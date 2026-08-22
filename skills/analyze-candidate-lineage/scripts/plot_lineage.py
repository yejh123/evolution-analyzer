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
    "evaluated": ("o", "#DFEAFA", "#3474D4", "Evaluated"),
    "frontier": ("o", "#E3F3E9", "#27835A", "Final frontier"),
    "final": ("D", "#F8D66D", "#A66A00", "Selected final"),
}
CONFIDENCE_STYLES = {"high": (3.0, 0.95), "medium": (2.2, 0.68)}
TEXT_COLOR = "#344054"
GRID_COLOR = "#E3EAF3"
BRANCH_GAP = 1.45
NODE_SIZE = 620
MIN_FIGURE_WIDTH = 14.0
MIN_FIGURE_HEIGHT = 8.0
ITERATION_WIDTH = 1.55
OUTPUT_DPI = 150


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


def _load_graph(nodes_path: Path, edges_path: Path) -> tuple[list[CsvRow], list[CsvRow], str]:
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
            performance = float(node["dev_performance_pct"]) if node["dev_performance_pct"] else None
        except ValueError as error:
            raise ValueError(f"Node row {row_number} has invalid numeric data.") from error
        if iteration < 0 or node["status"] not in STATUS_STYLES:
            raise ValueError(f"Node row {row_number} has invalid iteration or status.")
        if performance is not None and not 0 <= performance <= 100:
            raise ValueError(f"Node row {row_number} has invalid Dev performance.")

    base_targets: set[str] = set()
    for row_number, edge in enumerate(edges, start=2):
        if edge["run"] != run or edge["source"] not in candidates or edge["target"] not in candidates:
            raise ValueError(f"Edge row {row_number} has an invalid candidate reference.")
        if edge["relation"] not in RELATION_STYLES or edge["confidence"] not in CONFIDENCE_STYLES:
            raise ValueError(f"Edge row {row_number} has an invalid relation or confidence.")
        if edge["relation"] == "implementation_base":
            if edge["target"] in base_targets:
                raise ValueError("A candidate cannot have multiple implementation bases.")
            base_targets.add(edge["target"])
    return nodes, edges, run


def _choose_layout_parents(edges: list[CsvRow]) -> dict[str, str]:
    priorities = {"implementation_base": 0, "mechanism_source": 1, "negative_example": 2}
    choices: dict[str, tuple[int, str]] = {}
    for edge in edges:
        priority = priorities[edge["relation"]]
        current_choice = choices.get(edge["target"])
        if current_choice is None or priority < current_choice[0]:
            choices[edge["target"]] = (priority, edge["source"])
    return {target: source for target, (_, source) in choices.items()}


def _assign_positions(nodes: list[CsvRow], edges: list[CsvRow]) -> dict[str, Position]:
    layout_parents = _choose_layout_parents(edges)
    iterations = {node["candidate"]: int(node["iteration"]) for node in nodes}
    children: dict[str, list[str]] = defaultdict(list)
    for target, source in layout_parents.items():
        children[source].append(target)
    for child_candidates in children.values():
        child_candidates.sort(key=iterations.__getitem__)

    roots = sorted((candidate for candidate in iterations if candidate not in layout_parents), key=iterations.__getitem__)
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
            next_leaf_position -= BRANCH_GAP
        visiting.remove(candidate)
        return branch_positions[candidate]

    for root in roots:
        place_candidate(root)
        next_leaf_position -= BRANCH_GAP
    return {candidate: (float(iteration), branch_positions[candidate]) for candidate, iteration in iterations.items()}


def _short_candidate_id(candidate: str) -> str:
    if candidate == "baseline":
        return candidate
    suffix = candidate.rsplit("_", maxsplit=1)[-1]
    return f"c{int(suffix)}" if suffix.isdigit() else candidate


def _draw_edges(axes: Axes, edges: list[CsvRow], positions: dict[str, Position]) -> None:
    for edge in edges:
        color, line_style, _ = RELATION_STYLES[edge["relation"]]
        line_width, alpha = CONFIDENCE_STYLES[edge["confidence"]]
        curve = -0.12 if edge["relation"] == "negative_example" else 0.0
        arrow = FancyArrowPatch(
            positions[edge["source"]],
            positions[edge["target"]],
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


def _draw_nodes(axes: Axes, nodes: list[CsvRow], positions: dict[str, Position]) -> None:
    branch_counts = Counter(round(y_position, ndigits=3) for _, y_position in positions.values())
    dominant_branch = branch_counts.most_common(1)[0][0]
    for node in nodes:
        candidate = node["candidate"]
        x_position, y_position = positions[candidate]
        marker, face_color, edge_color, _ = STATUS_STYLES[node["status"]]
        axes.scatter(
            x_position,
            y_position,
            s=NODE_SIZE,
            marker=marker,
            facecolor=face_color,
            edgecolor=edge_color,
            linewidth=2.8,
            zorder=3,
        )
        place_above = round(y_position, ndigits=3) == dominant_branch and int(node["iteration"]) % 2 == 1
        performance = node["dev_performance_pct"]
        dev_label = f"Dev {float(performance):.2f}%" if performance else "Dev N/A"
        label = "\n".join(textwrap.wrap(node["label"], width=18))
        axes.text(
            x_position,
            y_position + (0.34 if place_above else -0.34),
            f"{_short_candidate_id(candidate)}\n{label}\n{dev_label}",
            color=TEXT_COLOR,
            fontsize=11.5,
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


def _style_axes(axes: Axes, nodes: list[CsvRow], positions: dict[str, Position], subtitle: str) -> None:
    iterations = [int(node["iteration"]) for node in nodes]
    branches = [position[1] for position in positions.values()]
    axes.set_title("Candidate Lineage", color=TEXT_COLOR, fontsize=24, fontweight="bold", loc="left", pad=22)
    axes.text(0.0, 1.01, subtitle, color="#667085", fontsize=14, transform=axes.transAxes, ha="left", va="bottom")
    axes.set_xlabel("Iteration", color=TEXT_COLOR, fontsize=16, labelpad=14)
    axes.set_xticks(range(min(iterations), max(iterations) + 1))
    axes.tick_params(axis="x", colors="#667085", labelsize=13)
    axes.set_yticks([])
    axes.grid(axis="x", color=GRID_COLOR, linewidth=1.2, alpha=0.85)
    axes.set_axisbelow(True)
    for spine in ("left", "right", "top"):
        axes.spines[spine].set_visible(False)
    axes.spines["bottom"].set_color("#C9D4E2")
    axes.set_xlim(min(iterations) - 0.5, max(iterations) + 0.5)
    axes.set_ylim(min(branches) - 1.35, max(branches) + 1.35)


def main() -> None:
    """Read lineage CSV files and render one run's graph."""

    arguments = _parse_arguments()
    nodes, edges, run = _load_graph(arguments.nodes, arguments.edges)
    positions = _assign_positions(nodes, edges)
    iteration_count = max(int(node["iteration"]) for node in nodes) + 1
    branch_count = len({position[1] for position in positions.values()})
    figure_size = (
        max(MIN_FIGURE_WIDTH, iteration_count * ITERATION_WIDTH),
        max(MIN_FIGURE_HEIGHT, branch_count * BRANCH_GAP + 3.0),
    )
    figure, axes = plt.subplots(figsize=figure_size)
    figure.patch.set_facecolor("#FFFFFF")
    axes.set_facecolor("#FFFFFF")
    _draw_edges(axes=axes, edges=edges, positions=positions)
    _draw_nodes(axes=axes, nodes=nodes, positions=positions)
    _style_axes(axes=axes, nodes=nodes, positions=positions, subtitle=arguments.subtitle or run)
    figure.legend(handles=_legend_handles(), loc="lower center", ncol=8, frameon=False, fontsize=11, bbox_to_anchor=(0.5, 0.01))
    figure.subplots_adjust(left=0.04, right=0.98, top=0.86, bottom=0.17)
    arguments.output.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(arguments.output, dpi=OUTPUT_DPI, facecolor=figure.get_facecolor())
    plt.close(figure)


if __name__ == "__main__":
    main()
