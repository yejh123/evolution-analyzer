---
name: analyze-proposal-chains
description: Reconstruct proposal-scoped evidence, reason, solution, outcome, and response from an inspected meta-optimization run. Use to assess what the optimizer observed, claimed, changed, measured, and did next.
---

# Analyze Proposal Chains

## Purpose

Reconstruct how selected optimizer proposals connect prior evidence to a candidate change and subsequent behavior.

Write JSON records to `<analysis-directory>/proposals/records/*.json`, readable cards to `<analysis-directory>/proposals/cards/*.md`, and a synthesis to `<analysis-directory>/proposals/report.md`.

Do not modify the source directory.

Follow the user's requested output language for prose fields and reports.

## Inputs

- Source directory used by the current inspection.
- Analysis directory containing `inspection.md`.
- Proposal range or a pilot selection rule.

If `inspection.md` does not locate proposal, candidate, and evaluation evidence, stop and rerun `inspect-evolution-run`.

## Required output

Validate every JSON record against the [proposal record schema](../../schemas/proposal-record.schema.json).

Use the [proposal card template](../../templates/proposal-card.md) as a minimum-content guide, not a rigid outline.

Each proposal record must contain evidence, reason, solution, outcome, and response nodes, including an explicit `not_identifiable` assertion when a node cannot be recovered.

Each readable card must preserve the proposal boundary, evidence boundary, assertion status, confidence, and source locators.

The synthesis must state the analyzed scope, dominant proposal patterns, recurrent breaks in the chain, and the strongest evidence limitations.

Choose additional sections, examples, and cross-card metrics according to the user's question and observed patterns.

Do not add generic categories or metrics that do not support a conclusion.

## Proposal unit

Treat the smallest optimizer action that connects evidence or context to a proposed artifact change as one proposal.

A proposal may produce zero, one, or multiple target candidates.

An iteration may contain multiple proposals, and a long coding-agent session may contain several proposed changes.

Use event spans, session identifiers, timestamps, iteration numbers, candidate snapshots, or method logs to justify the chosen boundary.

## Evidence boundary

Before interpreting a proposal, separate:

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

Use `optimizer_claimed` when the optimizer states the diagnosis.

Use `analyst_inferred` only for a separately identified post-hoc interpretation.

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

Possible responses include promotion, rejection, rollback, another mutation on the same source, branch switch, combination, or no observable response.

Use `not_identifiable` when the run ends or later history is missing.

## Assertion statuses

- `observed` means runtime or source artifacts directly establish the assertion.
- `optimizer_claimed` means the optimizer states the assertion but artifacts do not independently establish it.
- `analyst_inferred` means the analysis derives the assertion post-hoc from cited evidence.
- `not_identifiable` means the available artifacts cannot answer the node question.

Every non-missing assertion requires reopenable evidence.

## Workflow

1. Select a small representative proposal set, commonly three to five proposals for a new method.
2. Justify each proposal boundary from event or artifact evidence.
3. Establish source candidates, target candidates, and the optimizer-visible evidence boundary.
4. Extract evidence, reason, solution, outcome, and response assertions.
5. Mark unrecoverable nodes `not_identifiable` instead of filling gaps by inference.
6. Validate every record against the proposal schema.
7. Render one readable card per record.
8. Synthesize the most consequential cross-card patterns and chain failures.
9. Scale to more proposals only when proposal boundaries, evidence boundaries, and assertion statuses apply consistently.

## Common errors

- Using a later test score as proposal evidence.
- Treating a candidate comment as an independently verified diagnosis.
- Aligning an outcome to a label instead of candidate content.
- Ignoring rejected or unmaterialized proposals.
- Describing no later event as deliberate abandonment.
- Calling a targeted repair successful without checking the cited failures.
- Treating a historical candidate as influential merely because it was available.

## Quality checks

Before accepting a proposal record, check its proposal boundary, optimizer-visible evidence, candidate identity alignment, assertion status, outcome context, and whether the response was actually observed.

## Boundary and completion

This skill owns proposal-scoped reasoning and temporal response.

It may record the evaluation attached to one proposal, but `analyze-evolution-performance` owns run-level aggregation and comparison.

It may name source candidates needed to understand a proposal, but `analyze-candidate-lineage` owns systematic source-to-target relation classification.

Finish when the selected proposal scope is covered, every record is schema-valid and evidence-backed, and missing chain nodes are explicit.
