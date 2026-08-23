#!/usr/bin/env python3
"""Render evolution charts from the compact candidate metrics CSV."""

import argparse
import csv
import math
from collections import defaultdict
from dataclasses import dataclass
from itertools import accumulate
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

from matplotlib import pyplot as plt  # noqa: E402
from matplotlib.axes import Axes  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402
from matplotlib.ticker import MaxNLocator  # noqa: E402

CSV_COLUMNS = (
    "run",
    "candidate",
    "iteration",
    "performance",
    "cost",
    "status",
    "role",
    "frontier",
)
VALID_STATUSES = {"valid", "partial", "invalid", "unevaluated"}
VALID_ROLES = {"candidate", "initial", "final", "initial_final"}
COLORS = ("#3474D4", "#DE6F97", "#E69624", "#2FA17A", "#8B70C9", "#D96745")
GRID_COLOR = "#DCE6F2"
TEXT_COLOR = "#4E5E79"
BACKGROUND_COLOR = "#FAFCFF"
FIGURE_SIZE = (10.0, 6.0)
OUTPUT_DPI = 180
CANDIDATE_SIZE = 55
COST_CURVE_POINT_SIZE = 85
ROLE_SIZE = 150
LINE_WIDTH = 3.0


@dataclass(frozen=True)
class CandidatePoint:
    """One valid candidate evaluation used by the plots."""

    run: str
    iteration: int
    performance: float
    cost: float | None
    role: str
    is_frontier: bool


@dataclass(frozen=True)
class PerformanceDataset:
    """Validated plot points and the complete candidate coordinate domain."""

    candidate_points: tuple[CandidatePoint, ...]
    display_coordinates_by_run: dict[str, tuple[int, ...]]


@dataclass(frozen=True)
class CandidateObservationMetadata:
    """Identity and categorical fields shared by one CSV observation row."""

    run: str
    candidate: str
    iteration: int
    status: str
    role: str
    is_frontier: bool


def _parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Render evolution performance charts.")
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--iteration-output", required=True, type=Path)
    parser.add_argument("--cost-output", type=Path)
    parser.add_argument("--performance-label", required=True)
    parser.add_argument("--cost-label", default="Candidate cost")
    parser.add_argument(
        "--iteration-title", default="Performance over display coordinates"
    )
    parser.add_argument("--cost-title", default="Cost-performance tradeoff")
    parser.add_argument("--direction", choices=("higher", "lower"), default="higher")
    parser.add_argument(
        "--cost-scale", choices=("auto", "linear", "log"), default="auto"
    )
    parser.add_argument("--y-min", type=float)
    parser.add_argument("--y-max", type=float)
    return parser.parse_args()


def _parse_observation_metadata(
    row: dict[str, str], *, row_number: int
) -> CandidateObservationMetadata:
    run = row["run"].strip()
    candidate = row["candidate"].strip()
    status = row["status"].strip().lower()
    role = row["role"].strip().lower()
    frontier_value = row["frontier"].strip().lower()
    if not run or not candidate:
        raise ValueError(f"Row {row_number} must name both run and candidate.")
    if status not in VALID_STATUSES:
        raise ValueError(f"Row {row_number} has invalid status: {status!r}.")
    if role not in VALID_ROLES:
        raise ValueError(f"Row {row_number} has invalid role: {role!r}.")
    if frontier_value not in {"true", "false"}:
        raise ValueError(f"Row {row_number} has invalid frontier value.")
    try:
        iteration = int(row["iteration"])
    except ValueError as error:
        raise ValueError(f"Row {row_number} has invalid iteration.") from error
    if iteration < 0:
        raise ValueError(f"Row {row_number} has invalid iteration.")
    return CandidateObservationMetadata(
        run=run,
        candidate=candidate,
        iteration=iteration,
        status=status,
        role=role,
        is_frontier=frontier_value == "true",
    )


def _parse_candidate_point(
    row: dict[str, str],
    metadata: CandidateObservationMetadata,
    *,
    row_number: int,
) -> CandidatePoint | None:
    if metadata.status != "valid":
        return None
    try:
        performance = float(row["performance"])
        cost = float(row["cost"]) if row["cost"].strip() else None
    except ValueError as error:
        raise ValueError(f"Row {row_number} has invalid numeric values.") from error
    has_non_finite_value = not math.isfinite(performance) or (
        cost is not None and not math.isfinite(cost)
    )
    if has_non_finite_value:
        raise ValueError(f"Row {row_number} has invalid numeric values.")
    return CandidatePoint(
        run=metadata.run,
        iteration=metadata.iteration,
        performance=performance,
        cost=cost,
        role=metadata.role,
        is_frontier=metadata.is_frontier,
    )


def _read_csv_rows(input_path: Path) -> list[dict[str, str]]:
    if not input_path.is_file():
        raise FileNotFoundError(f"Candidate metrics CSV does not exist: {input_path}")
    with input_path.open(encoding="utf-8", newline="") as input_file:
        reader = csv.DictReader(input_file)
        if tuple(reader.fieldnames or ()) != CSV_COLUMNS:
            raise ValueError(f"CSV header must be: {','.join(CSV_COLUMNS)}")
        return list(reader)


def _record_candidate_coordinate(
    candidate_coordinates: dict[tuple[str, str], int],
    metadata: CandidateObservationMetadata,
) -> None:
    candidate_key = (metadata.run, metadata.candidate)
    previous_iteration = candidate_coordinates.setdefault(
        candidate_key,
        metadata.iteration,
    )
    if metadata.iteration != previous_iteration:
        raise ValueError(
            f"Rows for {metadata.run}/{metadata.candidate} use different display "
            "coordinates."
        )


def _read_dataset(input_path: Path) -> PerformanceDataset:
    rows = _read_csv_rows(input_path)
    candidate_points: list[CandidatePoint] = []
    candidate_coordinates: dict[tuple[str, str], int] = {}
    coordinates_by_run: dict[str, set[int]] = defaultdict(set)
    for row_number, row in enumerate(rows, start=2):
        metadata = _parse_observation_metadata(row=row, row_number=row_number)
        _record_candidate_coordinate(
            candidate_coordinates=candidate_coordinates,
            metadata=metadata,
        )
        coordinates_by_run[metadata.run].add(metadata.iteration)
        candidate_point = _parse_candidate_point(
            row=row,
            metadata=metadata,
            row_number=row_number,
        )
        if candidate_point is not None:
            candidate_points.append(candidate_point)
    if not candidate_points:
        raise ValueError("No valid candidate has plottable performance.")
    return PerformanceDataset(
        candidate_points=tuple(candidate_points),
        display_coordinates_by_run={
            run: tuple(sorted(display_coordinates))
            for run, display_coordinates in coordinates_by_run.items()
        },
    )


def _read_points(input_path: Path) -> list[CandidatePoint]:
    return list(_read_dataset(input_path).candidate_points)


def _group_points(
    candidate_points: list[CandidatePoint],
) -> dict[str, list[CandidatePoint]]:
    grouped_points: dict[str, list[CandidatePoint]] = defaultdict(list)
    for candidate_point in candidate_points:
        grouped_points[candidate_point.run].append(candidate_point)
    for run_points in grouped_points.values():
        run_points.sort(key=lambda point: point.iteration)
    return dict(grouped_points)


def _build_best_steps(
    candidate_points: list[CandidatePoint], *, direction: str
) -> tuple[list[int], list[float]]:
    choose = max if direction == "higher" else min
    values_by_iteration: dict[int, list[float]] = defaultdict(list)
    for candidate_point in candidate_points:
        values_by_iteration[candidate_point.iteration].append(
            candidate_point.performance
        )
    iterations = sorted(values_by_iteration)
    iteration_best = [
        choose(values_by_iteration[iteration]) for iteration in iterations
    ]
    return iterations, list(accumulate(iteration_best, choose))


def _display_coordinate_bounds(
    display_coordinates_by_run: dict[str, tuple[int, ...]],
) -> tuple[float, float]:
    display_coordinates = [
        coordinate
        for run_coordinates in display_coordinates_by_run.values()
        for coordinate in run_coordinates
    ]
    if not display_coordinates:
        raise ValueError("No candidate display coordinates are available.")
    return min(display_coordinates) - 0.25, max(display_coordinates) + 0.25


def _dominates(
    first: CandidatePoint, second: CandidatePoint, *, direction: str
) -> bool:
    if first.cost is None or second.cost is None:
        return False
    performance_is_no_worse = (
        first.performance >= second.performance
        if direction == "higher"
        else first.performance <= second.performance
    )
    performance_is_better = (
        first.performance > second.performance
        if direction == "higher"
        else first.performance < second.performance
    )
    return (
        first.cost <= second.cost
        and performance_is_no_worse
        and (first.cost < second.cost or performance_is_better)
    )


def _select_non_dominated_envelope(
    candidate_points: list[CandidatePoint], *, direction: str
) -> list[CandidatePoint]:
    cost_points = [point for point in candidate_points if point.cost is not None]
    envelope = [
        candidate_point
        for candidate_point in cost_points
        if not any(
            _dominates(other_point, candidate_point, direction=direction)
            for other_point in cost_points
            if other_point is not candidate_point
        )
    ]
    return sorted(envelope, key=lambda point: point.cost or 0.0)


def _select_cost_curve(
    candidate_points: list[CandidatePoint], *, direction: str
) -> list[CandidatePoint]:
    cost_points = [point for point in candidate_points if point.cost is not None]
    method_frontier = [point for point in candidate_points if point.is_frontier]
    if method_frontier:
        if any(point.cost is None for point in method_frontier):
            raise ValueError("Method frontier member has no aligned candidate cost.")
        return sorted(method_frontier, key=lambda point: point.cost or 0.0)
    return _select_non_dominated_envelope(cost_points, direction=direction)


def _configure_style() -> None:
    plt.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.size": 14,
            "axes.labelsize": 17,
            "axes.titlesize": 22,
            "axes.labelcolor": TEXT_COLOR,
            "axes.titlecolor": TEXT_COLOR,
            "xtick.labelsize": 13,
            "ytick.labelsize": 13,
            "xtick.color": TEXT_COLOR,
            "ytick.color": TEXT_COLOR,
            "legend.fontsize": 14,
            "text.color": TEXT_COLOR,
        }
    )


def _create_axes(*, title: str, x_label: str, y_label: str) -> tuple[Figure, Axes]:
    figure, axes = plt.subplots(figsize=FIGURE_SIZE, constrained_layout=True)
    axes.set_facecolor("white")
    axes.grid(color=GRID_COLOR, linewidth=1.0)
    axes.set_axisbelow(True)
    for spine_name in ("top", "right"):
        axes.spines[spine_name].set_visible(False)
    for spine_name in ("bottom", "left"):
        axes.spines[spine_name].set_color(GRID_COLOR)
    axes.set(title=title, xlabel=x_label, ylabel=y_label)
    return figure, axes


def _plot_roles(
    axes: Axes,
    candidate_points: list[CandidatePoint],
    *,
    color: str,
    x_values: list[float],
) -> None:
    for candidate_point, x_value in zip(candidate_points, x_values, strict=True):
        if candidate_point.role in {"initial", "initial_final"}:
            axes.scatter(
                x_value,
                candidate_point.performance,
                s=ROLE_SIZE,
                facecolor="white",
                edgecolor=color,
                linewidth=2.5,
                zorder=5,
            )
        if candidate_point.role in {"final", "initial_final"}:
            axes.scatter(
                x_value,
                candidate_point.performance,
                s=ROLE_SIZE,
                marker="D",
                facecolor=color,
                edgecolor="white",
                linewidth=1.5,
                zorder=6,
            )


def _finish_chart(
    figure: Figure,
    axes: Axes,
    *,
    output_path: Path,
    run_count: int,
    y_min: float | None,
    y_max: float | None,
) -> None:
    if y_min is not None or y_max is not None:
        axes.set_ylim(bottom=y_min, top=y_max)
    axes.legend(frameon=False, ncols=min(run_count, len(COLORS)), loc="lower right")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(output_path, dpi=OUTPUT_DPI, facecolor=BACKGROUND_COLOR)
    plt.close(figure)


def _render_iteration_chart(
    grouped_points: dict[str, list[CandidatePoint]],
    display_coordinates_by_run: dict[str, tuple[int, ...]],
    *,
    output_path: Path,
    title: str,
    performance_label: str,
    direction: str,
    y_min: float | None,
    y_max: float | None,
) -> None:
    figure, axes = _create_axes(
        title=title, x_label="Display position", y_label=performance_label
    )
    for run_index, (run, candidate_points) in enumerate(grouped_points.items()):
        color = COLORS[run_index % len(COLORS)]
        iterations = [point.iteration for point in candidate_points]
        axes.scatter(
            iterations,
            [point.performance for point in candidate_points],
            s=CANDIDATE_SIZE,
            color=color,
            alpha=0.22,
            edgecolor="none",
        )
        step_iterations, step_values = _build_best_steps(
            candidate_points, direction=direction
        )
        axes.step(
            step_iterations,
            step_values,
            where="post",
            color=color,
            linewidth=LINE_WIDTH,
            label=run,
        )
        _plot_roles(
            axes,
            candidate_points,
            color=color,
            x_values=[float(value) for value in iterations],
        )
    axes.set_xlim(*_display_coordinate_bounds(display_coordinates_by_run))
    axes.xaxis.set_major_locator(MaxNLocator(integer=True))
    _finish_chart(
        figure,
        axes,
        output_path=output_path,
        run_count=len(grouped_points),
        y_min=y_min,
        y_max=y_max,
    )


def _render_cost_chart(
    grouped_points: dict[str, list[CandidatePoint]],
    *,
    output_path: Path,
    title: str,
    performance_label: str,
    cost_label: str,
    direction: str,
    cost_scale: str,
    y_min: float | None,
    y_max: float | None,
) -> None:
    figure, axes = _create_axes(
        title=title, x_label=cost_label, y_label=performance_label
    )
    costed_groups = {
        run: candidate_points
        for run, candidate_points in grouped_points.items()
        if any(point.cost is not None for point in candidate_points)
    }
    if not costed_groups:
        raise ValueError("No run has aligned candidate cost.")
    all_costs: list[float] = []
    for run_index, (run, candidate_points) in enumerate(costed_groups.items()):
        cost_points = [point for point in candidate_points if point.cost is not None]
        color = COLORS[run_index % len(COLORS)]
        costs = [point.cost for point in cost_points if point.cost is not None]
        all_costs.extend(costs)
        axes.scatter(
            costs,
            [point.performance for point in cost_points],
            s=CANDIDATE_SIZE,
            color=color,
            alpha=0.22,
            edgecolor="none",
        )
        cost_curve = _select_cost_curve(candidate_points, direction=direction)
        curve_costs = [point.cost for point in cost_curve if point.cost is not None]
        curve_values = [point.performance for point in cost_curve]
        axes.step(
            [*curve_costs, max(costs)],
            [*curve_values, curve_values[-1]],
            where="post",
            color=color,
            linewidth=LINE_WIDTH,
            label=run,
        )
        axes.scatter(
            curve_costs,
            curve_values,
            s=COST_CURVE_POINT_SIZE,
            color=color,
            edgecolor="white",
            linewidth=1.3,
            zorder=4,
        )
        _plot_roles(axes, cost_points, color=color, x_values=costs)
    uses_log_scale = cost_scale == "log" or (
        cost_scale == "auto" and all(cost > 0 for cost in all_costs)
    )
    if uses_log_scale:
        axes.set_xscale("log")
        axes.set_xlabel(f"{cost_label} (log)")
    _finish_chart(
        figure,
        axes,
        output_path=output_path,
        run_count=len(costed_groups),
        y_min=y_min,
        y_max=y_max,
    )


def main() -> None:
    """Read candidate metrics and render the requested charts."""
    arguments = _parse_arguments()
    _configure_style()
    performance_dataset = _read_dataset(arguments.input)
    grouped_points = _group_points(list(performance_dataset.candidate_points))
    _render_iteration_chart(
        grouped_points=grouped_points,
        display_coordinates_by_run=performance_dataset.display_coordinates_by_run,
        output_path=arguments.iteration_output,
        title=arguments.iteration_title,
        performance_label=arguments.performance_label,
        direction=arguments.direction,
        y_min=arguments.y_min,
        y_max=arguments.y_max,
    )
    if arguments.cost_output is not None:
        _render_cost_chart(
            grouped_points,
            output_path=arguments.cost_output,
            title=arguments.cost_title,
            performance_label=arguments.performance_label,
            cost_label=arguments.cost_label,
            direction=arguments.direction,
            cost_scale=arguments.cost_scale,
            y_min=arguments.y_min,
            y_max=arguments.y_max,
        )


if __name__ == "__main__":
    main()
