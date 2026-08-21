# Metric Reconstruction

## Establish the analysis unit

Identify the smallest setting that should be compared without averaging away meaningful differences.

Typical axes include dataset, initial artifact, optimizer or proposer, worker, random seed, budget, revision, and evaluation protocol.

Use the local method evidence rather than assuming these axes always exist.

Distinguish a random optimization seed from a seed candidate.

## Establish identity

Before calculating improvement, determine whether the initial and final artifacts differ.

Use the strongest available identity evidence:

1. Content digest over the actual behavioral surface.
2. Method-owned immutable candidate id with documented semantics.
3. Complete normalized content comparison.
4. Source diff with explicit limitations.

If identity cannot be established, report score change without attributing it to artifact evolution.

## Define validity

Read error, completion, retry, and partial-evaluation artifacts before selecting rows.

Write the exact validity rule in the report.

Do not assume that completed means every planned iteration succeeded.

## Select metrics

Keep only metrics that support a conclusion.

The common useful set is:

- Initial score.
- Final score.
- Paired change.
- Content-aware improve, unchanged, or decline.
- Cost.
- Tokens.
- A selection diagnostic when checkpoint and held-out evidence support it.

Add method-specific metrics only when they change interpretation.

## Aggregate carefully

Present atomic rows before group means.

Use paired changes only when both measurements refer to aligned candidate contents and evaluation protocols.

Show the number of valid observations in every aggregate.

Avoid combining metrics with different directions, splits, task sets, or repetition policies.

## Selection and noise

Separate:

- The metric used by the optimizer.
- Confirmation evaluations.
- Full development evaluation.
- Repeated measurements.
- Sealed or post-hoc test evaluation.

A post-hoc best checkpoint can diagnose selection quality but must not be described as online information.

Same-content score variation is evidence about measurement noise, not evolution.

## Cost

State whether cost includes proposer, worker, evaluator, retries, failed runs, or only a subset.

Tokens require the same scope labels.

Avoid price-based optimizer claims when models, concurrency, revisions, or failure rates differ.
