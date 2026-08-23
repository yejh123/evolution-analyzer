# <Method> on <task>: performance analysis

## 1. Overview

### 1.1 Scope and question

Define the question, included source, causally connected search units, included candidate/output domains, excluded control-only domains, and report boundary.

### 1.2 Evidence boundary

State which assessment protocols are comparable, which outcomes are external to optimization, and which missing or invalid observations constrain the analysis. Defer conclusions until Section 3.

## 2. Key concepts

Define the finest recoverable version/state rule, exact machine identity, optional display alias, native order, stable candidate display coordinate, chosen comparable measure, other assessment protocols, aligned version cost, assessment validity, selected output, and repeated assessment. Repeated observations of one state share its coordinate. Define a method frontier only when recorded by the method; otherwise call an analyst-derived cost curve a non-dominated envelope. State metric directions and units.

## 3. Main conclusions

Lead with the selected-output result, then summarize the most consequential search dynamic and cost tradeoff. Use conclusion-first paragraphs supported by the later results and figures. Include fewer conclusions when the evidence cannot support three distinct claims, and state a decisive validity limitation instead of inventing a finding.

## 4. Experimental setup

Include only the task, evolving artifact, search organization, models or tools, budget, assessment protocol, retention or selection rule, and validity definition needed to interpret the results. Source code is optional.

## 5. Experimental results

### 5.1 Main result

Lead with the overall result and use at most five short columns. Remove mostly empty columns and explain identity or repeated-assessment qualifications below the table.

| Search unit | Selected output(s) | Optimization measure | Aligned cost | Search status |
|---|---:|---:|---:|---|
| <unit> | <zero, one, or multiple outputs and outcomes> | <initial to selected or range> | <initial to selected or range> | <status> |

### 5.2 Version or state metrics

For each comparable search unit, summarize recovered states and validity, performance and cost distributions, and zero, one, or multiple selected outputs. State whether a method frontier was recorded. If not, report any analytical cost curve only as a non-dominated envelope.

Keep every observation of the chosen comparable measure in `assets/performance-points.csv`, plus one empty row for each state without that measure. Report incompatible assessment protocols separately. Compare artifact changes only when a recoverable representation supports them.

## 6. Experimental analysis

### 6.1 Performance over display coordinates

![Performance over display coordinates](assets/performance-by-iteration.png)

Explain native-order preservation, the stable candidate display mapping, plot encoding, and observed progression. The axis retains coordinates of invalid and unevaluated states even though they are not performance points. Do not infer causality from adjacency, spacing, or a topological ordering.

### 6.2 Cost-performance tradeoff

![Cost-performance tradeoff](assets/performance-vs-cost.png)

Explain the aligned cost, scale, markers, curve basis, and any search units omitted for missing aligned cost. Name an explicit method frontier when recorded; otherwise call the analytical curve a non-dominated envelope. Omit this subsection when no search unit has aligned cost.

## 7. Limitations

State only consequential missing states, missing or incompatible assessments, uncertain identity or ordering, absent source representations, confounding, or validity limits.
