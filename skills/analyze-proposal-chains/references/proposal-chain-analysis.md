# Proposal Chain Analysis

## Proposal unit

Identify the smallest optimizer action that connects evidence or context to a proposed artifact change.

A proposal may produce zero, one, or multiple target candidates.

An iteration may contain multiple proposals, and a long coding-agent session may contain several proposed changes.

Use event spans, session ids, timestamps, iteration numbers, candidate snapshots, or method logs to justify the chosen scope.

## Evidence boundary

Before interpreting the proposal, separate:

- Information visible to the optimizer before generation.
- Information produced during generation.
- Evaluation observed after generation.
- Post-hoc or sealed information never visible online.

This boundary prevents hindsight from being rewritten as optimizer reasoning.

## Chain nodes

### Evidence

Record failures, traces, scores, candidate comparisons, archive entries, or other observations that the optimizer actually used.

Do not include every available artifact when there is no evidence that it informed the proposal.

### Reason

Record the optimizer's explanation of why the evidence indicates a problem or opportunity.

Use optimizer_claimed when the optimizer states the diagnosis.

Use analyst_inferred only for a separately identified post-hoc interpretation.

### Solution

Record the intended change and the actual materialized change.

If intent and implementation differ, use separate assertions.

Connect the solution to source and target candidates when possible.

### Outcome

Record evaluation context, metric, comparison candidate, task set, repetitions, and content identity.

Separate acceptance minibatch, full development evaluation, repeated measurements, and held-out test.

Aggregate improvement does not prove that cited failures were repaired.

### Response

Record what the optimizer did after observing the outcome.

Examples include promotion, rejection, rollback, another mutation on the same source, branch switch, combination, or no observable response.

Use not_identifiable when the run ends or the later history is missing.

## Assertion statuses

- observed: directly stated by runtime artifacts.
- optimizer_claimed: stated by the optimizer but not independently established.
- analyst_inferred: inferred during post-hoc analysis.
- not_identifiable: the artifacts cannot answer the question.

Every non-missing assertion needs evidence.

## Common mistakes

- Using a later test score as proposal evidence.
- Treating a candidate comment as an independently verified diagnosis.
- Aligning an outcome to a label instead of candidate content.
- Ignoring rejected or unmaterialized proposals.
- Describing no later event as deliberate abandonment.
- Calling a targeted repair successful without checking the cited failures.

## Acceptance checks

Before accepting a proposal card, check:

1. Proposal boundaries.
2. Optimizer-visible evidence.
3. Candidate identity alignment.
4. Claim status.
5. Outcome context.
6. Whether the response was actually observed.
