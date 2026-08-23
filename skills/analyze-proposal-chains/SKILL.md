---
name: analyze-proposal-chains
description: Reconstruct candidate-specific evidence, recorded decision basis, materialized mechanisms, outcomes, next optimizer responses, and analyst critique across meta-optimization runs. Use for generation or update decisions made by agents, mutation operators, search algorithms, or human processes, not candidate ancestry.
---

# Analyze Proposal Chains

## Goal and scope

Read `<output>/inspection.md` and `<output>/performance.md`, then reconstruct how candidate states move from a generation or update decision through evaluation and subsequent search response. Reuse the causally connected search units and candidate/output domains established by inspection instead of splitting by seed, process, session, or island label. Exclude control-only states from candidate records, but use their changes as scoped Evidence or Next optimizer responses when supported. Use the requested report language while preserving schema enums, literal identifiers, and defined technical labels. Do not modify source artifacts or overwrite inspection, performance, or lineage outputs.

Here, optimizer includes any agent, mutation operator, search algorithm, or human process that generates or updates candidates. A candidate may be code, a prompt, a configuration, a policy, or another search state.

Write `<output>/proposal-chains.md`, `<output>/assets/proposal-records.jsonl`, `<output>/assets/proposal-chains.csv`, and one English map per run. Validate records against [proposal-record.schema.json](../../schemas/proposal-record.schema.json) and use [proposal-chains-report.md](../../templates/proposal-chains-report.md) as the report contract.

Create one machine record for every resulting candidate state generated or updated inside the analyzed search. If one logical candidate is updated repeatedly, use stable recoverable state aliases so each decision result remains distinct. Exclude only states created outside that search. Include initial population members when the analyzed search created them. Mention consequential decisions that produced no candidate in the report, but do not create empty candidate records.

## Five-stage chain

Reconstruct five chronological stages:

1. **Evidence:** pre-decision information demonstrably used by the optimizer.
2. **Recorded reason:** a saved diagnosis, objective, decision basis, or direction derived from that evidence.
3. **Mechanisms:** major intended and materialized behavior or state changes.
4. **Outcome:** candidate-aligned validation, execution, evaluation, cost, and selection results.
5. **Next optimizer response:** the next explicit optimizer reaction to the candidate, mechanism, or outcome.

Analyst critique is post-hoc and remains visibly outside the chain.

When one decision creates a batch or population, keep one record per candidate. If complete machine records require the same shared assertion, preserve its exact batch or population scope in every affected record rather than restating it as candidate-specific. Explain shared evidence and feedback once in the report, then state only candidate-specific differences in rows or cards.

Evidence visibility is not evidence use, and later outcomes cannot be written back into the decision-time view. Recorded reason is a saved summary, rule, or objective, not private chain of thought. A candidate-specific saved direction can qualify when its supporting Evidence was not preserved. A generic creation notice cannot. If a stage cannot be established, use schema status `not_identifiable` and display the exact text `Not identifiable` in the CSV and map.

Next optimizer response can be an explicit repair or refinement, archive admission or rejection used by later search, parent reselection, population or batch response, or adaptive resource allocation. A recorded archive action is an Outcome and also a response only when it changes later search behavior. Silence, mere non-selection, post-hoc bookkeeping, and search termination are not responses. Record a shared response at its actual scope unless artifacts link it to a particular candidate.

`source_candidates` includes historical candidates whose code, outcome, or mechanism materially informed the decision. It is broader than lineage because evidence use need not create an ancestry edge.

## Assertion and causal status

Use `observed` for artifact-established facts, `optimizer_claimed` for unverified optimizer statements, `analyst_inferred` for cited post-hoc inference, and `not_identifiable` for unavailable saved evidence.

Assign one conservative causal-support label:

- `direct`: the primary target is tested through a controlled comparison, an explicit mechanism test, or an exact target-failure reproduction, with no other consequential change;
- `partial`: the candidate has an aligned outcome, but bundled changes, aggregate metrics, proxy evaluation, or unknown path activation prevent attribution;
- `not_established`: the target boundary or claimed action path was not tested.

Selection, archive admission, frontier membership, or an unchanged aggregate score does not by itself establish a mechanism effect.

## Complete records, selective report

Reconcile generation and update decisions, generated candidates, materialized candidates, evaluation states, archive or frontier membership, and final selection. Reuse the run-local chronological iteration from inspection and preserve conflicting local labels only in evidence locators.

Use this exact CSV header:

```text
run,candidate,iteration,evidence,recorded_reason,mechanisms,outcome,next_response,analyst_critique,causal_support
```

Use one row per in-scope candidate, concise English display text, stable aliases, and chronological order. Keep every candidate in the records, CSV, map, and run table. For long or low-observability runs, keep the report concise by adding detailed cards only for the smallest set needed to establish distinct reasoning patterns, feedback closures, strategy changes, consequential failures, final-selection decisions, or unusually informative outcomes.

Use the template's five sections: Overview, Key concepts, Overall analysis, Proposal chain analysis, and Interpretation boundary. Quantify identifiable Evidence, Recorded reason, Outcome, and Next optimizer response in Overview. Explain shared visibility gaps once. Overall analysis should use conclusion-first paragraphs only for supported workflow, reasoning, intervention-isolation, feedback, search-direction, and held-out-selection conclusions.

For each run, keep maps, the complete candidate table, shared batch or session explanations, and selected cards together. Each card contains an unbulleted process-overview paragraph, five concise bullets corresponding to the stages above, then an unbulleted analyst-critique paragraph. Keep concept labels consistent within the report, optimizer claims and analyst judgment separate, and remove repeated scaffolding that adds no candidate-specific value.

## Visualization

```bash
python scripts/plot_proposal_chains.py --input <output>/assets/proposal-chains.csv --run <run-alias> --output <output>/assets/proposal-chain-map-<run-alias>.png --subtitle "<method> | <task> | <run alias>"
```

The map shows one in-scope candidate per row and the five chronological stages, with Analyst critique after a visual boundary. Paginate long runs and embed every page. Keep map text English. `Not identifiable` must break adjacent arrows so the map does not imply missing links.

## Validation

Before finishing, verify complete candidate coverage across records, CSV, maps, and tables; schema and temporal correctness; scoped batch or population claims; conservative causal support; necessary and non-repetitive cards; agreement of counts and ordering; readable images; and a concise self-contained report in the requested language.
