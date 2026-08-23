# <Method> on <task>: performance analysis

## 1. Scope

Define the question, causally connected search units, finest recoverable version/state rule, source alias, native-order and display-coordinate mapping, the one comparable measure stored in the CSV, other assessment protocols reported separately, aligned cost, outcome evidence, directions, and units.

## 2. TL;DR

State the main result, selected-output cardinality and quality, cost tradeoff when available, and strongest evidence limit.

## 3. Experimental setup

Include only the task, evolving artifact, search organization, models or tools, budget, assessment protocol, retention or selection rule, and validity definition needed to interpret the results. Source code is optional.

## 4. Experimental results

### 4.1 Main result

Lead with the overall result and use at most five short columns. Remove mostly empty columns and explain identity or repeated-assessment qualifications below the table.

| Search unit | Selected output(s) | Optimization measure | Aligned cost | Search status |
|---|---:|---:|---:|---|
| <unit> | <zero, one, or multiple outputs and outcomes> | <initial to selected or range> | <initial to selected or range> | <status> |

### 4.2 Version or state metrics

For each comparable search unit, summarize recovered states and validity, performance and cost distributions, and zero, one, or multiple selected outputs. State whether a method frontier was recorded. If not, report any analytical cost curve only as a non-dominated envelope.

Keep every observation of the chosen comparable measure in `assets/performance-points.csv`, plus one empty row for each state without that measure. Report incompatible assessment protocols separately. Compare artifact changes only when a recoverable representation supports them.

## 5. Experimental analysis

### 5.1 Overall conclusions

Use conclusion-first paragraphs for patterns supported across comparable search units. Treat isolated observations as limits or consequential exceptions.

### 5.2 Performance over display coordinates

![Performance over display coordinates](assets/performance-by-iteration.png)

Explain native-order preservation, the integer display mapping, plot encoding, and observed progression. Do not infer causality from adjacency, spacing, or a topological ordering.

### 5.3 Cost-performance tradeoff

![Cost-performance tradeoff](assets/performance-vs-cost.png)

Explain the aligned cost, scale, markers, and curve basis. Name an explicit method frontier when recorded; otherwise call the analytical curve a non-dominated envelope. Omit this subsection when aligned cost is unavailable.

## 6. Limitations

State only consequential missing states, missing or incompatible assessments, uncertain identity or ordering, absent source representations, confounding, or validity limits.
