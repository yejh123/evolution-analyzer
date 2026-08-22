#!/usr/bin/env python3
"""Render an evidence-backed candidate lineage graph from compact CSV files."""

import argparse
import csv
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

from matplotlib import pyplot as plt  # noqa: E402
from matplotlib.axes import Axes  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import FancyArrowPatch  # noqa: E402
from matplotlib.ticker import MaxNLocator  # noqa: E402

NODE_COLUMNS = ("run", "candidate", "iteration", "role", "is_target")
EDGE_COLUMNS = ("run", "source", "target", "relation", "subject", "confidence")
VALID_ROLES = {"candidate", "initial", "final", "initial_final"}
RELATION_STYLES = {
    "content_equivalent": ("#7A8799", "--"),
    "editing_base": ("#3474D4", "-"),
    "implementation_reuse": ("#2FA17A", "-"),
    "idea_reuse": ("#8B70C9", ":"),
    "negative_reference": ("#D9534F", "-."),
    "influence_unresolved": ("#7A8799", ":"),
}
CONFIDENCE_STYLES = {
    "high": (2.8, 0.95),
    "medium": (2.0, 0.75),
    "low": (1.4, 0.50),
}
TEXT_COLOR = "#4E5E79"
GRID_COLOR = "#DCE6F2"
NODE_FILL = "#E8EEF7"
TARGET_BORDER = "#1F2937"
FIGURE_WIDTH = 12.0
PANEL_HEIGHT = 3.2
OUTPUT_DPI = 180
NODE_SIZE = 150
TARGET_NODE_SIZE = 210
LABEL_LIMIT = 24
SAME_ITERATION_GAP = 0.16
VERTICAL_MARGIN = 0.45


@dataclass(frozen=True)
class CandidateNode:
    """One candidate displayed in the lineage graph."""

    run: str
    candidate: str
    iteration: int | None
    role: str
    is_target: bool


@dataclass(frozen=True)
class LineageEdge:
    """One evidence-backed relation displayed in the lineage graph."""

    run: str
    source: str
    target: str
    relation: str
    subject: str
    confidence: str


def _parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Render a candidate lineage graph.")
    parser.add_argument("--nodes", required=True, type=Path)
    parser.add_argument("--edges", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--title", default="Candidate lineage")
    return parser.parse_args()


def _read_rows(csv_path: Path, expected_columns: tuple[str, ...]) -> list[dict[str, str]]:
    if not csv_path.is_file():
        raise FileNotFoundError(f"CSV file does not exist: {csv_path}")
    with csv_path.open(encoding="utf-8", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        if tuple(reader.fieldnames or ()) != expected_columns:
            raise ValueError(f"CSV header must be: {','.join(expected_columns)}")
        return list(reader)


def _read_nodes(nodes_path: Path) -> list[CandidateNode]:
    candidate_nodes: list[CandidateNode] = []
    seen_candidates: set[tuple[str, str]] = set()
    for row_number, row in enumerate(
        _read_rows(nodes_path, NODE_COLUMNS), start=2
    ):
        run = row["run"].strip()
        candidate = row["candidate"].strip()
        role = row["role"].strip()
        target_value = row["is_target"].strip().lower()
        if not run or not candidate:
            raise ValueError(f"Node row {row_number} must name run and candidate.")
        if role not in VALID_ROLES:
            raise ValueError(f"Node row {row_number} has invalid role: {role!r}.")
        if target_value not in {"true", "false"}:
            raise ValueError(f"Node row {row_number} has invalid is_target value.")
        try:
            iteration = int(row["iteration"]) if row["iteration"].strip() else None
        except ValueError as error:
            raise ValueError(f"Node row {row_number} has invalid iteration.") from error
        if iteration is not None and iteration < 0:
            raise ValueError(f"Node row {row_number} has negative iteration.")
        candidate_key = (run, candidate)
        if candidate_key in seen_candidates:
            raise ValueError(f"Duplicate node: {run}/{candidate}")
        seen_candidates.add(candidate_key)
        candidate_nodes.append(
            CandidateNode(
                run=run,
                candidate=candidate,
                iteration=iteration,
                role=role,
                is_target=target_value == "true",
            )
        )
    if not candidate_nodes:
        raise ValueError("Node CSV contains no candidates.")
    return candidate_nodes


def _read_edges(edges_path: Path) -> list[LineageEdge]:
    lineage_edges: list[LineageEdge] = []
    for row_number, row in enumerate(
        _read_rows(edges_path, EDGE_COLUMNS), start=2
    ):
        run = row["run"].strip()
        source = row["source"].strip()
        target = row["target"].strip()
        relation = row["relation"].strip()
        subject = row["subject"].strip()
        confidence = row["confidence"].strip()
        if not run or not source or not target or not subject:
            raise ValueError(f"Edge row {row_number} has an empty required field.")
        if relation not in RELATION_STYLES:
            raise ValueError(f"Edge row {row_number} has invalid relation: {relation!r}.")
        if confidence not in CONFIDENCE_STYLES:
            raise ValueError(
                f"Edge row {row_number} has invalid confidence: {confidence!r}."
            )
        lineage_edges.append(
            LineageEdge(
                run=run,
                source=source,
                target=target,
                relation=relation,
                subject=subject,
                confidence=confidence,
            )
        )
    return lineage_edges


def _validate_references(
    candidate_nodes: list[CandidateNode], lineage_edges: list[LineageEdge]
) -> None:
    node_keys = {(node.run, node.candidate) for node in candidate_nodes}
    for lineage_edge in lineage_edges:
        for candidate in (lineage_edge.source, lineage_edge.target):
            if (lineage_edge.run, candidate) not in node_keys:
                raise ValueError(
                    f"Edge references missing node: {lineage_edge.run}/{candidate}"
                )


def _group_by_run(values: list[CandidateNode] | list[LineageEdge]) -> dict[str, list]:
    grouped_values: dict[str, list] = defaultdict(list)
    for value in values:
        grouped_values[value.run].append(value)
    return dict(grouped_values)


def _assign_positions(
    candidate_nodes: list[CandidateNode],
) -> dict[str, tuple[float, float]]:
    sorted_nodes = sorted(
        candidate_nodes,
        key=lambda node: (
            node.iteration is None,
            node.iteration if node.iteration is not None else 0,
            node.candidate,
        ),
    )
    fallback_start = max(
        (node.iteration for node in sorted_nodes if node.iteration is not None),
        default=-1,
    ) + 1
    nodes_by_x: dict[float, list[CandidateNode]] = defaultdict(list)
    for fallback_offset, candidate_node in enumerate(sorted_nodes):
        x_position = float(
            candidate_node.iteration
            if candidate_node.iteration is not None
            else fallback_start + fallback_offset
        )
        nodes_by_x[x_position].append(candidate_node)

    positions: dict[str, tuple[float, float]] = {}
    for x_position, same_iteration_nodes in nodes_by_x.items():
        center = (len(same_iteration_nodes) - 1) / 2
        for node_index, candidate_node in enumerate(same_iteration_nodes):
            y_position = (node_index - center) * SAME_ITERATION_GAP
            positions[candidate_node.candidate] = (x_position, y_position)
    return positions


def _short_label(candidate: str) -> str:
    if len(candidate) <= LABEL_LIMIT:
        return candidate
    return f"{candidate[: LABEL_LIMIT - 1]}..."


def _draw_edges(
    axes: Axes,
    lineage_edges: list[LineageEdge],
    positions: dict[str, tuple[float, float]],
) -> None:
    for edge_index, lineage_edge in enumerate(lineage_edges):
        color, line_style = RELATION_STYLES[lineage_edge.relation]
        line_width, alpha = CONFIDENCE_STYLES[lineage_edge.confidence]
        curve_sign = 1 if edge_index % 2 == 0 else -1
        curve = curve_sign * (0.06 + 0.02 * (edge_index % 2))
        arrow = FancyArrowPatch(
            positions[lineage_edge.source],
            positions[lineage_edge.target],
            arrowstyle="-|>",
            color=color,
            connectionstyle=f"arc3,rad={curve}",
            linestyle=line_style,
            linewidth=line_width,
            alpha=alpha,
            mutation_scale=14,
            shrinkA=10,
            shrinkB=10,
            zorder=1,
        )
        axes.add_patch(arrow)


def _draw_nodes(
    axes: Axes,
    candidate_nodes: list[CandidateNode],
    positions: dict[str, tuple[float, float]],
) -> None:
    for candidate_node in candidate_nodes:
        x_position, y_position = positions[candidate_node.candidate]
        is_initial = candidate_node.role in {"initial", "initial_final"}
        is_final = candidate_node.role in {"final", "initial_final"}
        axes.scatter(
            x_position,
            y_position,
            s=TARGET_NODE_SIZE if candidate_node.is_target else NODE_SIZE,
            marker="D" if is_final else "o",
            facecolor="white" if is_initial else NODE_FILL,
            edgecolor=TARGET_BORDER if candidate_node.is_target else TEXT_COLOR,
            linewidth=2.8 if candidate_node.is_target else 1.5,
            zorder=3,
        )
        label_offset = 11 if y_position >= 0 else -15
        axes.annotate(
            _short_label(candidate_node.candidate),
            (x_position, y_position),
            xytext=(0, label_offset),
            textcoords="offset points",
            ha="center",
            va="bottom" if label_offset > 0 else "top",
            fontsize=9,
            color=TEXT_COLOR,
            zorder=4,
        )


def _configure_axes(axes: Axes, run: str) -> None:
    axes.set_title(run, fontsize=15, color=TEXT_COLOR, loc="left")
    axes.set_xlabel("Iteration", fontsize=13, color=TEXT_COLOR)
    axes.set_yticks([])
    axes.xaxis.set_major_locator(MaxNLocator(integer=True))
    axes.grid(axis="x", color=GRID_COLOR, linewidth=1.0)
    axes.set_axisbelow(True)
    for spine in axes.spines.values():
        spine.set_visible(False)
    axes.tick_params(axis="x", colors=TEXT_COLOR, labelsize=11)


def _legend_handles() -> list[Line2D]:
    handles = [
        Line2D(
            [0],
            [0],
            color=color,
            linestyle=line_style,
            linewidth=2.2,
            label=relation,
        )
        for relation, (color, line_style) in RELATION_STYLES.items()
    ]
    handles.append(
        Line2D(
            [0],
            [0],
            marker="o",
            color="none",
            markerfacecolor=NODE_FILL,
            markeredgecolor=TARGET_BORDER,
            markeredgewidth=2.4,
            markersize=9,
            label="analysis target",
        )
    )
    return handles


def _render_graph(
    candidate_nodes: list[CandidateNode],
    lineage_edges: list[LineageEdge],
    output_path: Path,
    title: str,
) -> None:
    nodes_by_run = _group_by_run(candidate_nodes)
    edges_by_run = _group_by_run(lineage_edges)
    run_count = len(nodes_by_run)
    figure, axes_value = plt.subplots(
        nrows=run_count,
        ncols=1,
        figsize=(FIGURE_WIDTH, max(PANEL_HEIGHT, PANEL_HEIGHT * run_count)),
        constrained_layout=True,
        squeeze=False,
    )
    figure.suptitle(title, fontsize=22, color=TEXT_COLOR)
    for axes, (run, run_nodes) in zip(axes_value.flat, nodes_by_run.items(), strict=True):
        positions = _assign_positions(run_nodes)
        _draw_edges(axes, edges_by_run.get(run, []), positions)
        _draw_nodes(axes, run_nodes, positions)
        _configure_axes(axes, run)
        max_offset = max((abs(position[1]) for position in positions.values()), default=0)
        axes.set_ylim(-VERTICAL_MARGIN - max_offset, VERTICAL_MARGIN + max_offset)
    figure.legend(
        handles=_legend_handles(),
        loc="outside lower center",
        ncols=4,
        frameon=False,
        fontsize=9,
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(output_path, dpi=OUTPUT_DPI, facecolor="#FAFCFF")
    plt.close(figure)


def main() -> None:
    """Read lineage CSV files and render the candidate relation graph."""
    arguments = _parse_arguments()
    candidate_nodes = _read_nodes(arguments.nodes)
    lineage_edges = _read_edges(arguments.edges)
    _validate_references(candidate_nodes, lineage_edges)
    _render_graph(
        candidate_nodes=candidate_nodes,
        lineage_edges=lineage_edges,
        output_path=arguments.output,
        title=arguments.title,
    )


if __name__ == "__main__":
    main()
