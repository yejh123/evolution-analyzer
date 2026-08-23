---
name: analyze-proposal-chains
description: Reconstruct candidate-specific evidence, recorded decision basis, materialized mechanisms, outcomes, next optimizer responses, and analyst critique across meta-optimization runs. Use for generation or update decisions made by agents, mutation operators, search algorithms, or human processes, not candidate ancestry.
---

# Analyze Proposal Chains

## Goal and outputs

Read `<output>/inspection.md` and `<output>/performance.md`, then reconstruct how candidate states move from a generation or update decision through evaluation and later search response. Reuse inspection's causal search units and candidate/output domains. Exclude control-only states as candidates, but use supported control changes as evidence or responses. Do not modify source artifacts or other reports.

Here, optimizer means any agent, mutation operator, search algorithm, or human process that generates or updates candidates.

Write `<output>/proposal-chains.md`, `<output>/assets/proposal-records.jsonl`, `<output>/assets/proposal-chains.csv`, and English maps. Create one record for every search-created candidate state, including search-created initial populations. Formal submission, assessment, retention, and selection are later lifecycle boundaries, not requirements for inclusion. If a search-local artifact cannot be tied to a generation or adoption decision, retain it only when needed for complete candidate-domain coverage, mark unavailable decision-time stages `not_identifiable`, and do not call it a formal proposal or infer a mechanism from its name. Exclude pre-existing inputs and decisions that produced no candidate, but discuss consequential no-output decisions in the report. Validate JSONL with [proposal-record.schema.json](../../schemas/proposal-record.schema.json) and follow [proposal-chains-report.md](../../templates/proposal-chains-report.md).

## Five-stage chain

1. **Evidence:** information demonstrably used before the decision.
2. **Recorded reason:** a saved diagnosis, objective, or decision basis derived from that evidence.
3. **Mechanisms:** major intended and materialized changes.
4. **Outcome:** candidate-aligned validation, evaluation, cost, retention, and selection results.
5. **Next optimizer response:** the next explicit search reaction to the candidate, mechanism, or outcome.

Keep post-hoc Analyst critique outside this chain. Do not turn visible context into used Evidence, private reasoning into a Recorded reason, or later outcomes into decision-time knowledge. A response requires an explicit repair, refinement, reselection, archive action that changes later search, population reaction, or adaptive allocation. Silence, bookkeeping, non-selection, and termination are not responses.

When a decision creates a batch, keep one record per candidate and preserve shared assertions at their batch scope. `source_candidates` may include historical code, outcomes, or mechanisms that materially informed the decision; this is broader than lineage.

Use `observed`, `optimizer_claimed`, `analyst_inferred`, or `not_identifiable` for assertion status. If unavailable, display exactly `Not identifiable` in CSV and maps.

## Causal support

- `direct`: the primary mechanism is isolated by a controlled comparison, exact mechanism test, or exact failure reproduction, without another consequential change.
- `partial`: an aligned outcome exists, but bundled changes, proxy or aggregate evaluation, or unknown path activation prevents attribution.
- `not_established`: the target boundary or claimed action path was not tested.

Selection, retention, frontier membership, or an unchanged aggregate score does not alone establish mechanism effect.

## Complete records, selective report

Use one chronological row per in-scope candidate:

```text
run,candidate,iteration,evidence,recorded_reason,mechanisms,outcome,next_response,analyst_critique,causal_support
```

Keep every candidate in records, CSV, maps, and run tables. In JSONL, `candidate.local_id` and every `source_candidates.local_id` must use the exact stable identities defined by inspection. Use stable aliases only in the CSV, maps, and human-facing tables, and document their exact-ID mapping. Reuse inspection's candidate display coordinate, even across resumes or repeated assessments. Use concise English map text. For long or low-observability runs, explain shared gaps once and add detailed cards only for the smallest set that establishes distinct reasoning patterns, feedback closures, strategy changes, consequential failures, selection decisions, or unusually informative outcomes.

Preserve the report's opening order: `Overview`, `Key concepts`, then Section 3 `Overall analysis`. Keep those headings in English and use the requested language elsewhere. Use conclusion-first analysis, separate optimizer claims from analyst judgment, and avoid repeated card scaffolding. Each selected card has one process paragraph, five concise stage bullets, and one critique paragraph.

```bash
python scripts/plot_proposal_chains.py --input <output>/assets/proposal-chains.csv --run <run-alias> --output <output>/assets/proposal-chain-map-<run-alias>.png --subtitle "<method> | <task> | <run alias>"
```

Paginate long runs. `Not identifiable` breaks adjacent arrows so the map does not imply missing links.

Before finishing, reconcile candidate coverage, stage timing, display coordinates, assertion status, causal support, records, maps, tables, cards, ordering, counts, and evidence limits with the source artifacts and other analysis outputs.
