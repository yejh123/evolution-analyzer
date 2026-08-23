"""Focused contract and pagination tests for candidate lineage plots."""

import csv
import importlib.util
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import ModuleType

from matplotlib import image as matplotlib_image
from matplotlib import pyplot as plt

REPOSITORY_ROOT = Path(__file__).parents[1]
LINEAGE_SCRIPT_PATH = (
    REPOSITORY_ROOT
    / "skills"
    / "analyze-candidate-lineage"
    / "scripts"
    / "plot_lineage.py"
)
RUN_ID = "population-run"


def _load_lineage_module() -> ModuleType:
    module_spec = importlib.util.spec_from_file_location(
        "plot_lineage_contract",
        LINEAGE_SCRIPT_PATH,
    )
    if module_spec is None or module_spec.loader is None:
        raise RuntimeError(f"Cannot load plotting script: {LINEAGE_SCRIPT_PATH}")
    lineage_module = importlib.util.module_from_spec(module_spec)
    module_spec.loader.exec_module(lineage_module)
    return lineage_module


LINEAGE_MODULE = _load_lineage_module()


def _write_rows(
    csv_path: Path,
    fieldnames: tuple[str, ...],
    rows: list[dict[str, str]],
) -> None:
    with csv_path.open("w", encoding="utf-8", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _node(
    candidate: str,
    *,
    display_alias: str,
    iteration: int,
    assessment_status: str = "valid",
    role: str = "candidate",
    frontier: str = "false",
    primary_metric: str = "",
) -> dict[str, str]:
    return {
        "run": RUN_ID,
        "candidate": candidate,
        "display_alias": display_alias,
        "iteration": str(iteration),
        "assessment_status": assessment_status,
        "role": role,
        "frontier": frontier,
        "label": f"Version {display_alias}",
        "primary_metric": primary_metric,
    }


class LineagePlotTest(unittest.TestCase):
    """Verify method-neutral metrics, multi-parent edges, and readable pages."""

    def test_generic_metric_and_multiple_implementation_parents_are_valid(self) -> None:
        """Native-scale metrics and recombination parents must remain representable."""
        with TemporaryDirectory() as temporary_directory:
            directory_path = Path(temporary_directory)
            nodes_path = directory_path / "nodes.csv"
            edges_path = directory_path / "edges.csv"
            _write_rows(
                nodes_path,
                LINEAGE_MODULE.NODE_COLUMNS,
                [
                    _node(
                        "island-a/v1",
                        display_alias="a1",
                        iteration=0,
                        role="initial",
                        primary_metric="-12.5",
                    ),
                    _node(
                        "island-b/v1",
                        display_alias="b1",
                        iteration=0,
                        role="initial",
                        primary_metric="150.25",
                    ),
                    _node(
                        "migrant/v2",
                        display_alias="m2",
                        iteration=1,
                        primary_metric="3.5",
                    ),
                ],
            )
            _write_rows(
                edges_path,
                LINEAGE_MODULE.EDGE_COLUMNS,
                [
                    {
                        "run": RUN_ID,
                        "source": "island-a/v1",
                        "target": "migrant/v2",
                        "relation": "implementation_base",
                        "confidence": "high",
                    },
                    {
                        "run": RUN_ID,
                        "source": "island-b/v1",
                        "target": "migrant/v2",
                        "relation": "implementation_base",
                        "confidence": "high",
                    },
                ],
            )

            nodes, edges, run = LINEAGE_MODULE._load_graph(nodes_path, edges_path)

        self.assertEqual(run, RUN_ID)
        self.assertEqual(nodes[0]["primary_metric"], "-12.5")
        self.assertEqual(len(edges), 2)

    def test_one_pair_can_have_multiple_evidenced_relations(self) -> None:
        """Structural inheritance and corrective influence must coexist."""
        with TemporaryDirectory() as temporary_directory:
            directory_path = Path(temporary_directory)
            nodes_path = directory_path / "nodes.csv"
            edges_path = directory_path / "edges.csv"
            _write_rows(
                nodes_path,
                LINEAGE_MODULE.NODE_COLUMNS,
                [
                    _node("source", display_alias="s", iteration=0),
                    _node("target", display_alias="t", iteration=1),
                ],
            )
            relation_rows = [
                {
                    "run": RUN_ID,
                    "source": "source",
                    "target": "target",
                    "relation": relation,
                    "confidence": "high",
                }
                for relation in ("implementation_base", "negative_example")
            ]
            _write_rows(edges_path, LINEAGE_MODULE.EDGE_COLUMNS, relation_rows)

            _, edges, _ = LINEAGE_MODULE._load_graph(nodes_path, edges_path)

        self.assertEqual(edges, relation_rows)
        self.assertNotEqual(
            LINEAGE_MODULE._edge_curve(
                relation="implementation_base",
                iteration_span=1,
                source_position=(0.0, 0.0),
            ),
            LINEAGE_MODULE._edge_curve(
                relation="negative_example",
                iteration_span=1,
                source_position=(0.0, 0.0),
            ),
        )

    def test_duplicate_relation_for_one_pair_is_rejected(self) -> None:
        """The same directed relation must not be emitted twice."""
        with TemporaryDirectory() as temporary_directory:
            directory_path = Path(temporary_directory)
            nodes_path = directory_path / "nodes.csv"
            edges_path = directory_path / "edges.csv"
            _write_rows(
                nodes_path,
                LINEAGE_MODULE.NODE_COLUMNS,
                [
                    _node("source", display_alias="s", iteration=0),
                    _node("target", display_alias="t", iteration=1),
                ],
            )
            duplicate_relation = {
                "run": RUN_ID,
                "source": "source",
                "target": "target",
                "relation": "implementation_base",
                "confidence": "high",
            }
            _write_rows(
                edges_path,
                LINEAGE_MODULE.EDGE_COLUMNS,
                [duplicate_relation, duplicate_relation],
            )

            with self.assertRaisesRegex(
                ValueError,
                "duplicates source-target-relation",
            ):
                LINEAGE_MODULE._load_graph(nodes_path, edges_path)

    def test_duplicate_display_alias_is_rejected(self) -> None:
        """Distinct exact IDs must not become ambiguous in the graph."""
        with TemporaryDirectory() as temporary_directory:
            directory_path = Path(temporary_directory)
            nodes_path = directory_path / "nodes.csv"
            edges_path = directory_path / "edges.csv"
            _write_rows(
                nodes_path,
                LINEAGE_MODULE.NODE_COLUMNS,
                [
                    _node("candidate/exact-1", display_alias="c1", iteration=0),
                    _node("candidate/exact-2", display_alias="c1", iteration=1),
                ],
            )
            _write_rows(edges_path, LINEAGE_MODULE.EDGE_COLUMNS, [])

            with self.assertRaisesRegex(ValueError, "duplicate display alias"):
                LINEAGE_MODULE._load_graph(nodes_path, edges_path)

    def test_legacy_dev_percentage_header_remains_readable(self) -> None:
        """The previous node contract must normalize to the generic metric field."""
        with TemporaryDirectory() as temporary_directory:
            directory_path = Path(temporary_directory)
            nodes_path = directory_path / "nodes.csv"
            edges_path = directory_path / "edges.csv"
            _write_rows(
                nodes_path,
                LINEAGE_MODULE.LEGACY_NODE_COLUMNS,
                [
                    {
                        "run": RUN_ID,
                        "candidate": "seed",
                        "iteration": "0",
                        "status": "seed",
                        "label": "Initial version",
                        "dev_performance_pct": "50",
                    }
                ],
            )
            _write_rows(edges_path, LINEAGE_MODULE.EDGE_COLUMNS, [])

            nodes, _, _ = LINEAGE_MODULE._load_graph(nodes_path, edges_path)

        self.assertEqual(nodes[0]["primary_metric"], "50")
        self.assertNotIn("dev_performance_pct", nodes[0])
        self.assertEqual(nodes[0]["display_alias"], "seed")
        self.assertEqual(nodes[0]["assessment_status"], "valid")
        self.assertEqual(nodes[0]["role"], "initial")
        self.assertEqual(nodes[0]["frontier"], "false")

    def test_legacy_generic_metric_header_has_deterministic_mapping(self) -> None:
        """Every combined legacy status must map to fixed orthogonal fields."""
        legacy_statuses = list(LINEAGE_MODULE.LEGACY_STATUS_DIMENSIONS)
        with TemporaryDirectory() as temporary_directory:
            directory_path = Path(temporary_directory)
            nodes_path = directory_path / "nodes.csv"
            edges_path = directory_path / "edges.csv"
            _write_rows(
                nodes_path,
                LINEAGE_MODULE.LEGACY_PRIMARY_METRIC_NODE_COLUMNS,
                [
                    {
                        "run": RUN_ID,
                        "candidate": f"legacy-{status}",
                        "iteration": str(iteration),
                        "status": status,
                        "label": status,
                        "primary_metric": "1",
                    }
                    for iteration, status in enumerate(legacy_statuses)
                ],
            )
            _write_rows(edges_path, LINEAGE_MODULE.EDGE_COLUMNS, [])

            nodes, _, _ = LINEAGE_MODULE._load_graph(nodes_path, edges_path)

        dimensions_by_status = {
            status: (
                node["assessment_status"],
                node["role"],
                node["frontier"],
            )
            for status, node in zip(legacy_statuses, nodes, strict=True)
        }
        self.assertEqual(
            dimensions_by_status,
            LINEAGE_MODULE.LEGACY_STATUS_DIMENSIONS,
        )

    def test_multiple_disconnected_initials_keep_distinct_positions(self) -> None:
        """Centering must not collapse multiple disconnected initial nodes."""
        nodes = [
            _node(
                f"initial-{initial_number}",
                display_alias=f"i{initial_number}",
                iteration=0,
                role="initial",
            )
            for initial_number in range(3)
        ]
        positions = LINEAGE_MODULE._assign_compact_positions(nodes, [])

        centered_positions = LINEAGE_MODULE._center_single_disconnected_initial(
            nodes=nodes,
            edges=[],
            positions=positions,
        )

        self.assertEqual(centered_positions, positions)
        self.assertEqual(
            len({position[1] for position in centered_positions.values()}),
            len(nodes),
        )

    def test_future_page_source_label_preserves_page_and_display(self) -> None:
        """Off-page context must not claim a future source is from a prior page."""
        nodes = [
            _node("target", display_alias="target", iteration=0),
            _node("middle", display_alias="middle", iteration=1),
            _node("future-source", display_alias="future", iteration=4),
        ]
        edges = [
            {
                "run": RUN_ID,
                "source": "future-source",
                "target": "target",
                "relation": "negative_example",
                "confidence": "high",
            }
        ]
        pages = LINEAGE_MODULE._plan_graph_pages(
            nodes,
            max_nodes_per_page=2,
            max_iteration_span=10,
        )
        page_numbers = LINEAGE_MODULE._candidate_page_numbers(pages)
        page_nodes, page_edges, context_details = LINEAGE_MODULE._prepare_page_graph(
            page=pages[0],
            page_numbers=page_numbers,
            nodes=nodes,
            edges=edges,
        )
        positions = LINEAGE_MODULE._assign_compact_positions(page_nodes, page_edges)
        figure, axes = plt.subplots()
        try:
            LINEAGE_MODULE._draw_nodes(
                axes=axes,
                nodes=page_nodes,
                positions=positions,
                uses_compact_labels=True,
                metric_label="Score",
                metric_suffix="",
                context_details=context_details,
            )
            rendered_labels = [label.get_text() for label in axes.texts]
            LINEAGE_MODULE._style_axes(
                axes=axes,
                nodes=page_nodes,
                positions=positions,
                subtitle=RUN_ID,
                vertical_margin=LINEAGE_MODULE.COMPACT_VERTICAL_MARGIN,
                page_number=1,
                page_count=len(pages),
                has_context_nodes=True,
            )
            tick_labels = [label.get_text() for label in axes.get_xticklabels()]
        finally:
            plt.close(figure)

        self.assertEqual(context_details["future-source"], (4, 2))
        self.assertTrue(
            any("future\npage 2, display 4" in label for label in rendered_labels)
        )
        self.assertIn("Off-page", tick_labels)
        self.assertTrue(all("Prior page" not in label for label in tick_labels))

    def test_102_node_run_is_paginated_with_complete_coverage(self) -> None:
        """A 100-step lineage must render as bounded pages without losing nodes."""
        nodes = [
            _node(
                f"candidate_{candidate_number:04d}",
                display_alias=f"c{candidate_number}",
                iteration=min(candidate_number, 100),
                role="initial" if candidate_number == 0 else "candidate",
                primary_metric=str(candidate_number / 10),
            )
            for candidate_number in range(102)
        ]
        edges = [
            {
                "run": RUN_ID,
                "source": f"candidate_{candidate_number - 1:04d}",
                "target": f"candidate_{candidate_number:04d}",
                "relation": "implementation_base",
                "confidence": "high",
            }
            for candidate_number in range(1, 102)
        ]
        pages = LINEAGE_MODULE._plan_graph_pages(
            nodes,
            max_nodes_per_page=LINEAGE_MODULE.DEFAULT_MAX_NODES_PER_PAGE,
            max_iteration_span=LINEAGE_MODULE.DEFAULT_MAX_ITERATION_SPAN,
        )
        primary_candidates = {
            candidate for page in pages for candidate in page.primary_candidates
        }

        self.assertGreater(len(pages), 1)
        self.assertEqual(primary_candidates, {node["candidate"] for node in nodes})
        self.assertTrue(
            all(
                len(page.primary_candidates)
                <= LINEAGE_MODULE.DEFAULT_MAX_NODES_PER_PAGE
                for page in pages
            )
        )

        page_numbers = LINEAGE_MODULE._candidate_page_numbers(pages)
        rendered_edges = []
        for page in pages:
            _, page_edges, _ = LINEAGE_MODULE._prepare_page_graph(
                page=page,
                page_numbers=page_numbers,
                nodes=nodes,
                edges=edges,
            )
            rendered_edges.extend(page_edges)
        self.assertEqual(rendered_edges, edges)

        with TemporaryDirectory() as temporary_directory:
            output_path = Path(temporary_directory) / "lineage.png"
            output_paths = LINEAGE_MODULE._render_graph(
                nodes=nodes,
                edges=edges,
                output_path=output_path,
                subtitle=RUN_ID,
                metric_label="Reward",
                metric_suffix="",
                max_nodes_per_page=LINEAGE_MODULE.DEFAULT_MAX_NODES_PER_PAGE,
                max_iteration_span=LINEAGE_MODULE.DEFAULT_MAX_ITERATION_SPAN,
            )
            image_widths = [
                matplotlib_image.imread(page_path).shape[1]
                for page_path in output_paths
            ]

            self.assertEqual(len(output_paths), len(pages))
            self.assertTrue(all(page_path.is_file() for page_path in output_paths))
            self.assertFalse(output_path.exists())
            self.assertTrue(all(width <= 3000 for width in image_widths))


if __name__ == "__main__":
    unittest.main()
