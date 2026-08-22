# <Method> on <task>: performance analysis

## 1. Scope

Define the question, experimental units, source alias, inclusion rule, and metric visibility.

Name the outcome, optimization performance, candidate cost, directions, splits, and units.

## 2. TL;DR

State the outcome, optimization-performance change, candidate-cost change, and strongest evidence limit.

## 3. Experimental setup

Include only the task, evolved artifact, optimizer, worker, search budget, selection rule, and evaluation protocol needed to interpret the numbers.

Define candidate validity and experimental-unit search status separately.

## 4. Experimental results

### 4.1 Main result

Use no more than five short columns. Remove a column when it is mostly unavailable.

| Run | Outcome | Optimization performance | Candidate cost | Status |
|---|---:|---:|---:|---|
| <run> | <final value or aligned change> | <initial to final> | <initial to final> | <search status> |

State the overall conclusion first. Then explain outcome alignment, identity, missing values, and evidence.

### 4.2 Candidate metrics by run

For each run, summarize all candidates:

- count and validity;
- performance median and range;
- cost median and range when available;
- returned candidate, iteration, performance, and cost;
- frontier size;
- one brief evidence-backed summary of the dominant changes among returned and frontier candidates.

Keep the full candidate rows in `performance-points.csv`, not in the report.

## 5. Experimental analysis

### 5.1 Overall conclusions

Report only patterns supported across comparable runs. Begin with the conclusion, then provide evidence.

Do not organize this section by run. Treat an isolated run pattern as a limitation or consequential exception, not an overall finding.

### 5.2 Performance over iterations

![Performance over iterations](performance-by-iteration.png)

State the cross-run evolution pattern first. Then define candidate points, best-so-far lines, markers, and the displayed y-range.

### 5.3 Performance-cost frontier

![Performance-cost frontier](performance-vs-cost.png)

State the cross-run performance-cost conclusion first. Then define candidate cost, axis scale, frontier basis, and markers.

If candidate cost is unavailable, omit this subsection and the image.

## 6. Limitations

State only consequential missing outcomes, incompatible protocols, uncertainty, confounding, or validity limits.
