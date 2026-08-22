---
name: analyze-proposal-chains
description: Reconstruct proposal-scoped evidence, reason, solution, outcome, and response from an inspected meta-optimization run. Use to assess what the optimizer observed, claimed, changed, measured, and did next.
---

# Analyze Proposal Chains

## Goal

Explain how selected optimizer proposals connect prior evidence to a candidate change, evaluation outcome, and later response.

Read `<output>/inspection.md` first, then reopen proposal events, candidate artifacts, evaluations, and later history. Do not modify the source run.

## Outputs

Write:

- `<output>/proposal-chains.md`: self-contained report in the requested language;
- `<output>/assets/proposal-records.jsonl`: one schema-valid deep record per line;
- `<output>/assets/proposal-index.csv`: compact inventory of discovered proposals.

Do not create separate Markdown cards or proposal directories.

Validate each JSONL object against the [proposal record schema](../../schemas/proposal-record.schema.json). Use the [proposal chains report template](../../templates/proposal-chains-report.md) as a minimum structure.

## Proposal unit

A proposal is the smallest optimizer action that connects evidence or context to a proposed artifact change. One iteration or coding-agent session may contain multiple proposals, and one proposal may produce zero, one, or multiple candidates.

Justify boundaries with event spans, session identifiers, timestamps, iteration numbers, candidate snapshots, or method logs. Do not force one proposal per iteration.

## Chain

Reconstruct five nodes:

1. **Evidence:** Information the optimizer actually used before generation.
2. **Reason:** The optimizer's diagnosis or opportunity claim.
3. **Solution:** Intended change and materialized change, separated when they differ.
4. **Outcome:** Aligned evaluation context, metric, comparison, and candidate identity.
5. **Response:** Observable promotion, rejection, rollback, continued mutation, branch switch, or run termination.

Mark a missing node `not_identifiable`. Do not fill temporal gaps with hindsight.

## Evidence boundary

Separate optimizer-visible information before generation, information produced during generation, evaluation observed afterward, and post-hoc or sealed information never visible online.

Use assertion statuses exactly as defined by the schema:

- `observed`: directly established by runtime or source artifacts;
- `optimizer_claimed`: stated by the optimizer but not independently established;
- `analyst_inferred`: post-hoc inference with cited evidence;
- `not_identifiable`: unavailable from the artifacts.

Every non-missing assertion requires reopenable evidence.

## Inventory and deep scope

Inventory every identifiable proposal boundary cheaply, then deeply reconstruct a smaller evidence-rich or user-selected subset.

If the user does not specify the subset, select three to five proposals that cover consequential diversity such as promoted, rejected, invalid, early, late, or branch-changing proposals. State deep coverage as analyzed proposals over inventoried proposals.

Write `proposal-index.csv` with this exact header:

```text
proposal,iteration,target_count,materialized,evaluated,response_observed,deep_analyzed
```

- `iteration` is a non-negative integer or empty when unavailable.
- Counts are non-negative integers.
- Boolean fields are `true` or `false`.
- `evaluated` requires an aligned candidate evaluation, not merely any later score.
- `response_observed` requires an observable later action; a missing later event is not deliberate abandonment.

Reuse proposal and candidate aliases consistently across the index, records, and report.

## Report

Keep `proposal-chains.md` compact and understandable without reading `inspection.md`.

Use a main table with at most five short columns:

| Proposal | Target | Outcome | Response | Coverage |
|---|---|---|---|---|

Coverage is the number of identifiable chain nodes out of five.

For each deeply analyzed proposal, present one embedded chain with exactly five bullets:

- **Evidence [status]:** one concise assertion;
- **Reason [status]:** one concise assertion;
- **Solution [status]:** one concise assertion;
- **Outcome [status]:** one concise assertion;
- **Response [status]:** one concise assertion.

Add one short interpretation only when it supports a conclusion. Put complete assertions, confidence, alternatives, and evidence arrays in JSONL rather than repeating them in the report.

Summarize cross-proposal patterns around four questions:

1. Did available evidence support the diagnosis?
2. Did the materialized solution address the diagnosis?
3. Did the outcome evaluate the claimed change?
4. Did the later response match the observed outcome?

Report only patterns supported by multiple proposals. Define one short source-root alias and use no more than three concise evidence locators per subsection where possible.

## Common errors

- Using a later test result as proposal evidence.
- Treating optimizer text as an independently verified diagnosis.
- Aligning an outcome by a stale label instead of candidate content.
- Ignoring rejected, invalid, or unmaterialized proposals.
- Calling a targeted repair successful without testing the cited failure.
- Treating an available historical candidate as influential without evidence.

## Completion boundary

Finish when the proposal inventory is bounded, the deep subset and coverage are explicit, each JSONL record validates, missing nodes remain explicit, and the report separates representative chains from cross-proposal conclusions.

Use `analyze-candidate-lineage` for systematic source-to-target relations. Use `analyze-evolution-performance` for run-level metrics.
