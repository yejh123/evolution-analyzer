#!/usr/bin/env python3
"""Render standardized evolution performance plots from candidate observations."""

import argparse
import csv
import math
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

from matplotlib import pyplot as plt  # noqa: E402
from matplotlib.axes import Axes  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402

REQUIRED_COLUMNS = {
    "unit",
    "candidate_id",
    "candidate_identity",
    "iteration",
    "evaluation_order",
    "performance",
    "candidate_cost",
    "validity",
    "is_initial",
    "is_final",
    "is_frontier",
    "frontier_basis",
    "source_locator",
}
VALID_VALIDITIES = {"valid", "partial", "invalid"}
VALID_FRONTIER_BASES = {"method", "derived", "none"}
TRUE_VALUES = {"true", "1", "yes"}
FALSE_VALUES = {"false", "0", "no"}
COLORS = (
    "#326CCB",
    "#DF7198",
    "#E29422",
    "#2E9F75",
    "#8A6BC1",
    "#D7653C",
)
BACKGROUND_COLOR = "#FBFCFE"
GRID_COLOR = "#DDE7F2"
TEXT_COLOR = "#53617A"
FRONTIER_LINE_WIDTH = 2.2
FRONTIER_EXTENSION_FACTOR = 1.05
CANDIDATE_MARKER_SIZE = 38
FRONTIER_MARKER_SIZE = 62
SPECIAL_MARKER_SIZE = 92
DEFAULT_DPI = 180
FIGURE_SIZE = (10.0, 6.4)
FONT_FAMILIES = ["Arial Unicode MS", "PingFang SC", "Microsoft YaHei", "DejaVu Sans"]


@dataclass(frozen=True)
class Observation:
    """One normalized candidate evaluation used by the plots."""

    unit: str
    candidate_id: str
    candidate_identity: str
    iteration: float
    evaluation_order: int
    performance: float | None
    candidate_cost: float | None
    validity: str
    is_initial: bool
    is_final: bool
    is_frontier: bool
    frontier_basis: str
    source_locator: str


def _parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Render iteration and candidate-cost performance frontiers.",
    )
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--iteration-output", required=True, type=Path)
    parser.add_argument("--cost-output", type=Path)
    parser.add_argument("--performance-label", required=True)
    parser.add_argument("--cost-label", default="Candidate cost")
    parser.add_argument("--title-prefix", required=True)
    parser.add_argument("--iteration-title")
    parser.add_argument("--cost-title")
    parser.add_argument("--iteration-label", default="Iteration")
    parser.add_argument(
        "--performance-direction",
        choices=("higher", "lower"),
        default="higher",
    )
    parser.add_argument(
        "--cost-scale",
        choices=("auto", "linear", "log"),
        default="auto",
    )
    parser.add_argument("--y-min", type=float)
    parser.add_argument("--y-max", type=float)
    return parser.parse_args()


def _parse_bool(raw_value: str, *, field_name: str, row_number: int) -> bool:
    normalized_value = raw_value.strip().lower()
    if normalized_value in TRUE_VALUES:
        return True
    if normalized_value in FALSE_VALUES:
        return False
    raise ValueError(
        f"Row {row_number} has invalid {field_name}={raw_value!r}; use true or false.",
    )


def _parse_optional_float(
    raw_value: str,
    *,
    field_name: str,
    row_number: int,
) -> float | None:
    if not raw_value.strip():
        return None
    try:
        parsed_value = float(raw_value)
    except ValueError as error:
        raise ValueError(
            f"Row {row_number} has non-numeric {field_name}={raw_value!r}.",
        ) from error
    if not math.isfinite(parsed_value):
        raise ValueError(f"Row {row_number} has non-finite {field_name}.")
    return parsed_value


def _parse_observation(raw_row: dict[str, str], *, row_number: int) -> Observation:
    validity = raw_row["validity"].strip().lower()
    if validity not in VALID_VALIDITIES:
        raise ValueError(
            f"Row {row_number} has invalid validity={validity!r}; expected {sorted(VALID_VALIDITIES)}.",
        )
    frontier_basis = raw_row["frontier_basis"].strip().lower()
    if frontier_basis not in VALID_FRONTIER_BASES:
        raise ValueError(
            f"Row {row_number} has invalid frontier_basis={frontier_basis!r}; expected {sorted(VALID_FRONTIER_BASES)}.",
        )
    performance = _parse_optional_float(
        raw_row["performance"],
        field_name="performance",
        row_number=row_number,
    )
    if validity == "valid" and performance is None:
        raise ValueError(f"Row {row_number} is valid but has no performance value.")
    return Observation(
        unit=raw_row["unit"].strip(),
        candidate_id=raw_row["candidate_id"].strip(),
        candidate_identity=raw_row["candidate_identity"].strip(),
        iteration=float(raw_row["iteration"]),
        evaluation_order=int(raw_row["evaluation_order"]),
        performance=performance,
        candidate_cost=_parse_optional_float(
            raw_row["candidate_cost"],
            field_name="candidate_cost",
            row_number=row_number,
        ),
        validity=validity,
        is_initial=_parse_bool(
            raw_row["is_initial"],
            field_name="is_initial",
            row_number=row_number,
        ),
        is_final=_parse_bool(
            raw_row["is_final"],
            field_name="is_final",
            row_number=row_number,
        ),
        is_frontier=_parse_bool(
            raw_row["is_frontier"],
            field_name="is_frontier",
            row_number=row_number,
        ),
        frontier_basis=frontier_basis,
        source_locator=raw_row["source_locator"].strip(),
    )


def _read_observations(input_path: Path) -> list[Observation]:
    if not input_path.is_file():
        raise FileNotFoundError(
            f"Candidate observation CSV does not exist: {input_path}"
        )
    with input_path.open(encoding="utf-8", newline="") as input_file:
        reader = csv.DictReader(input_file)
        fieldnames = set(reader.fieldnames or [])
        missing_columns = sorted(REQUIRED_COLUMNS - fieldnames)
        unexpected_columns = sorted(fieldnames - REQUIRED_COLUMNS)
        if missing_columns or unexpected_columns:
            raise ValueError(
                f"CSV header mismatch. Missing={missing_columns}; unexpected={unexpected_columns}.",
            )
        observations = [
            _parse_observation(raw_row, row_number=row_number)
            for row_number, raw_row in enumerate(reader, start=2)
        ]
    if not observations:
        raise ValueError("Candidate observation CSV is empty.")
    return observations


def _group_valid_observations(
    observations: list[Observation],
) -> dict[str, list[Observation]]:
    grouped_observations: dict[str, list[Observation]] = defaultdict(list)
    for observation in observations:
        if observation.validity == "valid" and observation.performance is not None:
            grouped_observations[observation.unit].append(observation)
    if not grouped_observations:
        raise ValueError("No valid candidate observations have plottable performance.")
    for unit_observations in grouped_observations.values():
        unit_observations.sort(
            key=lambda observation: (
                observation.iteration,
                observation.evaluation_order,
            ),
        )
    return dict(grouped_observations)


def _is_better(
    candidate_value: float, incumbent_value: float, *, direction: str
) -> bool:
    if direction == "higher":
        return candidate_value > incumbent_value
    return candidate_value < incumbent_value


def _best_by_iteration(
    observations: list[Observation],
    *,
    direction: str,
) -> tuple[list[float], list[float]]:
    best_at_iteration: dict[float, float] = {}
    for observation in observations:
        if observation.performance is None:
            continue
        incumbent_value = best_at_iteration.get(observation.iteration)
        if incumbent_value is None or _is_better(
            observation.performance,
            incumbent_value,
            direction=direction,
        ):
            best_at_iteration[observation.iteration] = observation.performance
    iteration_values: list[float] = []
    envelope_values: list[float] = []
    running_best: float | None = None
    for iteration, candidate_best in sorted(best_at_iteration.items()):
        if running_best is None or _is_better(
            candidate_best,
            running_best,
            direction=direction,
        ):
            running_best = candidate_best
        iteration_values.append(iteration)
        envelope_values.append(running_best)
    return iteration_values, envelope_values


def _derive_frontier(
    observations: list[Observation],
    *,
    direction: str,
) -> list[Observation]:
    cost_observations = [
        observation
        for observation in observations
        if observation.candidate_cost is not None
    ]
    cost_observations.sort(
        key=lambda observation: (
            observation.candidate_cost or 0.0,
            observation.evaluation_order,
        ),
    )
    frontier: list[Observation] = []
    running_best: float | None = None
    for observation in cost_observations:
        if observation.performance is None:
            continue
        if running_best is None or _is_better(
            observation.performance,
            running_best,
            direction=direction,
        ):
            frontier.append(observation)
            running_best = observation.performance
    return frontier


def _frontier_observations(
    observations: list[Observation],
    *,
    direction: str,
) -> list[Observation]:
    method_frontier = [
        observation for observation in observations if observation.is_frontier
    ]
    if method_frontier:
        method_frontier.sort(
            key=lambda observation: (
                observation.candidate_cost or 0.0,
                observation.evaluation_order,
            ),
        )
        return method_frontier
    return _derive_frontier(observations, direction=direction)


def _frontier_line_points(
    frontier: list[Observation],
    *,
    maximum_cost: float,
) -> tuple[list[float], list[float]]:
    unique_coordinates: list[tuple[float, float]] = []
    for observation in frontier:
        if observation.candidate_cost is None or observation.performance is None:
            continue
        coordinate = (observation.candidate_cost, observation.performance)
        if coordinate not in unique_coordinates:
            unique_coordinates.append(coordinate)
    if not unique_coordinates:
        raise ValueError("The selected frontier has no plottable coordinates.")
    line_costs = [coordinate[0] for coordinate in unique_coordinates]
    line_values = [coordinate[1] for coordinate in unique_coordinates]
    line_end_cost = max(maximum_cost, line_costs[-1] * FRONTIER_EXTENSION_FACTOR)
    if line_end_cost > line_costs[-1]:
        line_costs.append(line_end_cost)
        line_values.append(line_values[-1])
    return line_costs, line_values


def _configure_style() -> None:
    plt.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": FONT_FAMILIES,
            "axes.edgecolor": GRID_COLOR,
            "axes.labelcolor": TEXT_COLOR,
            "axes.titlecolor": TEXT_COLOR,
            "figure.facecolor": BACKGROUND_COLOR,
            "grid.color": GRID_COLOR,
            "grid.linewidth": 0.9,
            "legend.frameon": False,
            "text.color": TEXT_COLOR,
            "xtick.color": TEXT_COLOR,
            "ytick.color": TEXT_COLOR,
        },
    )


def _create_figure() -> tuple[Figure, Axes]:
    figure, axes = plt.subplots(figsize=FIGURE_SIZE, constrained_layout=True)
    axes.set_facecolor("white")
    axes.grid(visible=True, alpha=0.85)
    axes.set_axisbelow(True)
    axes.spines["top"].set_visible(False)
    axes.spines["right"].set_visible(False)
    return figure, axes


def _apply_y_limits(axes: Axes, *, y_min: float | None, y_max: float | None) -> None:
    if y_min is not None or y_max is not None:
        axes.set_ylim(bottom=y_min, top=y_max)


def _plot_special_markers(
    axes: Axes,
    observations: list[Observation],
    *,
    color: str,
    x_values: dict[int, float],
) -> None:
    for observation_index, observation in enumerate(observations):
        if observation.performance is None:
            continue
        x_value = x_values[observation_index]
        if observation.is_initial:
            axes.scatter(
                x_value,
                observation.performance,
                s=SPECIAL_MARKER_SIZE,
                facecolor="white",
                edgecolor=color,
                linewidth=2.0,
                zorder=5,
            )
        if observation.is_final:
            axes.scatter(
                x_value,
                observation.performance,
                s=SPECIAL_MARKER_SIZE,
                marker="D",
                facecolor=color,
                edgecolor="white",
                linewidth=1.2,
                zorder=6,
            )


def _plot_iteration(
    grouped_observations: dict[str, list[Observation]],
    *,
    output_path: Path,
    title: str,
    iteration_label: str,
    performance_label: str,
    direction: str,
    y_min: float | None,
    y_max: float | None,
) -> None:
    figure, axes = _create_figure()
    for unit_index, (unit, observations) in enumerate(grouped_observations.items()):
        color = COLORS[unit_index % len(COLORS)]
        iteration_values = [observation.iteration for observation in observations]
        performance_values = [
            observation.performance
            for observation in observations
            if observation.performance is not None
        ]
        axes.scatter(
            iteration_values,
            performance_values,
            s=CANDIDATE_MARKER_SIZE,
            color=color,
            alpha=0.28,
            edgecolor="none",
            zorder=2,
        )
        envelope_iterations, envelope_values = _best_by_iteration(
            observations,
            direction=direction,
        )
        axes.step(
            envelope_iterations,
            envelope_values,
            where="post",
            color=color,
            linewidth=FRONTIER_LINE_WIDTH,
            label=unit,
            zorder=3,
        )
        x_values = {
            observation_index: observation.iteration
            for observation_index, observation in enumerate(observations)
        }
        _plot_special_markers(
            axes,
            observations,
            color=color,
            x_values=x_values,
        )
    axes.set_title(title)
    axes.set_xlabel(iteration_label)
    axes.set_ylabel(performance_label)
    _apply_y_limits(axes, y_min=y_min, y_max=y_max)
    axes.legend(loc="best")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(output_path, dpi=DEFAULT_DPI, facecolor=BACKGROUND_COLOR)
    plt.close(figure)


def _plot_cost(
    grouped_observations: dict[str, list[Observation]],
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
    figure, axes = _create_figure()
    all_costs: list[float] = []
    for unit_index, (unit, observations) in enumerate(grouped_observations.items()):
        color = COLORS[unit_index % len(COLORS)]
        cost_observations = [
            observation
            for observation in observations
            if observation.candidate_cost is not None
        ]
        if not cost_observations:
            raise ValueError(f"Unit {unit!r} has no candidate-level cost values.")
        cost_values = [
            observation.candidate_cost
            for observation in cost_observations
            if observation.candidate_cost is not None
        ]
        performance_values = [
            observation.performance
            for observation in cost_observations
            if observation.performance is not None
        ]
        all_costs.extend(cost_values)
        axes.scatter(
            cost_values,
            performance_values,
            s=CANDIDATE_MARKER_SIZE,
            color=color,
            alpha=0.28,
            edgecolor="none",
            zorder=2,
        )
        frontier = _frontier_observations(
            cost_observations,
            direction=direction,
        )
        frontier_costs = [
            observation.candidate_cost
            for observation in frontier
            if observation.candidate_cost is not None
        ]
        frontier_values = [
            observation.performance
            for observation in frontier
            if observation.performance is not None
        ]
        line_costs, line_values = _frontier_line_points(
            frontier,
            maximum_cost=max(cost_values),
        )
        axes.step(
            line_costs,
            line_values,
            where="post",
            color=color,
            linewidth=FRONTIER_LINE_WIDTH,
            label=unit,
            zorder=3,
        )
        axes.scatter(
            frontier_costs,
            frontier_values,
            s=FRONTIER_MARKER_SIZE,
            color=color,
            edgecolor="white",
            linewidth=1.1,
            zorder=4,
        )
        x_values = {
            observation_index: observation.candidate_cost or 0.0
            for observation_index, observation in enumerate(cost_observations)
        }
        _plot_special_markers(
            axes,
            cost_observations,
            color=color,
            x_values=x_values,
        )
    uses_log_scale = cost_scale == "log" or (
        cost_scale == "auto" and all(cost_value > 0 for cost_value in all_costs)
    )
    if uses_log_scale:
        axes.set_xscale("log")
    axes.set_title(title)
    scale_suffix = " (log)" if uses_log_scale else ""
    axes.set_xlabel(f"{cost_label}{scale_suffix}")
    axes.set_ylabel(performance_label)
    _apply_y_limits(axes, y_min=y_min, y_max=y_max)
    axes.legend(loc="best")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(output_path, dpi=DEFAULT_DPI, facecolor=BACKGROUND_COLOR)
    plt.close(figure)


def main() -> None:
    """Load normalized observations and render the requested plots."""
    arguments = _parse_arguments()
    _configure_style()
    observations = _read_observations(arguments.input)
    grouped_observations = _group_valid_observations(observations)
    iteration_title = arguments.iteration_title or (
        f"{arguments.title_prefix}: performance over iteration"
    )
    cost_title = arguments.cost_title or (
        f"{arguments.title_prefix}: performance-cost frontier"
    )
    _plot_iteration(
        grouped_observations,
        output_path=arguments.iteration_output,
        title=iteration_title,
        iteration_label=arguments.iteration_label,
        performance_label=arguments.performance_label,
        direction=arguments.performance_direction,
        y_min=arguments.y_min,
        y_max=arguments.y_max,
    )
    if arguments.cost_output is not None:
        _plot_cost(
            grouped_observations,
            output_path=arguments.cost_output,
            title=cost_title,
            performance_label=arguments.performance_label,
            cost_label=arguments.cost_label,
            direction=arguments.performance_direction,
            cost_scale=arguments.cost_scale,
            y_min=arguments.y_min,
            y_max=arguments.y_max,
        )


if __name__ == "__main__":
    main()
