"""Focused contract and pagination tests for candidate lineage plots."""

import csv
import importlib.util
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import ModuleType

from matplotlib import image as matplotlib_image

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
                    {
                        "run": RUN_ID,
                        "candidate": "island-a/v1",
                        "iteration": "0",
                        "status": "seed",
                        "label": "Island A seed",
                        "primary_metric": "-12.5",
                    },
                    {
                        "run": RUN_ID,
                        "candidate": "island-b/v1",
                        "iteration": "0",
                        "status": "seed",
                        "label": "Island B seed",
                        "primary_metric": "150.25",
                    },
                    {
                        "run": RUN_ID,
                        "candidate": "migrant/v2",
                        "iteration": "1",
                        "status": "evaluated",
                        "label": "Recombined migrant",
                        "primary_metric": "3.5",
                    },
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

    def test_102_node_run_is_paginated_with_complete_coverage(self) -> None:
        """A 100-step lineage must render as bounded pages without losing nodes."""
        nodes = [
            {
                "run": RUN_ID,
                "candidate": f"candidate_{candidate_number:04d}",
                "iteration": str(min(candidate_number, 100)),
                "status": "seed" if candidate_number == 0 else "evaluated",
                "label": f"Version {candidate_number}",
                "primary_metric": str(candidate_number / 10),
            }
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
