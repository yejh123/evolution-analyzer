"""Regression tests for proposal-chain map formatting."""

import csv
import importlib.util
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

SCRIPT_PATH = (
    Path(__file__).parents[1]
    / "skills"
    / "analyze-proposal-chains"
    / "scripts"
    / "plot_proposal_chains.py"
)
MODULE_SPEC = importlib.util.spec_from_file_location(
    "plot_proposal_chains", SCRIPT_PATH
)
if MODULE_SPEC is None or MODULE_SPEC.loader is None:
    raise RuntimeError(f"Cannot load plotting script: {SCRIPT_PATH}")
PLOT_MODULE = importlib.util.module_from_spec(MODULE_SPEC)
MODULE_SPEC.loader.exec_module(PLOT_MODULE)


class ProposalChainPlotTest(unittest.TestCase):
    """Exercise sorting and cell text through the plotting module's public seams."""

    def test_read_rows_sorts_numbered_aliases_naturally(self) -> None:
        """Aliases with the same iteration must use numeric suffix order."""
        with TemporaryDirectory() as temporary_directory:
            csv_path = Path(temporary_directory) / "proposal-chains.csv"
            with csv_path.open("w", encoding="utf-8", newline="") as csv_file:
                writer = csv.DictWriter(csv_file, fieldnames=PLOT_MODULE.CSV_COLUMNS)
                writer.writeheader()
                for candidate in ("p10", "p9"):
                    writer.writerow(
                        {
                            "run": "seed0",
                            "candidate": candidate,
                            "iteration": "5",
                            "evidence": "Not identifiable",
                            "recorded_reason": "Not identifiable",
                            "mechanisms": "Focused change",
                            "outcome": "Dev 50%",
                            "next_response": "Not identifiable",
                            "analyst_critique": "Aggregate evaluation cannot isolate this mechanism.",
                            "causal_support": "partial",
                        }
                    )

            proposal_rows, _ = PLOT_MODULE.read_rows(
                input_path=csv_path,
                run_alias="seed0",
            )

        self.assertEqual([row["candidate"] for row in proposal_rows], ["p9", "p10"])

    def test_stage_label_is_bounded_to_its_box(self) -> None:
        """Long display text must be shortened before it reaches the figure."""
        long_label = " ".join(["candidate-specific causal limitation"] * 12)

        formatted_label = PLOT_MODULE.format_stage_label(long_label)
        formatted_lines = formatted_label.splitlines()

        self.assertLessEqual(len(formatted_lines), PLOT_MODULE.STAGE_TEXT_MAX_LINES)
        self.assertTrue(
            all(
                len(line) <= PLOT_MODULE.STAGE_TEXT_WRAP_WIDTH
                for line in formatted_lines
            )
        )
        self.assertTrue(formatted_label.endswith("..."))

    def test_missing_stage_breaks_connector_chain(self) -> None:
        """Arrows must not imply a chain through unavailable stages."""
        proposal_row = {
            "run": "seed0",
            "candidate": "p1",
            "iteration": "1",
            "evidence": "Not identifiable",
            "recorded_reason": "Not identifiable",
            "mechanisms": "Focused change",
            "outcome": "Dev 50%",
            "next_response": "Not identifiable",
            "analyst_critique": "Aggregate evaluation cannot isolate this mechanism.",
            "causal_support": "partial",
        }
        figure, axes = PLOT_MODULE.plt.subplots()
        self.addCleanup(PLOT_MODULE.plt.close, figure)

        PLOT_MODULE.add_arrows(
            axes=axes,
            proposal_row=proposal_row,
            y_position=1.0,
        )

        arrows = [
            patch
            for patch in axes.patches
            if isinstance(patch, PLOT_MODULE.FancyArrowPatch)
        ]
        self.assertEqual(len(arrows), 1)

    def test_candidate_labels_remain_distinct(self) -> None:
        """The plotter must not collapse user-provided aliases."""
        figure, axes = PLOT_MODULE.plt.subplots()
        self.addCleanup(PLOT_MODULE.plt.close, figure)
        for y_position, candidate in enumerate(("candidate_1", "c1"), start=1):
            proposal_row = {
                "candidate": candidate,
                "causal_support": "partial",
            }
            PLOT_MODULE.add_candidate_label(
                axes=axes,
                proposal_row=proposal_row,
                y_position=float(y_position),
            )

        displayed_labels = {text.get_text() for text in axes.texts}
        self.assertIn("candidate_1", displayed_labels)
        self.assertIn("c1", displayed_labels)


if __name__ == "__main__":
    unittest.main()
