---
name: analyze-evolution-performance
description: Reconstruct candidate-level performance and cost from an inspected meta-optimization run, then report experimental results and evolution dynamics without assuming a fixed artifact layout.
---

# Analyze Evolution Performance

## Goal

Analyze quantitative outcomes after `inspect-evolution-run` has established the local method, experimental units, lifecycle, and artifact roles.

Read `<analysis-directory>/inspection.md` first, then reopen the primary artifacts for configuration, candidate evaluations, final selection, validity, and held-out outcomes. Treat source artifacts as authoritative. Rerun inspection only when a contradiction changes the experimental units, evaluation protocol, or method lifecycle.

Do not modify the source run directory.

## Outputs

Always write:

- `performance.md`: self-contained report in the requested language;
- `performance-points.csv`: compact candidate metrics;
- `performance-by-iteration.png`: performance over integer iterations.

Also write `performance-vs-cost.png` when comparable candidate cost exists. Do not replace missing candidate cost with optimizer spend.

## Metric model

Keep these quantities distinct:

- **Outcome:** Strongest comparable final measure, preferably held-out or sealed.
- **Optimization performance:** Candidate metric visible to the optimizer and used on both plot y-axes.
- **Candidate cost:** Downstream execution cost paired with the optimization metric.
- **Search status:** Whether the experimental unit completed its intended search lifecycle.

Outcome and optimization performance may be the same metric. When they differ, explain their visibility and evaluation protocols before the results.

Optimizer spend, proposer tokens, runtime, and retries are resource metrics. Include them only when they change the interpretation.

## Candidate CSV

Write this exact header:

```text
run,candidate,iteration,performance,cost,status,role,frontier
```

Each row is one candidate evaluation:

- `run`: concise reader-facing experimental-unit alias;
- `candidate`: local candidate name or immutable ID;
- `iteration`: non-negative integer, with the initial candidate at 0;
- `performance`: optimization metric in report display units;
- `cost`: aligned candidate cost in report display units, or empty when unavailable;
- `status`: `valid`, `partial`, or `invalid` for this candidate evaluation;
- `role`: `candidate`, `initial`, `final`, or `initial_final`;
- `frontier`: `true` or `false` for final frontier membership.

Preserve failed candidates when they change lifecycle counts. Leave unavailable metrics empty and exclude non-valid rows from plots.

Use a method-owned final frontier when its semantics are explicit. Otherwise derive the non-dominated set and say so in the report. Keep content identity and evidence locators out of the CSV; use them internally to map roles and cite the relevant artifact family in the report.

## Workflow

### 1. Establish comparability

Define the smallest experimental unit and exact inclusion rule. Do not aggregate across incompatible tasks, metrics, directions, costs, splits, or evaluation protocols.

Choose one outcome, one optimization performance metric, and at most one candidate cost. State direction, unit, split, sample count or repetitions, and optimizer visibility.

### 2. Establish identity and validity

Map initial, returned, and frontier roles using content identity or the strongest documented immutable identifier. Do not attribute score movement to evolution when content equivalence is unresolved.

Separate candidate evaluation status from experimental-unit search status. A usable returned candidate may come from a partial search.

### 3. Reconstruct all candidates

Write one CSV row for every observed candidate, ordered by run, iteration, and evaluation order. Use integer iterations in both CSV and chart ticks.

For every run, summarize all candidates in the report with:

- candidate count and validity;
- performance median and range;
- cost median and range when available;
- returned candidate, discovery iteration, performance, and cost;
- final frontier size;
- one short summary of the dominant concrete changes among returned and frontier candidates.

Derive the change summary from candidate code, prompts, manifests, or direct diffs. Describe structure only. Do not infer proposer reasoning, historical influence, or causal benefit.

### 4. Present experimental results

Make the primary table the experiment result, not an audit table. Use no more than five short columns:

- run;
- outcome when available;
- optimization performance;
- candidate cost;
- search status.

Remove columns that are mostly missing. Put identity, alignment, and evidence qualifications in prose below the table.

### 5. Analyze the experiment

Start each analysis subsection with a direct conclusion, then give the supporting evidence.

When multiple comparable runs exist, report patterns supported across runs. Do not create run-by-run analysis subsections or elevate a one-run observation into an overall conclusion. Mention an isolated observation only when it limits an aggregate claim or exposes a consequential selection failure.

Place both evolution plots inside Experimental analysis. Explain only the pattern, evidence, and interpretation needed to support a conclusion.

### 6. Render and inspect plots

Run the bundled script after writing the CSV:

```bash
python scripts/plot_performance.py \
  --input <analysis-directory>/performance-points.csv \
  --iteration-output <analysis-directory>/performance-by-iteration.png \
  --cost-output <analysis-directory>/performance-vs-cost.png \
  --performance-label "<metric and unit in English>" \
  --cost-label "<candidate cost and unit in English>" \
  --y-min <optional lower bound> \
  --y-max <optional upper bound>
```

Use `--direction lower` when lower performance values are better. Use `--cost-scale linear` when logarithmic cost is invalid or misleading.

All plot text must be English. Keep titles short, fonts large, and legends concise. Use integer iteration ticks. Candidate points should be faint; best-so-far and Pareto frontier lines should be prominent; initial candidates are open circles and returned candidates are diamonds.

Choose a common y-range within one report. A focused range is allowed when it makes evolution legible, but disclose it in the report and leave visible headroom around the observations.

Inspect both rendered images for labels, integer ticks, scale, candidate points, markers, frontier membership, and agreement with the CSV.

### 7. Write the report

Use the [performance report template](../../templates/performance-report.md) as a minimum structure. Keep the report compact and understandable without reading `inspection.md`.

## Evidence rules

- Cite the source artifact family for each metric and candidate-change claim.
- Keep optimizer-visible, held-out, and post-hoc measurements separate.
- Do not treat same-content score variation as artifact improvement.
- Do not aggregate missing, invalid, and valid observations as equivalent.
- Do not infer candidate lineage or proposal reasoning.

## Completion boundary

Finish when the report, CSV, and plots agree; all candidates are represented; each run has a compact candidate summary; the primary table answers the experiment question; and the analysis filters unsupported one-run patterns.

Use `analyze-candidate-lineage` for historical influence and `analyze-proposal-chains` for optimizer reasoning.
