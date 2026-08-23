#!/usr/bin/env python3
"""Render one run's candidate decision chains as a readable stage map."""

import argparse
import csv
import re
import textwrap
from pathlib import Path
from typing import NamedTuple

import matplotlib

matplotlib.use("Agg")

from matplotlib import pyplot as plt  # noqa: E402
from matplotlib.axes import Axes  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

CsvRow = dict[str, str]


class _Stage(NamedTuple):
    key: str
    title: str
    x_position: float
    width: float
    fill_color: str
    edge_color: str


CSV_COLUMNS = (
    "run",
    "candidate",
    "iteration",
    "evidence",
    "recorded_reason",
    "mechanisms",
    "outcome",
    "next_response",
    "analyst_critique",
    "causal_support",
)
STAGES = (
    _Stage("evidence", "Evidence", 13.0, 13.0, "#EAF2FF", "#3B73C5"),
    _Stage("recorded_reason", "Recorded reason", 27.5, 14.0, "#F1ECFF", "#7656B3"),
    _Stage("mechanisms", "Mechanisms", 43.0, 14.0, "#FFF2DE", "#C47A16"),
    _Stage("outcome", "Outcome", 58.5, 12.0, "#E8F6EE", "#33845A"),
    _Stage(
        "next_response",
        "Next optimizer\nresponse",
        72.0,
        12.5,
        "#E8F7F8",
        "#26808A",
    ),
    _Stage(
        "analyst_critique",
        "Analyst critique",
        86.0,
        13.0,
        "#F2F3F5",
        "#657184",
    ),
)
SUPPORT_STYLES = {
    "direct": ("#DDF3E5", "#247549"),
    "partial": ("#FFF0D6", "#A96500"),
    "not_established": ("#EEF0F3", "#667085"),
}
FIGURE_WIDTH = 30.0
ROW_GAP = 1.9
ROW_HEIGHT = 1.55
HEADER_HEIGHT = 4.4
FOOTER_HEIGHT = 1.2
BOX_FONT_SIZE = 14.0
OUTPUT_DPI = 150
MAX_ROWS_PER_PAGE = 12
BACKGROUND_COLOR = "#FBFCFE"
PRIMARY_TEXT_COLOR = "#172033"
SECONDARY_TEXT_COLOR = "#657184"
BODY_TEXT_COLOR = "#24324A"
ARROW_COLOR = "#A5ADBA"
DIVIDER_COLOR = "#BBC1CB"
ROW_BACKGROUND_COLOR = "#F6F8FB"
CANVAS_LEFT = 0.0
CANVAS_RIGHT = 100.0
CANVAS_BOTTOM = 0.2
TITLE_X_POSITION = 1.5
CANDIDATE_X_POSITION = 6.4
ANALYST_DIVIDER_X_POSITION = 85.0
FOOTER_NOTE_X_POSITION = 98.5
ROW_BACKGROUND_X_POSITION = 1.0
ROW_BACKGROUND_WIDTH = 98.0
ROW_BACKGROUND_HEIGHT = 1.8
STAGE_TEXT_WRAP_WIDTH = 24
STAGE_TEXT_MAX_LINES = 4
MISSING_STAGE_LABEL = "Not identifiable"
CANDIDATE_ALIAS_PATTERN = re.compile(
    r"^(?P<prefix>.*?)(?P<number>\d+)(?P<suffix>[a-z]*)$"
)


def parse_arguments() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(description="Render one run's decision-chain map.")
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--run", default=None)
    parser.add_argument("--subtitle", default=None)
    return parser.parse_args()


def candidate_sort_key(candidate: str) -> tuple[int, str, int, str, str]:
    """Return a natural sort key for concise candidate aliases."""
    match = CANDIDATE_ALIAS_PATTERN.fullmatch(candidate)
    if match is None:
        return (1, candidate, 0, "", candidate)
    return (
        0,
        match.group("prefix"),
        int(match.group("number")),
        match.group("suffix"),
        candidate,
    )


def format_stage_label(label: str) -> str:
    """Shorten and wrap display text so it fits inside one stage box."""
    normalized_label = " ".join(label.split())
    wrapped_lines = textwrap.wrap(
        normalized_label,
        width=STAGE_TEXT_WRAP_WIDTH,
        break_long_words=True,
        break_on_hyphens=False,
    )
    if len(wrapped_lines) <= STAGE_TEXT_MAX_LINES:
        return "\n".join(wrapped_lines)
    final_line = textwrap.shorten(
        " ".join(wrapped_lines[STAGE_TEXT_MAX_LINES - 1 :]),
        width=STAGE_TEXT_WRAP_WIDTH,
        placeholder="...",
    )
    return "\n".join([*wrapped_lines[: STAGE_TEXT_MAX_LINES - 1], final_line])


def read_rows(input_path: Path, run_alias: str | None) -> tuple[list[CsvRow], str]:
    """Read and validate rows for exactly one run."""
    if not input_path.is_file():
        raise FileNotFoundError(f"Proposal CSV does not exist: {input_path}")
    with input_path.open(encoding="utf-8", newline="") as input_file:
        reader = csv.DictReader(input_file)
        if tuple(reader.fieldnames or ()) != CSV_COLUMNS:
            raise ValueError(f"CSV header must be: {','.join(CSV_COLUMNS)}")
        all_proposal_rows = list(reader)
    available_runs = {proposal_row["run"] for proposal_row in all_proposal_rows}
    if run_alias is None:
        if len(available_runs) != 1:
            raise ValueError("Use --run when the CSV contains multiple runs.")
        selected_run = available_runs.pop()
    else:
        selected_run = run_alias
        if selected_run not in available_runs:
            raise ValueError(f"Run alias is absent from CSV: {selected_run}")
    selected_rows = [
        proposal_row
        for proposal_row in all_proposal_rows
        if proposal_row["run"] == selected_run
    ]
    if not selected_rows:
        raise ValueError("Selected run has no proposal rows.")
    candidates: set[str] = set()
    for row_number, proposal_row in enumerate(selected_rows, start=2):
        candidate = proposal_row["candidate"]
        if not candidate or candidate in candidates:
            raise ValueError(f"Candidate is empty or duplicated near row {row_number}.")
        candidates.add(candidate)
        try:
            iteration = int(proposal_row["iteration"])
        except ValueError as error:
            raise ValueError(f"Iteration is invalid near row {row_number}.") from error
        if iteration < 0 or proposal_row["causal_support"] not in SUPPORT_STYLES:
            raise ValueError(
                f"Row {row_number} has invalid iteration or causal support."
            )
        if any(not proposal_row[column] for column in CSV_COLUMNS):
            raise ValueError(f"Row {row_number} contains an empty field.")
    selected_rows.sort(
        key=lambda proposal_row: (
            int(proposal_row["iteration"]),
            candidate_sort_key(proposal_row["candidate"]),
        )
    )
    return selected_rows, selected_run


def add_stage_box(
    axes: Axes,
    *,
    x_position: float,
    y_position: float,
    width: float,
    fill_color: str,
    edge_color: str,
    label: str,
) -> None:
    """Draw one rounded stage box."""
    axes.add_patch(
        FancyBboxPatch(
            (x_position, y_position - ROW_HEIGHT / 2),
            width,
            ROW_HEIGHT,
            boxstyle="round,pad=0.16,rounding_size=0.18",
            facecolor=fill_color,
            edgecolor=edge_color,
            linewidth=1.7,
        )
    )
    axes.text(
        x_position + width / 2,
        y_position,
        format_stage_label(label),
        ha="center",
        va="center",
        color=BODY_TEXT_COLOR,
        fontsize=BOX_FONT_SIZE,
        linespacing=1.1,
    )


def add_candidate_label(axes: Axes, *, proposal_row: CsvRow, y_position: float) -> None:
    """Draw one candidate identifier and causal-support badge."""
    fill_color, edge_color = SUPPORT_STYLES[proposal_row["causal_support"]]
    candidate = proposal_row["candidate"]
    axes.text(
        CANDIDATE_X_POSITION,
        y_position + 0.27,
        candidate,
        ha="center",
        va="center",
        color=PRIMARY_TEXT_COLOR,
        fontsize=17.0,
        fontweight="bold",
    )
    axes.text(
        CANDIDATE_X_POSITION,
        y_position - 0.38,
        proposal_row["causal_support"].replace("_", " "),
        ha="center",
        va="center",
        color=edge_color,
        fontsize=12.5,
        fontweight="bold",
        bbox={
            "boxstyle": "round,pad=0.28",
            "facecolor": fill_color,
            "edgecolor": edge_color,
        },
    )


def is_identifiable_stage(label: str) -> bool:
    """Return whether a stage label represents saved information."""
    return " ".join(label.split()).casefold() != MISSING_STAGE_LABEL.casefold()


def add_arrows(
    axes: Axes,
    *,
    proposal_row: CsvRow,
    y_position: float,
) -> None:
    """Connect adjacent decision stages only when both are identifiable."""
    chronological_stages = STAGES[:5]
    for left_stage, right_stage in zip(chronological_stages, chronological_stages[1:]):
        if not all(
            is_identifiable_stage(proposal_row[stage.key])
            for stage in (left_stage, right_stage)
        ):
            continue
        axes.add_patch(
            FancyArrowPatch(
                (
                    left_stage.x_position + left_stage.width + 0.12,
                    y_position,
                ),
                (right_stage.x_position - 0.12, y_position),
                arrowstyle="-|>",
                mutation_scale=16,
                color=ARROW_COLOR,
                linewidth=1.5,
            )
        )


def add_headers(axes: Axes, *, top_row_y: float) -> None:
    """Draw stage headers and optimizer-versus-analyst role headers."""
    for stage in STAGES:
        axes.text(
            stage.x_position + stage.width / 2,
            top_row_y + 1.38,
            stage.title,
            ha="center",
            color=stage.edge_color,
            fontsize=19.0,
            fontweight="bold",
        )
    role_headers = (
        (35.5, "GENERATION / UPDATE DECISION"),
        (71.0, "AFTER DECISION"),
        (92.5, "ANALYST VIEW"),
    )
    for x_position, title in role_headers:
        axes.text(
            x_position,
            top_row_y + 2.16,
            title,
            ha="center",
            color="#596579",
            fontsize=15.5,
            fontweight="bold",
        )


def add_legend(axes: Axes) -> None:
    """Draw the causal-support legend."""
    axes.text(
        TITLE_X_POSITION,
        0.55,
        "Causal support",
        fontsize=14.0,
        fontweight="bold",
        color="#596579",
    )
    positions = ((9.0, "direct"), (18.5, "partial"), (30.7, "not_established"))
    for x_position, support in positions:
        fill_color, edge_color = SUPPORT_STYLES[support]
        axes.text(
            x_position,
            0.55,
            support.replace("_", " "),
            fontsize=13.0,
            color=edge_color,
            fontweight="bold",
            bbox={
                "boxstyle": "round,pad=0.25",
                "facecolor": fill_color,
                "edgecolor": edge_color,
            },
        )
    axes.text(
        FOOTER_NOTE_X_POSITION,
        0.55,
        "Missing stages break arrows; see the report for complete chains.",
        ha="right",
        fontsize=12.5,
        color="#7A8495",
    )


def build_page_path(output_path: Path, page_number: int, page_count: int) -> Path:
    """Return the output path for one rendered page."""
    if page_count == 1:
        return output_path
    return output_path.with_name(
        f"{output_path.stem}-part{page_number}{output_path.suffix}"
    )


def create_page_canvas(*, figure_height: float) -> tuple[plt.Figure, Axes]:
    """Create and configure a blank proposal-chain page."""
    figure, axes = plt.subplots(figsize=(FIGURE_WIDTH, figure_height))
    figure.patch.set_facecolor(BACKGROUND_COLOR)
    axes.set_facecolor(BACKGROUND_COLOR)
    axes.set_xlim(CANVAS_LEFT, CANVAS_RIGHT)
    axes.set_ylim(CANVAS_BOTTOM, figure_height)
    axes.axis("off")
    return figure, axes


def add_page_title(
    axes: Axes,
    *,
    figure_height: float,
    subtitle: str,
) -> None:
    """Draw the page title and its run or pagination subtitle."""
    axes.text(
        TITLE_X_POSITION,
        figure_height - 0.35,
        "Search Decision Chain Map",
        ha="left",
        va="top",
        fontsize=34,
        fontweight="bold",
        color=PRIMARY_TEXT_COLOR,
    )
    axes.text(
        TITLE_X_POSITION,
        figure_height - 1.25,
        subtitle,
        ha="left",
        va="top",
        fontsize=18,
        color=SECONDARY_TEXT_COLOR,
    )


def build_page_subtitle(
    *,
    subtitle: str | None,
    run_alias: str,
    first_candidate_number: int,
    page_candidate_count: int,
    total_candidate_count: int,
) -> str:
    """Return a concise run and pagination label."""
    subtitle_prefix = subtitle or run_alias
    if page_candidate_count == total_candidate_count:
        return subtitle_prefix
    last_candidate_number = first_candidate_number + page_candidate_count - 1
    return (
        f"{subtitle_prefix} | rows {first_candidate_number}"
        f"-{last_candidate_number} of {total_candidate_count}"
    )


def add_proposal_rows(
    axes: Axes,
    *,
    proposal_rows: list[CsvRow],
    top_row_y: float,
) -> None:
    """Draw every candidate row and its six decision stages."""
    for row_index, proposal_row in enumerate(proposal_rows):
        y_position = top_row_y - row_index * ROW_GAP
        if row_index % 2 == 0:
            axes.add_patch(
                FancyBboxPatch(
                    (ROW_BACKGROUND_X_POSITION, y_position - ROW_BACKGROUND_HEIGHT / 2),
                    ROW_BACKGROUND_WIDTH,
                    ROW_BACKGROUND_HEIGHT,
                    boxstyle="round,pad=0.04,rounding_size=0.12",
                    facecolor=ROW_BACKGROUND_COLOR,
                    edgecolor="none",
                )
            )
        add_candidate_label(
            axes=axes,
            proposal_row=proposal_row,
            y_position=y_position,
        )
        add_arrows(axes=axes, proposal_row=proposal_row, y_position=y_position)
        for stage in STAGES:
            add_stage_box(
                axes=axes,
                x_position=stage.x_position,
                y_position=y_position,
                width=stage.width,
                fill_color=stage.fill_color,
                edge_color=stage.edge_color,
                label=proposal_row[stage.key],
            )


def render_page(
    proposal_rows: list[CsvRow],
    run_alias: str,
    output_path: Path,
    *,
    subtitle: str | None,
    first_candidate_number: int,
    total_candidate_count: int,
) -> None:
    """Render one readable page of a run-level proposal-chain map."""
    figure_height = HEADER_HEIGHT + FOOTER_HEIGHT + len(proposal_rows) * ROW_GAP
    top_row_y = figure_height - HEADER_HEIGHT
    figure, axes = create_page_canvas(figure_height=figure_height)
    page_subtitle = build_page_subtitle(
        subtitle=subtitle,
        run_alias=run_alias,
        first_candidate_number=first_candidate_number,
        page_candidate_count=len(proposal_rows),
        total_candidate_count=total_candidate_count,
    )
    add_page_title(axes=axes, figure_height=figure_height, subtitle=page_subtitle)
    add_headers(axes=axes, top_row_y=top_row_y)
    axes.plot(
        [ANALYST_DIVIDER_X_POSITION, ANALYST_DIVIDER_X_POSITION],
        [1.2, top_row_y + 1.75],
        color=DIVIDER_COLOR,
        linewidth=1.6,
        linestyle=(0, (4, 4)),
    )
    add_proposal_rows(axes=axes, proposal_rows=proposal_rows, top_row_y=top_row_y)
    add_legend(axes=axes)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(
        output_path,
        dpi=OUTPUT_DPI,
        bbox_inches="tight",
        facecolor=figure.get_facecolor(),
    )
    plt.close(figure)


def render(
    proposal_rows: list[CsvRow],
    run_alias: str,
    output_path: Path,
    *,
    subtitle: str | None,
) -> list[Path]:
    """Render one run as one or more readable proposal-chain map pages."""
    pages = [
        proposal_rows[start_index : start_index + MAX_ROWS_PER_PAGE]
        for start_index in range(0, len(proposal_rows), MAX_ROWS_PER_PAGE)
    ]
    rendered_paths: list[Path] = []
    for page_index, page_rows in enumerate(pages):
        page_path = build_page_path(
            output_path=output_path,
            page_number=page_index + 1,
            page_count=len(pages),
        )
        render_page(
            proposal_rows=page_rows,
            run_alias=run_alias,
            output_path=page_path,
            subtitle=subtitle,
            first_candidate_number=page_index * MAX_ROWS_PER_PAGE + 1,
            total_candidate_count=len(proposal_rows),
        )
        rendered_paths.append(page_path)
    return rendered_paths


def main() -> None:
    """Read one run from CSV and render its proposal-chain map."""
    arguments = parse_arguments()
    proposal_rows, run_alias = read_rows(
        input_path=arguments.input,
        run_alias=arguments.run,
    )
    rendered_paths = render(
        proposal_rows=proposal_rows,
        run_alias=run_alias,
        output_path=arguments.output,
        subtitle=arguments.subtitle,
    )
    for rendered_path in rendered_paths:
        print(rendered_path)


if __name__ == "__main__":
    main()
