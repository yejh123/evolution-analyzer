#!/usr/bin/env python3
"""Render one run's candidate lineage as a topological graph."""

import argparse
import csv
import textwrap
from collections import Counter, defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

from matplotlib import pyplot as plt  # noqa: E402
from matplotlib.axes import Axes  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.path import Path as MatplotlibPath  # noqa: E402
from matplotlib.patches import FancyArrowPatch  # noqa: E402

CsvRow = dict[str, str]
Position = tuple[float, float]
NODE_COLUMNS = (
    "run",
    "candidate",
    "iteration",
    "status",
    "label",
    "dev_performance_pct",
)
EDGE_COLUMNS = ("run", "source", "target", "relation", "confidence")
RELATION_STYLES = {
    "implementation_base": ("#3474D4", "-", "Implementation base"),
    "mechanism_source": ("#239B73", ":", "Mechanism source"),
    "negative_example": ("#D8584B", "--", "Negative example"),
}
STATUS_STYLES = {
    "seed": ("s", "#E5E9F0", "#667085", "Seed"),
    "invalid": ("X", "#F4A261", "#B65D17", "Invalid"),
    "partial": ("^", "#FFF0D6", "#A96500", "Partial"),
    "evaluated": ("o", "#DFEAFA", "#3474D4", "Evaluated"),
    "frontier": ("o", "#E3F3E9", "#27835A", "Final frontier"),
    "final": ("D", "#F8D66D", "#A66A00", "Selected final"),
}
CONFIDENCE_STYLES = {"high": (3.0, 0.95), "medium": (2.2, 0.68)}
TEXT_COLOR = "#344054"
GRID_COLOR = "#E3EAF3"
BRANCH_GAP = 1.75
COMPACT_BRANCH_GAP = 1.0
NODE_SIZE = 900
COMPACT_NODE_SIZE = 1800
MIN_FIGURE_WIDTH = 16.0
MIN_FIGURE_HEIGHT = 9.0
ITERATION_WIDTH = 1.9
COMPACT_ITERATION_WIDTH = 0.85
COMPACT_GRAPH_MINIMUM_NODES = 16
OUTPUT_DPI = 150
LEGEND_COLUMN_COUNT = 5
LONG_EDGE_ITERATION_SPAN = 2.0
LONG_EDGE_CURVE = 0.22
NEGATIVE_EDGE_CURVE = -0.12
LONG_NEGATIVE_EDGE_CURVE = -0.35
VERTICAL_MARGIN = 1.35
COMPACT_VERTICAL_MARGIN = 1.7
COMPACT_EDGE_VERTICAL_CLEARANCE = 0.9
COMPACT_EDGE_CONTROL_RATIO = 0.28
COMPACT_EDGE_TARGET_OFFSET = 0.46
COMPACT_EDGE_ARROW_SCALE = 26


def _parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Render one candidate lineage graph.")
    parser.add_argument("--nodes", required=True, type=Path)
    parser.add_argument("--edges", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--subtitle", default=None)
    return parser.parse_args()


def _read_csv(csv_path: Path, columns: tuple[str, ...]) -> list[CsvRow]:
    if not csv_path.is_file():
        raise FileNotFoundError(f"CSV file does not exist: {csv_path}")
    with csv_path.open(encoding="utf-8", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        if tuple(reader.fieldnames or ()) != columns:
            raise ValueError(f"CSV header must be: {','.join(columns)}")
        return list(reader)


def _load_graph(
    nodes_path: Path, edges_path: Path
) -> tuple[list[CsvRow], list[CsvRow], str]:
    nodes = _read_csv(nodes_path, NODE_COLUMNS)
    edges = _read_csv(edges_path, EDGE_COLUMNS)
    if not nodes:
        raise ValueError("Node CSV is empty.")

    runs = {node["run"] for node in nodes}
    if len(runs) != 1:
        raise ValueError("Each lineage graph must contain exactly one run.")
    run = runs.pop()
    candidates: set[str] = set()
    for row_number, node in enumerate(nodes, start=2):
        candidate = node["candidate"]
        if not candidate or not node["label"] or candidate in candidates:
            raise ValueError(f"Node row {row_number} is empty or duplicated.")
        candidates.add(candidate)
        try:
            iteration = int(node["iteration"])
            performance = (
                float(node["dev_performance_pct"])
                if node["dev_performance_pct"]
                else None
            )
        except ValueError as error:
            raise ValueError(
                f"Node row {row_number} has invalid numeric data."
            ) from error
        if iteration < 0 or node["status"] not in STATUS_STYLES:
            raise ValueError(f"Node row {row_number} has invalid iteration or status.")
        if performance is not None and not 0 <= performance <= 100:
            raise ValueError(f"Node row {row_number} has invalid Dev performance.")

    base_targets: set[str] = set()
    relation_pairs: set[tuple[str, str]] = set()
    for row_number, edge in enumerate(edges, start=2):
        if (
            edge["run"] != run
            or edge["source"] not in candidates
            or edge["target"] not in candidates
        ):
            raise ValueError(
                f"Edge row {row_number} has an invalid candidate reference."
            )
        if (
            edge["relation"] not in RELATION_STYLES
            or edge["confidence"] not in CONFIDENCE_STYLES
        ):
            raise ValueError(
                f"Edge row {row_number} has an invalid relation or confidence."
            )
        relation_pair = (edge["source"], edge["target"])
        if relation_pair in relation_pairs:
            raise ValueError(
                f"Edge row {row_number} duplicates source-target pair: "
                f"{edge['source']} -> {edge['target']}"
            )
        relation_pairs.add(relation_pair)
        if edge["relation"] == "implementation_base":
            if edge["target"] in base_targets:
                raise ValueError(
                    "A candidate cannot have multiple implementation bases."
                )
            base_targets.add(edge["target"])
    return nodes, edges, run


def _choose_layout_parents(edges: list[CsvRow]) -> dict[str, str]:
    priorities = {
        "implementation_base": 0,
        "mechanism_source": 1,
        "negative_example": 2,
    }
    choices: dict[str, tuple[int, str]] = {}
    for edge in edges:
        priority = priorities[edge["relation"]]
        current_choice = choices.get(edge["target"])
        if current_choice is None or priority < current_choice[0]:
            choices[edge["target"]] = (priority, edge["source"])
    return {target: source for target, (_, source) in choices.items()}


def _assign_positions(
    nodes: list[CsvRow], edges: list[CsvRow], *, branch_gap: float
) -> dict[str, Position]:
    layout_parents = _choose_layout_parents(edges)
    iterations = {node["candidate"]: int(node["iteration"]) for node in nodes}
    children: dict[str, list[str]] = defaultdict(list)
    for target, source in layout_parents.items():
        children[source].append(target)
    for child_candidates in children.values():
        child_candidates.sort(key=iterations.__getitem__)

    roots = sorted(
        (candidate for candidate in iterations if candidate not in layout_parents),
        key=iterations.__getitem__,
    )
    branch_positions: dict[str, float] = {}
    visiting: set[str] = set()
    next_leaf_position = 0.0

    def place_candidate(candidate: str) -> float:
        nonlocal next_leaf_position
        if candidate in visiting:
            raise ValueError("Lineage graph contains a cycle.")
        visiting.add(candidate)
        child_candidates = children.get(candidate, [])
        if child_candidates:
            child_positions = [place_candidate(child) for child in child_candidates]
            branch_positions[candidate] = sum(child_positions) / len(child_positions)
        else:
            branch_positions[candidate] = next_leaf_position
            next_leaf_position -= branch_gap
        visiting.remove(candidate)
        return branch_positions[candidate]

    for root in roots:
        place_candidate(root)
        next_leaf_position -= branch_gap
    return {
        candidate: (float(iteration), branch_positions[candidate])
        for candidate, iteration in iterations.items()
    }


def _assign_compact_positions(
    nodes: list[CsvRow], edges: list[CsvRow]
) -> dict[str, Position]:
    candidates_by_iteration: dict[int, list[str]] = defaultdict(list)
    for node in nodes:
        candidates_by_iteration[int(node["iteration"])].append(node["candidate"])

    layout_parents = _choose_layout_parents(edges)
    positions: dict[str, Position] = {}
    for iteration in sorted(candidates_by_iteration):
        candidates = candidates_by_iteration[iteration]
        top_position = (len(candidates) - 1) * COMPACT_BRANCH_GAP / 2
        available_positions = [
            top_position - candidate_index * COMPACT_BRANCH_GAP
            for candidate_index in range(len(candidates))
        ]
        connected_candidates = [
            candidate
            for candidate in candidates
            if layout_parents.get(candidate) in positions
        ]
        connected_candidates.sort(
            key=lambda candidate: (
                -positions[layout_parents[candidate]][1],
                candidate,
            )
        )
        candidate_positions: dict[str, float] = {}
        for candidate in connected_candidates:
            parent_position = positions[layout_parents[candidate]][1]
            closest_position = min(
                available_positions,
                key=lambda position: (abs(position - parent_position), -position),
            )
            candidate_positions[candidate] = closest_position
            available_positions.remove(closest_position)
        for candidate, y_position in zip(
            sorted(set(candidates) - set(connected_candidates)),
            available_positions,
            strict=True,
        ):
            candidate_positions[candidate] = y_position
        for candidate in candidates:
            positions[candidate] = (
                float(iteration),
                candidate_positions[candidate],
            )
    return positions


def _center_disconnected_seeds(
    nodes: list[CsvRow],
    edges: list[CsvRow],
    positions: dict[str, Position],
) -> dict[str, Position]:
    connected_candidates = {
        candidate for edge in edges for candidate in (edge["source"], edge["target"])
    }
    non_seed_positions = [
        positions[node["candidate"]][1] for node in nodes if node["status"] != "seed"
    ]
    if not non_seed_positions:
        return positions

    vertical_center = (min(non_seed_positions) + max(non_seed_positions)) / 2
    centered_positions = positions.copy()
    for node in nodes:
        candidate = node["candidate"]
        if node["status"] == "seed" and candidate not in connected_candidates:
            centered_positions[candidate] = (positions[candidate][0], vertical_center)
    return centered_positions


def _short_candidate_id(candidate: str) -> str:
    if candidate == "baseline":
        return candidate
    suffix = candidate.rsplit("_", maxsplit=1)[-1]
    return f"c{int(suffix)}" if suffix.isdigit() else candidate


def _draw_edges(
    axes: Axes,
    edges: list[CsvRow],
    positions: dict[str, Position],
    *,
    uses_compact_labels: bool,
) -> None:
    for edge in edges:
        color, line_style, _ = RELATION_STYLES[edge["relation"]]
        line_width, alpha = CONFIDENCE_STYLES[edge["confidence"]]
        source_position = positions[edge["source"]]
        target_position = positions[edge["target"]]
        iteration_span = target_position[0] - source_position[0]
        if uses_compact_labels and iteration_span >= LONG_EDGE_ITERATION_SPAN:
            arrow = FancyArrowPatch(
                path=_build_compact_long_edge_path(
                    source_position=source_position,
                    target_position=target_position,
                    positions=positions,
                ),
                arrowstyle="-|>",
                color=color,
                linestyle=line_style,
                linewidth=line_width,
                alpha=alpha,
                mutation_scale=COMPACT_EDGE_ARROW_SCALE,
                zorder=1,
            )
            axes.add_patch(arrow)
            continue
        curve = 0.0
        if edge["relation"] == "negative_example":
            curve = (
                LONG_NEGATIVE_EDGE_CURVE
                if iteration_span >= LONG_EDGE_ITERATION_SPAN
                else NEGATIVE_EDGE_CURVE
            )
        elif iteration_span >= LONG_EDGE_ITERATION_SPAN:
            curve = -LONG_EDGE_CURVE if source_position[1] >= 0 else LONG_EDGE_CURVE
        arrow = FancyArrowPatch(
            source_position,
            target_position,
            arrowstyle="-|>",
            color=color,
            connectionstyle=f"arc3,rad={curve}",
            linestyle=line_style,
            linewidth=line_width,
            alpha=alpha,
            mutation_scale=17,
            shrinkA=15,
            shrinkB=15,
            zorder=1,
        )
        axes.add_patch(arrow)


def _build_compact_long_edge_path(
    *,
    source_position: Position,
    target_position: Position,
    positions: dict[str, Position],
) -> MatplotlibPath:
    """Route a long dense-graph edge outside the candidate rows."""
    branch_positions = [position[1] for position in positions.values()]
    branch_center = (min(branch_positions) + max(branch_positions)) / 2
    uses_upper_route = source_position[1] >= branch_center
    route_y_position = (
        max(branch_positions) + COMPACT_EDGE_VERTICAL_CLEARANCE
        if uses_upper_route
        else min(branch_positions) - COMPACT_EDGE_VERTICAL_CLEARANCE
    )
    iteration_span = target_position[0] - source_position[0]
    control_offset = iteration_span * COMPACT_EDGE_CONTROL_RATIO
    visible_target_position = (
        target_position[0] - COMPACT_EDGE_TARGET_OFFSET,
        target_position[1],
    )
    vertices = (
        source_position,
        (source_position[0] + control_offset, route_y_position),
        (target_position[0] - control_offset, route_y_position),
        visible_target_position,
    )
    codes = (
        MatplotlibPath.MOVETO,
        MatplotlibPath.CURVE4,
        MatplotlibPath.CURVE4,
        MatplotlibPath.CURVE4,
    )
    return MatplotlibPath(vertices=vertices, codes=codes)


def _draw_nodes(
    axes: Axes,
    nodes: list[CsvRow],
    positions: dict[str, Position],
    *,
    uses_compact_labels: bool,
) -> None:
    branch_counts = Counter(
        round(y_position, ndigits=3) for _, y_position in positions.values()
    )
    dominant_branch = branch_counts.most_common(1)[0][0]
    for node in nodes:
        candidate = node["candidate"]
        x_position, y_position = positions[candidate]
        marker, face_color, edge_color, _ = STATUS_STYLES[node["status"]]
        performance = node["dev_performance_pct"]
        dev_label = f"Dev {float(performance):.2f}%" if performance else "Dev N/A"
        axes.scatter(
            x_position,
            y_position,
            s=COMPACT_NODE_SIZE if uses_compact_labels else NODE_SIZE,
            marker=marker,
            facecolor=face_color,
            edgecolor=edge_color,
            linewidth=2.8,
            zorder=3,
        )
        if uses_compact_labels:
            compact_performance = f"{float(performance):.1f}%" if performance else "N/A"
            axes.text(
                x_position,
                y_position,
                f"{_short_candidate_id(candidate)}\n{compact_performance}",
                color=TEXT_COLOR,
                fontsize=11.5,
                fontweight="bold",
                ha="center",
                va="center",
                linespacing=0.95,
                zorder=4,
            )
            continue
        place_above = (
            round(y_position, ndigits=3) == dominant_branch
            and int(node["iteration"]) % 2 == 1
        )
        candidate_label = _short_candidate_id(candidate)
        label = "\n".join(textwrap.wrap(node["label"], width=18))
        candidate_label = f"{candidate_label}\n{label}"
        axes.text(
            x_position,
            y_position + (0.34 if place_above else -0.34),
            f"{candidate_label}\n{dev_label}",
            color=TEXT_COLOR,
            fontsize=14.5,
            fontweight="semibold",
            ha="center",
            va="bottom" if place_above else "top",
            linespacing=1.15,
            zorder=4,
        )


def _legend_handles() -> list[Line2D]:
    relations = [
        Line2D([0], [0], color=color, linestyle=line_style, linewidth=3, label=label)
        for color, line_style, label in RELATION_STYLES.values()
    ]
    statuses = [
        Line2D(
            [0],
            [0],
            marker=marker,
            markerfacecolor=face_color,
            markeredgecolor=edge_color,
            markeredgewidth=2,
            color="none",
            markersize=10,
            label=label,
        )
        for marker, face_color, edge_color, label in STATUS_STYLES.values()
    ]
    return relations + statuses


def _style_axes(
    axes: Axes,
    nodes: list[CsvRow],
    positions: dict[str, Position],
    subtitle: str,
    *,
    vertical_margin: float,
) -> None:
    iterations = [int(node["iteration"]) for node in nodes]
    branches = [position[1] for position in positions.values()]
    axes.set_title(
        "Candidate Lineage",
        color=TEXT_COLOR,
        fontsize=30,
        fontweight="bold",
        loc="left",
        pad=44,
    )
    axes.text(
        0.0,
        1.01,
        subtitle,
        color="#667085",
        fontsize=17,
        transform=axes.transAxes,
        ha="left",
        va="bottom",
    )
    axes.set_xlabel("Iteration", color=TEXT_COLOR, fontsize=19, labelpad=14)
    axes.set_xticks(range(min(iterations), max(iterations) + 1))
    axes.tick_params(axis="x", colors="#667085", labelsize=15)
    axes.set_yticks([])
    axes.grid(axis="x", color=GRID_COLOR, linewidth=1.2, alpha=0.85)
    axes.set_axisbelow(True)
    for spine in ("left", "right", "top"):
        axes.spines[spine].set_visible(False)
    axes.spines["bottom"].set_color("#C9D4E2")
    axes.set_xlim(min(iterations) - 0.5, max(iterations) + 0.5)
    axes.set_ylim(min(branches) - vertical_margin, max(branches) + vertical_margin)


def main() -> None:
    """Read lineage CSV files and render one run's graph."""

    arguments = _parse_arguments()
    nodes, edges, run = _load_graph(arguments.nodes, arguments.edges)
    uses_compact_labels = len(nodes) >= COMPACT_GRAPH_MINIMUM_NODES
    iteration_width = (
        COMPACT_ITERATION_WIDTH if uses_compact_labels else ITERATION_WIDTH
    )
    vertical_gap = COMPACT_BRANCH_GAP if uses_compact_labels else BRANCH_GAP
    initial_positions = (
        _assign_compact_positions(nodes, edges)
        if uses_compact_labels
        else _assign_positions(nodes, edges, branch_gap=BRANCH_GAP)
    )
    positions = _center_disconnected_seeds(
        nodes=nodes,
        edges=edges,
        positions=initial_positions,
    )
    iteration_count = max(int(node["iteration"]) for node in nodes) + 1
    branch_count = len({position[1] for position in positions.values()})
    figure_size = (
        max(MIN_FIGURE_WIDTH, iteration_count * iteration_width),
        max(MIN_FIGURE_HEIGHT, branch_count * vertical_gap + 3.0),
    )
    figure, axes = plt.subplots(figsize=figure_size)
    figure.patch.set_facecolor("#FFFFFF")
    axes.set_facecolor("#FFFFFF")
    _draw_edges(
        axes=axes,
        edges=edges,
        positions=positions,
        uses_compact_labels=uses_compact_labels,
    )
    _draw_nodes(
        axes=axes,
        nodes=nodes,
        positions=positions,
        uses_compact_labels=uses_compact_labels,
    )
    _style_axes(
        axes=axes,
        nodes=nodes,
        positions=positions,
        subtitle=arguments.subtitle or run,
        vertical_margin=(
            COMPACT_VERTICAL_MARGIN if uses_compact_labels else VERTICAL_MARGIN
        ),
    )
    figure.legend(
        handles=_legend_handles(),
        loc="lower center",
        ncol=LEGEND_COLUMN_COUNT,
        frameon=False,
        fontsize=13,
        bbox_to_anchor=(0.5, 0.01),
    )
    figure.subplots_adjust(left=0.04, right=0.98, top=0.86, bottom=0.21)
    arguments.output.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(arguments.output, dpi=OUTPUT_DPI, facecolor=figure.get_facecolor())
    plt.close(figure)


if __name__ == "__main__":
    main()
