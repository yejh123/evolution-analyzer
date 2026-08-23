#!/usr/bin/env python3
"""Render one run's candidate lineage as a topological graph."""

import argparse
import csv
import math
import textwrap
from collections import Counter, defaultdict
from pathlib import Path
from typing import NamedTuple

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
    "display_alias",
    "iteration",
    "assessment_status",
    "role",
    "frontier",
    "label",
    "primary_metric",
)
LEGACY_PRIMARY_METRIC_NODE_COLUMNS = (
    "run",
    "candidate",
    "iteration",
    "status",
    "label",
    "primary_metric",
)
LEGACY_DEV_NODE_COLUMNS = (
    *LEGACY_PRIMARY_METRIC_NODE_COLUMNS[:-1],
    "dev_performance_pct",
)
LEGACY_NODE_COLUMNS = LEGACY_DEV_NODE_COLUMNS
EDGE_COLUMNS = ("run", "source", "target", "relation", "confidence")
RELATION_STYLES = {
    "implementation_base": ("#3474D4", "-", "Implementation base"),
    "mechanism_source": ("#239B73", ":", "Mechanism source"),
    "negative_example": ("#D8584B", "--", "Negative example"),
}
ASSESSMENT_STYLES = {
    "valid": ("#DFEAFA", "#3474D4", "Valid assessment"),
    "partial": ("#FFF0D6", "#A96500", "Partial assessment"),
    "invalid": ("#F4A261", "#B65D17", "Invalid assessment"),
    "unevaluated": ("#F3F4F6", "#7A8495", "Unevaluated"),
}
ROLE_STYLES = {
    "candidate": ("o", "Candidate"),
    "initial": ("s", "Initial"),
    "final": ("D", "Selected output"),
    "initial_final": ("*", "Initial and selected"),
}
LEGACY_STATUS_DIMENSIONS = {
    "seed": ("valid", "initial", "false"),
    "unevaluated": ("unevaluated", "candidate", "false"),
    "invalid": ("invalid", "candidate", "false"),
    "partial": ("partial", "candidate", "false"),
    "evaluated": ("valid", "candidate", "false"),
    "frontier": ("valid", "candidate", "true"),
    "final": ("valid", "final", "false"),
}
FRONTIER_VALUES = {"true", "false"}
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
HORIZONTAL_MARGIN = 1.0
COMPACT_VERTICAL_MARGIN = 1.7
COMPACT_EDGE_VERTICAL_CLEARANCE = 0.9
COMPACT_EDGE_CONTROL_RATIO = 0.28
COMPACT_EDGE_TARGET_OFFSET = 0.46
COMPACT_EDGE_ARROW_SCALE = 26
DEFAULT_MAX_NODES_PER_PAGE = 24
DEFAULT_MAX_ITERATION_SPAN = 12
CONTEXT_ITERATION_OFFSET = 1
PAGE_NUMBER_WIDTH = 2
GENERIC_METRIC_LABEL = "Metric"
LEGACY_METRIC_LABEL = "Dev"
LEGACY_METRIC_SUFFIX = "%"
CONTEXT_SUBTITLE = "Off-page sources repeated at left"
OFF_PAGE_TICK_LABEL = "Off-page"
FRONTIER_RING_COLOR = "#27835A"
FRONTIER_RING_SIZE_MULTIPLIER = 1.34


class GraphPage(NamedTuple):
    """Candidates assigned to one readable lineage page."""

    primary_candidates: tuple[str, ...]


def _parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Render one candidate lineage graph.")
    parser.add_argument("--nodes", required=True, type=Path)
    parser.add_argument("--edges", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--subtitle", default=None)
    parser.add_argument("--metric-label", default=None)
    parser.add_argument(
        "--max-nodes-per-page",
        default=DEFAULT_MAX_NODES_PER_PAGE,
        type=int,
    )
    parser.add_argument(
        "--max-iteration-span",
        default=DEFAULT_MAX_ITERATION_SPAN,
        type=int,
    )
    return parser.parse_args()


def _read_csv(csv_path: Path, columns: tuple[str, ...]) -> list[CsvRow]:
    if not csv_path.is_file():
        raise FileNotFoundError(f"CSV file does not exist: {csv_path}")
    with csv_path.open(encoding="utf-8", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        if tuple(reader.fieldnames or ()) != columns:
            raise ValueError(f"CSV header must be: {','.join(columns)}")
        return list(reader)


def _read_nodes_csv(csv_path: Path) -> tuple[list[CsvRow], bool]:
    if not csv_path.is_file():
        raise FileNotFoundError(f"CSV file does not exist: {csv_path}")
    with csv_path.open(encoding="utf-8", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        fieldnames = tuple(reader.fieldnames or ())
        supported_headers = (
            NODE_COLUMNS,
            LEGACY_PRIMARY_METRIC_NODE_COLUMNS,
            LEGACY_DEV_NODE_COLUMNS,
        )
        if fieldnames not in supported_headers:
            raise ValueError(f"Node CSV header must be: {','.join(NODE_COLUMNS)}")
        uses_legacy_metric = fieldnames == LEGACY_DEV_NODE_COLUMNS
        raw_nodes = list(reader)
    if fieldnames == NODE_COLUMNS:
        return raw_nodes, uses_legacy_metric

    nodes = [
        _normalize_legacy_node(
            node=node,
            uses_legacy_metric=uses_legacy_metric,
            row_number=row_number,
        )
        for row_number, node in enumerate(raw_nodes, start=2)
    ]
    return nodes, uses_legacy_metric


def _normalize_legacy_node(
    *,
    node: CsvRow,
    uses_legacy_metric: bool,
    row_number: int,
) -> CsvRow:
    status = node["status"]
    if status not in LEGACY_STATUS_DIMENSIONS:
        raise ValueError(f"Legacy node row {row_number} has invalid status: {status}")
    assessment_status, role, frontier = LEGACY_STATUS_DIMENSIONS[status]
    metric_column = "dev_performance_pct" if uses_legacy_metric else "primary_metric"
    return {
        "run": node["run"],
        "candidate": node["candidate"],
        "display_alias": node["candidate"],
        "iteration": node["iteration"],
        "assessment_status": assessment_status,
        "role": role,
        "frontier": frontier,
        "label": node["label"],
        "primary_metric": node[metric_column],
    }


def _load_graph(
    nodes_path: Path, edges_path: Path
) -> tuple[list[CsvRow], list[CsvRow], str]:
    nodes, uses_legacy_metric = _read_nodes_csv(nodes_path)
    edges = _read_csv(edges_path, EDGE_COLUMNS)
    if not nodes:
        raise ValueError("Node CSV is empty.")

    runs = {node["run"] for node in nodes}
    if len(runs) != 1:
        raise ValueError("Each lineage graph must contain exactly one run.")
    run = runs.pop()
    candidates: set[str] = set()
    display_aliases: set[str] = set()
    for row_number, node in enumerate(nodes, start=2):
        candidate = node["candidate"]
        display_alias = node["display_alias"]
        if not candidate or candidate in candidates:
            raise ValueError(
                f"Node row {row_number} has an empty or duplicate candidate."
            )
        if not display_alias or display_alias in display_aliases:
            raise ValueError(
                f"Node row {row_number} has an empty or duplicate display alias."
            )
        if not node["label"]:
            raise ValueError(f"Node row {row_number} has an empty label.")
        candidates.add(candidate)
        display_aliases.add(display_alias)
        try:
            iteration = int(node["iteration"])
            primary_metric = (
                float(node["primary_metric"]) if node["primary_metric"] else None
            )
        except ValueError as error:
            raise ValueError(
                f"Node row {row_number} has invalid numeric data."
            ) from error
        if iteration < 0:
            raise ValueError(f"Node row {row_number} has a negative iteration.")
        if node["assessment_status"] not in ASSESSMENT_STYLES:
            raise ValueError(f"Node row {row_number} has invalid assessment status.")
        if node["role"] not in ROLE_STYLES:
            raise ValueError(f"Node row {row_number} has invalid role.")
        if node["frontier"] not in FRONTIER_VALUES:
            raise ValueError(f"Node row {row_number} has invalid frontier value.")
        if primary_metric is not None and not math.isfinite(primary_metric):
            raise ValueError(f"Node row {row_number} has a non-finite metric.")
        if (
            uses_legacy_metric
            and primary_metric is not None
            and not 0 <= primary_metric <= 100
        ):
            raise ValueError(f"Node row {row_number} has invalid Dev performance.")

    relation_keys: set[tuple[str, str, str]] = set()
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
        relation_key = (edge["source"], edge["target"], edge["relation"])
        if relation_key in relation_keys:
            raise ValueError(
                f"Edge row {row_number} duplicates source-target-relation: "
                f"{edge['source']} -> {edge['target']} ({edge['relation']})"
            )
        relation_keys.add(relation_key)
    return nodes, edges, run


def _plan_graph_pages(
    nodes: list[CsvRow],
    *,
    max_nodes_per_page: int,
    max_iteration_span: int,
) -> list[GraphPage]:
    if max_nodes_per_page < 1:
        raise ValueError("Maximum nodes per page must be positive.")
    if max_iteration_span < 1:
        raise ValueError("Maximum iteration span must be positive.")

    indexed_nodes = list(enumerate(nodes))
    ordered_nodes = sorted(
        indexed_nodes,
        key=lambda indexed_node: (
            int(indexed_node[1]["iteration"]),
            indexed_node[0],
        ),
    )
    pages: list[GraphPage] = []
    page_candidates: list[str] = []
    page_start_iteration = 0
    for _, node in ordered_nodes:
        iteration = int(node["iteration"])
        exceeds_node_limit = len(page_candidates) >= max_nodes_per_page
        exceeds_iteration_limit = (
            bool(page_candidates)
            and iteration - page_start_iteration > max_iteration_span
        )
        if exceeds_node_limit or exceeds_iteration_limit:
            pages.append(GraphPage(primary_candidates=tuple(page_candidates)))
            page_candidates = []
        if not page_candidates:
            page_start_iteration = iteration
        page_candidates.append(node["candidate"])
    if page_candidates:
        pages.append(GraphPage(primary_candidates=tuple(page_candidates)))
    return pages


def _candidate_page_numbers(pages: list[GraphPage]) -> dict[str, int]:
    return {
        candidate: page_number
        for page_number, page in enumerate(pages, start=1)
        for candidate in page.primary_candidates
    }


def _prepare_page_graph(
    *,
    page: GraphPage,
    page_numbers: dict[str, int],
    nodes: list[CsvRow],
    edges: list[CsvRow],
) -> tuple[list[CsvRow], list[CsvRow], dict[str, tuple[int, int]]]:
    primary_candidates = set(page.primary_candidates)
    page_edges = [edge for edge in edges if edge["target"] in primary_candidates]
    context_candidates = {
        edge["source"]
        for edge in page_edges
        if edge["source"] not in primary_candidates
    }
    nodes_by_candidate = {node["candidate"]: node for node in nodes}
    primary_iterations = [
        int(nodes_by_candidate[candidate]["iteration"])
        for candidate in page.primary_candidates
    ]
    context_position = min(primary_iterations) - CONTEXT_ITERATION_OFFSET
    context_details: dict[str, tuple[int, int]] = {}
    page_nodes: list[CsvRow] = []
    for candidate in sorted(
        context_candidates,
        key=lambda context_candidate: (
            int(nodes_by_candidate[context_candidate]["iteration"]),
            context_candidate,
        ),
    ):
        source_node = nodes_by_candidate[candidate]
        context_details[candidate] = (
            int(source_node["iteration"]),
            page_numbers[candidate],
        )
        context_node = source_node.copy()
        context_node["iteration"] = str(context_position)
        page_nodes.append(context_node)
    page_nodes.extend(
        nodes_by_candidate[candidate] for candidate in page.primary_candidates
    )
    return page_nodes, page_edges, context_details


def _page_output_path(output_path: Path, page_number: int, page_count: int) -> Path:
    if page_count == 1:
        return output_path
    page_suffix = str(page_number).zfill(PAGE_NUMBER_WIDTH)
    return output_path.with_name(
        f"{output_path.stem}-page-{page_suffix}{output_path.suffix}"
    )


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


def _center_single_disconnected_initial(
    nodes: list[CsvRow],
    edges: list[CsvRow],
    positions: dict[str, Position],
) -> dict[str, Position]:
    connected_candidates = {
        candidate for edge in edges for candidate in (edge["source"], edge["target"])
    }
    disconnected_initials = [
        node["candidate"]
        for node in nodes
        if node["role"] in {"initial", "initial_final"}
        and node["candidate"] not in connected_candidates
    ]
    if len(disconnected_initials) != 1:
        return positions

    disconnected_initial = disconnected_initials[0]
    other_positions = [
        position[1]
        for candidate, position in positions.items()
        if candidate != disconnected_initial
    ]
    if not other_positions:
        return positions

    vertical_center = (min(other_positions) + max(other_positions)) / 2
    centered_positions = positions.copy()
    centered_positions[disconnected_initial] = (
        positions[disconnected_initial][0],
        vertical_center,
    )
    return centered_positions


def _format_metric(metric: str, suffix: str, *, precision: int) -> str:
    if not metric:
        return "N/A"
    return f"{float(metric):.{precision}g}{suffix}"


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
                    relation=edge["relation"],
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
        curve = _edge_curve(
            relation=edge["relation"],
            iteration_span=iteration_span,
            source_position=source_position,
        )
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


def _edge_curve(
    *, relation: str, iteration_span: float, source_position: Position
) -> float:
    if relation == "negative_example":
        return (
            LONG_NEGATIVE_EDGE_CURVE
            if iteration_span >= LONG_EDGE_ITERATION_SPAN
            else NEGATIVE_EDGE_CURVE
        )
    if relation == "mechanism_source":
        return LONG_EDGE_CURVE if iteration_span >= LONG_EDGE_ITERATION_SPAN else 0.12
    if iteration_span >= LONG_EDGE_ITERATION_SPAN:
        return -LONG_EDGE_CURVE if source_position[1] >= 0 else LONG_EDGE_CURVE
    return 0.0


def _build_compact_long_edge_path(
    *,
    source_position: Position,
    target_position: Position,
    positions: dict[str, Position],
    relation: str,
) -> MatplotlibPath:
    """Route a long dense-graph edge outside the candidate rows."""
    branch_positions = [position[1] for position in positions.values()]
    branch_center = (min(branch_positions) + max(branch_positions)) / 2
    default_upper_route = source_position[1] >= branch_center
    uses_upper_route = (
        not default_upper_route
        if relation == "mechanism_source"
        else default_upper_route
    )
    clearance_multiplier = 1.6 if relation == "negative_example" else 1.0
    route_y_position = (
        max(branch_positions) + COMPACT_EDGE_VERTICAL_CLEARANCE * clearance_multiplier
        if uses_upper_route
        else min(branch_positions)
        - COMPACT_EDGE_VERTICAL_CLEARANCE * clearance_multiplier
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
    metric_label: str,
    metric_suffix: str,
    context_details: dict[str, tuple[int, int]],
) -> None:
    branch_counts = Counter(
        round(y_position, ndigits=3) for _, y_position in positions.values()
    )
    dominant_branch = branch_counts.most_common(1)[0][0]
    for node in nodes:
        candidate = node["candidate"]
        x_position, y_position = positions[candidate]
        marker, _ = ROLE_STYLES[node["role"]]
        face_color, edge_color, _ = ASSESSMENT_STYLES[node["assessment_status"]]
        primary_metric = node["primary_metric"]
        full_metric = _format_metric(primary_metric, metric_suffix, precision=4)
        metric_text = f"{metric_label} {full_metric}"
        node_size = COMPACT_NODE_SIZE if uses_compact_labels else NODE_SIZE
        if node["frontier"] == "true":
            axes.scatter(
                x_position,
                y_position,
                s=node_size * FRONTIER_RING_SIZE_MULTIPLIER,
                marker=marker,
                facecolor="none",
                edgecolor=FRONTIER_RING_COLOR,
                linewidth=3.0,
                zorder=2,
            )
        axes.scatter(
            x_position,
            y_position,
            s=node_size,
            marker=marker,
            facecolor=face_color,
            edgecolor=edge_color,
            linewidth=2.8,
            zorder=3,
        )
        if uses_compact_labels:
            compact_metric = _format_metric(primary_metric, metric_suffix, precision=3)
            context_detail = context_details.get(candidate)
            context_text = (
                f"\npage {context_detail[1]}, display {context_detail[0]}"
                if context_detail
                else ""
            )
            axes.text(
                x_position,
                y_position,
                f"{node['display_alias']}{context_text}\n{compact_metric}",
                color=TEXT_COLOR,
                fontsize=10.5 if context_detail else 11.5,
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
        candidate_label = node["display_alias"]
        label = "\n".join(textwrap.wrap(node["label"], width=18))
        context_detail = context_details.get(candidate)
        if context_detail:
            label = (
                f"from page {context_detail[1]}, display {context_detail[0]}\n{label}"
            )
        candidate_label = f"{candidate_label}\n{label}"
        axes.text(
            x_position,
            y_position + (0.34 if place_above else -0.34),
            f"{candidate_label}\n{metric_text}",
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
    assessments = [
        Line2D(
            [0],
            [0],
            marker="o",
            markerfacecolor=face_color,
            markeredgecolor=edge_color,
            markeredgewidth=2,
            color="none",
            markersize=10,
            label=label,
        )
        for face_color, edge_color, label in ASSESSMENT_STYLES.values()
    ]
    roles = [
        Line2D(
            [0],
            [0],
            marker=marker,
            markerfacecolor="#FFFFFF",
            markeredgecolor=TEXT_COLOR,
            markeredgewidth=2,
            color="none",
            markersize=10,
            label=label,
        )
        for marker, label in ROLE_STYLES.values()
    ]
    frontier = Line2D(
        [0],
        [0],
        marker="o",
        markerfacecolor="none",
        markeredgecolor=FRONTIER_RING_COLOR,
        markeredgewidth=3,
        color="none",
        markersize=12,
        label="Method frontier",
    )
    return relations + assessments + roles + [frontier]


def _style_axes(
    axes: Axes,
    nodes: list[CsvRow],
    positions: dict[str, Position],
    subtitle: str,
    *,
    vertical_margin: float,
    page_number: int,
    page_count: int,
    has_context_nodes: bool,
) -> None:
    iterations = [int(node["iteration"]) for node in nodes]
    branches = [position[1] for position in positions.values()]
    title = "Candidate Lineage"
    if page_count > 1:
        title = f"{title} | Page {page_number} of {page_count}"
    axes.set_title(
        title,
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
    axes.set_xlabel("Display coordinate", color=TEXT_COLOR, fontsize=19, labelpad=14)
    iteration_ticks = list(range(min(iterations), max(iterations) + 1))
    axes.set_xticks(iteration_ticks)
    if has_context_nodes:
        axes.set_xticklabels(
            [
                OFF_PAGE_TICK_LABEL if tick == min(iterations) else str(tick)
                for tick in iteration_ticks
            ]
        )
    axes.tick_params(axis="x", colors="#667085", labelsize=15)
    axes.set_yticks([])
    axes.grid(axis="x", color=GRID_COLOR, linewidth=1.2, alpha=0.85)
    axes.set_axisbelow(True)
    for spine in ("left", "right", "top"):
        axes.spines[spine].set_visible(False)
    axes.spines["bottom"].set_color("#C9D4E2")
    axes.set_xlim(
        min(iterations) - HORIZONTAL_MARGIN,
        max(iterations) + HORIZONTAL_MARGIN,
    )
    axes.set_ylim(min(branches) - vertical_margin, max(branches) + vertical_margin)


def _render_page(
    *,
    nodes: list[CsvRow],
    edges: list[CsvRow],
    context_details: dict[str, tuple[int, int]],
    output_path: Path,
    subtitle: str,
    metric_label: str,
    metric_suffix: str,
    page_number: int,
    page_count: int,
) -> None:
    uses_compact_labels = page_count > 1 or len(nodes) >= COMPACT_GRAPH_MINIMUM_NODES
    iteration_width = (
        COMPACT_ITERATION_WIDTH if uses_compact_labels else ITERATION_WIDTH
    )
    vertical_gap = COMPACT_BRANCH_GAP if uses_compact_labels else BRANCH_GAP
    initial_positions = (
        _assign_compact_positions(nodes, edges)
        if uses_compact_labels
        else _assign_positions(nodes, edges, branch_gap=BRANCH_GAP)
    )
    positions = _center_single_disconnected_initial(
        nodes=nodes,
        edges=edges,
        positions=initial_positions,
    )
    iterations = [int(node["iteration"]) for node in nodes]
    iteration_count = max(iterations) - min(iterations) + 1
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
        metric_label=metric_label,
        metric_suffix=metric_suffix,
        context_details=context_details,
    )
    page_subtitle = subtitle
    if context_details:
        page_subtitle = f"{subtitle} | {CONTEXT_SUBTITLE}"
    _style_axes(
        axes=axes,
        nodes=nodes,
        positions=positions,
        subtitle=page_subtitle,
        vertical_margin=(
            COMPACT_VERTICAL_MARGIN if uses_compact_labels else VERTICAL_MARGIN
        ),
        page_number=page_number,
        page_count=page_count,
        has_context_nodes=bool(context_details),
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
    output_path.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(output_path, dpi=OUTPUT_DPI, facecolor=figure.get_facecolor())
    plt.close(figure)


def _render_graph(
    *,
    nodes: list[CsvRow],
    edges: list[CsvRow],
    output_path: Path,
    subtitle: str,
    metric_label: str,
    metric_suffix: str,
    max_nodes_per_page: int,
    max_iteration_span: int,
) -> list[Path]:
    pages = _plan_graph_pages(
        nodes,
        max_nodes_per_page=max_nodes_per_page,
        max_iteration_span=max_iteration_span,
    )
    page_numbers = _candidate_page_numbers(pages)
    output_paths: list[Path] = []
    for page_number, page in enumerate(pages, start=1):
        page_nodes, page_edges, context_details = _prepare_page_graph(
            page=page,
            page_numbers=page_numbers,
            nodes=nodes,
            edges=edges,
        )
        page_output_path = _page_output_path(
            output_path=output_path,
            page_number=page_number,
            page_count=len(pages),
        )
        _render_page(
            nodes=page_nodes,
            edges=page_edges,
            context_details=context_details,
            output_path=page_output_path,
            subtitle=subtitle,
            metric_label=metric_label,
            metric_suffix=metric_suffix,
            page_number=page_number,
            page_count=len(pages),
        )
        output_paths.append(page_output_path)
    return output_paths


def main() -> None:
    """Read lineage CSV files and render one run's graph pages."""

    arguments = _parse_arguments()
    _, uses_legacy_metric = _read_nodes_csv(arguments.nodes)
    nodes, edges, run = _load_graph(arguments.nodes, arguments.edges)
    metric_label = arguments.metric_label or (
        LEGACY_METRIC_LABEL if uses_legacy_metric else GENERIC_METRIC_LABEL
    )
    metric_suffix = (
        LEGACY_METRIC_SUFFIX
        if uses_legacy_metric and arguments.metric_label is None
        else ""
    )
    output_paths = _render_graph(
        nodes=nodes,
        edges=edges,
        output_path=arguments.output,
        subtitle=arguments.subtitle or run,
        metric_label=metric_label,
        metric_suffix=metric_suffix,
        max_nodes_per_page=arguments.max_nodes_per_page,
        max_iteration_span=arguments.max_iteration_span,
    )
    for output_path in output_paths:
        print(output_path)


if __name__ == "__main__":
    main()
