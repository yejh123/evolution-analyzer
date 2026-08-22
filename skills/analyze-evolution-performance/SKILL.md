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
- Optional comparison scope or quantitative questions.

If `inspection.md` does not identify evaluations, candidate identity, and validity evidence, stop and rerun `inspect-evolution-run`.

## Required output

Use the [performance report template](../../templates/performance-report.md) as a minimum-content guide, not a rigid outline.

The report must contain Scope, TL;DR, Experimental settings, Main result, and Limitations.

Main result must contain one primary performance table at the smallest comparable setting and a direct analysis of that table.

The report may add, remove, rename, or reorder other sections according to the user's question and available evidence.

Add cost, tokens, validity, failures, selection, noise, generalization, checkpoint behavior, or setting-level variation only when they materially change the interpretation.

Do not fill optional sections merely because data exists.

## Analysis method

### Establish the experimental unit

Identify the smallest setting that should be compared without averaging away meaningful differences.

Possible axes include dataset, initial artifact, optimizer or proposer, worker, optimization seed, budget, revision, and evaluation protocol.

Use the local method evidence rather than assuming these axes always exist.

Distinguish a random optimization seed from a seed candidate.

### Establish candidate identity

Before attributing improvement to evolution, determine whether the initial and final artifacts differ.

Use the strongest available identity evidence in this order:

1. Content digest over the actual behavioral surface.
2. Method-owned immutable candidate identifier with documented semantics.
3. Complete normalized content comparison.
4. Source diff with explicit limitations.

If identity cannot be established, report score change without attributing it to artifact evolution.

### Define validity

Read error, completion, retry, and partial-evaluation artifacts before selecting rows.

Write the exact validity rule in Experimental settings.

Do not assume that a completed run means every planned iteration or evaluation succeeded.

### Select the main performance metric

Choose the metric that most directly answers the research question and identify whether higher or lower is better.

Report initial value, final value, paired change, performance outcome, and candidate identity when those quantities are supported.

If the run does not expose an initial-to-final trajectory, adapt the table to its actual comparison while retaining one clearly identified primary metric.

Keep secondary metrics only when they support a conclusion that the primary metric cannot establish.

### Aggregate carefully

Present atomic rows before group aggregates.

Use paired changes only when both measurements refer to aligned candidate contents and evaluation protocols.

Show the valid observation count in every aggregate.

Do not combine metrics with different directions, splits, task sets, or repetition policies.

### Analyze selection, noise, and generalization when supported

Separate the metric visible to the optimizer, confirmation evaluations, full development evaluation, repeated measurements, and held-out or post-hoc evaluation.

A post-hoc best checkpoint may diagnose selection quality but must not be described as online information.

Same-content score variation is evidence about measurement noise, not artifact evolution.

### Report resource metrics when relevant

State whether cost includes proposer, worker, evaluator, retries, failed runs, or only a subset.

Apply the same scope rule to tokens, calls, and runtime.

Avoid price-based optimizer comparisons when models, concurrency, revisions, or failure rates differ materially.

## Workflow

1. Restate the comparison question and experimental unit.
2. Establish candidate identity and validity before selecting observations.
3. Build the primary performance table from atomic comparable settings.
4. Derive only aggregates that preserve alignment and report their valid counts.
5. Analyze the main pattern and important heterogeneity.
6. Add secondary analyses only when they change interpretation.
7. Place evidence limitations beside affected conclusions and summarize remaining limits.

## Evidence rules

- Cite the field or artifact used for every metric.
- Keep optimizer-visible metrics separate from post-hoc or sealed outcomes.
- Do not aggregate invalid, missing, and valid observations as equivalent.
- Do not compare materially confounded settings as if they were controlled.
- Do not interpret repeated scores of identical content as candidate improvement.

## Boundary and completion

This skill owns quantitative reconstruction and run-level comparisons.

It may report the outcome of a candidate or checkpoint, but it must not infer which historical candidate influenced it or why the optimizer proposed it.

Finish when the required report sections answer the user's quantitative question and every optional section contributes a meaningful conclusion.

Use `analyze-candidate-lineage` for historical influence and `analyze-proposal-chains` for proposal reasoning.
