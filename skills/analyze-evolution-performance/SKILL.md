---
name: analyze-evolution-performance
description: Reconstruct candidate-level quantitative outcomes from an inspected meta-optimization run, then report the main result, evolution dynamics, and performance-cost frontier without assuming a fixed artifact layout.
---

# Analyze Evolution Performance

## Goal

Quantify an inspected meta-optimization experiment without changing its source directory.

Read `<analysis-directory>/inspection.md` first. It defines the experimental units, local candidate identities, lifecycle, evaluation protocol, and artifact roles. If those semantics are missing or contradicted by the source artifacts, stop and rerun `inspect-evolution-run` before analyzing performance.

Write all analyst-authored headings, table labels, chart labels, and prose in the requested output language. Preserve literal paths, field names, metric names, method names, and model names.

## Outputs

Always write:

- `performance.md`: self-contained report;
- `performance-points.csv`: normalized candidate observations used by the plots;
- `performance-by-iteration.png`: optimizer-visible performance over search progress.

Also write `performance-vs-cost.png` when comparable candidate-level execution cost exists. If it does not, state that boundary in the report and do not replace it with optimizer spend.

Do not create additional tables or plots unless they support a conclusion in the report.

## Metric model

Keep three quantities distinct:

- **Outcome metric:** The strongest comparable measure of the initial and returned artifacts, preferably a held-out or sealed evaluation. This owns the main result table.
- **Optimization metric:** The candidate-level metric visible to the optimizer. This is the y-axis of both evolution plots.
- **Candidate cost:** The downstream execution cost paired with the optimization metric, such as context tokens per task or USD per task. This is the x-axis of the cost frontier.

The outcome and optimization metrics may be identical. When they differ, explain the split and visibility boundary before presenting results.

Optimization spend, proposer tokens, runtime, and retries are resource metrics, not candidate cost. Analyze them separately only when they change the interpretation.

## Candidate observation contract

Create `performance-points.csv` with this exact header:

```text
unit,candidate_id,candidate_identity,iteration,evaluation_order,performance,candidate_cost,validity,is_initial,is_final,is_frontier,frontier_basis,source_locator
```

Each row represents one candidate evaluation under the chosen optimization metric and protocol.

- `unit`: concise reader-facing run or seed alias. Never use a bare numeric value.
- `candidate_id`: local candidate name or immutable identifier.
- `candidate_identity`: content identity when available; otherwise empty.
- `iteration`: local proposal iteration, with the initial candidate at 0.
- `evaluation_order`: zero-based chronological order within the unit, used to break iteration ties.
- `performance`: numeric optimization metric in the report's display unit.
- `candidate_cost`: aligned candidate-level cost in the report's display unit; empty only when unavailable.
- `validity`: row-level evaluation validity, using `valid`, `partial`, or `invalid`. A comparable completed candidate evaluation remains `valid` even when its containing search later encounters failures. Invalid rows may leave both metrics empty.
- `is_initial`, `is_final`, `is_frontier`: lowercase `true` or `false`.
- `frontier_basis`: `method`, `derived`, or `none`.
- `source_locator`: one reopenable artifact locator supporting the row.

Do not put outcome-only held-out scores into this file unless they are also the comparable candidate-level optimization metric.

Use a method-owned final frontier when its membership and metric semantics are explicit. Otherwise derive the non-dominated set from valid rows, label `frontier_basis=derived`, and state the derivation in the report.

## Analysis workflow

### 1. Confirm scope and comparability

Read `inspection.md`, then reopen the primary configuration, candidate evaluation records, final selection, validity state, and held-out outcome when present. Treat the source artifacts as authoritative.

Define the experimental unit and the exact inclusion rule. Do not average across different datasets, metrics, splits, directions, candidate costs, or evaluation protocols.

### 2. Establish identity and validity

Use content digest over the behavioral surface when available. Otherwise use a documented immutable candidate ID, complete normalized content comparison, or a source diff with an explicit limitation.

Check completion, retries, failed proposals, partial evaluations, and resumed processes. Keep candidate-evaluation validity separate from experimental-unit search status. A completed final process does not prove that every planned iteration succeeded.

### 3. Select metrics

Choose one outcome metric and one optimizer-visible metric. State their directions, units, splits, sample counts or repetitions, and visibility to the optimizer.

Select candidate cost only when it is recorded under the same candidate and evaluation protocol as the optimization metric.

### 4. Reconstruct candidate observations

Create one CSV row per candidate evaluation. Preserve failed candidates with `validity=invalid` when their existence changes lifecycle counts, but exclude them from plotted metric lines.

Map final and frontier roles by identity rather than display labels. Sort chronology using observed iterations and evaluation order, not filenames alone.

### 5. Build the main result

Present atomic experimental units before aggregates. Compare initial and returned artifacts on the outcome metric when aligned measurements exist. If they do not, adapt the table and state what comparison is unresolved.

Show candidate identity change, outcome-measurement alignment, and search status beside performance change. Use `complete`, `partial`, or `invalid` for the search status and define the rule. Report valid observation count for every aggregate.

### 6. Render and inspect plots

Run the bundled script after writing the CSV:

```bash
python scripts/plot_performance.py \
  --input <analysis-directory>/performance-points.csv \
  --iteration-output <analysis-directory>/performance-by-iteration.png \
  --cost-output <analysis-directory>/performance-vs-cost.png \
  --performance-label "<metric and unit>" \
  --cost-label "<candidate cost and unit>" \
  --title-prefix "<method and task>" \
  --iteration-title "<performance over iteration>" \
  --cost-title "<performance-cost frontier>" \
  --iteration-label "<iteration>" \
  --performance-direction higher
```

Use truthful common y-limits across units within one report. Prefer the metric's natural lower bound. If the full natural range hides all variation, choose a documented upper bound with clear headroom above the data; never truncate the axis to imply improvement. Use `--cost-scale linear` only when logarithmic cost would be invalid or misleading.

Translate chart titles and analyst-authored axis labels into the requested output language. Inspect both rendered images. Verify labels, legibility, scale, candidate points, unit colors, initial and final markers, frontier membership, and agreement with the CSV. Rerender after correcting any visual or data defect.

### 7. Write the report

Use the [performance report template](../../templates/performance-report.md) as the minimum structure. State conclusions before qualifications, then place each qualification beside the conclusion it limits.

## Visualization semantics

Use a consistent restrained style: white background, light blue-gray grid, muted blue, pink, orange, and green unit colors, faint candidate points, emphasized frontier points, and step lines.

- **Iteration plot:** Scatter every valid candidate at its proposal iteration. Draw the best-so-far optimization-metric envelope for each experimental unit. This is a one-dimensional performance envelope, not the multi-objective Pareto frontier.
- **Cost plot:** Scatter every valid candidate using candidate cost and optimization performance. Emphasize the final method-owned or explicitly derived non-dominated frontier. Use logarithmic x-axis when all costs are positive unless that scale would mislead.
- **Markers:** Show the initial candidate as an open circle and the returned candidate as a diamond when their rows are identifiable.

Do not connect candidates in proposal order on the cost plot. Do not draw a frontier across incomparable units or metric protocols.

## Report contract

The report must be understandable without reading `inspection.md` and must contain:

1. **Scope:** Question, units, source path alias, inclusion rule, and metric visibility.
2. **TL;DR:** Direct quantitative conclusions and the strongest qualification.
3. **Experimental settings:** Only settings needed to interpret the numbers.
4. **Main result:** One primary outcome table followed by analysis.
5. **Evolution dynamics:** Both plots, frontier definitions, and conclusions supported by them.
6. **Additional analysis:** Only resource, validity, selection, noise, or generalization findings that change the main interpretation.
7. **Limitations:** Remaining evidence boundaries.

Use tables only when every cell is short and atomic. Keep paths in evidence lines or aliases instead of repeating them in prose.

## Evidence and interpretation rules

- Cite the artifact field or locator used for each metric family.
- Keep optimizer-visible, held-out, and post-hoc measurements separate.
- Do not interpret same-content score variation as artifact evolution.
- Do not treat post-hoc best checkpoints as online information.
- Do not aggregate invalid, missing, and valid observations as equivalent.
- Do not infer historical influence or proposal reasoning.

## Completion boundary

Finish when the report, CSV, and supported plots agree; each plotted point is traceable; the main table answers the outcome question; and optional analyses materially affect a conclusion.

Use `analyze-candidate-lineage` for historical influence and `analyze-proposal-chains` for proposal reasoning.
