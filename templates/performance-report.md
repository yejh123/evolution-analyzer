# <Method> on <task>: performance analysis

## 1. Scope

Explain the quantitative question, experimental units, source directory, inclusion rule, and exclusions.

Define the outcome metric, optimizer-visible metric, candidate cost, their directions, and their evaluation splits. State when a metric is unavailable.

Define `ROOT` once and use short aliases afterward.

## 2. TL;DR

State the initial-to-final outcome, valid observation count, evolution pattern, and performance-cost finding in direct language.

Include only qualifications that materially constrain those conclusions.

## 3. Experimental settings

Use compact bullets or a small table. Include only settings needed to interpret the results:

- task, dataset, and evolved artifact;
- experimental units and initial artifact;
- optimizer, worker, and evaluator roles;
- search budget and stopping rule;
- optimization and outcome evaluation protocols;
- identity and validity rules.

## 4. Main result

### 4.1 Primary outcome

Name the outcome metric and direction. Present atomic units before any aggregate.

| Unit | Initial outcome | Final outcome | Change | Identity | Outcome evidence | Search status |
|---|---:|---:|---:|---|---|---|
| <unit> | <value> | <value> | <change> | <changed, equivalent, unresolved> | <aligned, missing, unresolved> | <complete, partial, invalid> |

Adapt columns when aligned initial and final outcomes do not exist. Keep candidate-evaluation validity separate from experimental-unit search status. Keep cells short and explain qualifications below the table.

### 4.2 Analysis

Explain the dominant outcome, variation across units, and whether score movement corresponds to content change. Place each evidence limitation beside the affected conclusion.

## 5. Evolution dynamics

### 5.1 Performance over iteration

![Performance over iteration](performance-by-iteration.png)

Define the plotted optimization metric, valid plotted rows, iteration semantics, and best-so-far envelope. State the main pattern.

### 5.2 Performance-cost frontier

![Performance-cost frontier](performance-vs-cost.png)

Define candidate cost, axis scale, frontier basis, and marker semantics. State whether evolution improved performance, cost, both, or neither.

If comparable candidate cost is unavailable, replace this subsection with a concise explanation and omit the broken image link.

## 6. Additional analysis

Add only findings that change interpretation, such as optimization spend, tokens, invalid proposals, measurement noise, selection quality, or held-out generalization.

Do not repeat the main table or plots.

## 7. Limitations

State only consequential confounding, missing observations, incompatible metrics, identity uncertainty, or evidence gaps.
