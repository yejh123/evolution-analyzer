---
name: analyze-evolution-performance
description: Analyze performance, selection, and aligned cost across recoverable evolved versions or states after an unfamiliar meta-optimization run has been inspected.
---

# Analyze Evolution Performance

## Goal and outputs

Read `<output>/inspection.md`, reopen primary artifacts, and quantify search progress, selected-output quality, resource use, and external assessment evidence without modifying the source. Do not infer lineage, proposal reasoning, or mechanism causality.

Write `<output>/performance.md`, `<output>/assets/performance-points.csv`, and `<output>/assets/performance-by-iteration.png`. Also write `<output>/assets/performance-vs-cost.png` when at least one search unit has comparable version-aligned cost. Optimizer spend is not version cost.

## Analysis model

- Reuse inspection's causal search units and candidate/output domains. Exclude control-only state unless it is also a candidate/output or explicitly requested.
- Include every recovered version, including event-only, partial, invalid, and unevaluated states. Preserve repeated assessments of one exact state as separate observations.
- Define each assessment by subject, workload or slice, metric, direction, unit, repetitions, optimizer visibility, validity boundary, and selection use. Never combine incompatible protocols.
- Choose one comparable optimization measure for the plots, at most one aligned version cost, and the strongest external outcome relevant to the question.
- Reuse each state's display coordinate from inspection. Repeated assessments of that state share the coordinate; record their assessment order in prose or evidence, not by inventing a new candidate position.
- Keep search completion, assessment validity, retention, selection, and external outcomes distinct. A run may select zero, one, or multiple outputs.

## Candidate CSV

Use this exact header:

```text
run,candidate,iteration,performance,cost,status,role,frontier
```

Each row is one assessment of the chosen comparable measure. The `candidate` field must use the exact stable identity defined by inspection, never a display alias. Preserve repeated assessments, then add one metric-empty row for every state without that measure. Use `valid`, `partial`, `invalid`, or `unevaluated` for assessment status; use `candidate`, `initial`, `final`, or `initial_final` for role; and set `frontier=true` only for recorded method membership. Empty measures and non-valid rows do not enter plots. Never write an analyst-derived curve back as method frontier membership.

## Report and plots

Follow [performance-report.md](../../templates/performance-report.md) and make it understandable without `inspection.md`. Preserve its opening order: `Overview`, `Key concepts`, then Section 3 `Main conclusions`. Keep those headings in English and use the requested language elsewhere. Define concepts before conclusions, report exact selected-output cardinality, and use conclusion-first prose only across comparable evidence. Treat repeated identical-state variation as assessment variation, not evolution.

Use a recorded method frontier when available. Otherwise label a derived cost curve a **non-dominated envelope**. Plot only search units with aligned cost and name omitted units in the report.

```bash
python scripts/plot_performance.py --input <output>/assets/performance-points.csv --iteration-output <output>/assets/performance-by-iteration.png --cost-output <output>/assets/performance-vs-cost.png --performance-label "<measure and unit in English>" --cost-label "<aligned cost and unit in English>"
```

Use `--direction lower`, `--cost-scale linear`, or y-axis bounds when required. Plot text must be English and display ticks must be integers. Omit the cost output when no aligned cost exists.

Before finishing, reconcile source states and assessments with the CSV, report, plots, selected outputs, frontier flags, counts, ordering, and evidence limits. The same exact state must use one run, identity, and display coordinate across all analysis outputs.
