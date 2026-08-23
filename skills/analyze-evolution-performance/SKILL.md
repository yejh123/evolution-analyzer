---
name: analyze-evolution-performance
description: Analyze performance, selection, and aligned cost across recoverable evolved versions or states after an unfamiliar meta-optimization run has been inspected.
---

# Analyze Evolution Performance

## Goal and boundary

Read `<output>/inspection.md`, reopen primary artifacts, and quantify search progress, selected-output quality, resource use, and external assessment evidence without modifying the source. Use the requested report language while preserving schema enums, literal identifiers, and defined technical labels. Do not infer lineage, proposal reasoning, or mechanism causality.

## Outputs

Write `<output>/performance.md`, `<output>/assets/performance-points.csv`, and `<output>/assets/performance-by-iteration.png`. Also write `<output>/assets/performance-vs-cost.png` when comparable version-aligned cost exists. Optimizer spend is not version cost.

## Analysis model

- Use the inspection's causally connected search units, not seeds, sessions, or directory labels unless they coincide.
- Analyze every candidate/output version in the domains established by inspection, including event-only and checkpoint-only versions. Exclude control-only state unless the method also treats it as a candidate/output or the user explicitly requests it. Source code is optional.
- Preserve native step, generation, batch, and partial-order semantics. Map them to a non-negative integer display coordinate for the CSV and plot; it is a display device, not evidence of time, distance, influence, or causality. Incomparable versions may share a coordinate.
- Define each assessment by subject, workload or data slice, metric, direction, unit, repetitions, optimizer visibility, validity boundary, and selection use. Do not assume named data stages or a centralized metric store.
- When one search evolves multiple artifact domains, compare only versions sharing the chosen measure and explain metric-empty states by domain.
- Keep search completion, assessment validity, retention, selection, and external outcomes distinct. A method may select zero, one, or multiple outputs.
- Preserve repeated assessments of identical state as separate observations and do not describe their variation as evolution.

Choose one comparable optimization measure for plot y-axes, at most one aligned version cost, and the strongest outcome evidence relevant to the user's question. Never aggregate incompatible tasks, protocols, metrics, directions, or costs.

## Candidate CSV

Retain this header for compatibility:

```text
run,candidate,iteration,performance,cost,status,role,frontier
```

Each row represents one assessment of the chosen comparable optimization measure at the finest recoverable version/state granularity. Preserve repeated assessments of the same state as separate rows. Add one metric-empty row for every recovered state with no assessment of that measure. Describe other assessment protocols separately in the report instead of mixing incompatible measures in this CSV. Interpret the legacy fields as follows:

- `run`: causally connected search-unit alias;
- `candidate`: version or state identity;
- `iteration`: integer display coordinate, not a causal edge;
- `performance`: comparable optimization measure, empty when unavailable;
- `cost`: aligned version cost, empty when unavailable;
- `status`: `valid`, `partial`, `invalid`, or `unevaluated` for the chosen measure;
- `role`: `candidate`, `initial`, `final`, or `initial_final`, where `final` is the legacy encoding for any explicitly selected output and may occur zero, one, or many times;
- `frontier`: `true` only for explicitly recorded membership in a method-defined frontier, otherwise `false`.

Use `partial` when an assessment began but did not reach its stated boundary, `invalid` for explicit failure, and `unevaluated` when no assessment attempt is evidenced. Exclude non-valid rows from plots. Never write an analytically derived envelope back as method frontier membership.

## Analysis and report

Follow [performance-report.md](../../templates/performance-report.md) as a minimum-content contract and make the report understandable without reopening `inspection.md`. Open with Overview and Key concepts so later results do not depend on undefined terms.

Report all recovered states and assessment validity, then describe selected outputs with their actual cardinality. Compare artifacts only when a prompt, configuration, manifest, checkpoint, source snapshot, or other recoverable representation supports the comparison.

Use conclusion-first prose for supported cross-unit patterns. Discuss progress over display coordinates without causal language. Compare selected outputs with initial or retained states only under compatible assessments, and do not treat selection from many observations as evidence of generalization.

For cost analysis, use an explicitly recorded method frontier when it exists. Otherwise compute and label the plotted analytical curve a **non-dominated envelope**; do not call it a method frontier. When only some search units have aligned cost, plot those units and identify the omitted units in the report.

Render plots from the final CSV:

```bash
python scripts/plot_performance.py \
  --input <output>/assets/performance-points.csv \
  --iteration-output <output>/assets/performance-by-iteration.png \
  --cost-output <output>/assets/performance-vs-cost.png \
  --performance-label "<measure and unit in English>" \
  --cost-label "<aligned cost and unit in English>"
```

Use `--direction lower`, `--cost-scale linear`, or `--y-min/--y-max` when required. Plot text must be English, display-coordinate ticks must be integers, and markers must agree with the CSV. Omit the cost output when aligned cost is unavailable.

## Validation

Verify that every recovered state and every assessment of the chosen measure appears at the intended granularity; search units, native order, display coordinates, selected-output cardinality, method-frontier flags, and repeated identities are correct; report, CSV, plots, and counts agree; other protocols stay separate; invalid or missing measures are excluded from aggregates; and all claims stay within quantitative evidence.
