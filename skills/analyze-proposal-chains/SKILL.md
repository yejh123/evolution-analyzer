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

For Git review, the user must choose an analysis directory inside a results worktree.

Do not initialize, commit, or push that results worktree without user authorization.

## Required resources

Read the [proposal chain analysis guide](references/proposal-chain-analysis.md) in full before extracting chains.

Validate each JSON record against the [proposal record schema](../../schemas/proposal-record.schema.json).

Use the [proposal card template](../../templates/proposal-card.md) to render each readable card.

## Workflow

1. Select three to five representative proposals for the first pass.
2. Justify each proposal boundary using events, sessions, timestamps, iterations, or candidate snapshots.
3. Establish source candidates, target candidates, and the optimizer-visible evidence boundary.
4. Extract evidence, reason, solution, outcome, and response assertions.
5. Mark a node `not_identifiable` when the artifacts cannot recover it.
6. Validate every record against the schema.
7. Render one proposal card per record and summarize cross-card patterns.
8. Stop after the pilot so a reviewer can inspect the records and their cited evidence through a Git diff.

## Evidence rules

- Do not expose test evidence as information the optimizer saw online.
- Keep optimizer_claimed reasoning separate from analyst_inferred reasoning.
- Align outcomes to the candidate content and evaluation context.
- Do not infer a causal repair from aggregate score movement alone.
- Do not treat a historical candidate as influential merely because it was available.

## Boundary and handoff

This skill owns proposal-scoped reasoning and temporal response.

It may record the evaluation attached to one proposal, but `analyze-evolution-performance` owns run-level aggregation and comparison.

It may name source candidates needed to understand a proposal, but `analyze-candidate-lineage` owns systematic source-to-target relation classification.

Finish the pilot after three to five proposal records.

Scale only after ordinary Git review confirms the proposal boundaries, evidence boundary, and assertion statuses.
