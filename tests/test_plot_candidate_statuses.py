"""Regression tests for candidate lifecycle statuses used by plots."""

import csv
import importlib.util
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import ModuleType

REPOSITORY_ROOT = Path(__file__).parents[1]
PERFORMANCE_SCRIPT_PATH = (
    REPOSITORY_ROOT
    / "skills"
    / "analyze-evolution-performance"
    / "scripts"
    / "plot_performance.py"
)
LINEAGE_SCRIPT_PATH = (
    REPOSITORY_ROOT
    / "skills"
    / "analyze-candidate-lineage"
    / "scripts"
    / "plot_lineage.py"
)


def load_script_module(module_name: str, script_path: Path) -> ModuleType:
    """Load a plotting script as a module for direct contract tests."""
    module_spec = importlib.util.spec_from_file_location(module_name, script_path)
    if module_spec is None or module_spec.loader is None:
        raise RuntimeError(f"Cannot load plotting script: {script_path}")
    script_module = importlib.util.module_from_spec(module_spec)
    module_spec.loader.exec_module(script_module)
    return script_module


PERFORMANCE_MODULE = load_script_module("plot_performance", PERFORMANCE_SCRIPT_PATH)
LINEAGE_MODULE = load_script_module("plot_lineage", LINEAGE_SCRIPT_PATH)


class CandidateStatusPlotTest(unittest.TestCase):
    """Verify that materialized candidates can remain explicitly unevaluated."""

    def test_performance_reader_accepts_unevaluated_candidate(self) -> None:
        """An unevaluated row must validate and remain outside plotted points."""
        with TemporaryDirectory() as temporary_directory:
            csv_path = Path(temporary_directory) / "performance-points.csv"
            with csv_path.open("w", encoding="utf-8", newline="") as csv_file:
                writer = csv.DictWriter(
                    csv_file,
                    fieldnames=PERFORMANCE_MODULE.CSV_COLUMNS,
                )
                writer.writeheader()
                writer.writerows(
                    [
                        {
                            "run": "seed0",
                            "candidate": "c0",
                            "iteration": "0",
                            "performance": "50",
                            "cost": "10",
                            "status": "valid",
                            "role": "initial",
                            "frontier": "false",
                        },
                        {
                            "run": "seed0",
                            "candidate": "c1",
                            "iteration": "1",
                            "performance": "",
                            "cost": "",
                            "status": "unevaluated",
                            "role": "candidate",
                            "frontier": "false",
                        },
                    ]
                )

            candidate_points = PERFORMANCE_MODULE._read_points(csv_path)

        self.assertEqual(len(candidate_points), 1)

    def test_lineage_reader_accepts_unevaluated_node(self) -> None:
        """An unevaluated candidate must remain a node without a primary metric."""
        with TemporaryDirectory() as temporary_directory:
            directory_path = Path(temporary_directory)
            nodes_path = directory_path / "lineage-nodes.csv"
            edges_path = directory_path / "lineage-edges.csv"
            with nodes_path.open("w", encoding="utf-8", newline="") as nodes_file:
                writer = csv.DictWriter(
                    nodes_file, fieldnames=LINEAGE_MODULE.NODE_COLUMNS
                )
                writer.writeheader()
                writer.writerows(
                    [
                        {
                            "run": "seed0",
                            "candidate": "c0",
                            "iteration": "0",
                            "status": "seed",
                            "label": "Initial",
                            "primary_metric": "50",
                        },
                        {
                            "run": "seed0",
                            "candidate": "c1",
                            "iteration": "1",
                            "status": "unevaluated",
                            "label": "Materialized only",
                            "primary_metric": "",
                        },
                    ]
                )
            with edges_path.open("w", encoding="utf-8", newline="") as edges_file:
                writer = csv.DictWriter(
                    edges_file, fieldnames=LINEAGE_MODULE.EDGE_COLUMNS
                )
                writer.writeheader()

            nodes, _, _ = LINEAGE_MODULE._load_graph(nodes_path, edges_path)

        self.assertEqual([node["candidate"] for node in nodes], ["c0", "c1"])


if __name__ == "__main__":
    unittest.main()
