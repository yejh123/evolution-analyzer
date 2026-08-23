"""Contract tests for method-neutral evolution performance plots."""

import csv
import importlib.util
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

SCRIPT_PATH = (
    Path(__file__).parents[1]
    / "skills"
    / "analyze-evolution-performance"
    / "scripts"
    / "plot_performance.py"
)
MODULE_SPEC = importlib.util.spec_from_file_location(
    "plot_performance_contract", SCRIPT_PATH
)
if MODULE_SPEC is None or MODULE_SPEC.loader is None:
    raise RuntimeError(f"Cannot load plotting script: {SCRIPT_PATH}")
PLOT_MODULE = importlib.util.module_from_spec(MODULE_SPEC)
MODULE_SPEC.loader.exec_module(PLOT_MODULE)


def make_point(
    *,
    iteration: int,
    performance: float,
    cost: float | None,
    is_frontier: bool = False,
) -> object:
    """Build a minimal point for cost-curve and display-order tests."""
    return PLOT_MODULE.CandidatePoint(
        run="search-a",
        iteration=iteration,
        performance=performance,
        cost=cost,
        role="candidate",
        is_frontier=is_frontier,
    )


class PerformancePlotContractTest(unittest.TestCase):
    """Verify legacy CSV compatibility and method-neutral curve semantics."""

    def test_csv_header_remains_backward_compatible(self) -> None:
        """Existing performance CSV producers must retain their contract."""
        self.assertEqual(
            PLOT_MODULE.CSV_COLUMNS,
            (
                "run",
                "candidate",
                "iteration",
                "performance",
                "cost",
                "status",
                "role",
                "frontier",
            ),
        )

    def test_cost_curve_respects_explicit_method_frontier(self) -> None:
        """Recorded frontier membership must not be replaced by analysis."""
        recorded_member = make_point(
            iteration=1,
            performance=0.5,
            cost=10.0,
            is_frontier=True,
        )
        dominating_nonmember = make_point(iteration=2, performance=0.8, cost=5.0)

        cost_curve = PLOT_MODULE._select_cost_curve(
            [recorded_member, dominating_nonmember],
            direction="higher",
        )

        self.assertEqual(cost_curve, [recorded_member])

    def test_cost_curve_derives_envelope_without_method_frontier(self) -> None:
        """Absent method membership produces an analytical non-dominated set."""
        low_cost = make_point(iteration=0, performance=0.6, cost=2.0)
        dominated = make_point(iteration=1, performance=0.5, cost=4.0)
        high_performance = make_point(iteration=2, performance=0.9, cost=6.0)

        cost_curve = PLOT_MODULE._select_cost_curve(
            [low_cost, dominated, high_performance],
            direction="higher",
        )

        self.assertEqual(cost_curve, [low_cost, high_performance])
        self.assertTrue(all(not point.is_frontier for point in cost_curve))

    def test_method_frontier_requires_aligned_cost(self) -> None:
        """A recorded but unplottable frontier must not become an envelope."""
        frontier_without_cost = make_point(
            iteration=1,
            performance=0.8,
            cost=None,
            is_frontier=True,
        )
        costed_nonmember = make_point(iteration=2, performance=0.7, cost=5.0)

        with self.assertRaisesRegex(ValueError, "no aligned candidate cost"):
            PLOT_MODULE._select_cost_curve(
                [frontier_without_cost, costed_nonmember],
                direction="higher",
            )

    def test_equal_display_positions_share_one_best_step(self) -> None:
        """A batch or partial-order layer may share one display coordinate."""
        first = make_point(iteration=3, performance=0.6, cost=2.0)
        second = make_point(iteration=3, performance=0.8, cost=3.0)
        later = make_point(iteration=4, performance=0.7, cost=1.0)

        positions, best_values = PLOT_MODULE._build_best_steps(
            [first, second, later],
            direction="higher",
        )

        self.assertEqual(positions, [3, 4])
        self.assertEqual(best_values, [0.8, 0.8])

    def test_reader_allows_multiple_or_no_selected_outputs(self) -> None:
        """Legacy final roles may encode any selected-output cardinality."""
        with TemporaryDirectory() as temporary_directory:
            csv_path = Path(temporary_directory) / "performance-points.csv"
            with csv_path.open("w", encoding="utf-8", newline="") as csv_file:
                writer = csv.DictWriter(csv_file, fieldnames=PLOT_MODULE.CSV_COLUMNS)
                writer.writeheader()
                writer.writerows(
                    [
                        {
                            "run": "search-with-two",
                            "candidate": version,
                            "iteration": position,
                            "performance": performance,
                            "cost": "",
                            "status": "valid",
                            "role": "final",
                            "frontier": "false",
                        }
                        for version, position, performance in (
                            ("checkpoint-a", 1, 0.7),
                            ("event-state-b", 2, 0.8),
                        )
                    ]
                )
                writer.writerow(
                    {
                        "run": "search-with-none",
                        "candidate": "checkpoint-c",
                        "iteration": 0,
                        "performance": 0.6,
                        "cost": "",
                        "status": "valid",
                        "role": "candidate",
                        "frontier": "false",
                    }
                )

            candidate_points = PLOT_MODULE._read_points(csv_path)

        selected_roles = [
            point.role for point in candidate_points if point.run == "search-with-two"
        ]
        unselected_roles = [
            point.role for point in candidate_points if point.run == "search-with-none"
        ]
        self.assertEqual(selected_roles, ["final", "final"])
        self.assertEqual(unselected_roles, ["candidate"])

    def test_repeated_assessments_share_candidate_coordinate(self) -> None:
        """One exact state must not move when it is assessed again."""
        with TemporaryDirectory() as temporary_directory:
            csv_path = Path(temporary_directory) / "performance-points.csv"
            with csv_path.open("w", encoding="utf-8", newline="") as csv_file:
                writer = csv.DictWriter(csv_file, fieldnames=PLOT_MODULE.CSV_COLUMNS)
                writer.writeheader()
                writer.writerows(
                    [
                        {
                            "run": "search-a",
                            "candidate": "same-state",
                            "iteration": iteration,
                            "performance": performance,
                            "cost": "",
                            "status": "valid",
                            "role": "final",
                            "frontier": "false",
                        }
                        for iteration, performance in ((4, 0.8), (10, 0.6))
                    ]
                )

            with self.assertRaisesRegex(ValueError, "different display coordinates"):
                PLOT_MODULE._read_dataset(csv_path)

    def test_cost_chart_skips_runs_without_aligned_cost(self) -> None:
        """A costed search unit remains plottable beside an uncosted unit."""
        grouped_points = {
            "costed": [make_point(iteration=0, performance=0.7, cost=1.0)],
            "uncosted": [make_point(iteration=0, performance=0.8, cost=None)],
        }
        with TemporaryDirectory() as temporary_directory:
            output_path = Path(temporary_directory) / "cost.png"
            PLOT_MODULE._render_cost_chart(
                grouped_points,
                output_path=output_path,
                title="Cost-performance tradeoff",
                performance_label="Accuracy",
                cost_label="Cost",
                direction="higher",
                cost_scale="linear",
                y_min=None,
                y_max=None,
            )

            self.assertTrue(output_path.is_file())

    def test_cost_chart_rejects_fully_uncosted_input(self) -> None:
        """Requesting a cost plot without any aligned cost must fail clearly."""
        grouped_points = {
            "uncosted": [make_point(iteration=0, performance=0.8, cost=None)]
        }
        with TemporaryDirectory() as temporary_directory:
            output_path = Path(temporary_directory) / "cost.png"
            with self.assertRaisesRegex(
                ValueError, "No run has aligned candidate cost"
            ):
                PLOT_MODULE._render_cost_chart(
                    grouped_points,
                    output_path=output_path,
                    title="Cost-performance tradeoff",
                    performance_label="Accuracy",
                    cost_label="Cost",
                    direction="higher",
                    cost_scale="linear",
                    y_min=None,
                    y_max=None,
                )


if __name__ == "__main__":
    unittest.main()
