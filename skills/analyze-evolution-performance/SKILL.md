---
name: analyze-evolution-performance
description: Analyze candidate-aware performance, cost, tokens, validity, selection, noise, and generalization from an inspected meta-optimization run. Use for quantitative conclusions without assuming a fixed metric schema.
---

# Analyze Evolution Performance

## Purpose

Answer quantitative questions about an inspected meta-optimization run.

Write `<analysis-directory>/performance.md` and only the small CSV tables that materially support it.

Do not modify the source directory.

Follow the user's requested output language.

## Inputs

- Source directory used by the current inspection.
- Analysis directory containing `inspection.md`.
- Optional comparison scope.

If `inspection.md` does not identify evaluations, candidate identity, and validity evidence, stop and rerun `inspect-evolution-run`.

## Required resources

Read the [metric reconstruction guide](references/metric-reconstruction.md) before calculating results.

Use the [performance report template](../../templates/performance-report.md) for the report shape.

## Workflow

1. Restate the experimental unit and the settings that change across comparable runs.
2. Establish candidate identity before comparing scores.
3. Define valid, invalid, partial, and missing observations from artifact evidence.
4. Recover only metrics needed to answer the user's question.
5. Present atomic setting rows before aggregates.
6. Prefer paired initial-to-final comparisons within the same setting and seed.
7. Separate content changes from repeated evaluation of identical content.
8. Report cost and tokens with explicit inclusion scope.
9. Analyze selection, noise, or generalization only when aligned evidence exists.
10. State comparison limits next to every affected conclusion.

## Evidence rules

- Cite the field or artifact used for every metric.
- Keep online-visible metrics separate from post-hoc or sealed outcomes.
- Do not aggregate invalid, missing, and valid observations as if they were equivalent.
- Do not compare methods when settings, revisions, or validity are materially confounded.
- Do not interpret repeated scores of identical content as an optimizer improvement.

## Boundary and handoff

This skill owns quantitative reconstruction and run-level comparisons.

It may report the outcome of a candidate or checkpoint, but it must not infer which historical candidate influenced it or why the optimizer proposed it.

Finish when the report answers the user's quantitative questions with the fewest decision-relevant metrics.

Use `analyze-candidate-lineage` for historical influence and `analyze-proposal-chains` for proposal reasoning.
