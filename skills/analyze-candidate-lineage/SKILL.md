---
name: analyze-candidate-lineage
description: Reconstruct every candidate's evidence-backed implementation ancestry and direct historical influences in one or more inspected meta-optimization runs. Use for candidate topology, branch reuse, mechanism transfer, and explicit negative references, not optimizer reasoning chains.
---

# Analyze Candidate Lineage

## Goal

Explain which historical candidate directly influenced each candidate, how, and where the search continued a branch or returned to an older implementation.

Read `<output>/inspection.md` and `<output>/performance.md` first. Then reopen the source candidates, generation events, reports, and code needed to establish relations. Do not modify the source run or overwrite inspection and performance outputs.

Treat each seed or independent search as a separate run. Never connect candidates across runs.

## Outputs

Write:

- `<output>/lineage.md`: self-contained report in the requested language;
- `<output>/assets/lineage-records.jsonl`: one schema-valid direct relation per line;
- lineage node and edge CSV files;
- one English lineage graph per run.

For one run, use `lineage-nodes.csv`, `lineage-edges.csv`, and `lineage.png`. For multiple runs, suffix each file with the stable run alias, such as `lineage-nodes-seed0.csv`, `lineage-edges-seed0.csv`, and `lineage-seed0.png`.

Validate JSONL against the [lineage record schema](../../schemas/lineage-record.schema.json). Use the [lineage report template](../../templates/lineage-report.md) as a minimum-content guide.

## Analysis scope

Include every discovered candidate as a graph node and explain every candidate in the report. A root may have no incoming edge when its implementation base cannot be established.

Record only direct influence. Inherited content is represented through the implementation-base path, not by edges from every transitive ancestor.

Shortlist possible sources from direct evidence:

1. Copy, checkout, explicit parent, patch, or provenance events whose semantics establish an origin rather than rank similarity.
2. Candidates explicitly opened, named, compared, or rejected while generating the target.
3. A distinctive mechanism deliberately transferred from another branch.

Do not compare every historical candidate with every target using an LLM. Similar code and context visibility do not establish influence. A missing parent does not establish fresh construction.

## Relation taxonomy

| Relation | Definition | Minimum evidence |
|---|---|---|
| `implementation_base` | The target directly edits or copies the source implementation. | Copy, checkout, or explicit statement that the source was the implementation edited to create the target. |
| `mechanism_source` | The target imports a specific mechanism from a source that is not its implementation base. | The proposer identifies the source candidate or artifact and the transferred mechanism is identifiable in the target. |
| `negative_example` | The target explicitly avoids or reverses a source mechanism because of an observed failure. | Source, failure evidence, and target response are all identifiable. |

Preserved public interfaces, framework compatibility, similar code, or a source being read do not establish `implementation_base`. A framework-inferred nearest-content parent is only a shortlist clue unless the framework records stronger origin semantics. Use `mechanism_source` only for a distinctive algorithmic behavior, not shared interface requirements. A phrase such as "existing mechanism" plus code similarity is insufficient unless the source candidate is uniquely identified in the proposer record.

Record at most one relation for each source-target pair. Use this precedence: `implementation_base`, then `mechanism_source`, then `negative_example`. If a target edits a source in response to that source's failure, record `implementation_base` and describe the failure-driven change in the record and report. Use `negative_example` only when that source is not the target's implementation base or mechanism source. An initial baseline may be a `negative_example` when the proposer identifies an observed baseline failure and the target explicitly reverses the failed behavior; a generic statement that the baseline is simple or weak is insufficient. Omit low-confidence possibilities from the graph and explain consequential unresolved origins in the report.

A target-authored comment that names a source failure establishes `negative_example` when the response is identifiable. It does not establish `implementation_base` without origin semantics such as copy, checkout, parent, or an explicit statement that the source implementation was edited. Near-identical code remains corroboration, not origin evidence.

Use `high` confidence when an origin event or proposer statement names the source and relation unambiguously. Use `medium` when the source is not named but a unique combination of recorded mechanism, metric, and target change resolves exactly one source. Framework similarity alone and non-unique descriptions remain below the graph threshold.

## Analysis workflow

Complete this reasoning before writing the report. It is an analysis checklist, not an additional output format.

1. Build the complete candidate inventory for each run, including status, iteration, main mechanism, Dev performance, cost when available, frontier membership, and final selection. Reconcile separate counts for all discovered nodes, framework seeds, proposer-generated candidates, invalid candidates, partial candidates, candidates with an observed Dev metric, frontier members, and returned candidates. These sets may overlap, so never substitute one count for another.
2. Establish direct relations using the taxonomy and evidence boundary above. Keep unresolved roots unresolved.
3. Read candidates in chronological order and identify changes to the overall harness strategy separately from local refinements. An overall strategy changes how the harness selects, combines, or produces answers; a local refinement changes a threshold, filter, prompt detail, fallback, or budget within the same strategy.
4. Align topology and chronological mechanism changes with observed outcomes. Check what follows invalid candidates, partial evaluations, regressions, improvements, and frontier additions. Do not claim a response unless the later candidate is directly linked or the artifact explicitly records the response.
5. Derive run-level conclusions about the search, not isolated candidates. A conclusion needs support from multiple candidates, a complete branch, or an explicit branch decision with aligned outcomes.
6. For multiple runs, compare their common overall strategy, meaningful divergence, final-selection timing, late-search contribution, historical-candidate reuse, and provenance coverage.

Keep direct ancestry, chronological mechanism evolution, and performance association distinct throughout this workflow.

## Records and CSV

Each JSONL record uses the schema fields `run`, `source`, `target`, `relation`, `description`, `evidence`, and `confidence`. Keep descriptions direct and understandable without reading source code. Use short reopenable evidence locators.

Use a stable candidate identifier in JSONL and CSV. Preserve a concise source identifier when it is already unambiguous. When shortening a long source name, use `c` followed by the integer candidate number without leading zeros, such as `c24`; add lowercase suffixes in iteration and name order for collisions, such as `c24a` and `c24b`. Define the mapping once in the report. A graph may shorten a zero-padded source identifier for display, but every displayed alias must map to exactly one record identifier.

Write each node CSV with this exact header:

```text
run,candidate,iteration,status,label,dev_performance_pct
```

- `iteration` is a non-negative integer.
- `status` is `seed`, `invalid`, `partial`, `evaluated`, `frontier`, or `final`. Use `partial` when the candidate materialized and began evaluation but did not complete the requested evaluation boundary.
- When statuses overlap, use `final` for the returned candidate, then `frontier`, `partial`, `invalid`, `seed`, and `evaluated`. Explain a returned seed or another hidden secondary role in the report.
- `label` is a short English description of the candidate's main change.
- `dev_performance_pct` is a percentage from 0 to 100 or empty when unavailable.
- Include the seed and every discovered candidate in that run.

Write each edge CSV with this exact header:

```text
run,source,target,relation,confidence
```

Every edge must correspond to one JSONL record. Use `high` or `medium` confidence in the graph; keep weaker possibilities out of it.

## Report

Keep `lineage.md` self-contained for a reader who has not seen the evolved harness. Define the evaluation metric, cost unit, frontier, final candidate, and any method-specific term used in the analysis. Replace unexplained shorthand such as archive, gate, prior, or trace guard with plain language.

Write a specific report title that names the method and task in the requested language. Do not use a generic title such as `Candidate lineage analysis`.

Use exactly these numbered top-level headings in every language: `## 1. Overview`, `## 2. Key concepts`, `## 3. Lineage analysis`, and `## 4. Interpretation boundary`. Do not omit the numbering or use an unnumbered variant. Explain the task, what the harness selects or produces, the run boundary, candidate, source, target, relation taxonomy, and graph encoding before presenting candidate details. Replace method-internal shorthand with direct behavior descriptions, or define it when unavoidable.

Under `Lineage analysis`, create one subsection per run:

1. Embed that run's graph and state what it covers.
2. Explain every candidate in iteration order with one concise bullet: direct implementation base, other direct influence, and main preserved or changed behavior.
3. State run-level conclusions as paragraphs that begin with a bold, plain-language conclusion sentence and then provide candidate-level evidence.

The analysis must explain what the complete evolution says about search behavior, not stop after naming parents. Derive the consequential conclusions supported by that run, including where relevant:

- whether the search extends the latest implementation, returns to older candidates, or opens independent roots;
- whether it explores a new overall harness strategy or mostly refines one established approach;
- whether runtime failures, evaluation failures, or successful candidates trigger different lineage responses;
- whether later branches improve the main metric, establish a new cost-performance tradeoff, or fail to displace an earlier candidate;
- how much of the apparent evolution has verifiable provenance.

When direct edges are sparse, continue analyzing the observed chronological sequence of candidate mechanisms and outcomes, but label it as mechanism evolution rather than ancestry. Sparse provenance is an evidence limitation, not a reason to reduce the report to a candidate inventory.

Use topology terms precisely. Sibling candidates are alternative branches; call them parallel only when the artifacts show concurrent proposal or evaluation.

Keep each conclusion sentence understandable without candidate IDs or implementation jargon. Put candidate names, counts, metrics, and mechanism details in the supporting sentences. Do not stop at one provenance caveat per run when the artifacts support conclusions about branching, strategy convergence, feedback response, or selection timing.

Use the exact subsection headings `Every candidate` and `Run conclusions` for every run so independently generated reports remain structurally consistent.

Before finishing, mechanically confirm that each run contains one literal `Every candidate` heading and one literal `Run conclusions` heading. Do not replace them with alternatives such as `Candidate coverage` or `Findings`.

Write natural prose in the requested language. Keep artifact identifiers and defined technical terms unchanged, but replace untranslated workflow language with direct descriptions. Before finishing, scan for doubled closing punctuation, missing spaces between candidate aliases or Latin terms and Chinese text, repeated conclusion frames, and unexplained method jargon. Read the complete report after the mechanical scan; schema, coverage, and graph checks do not compensate for unclear prose.

Audit every prose quantity against the inventory and CSV. The number and the noun phrase naming its set must both match. `Graph nodes` means every row in the node CSV, including seeds and incomplete candidates; a smaller selection-eligible or metric-observed subset must be named explicitly. A candidate with an empty Dev field is not part of a claim about candidates sharing a Dev value, even when it materialized or began evaluation. Use precise subsets such as `proposer-generated`, `completed Dev`, `invalid`, or `partial`; use `valid candidates` only when validity is explicitly defined and every counted candidate satisfies it.

Iteration numbers are local to one run. Do not add iteration ranges or indices across runs and call the sum a number of rounds. Compare per-run iteration ranges, or count the exact candidates or proposer actions that support a cross-run claim.

When multiple runs are present, compare them directly. Explain shared patterns, meaningful differences, when each returned candidate appeared, whether later search changed the overall strategy, and whether explicit reuse of historical candidates improved outcomes. Do not promote a one-run observation into a general pattern.

Use one short source-root alias and keep evidence locators concise. Link the complete records and graph CSV files in `assets/`.

## Graph

Render each run separately with the bundled script:

```bash
python scripts/plot_lineage.py \
  --nodes <nodes.csv> \
  --edges <edges.csv> \
  --output <lineage.png> \
  --subtitle "<run alias> | <method and task>"
```

The graph is a topological view, not a performance causal graph. Source-to-target arrow color and style encode relation; node shape encodes status. Small graphs label each node with its main change and Dev performance. Dense graphs use only the candidate alias and Dev performance so the complete topology remains readable; explain the change in the report. Keep the title and subtitle in English. The subtitle must identify the run and method-task setting, not describe the node encoding.

Inspect every image both at full size and at normal Markdown page width. Confirm that all candidates appear, labels are readable without browser zoom, arrows point from source to target, iteration ticks are integers, legends do not overlap, long edges do not pass through unrelated nodes, and graph content matches both CSV files.

## Evidence boundary

Keep observed copy or source facts, proposer claims, and analyst inference distinct. Lineage establishes historical influence, not whether that influence improved performance.

Finish only when every candidate is covered, every record validates, every graph edge maps to one record, no source-target pair is duplicated, each alias is unambiguous, each run has a separate readable graph, undefined method shorthand is removed, and unresolved roots remain explicit. Reconcile reported node, edge, unique-source, unique-target, status-subset, and metric-availability counts with the CSV files before finishing.

Use `analyze-proposal-chains` for proposer evidence, reasoning, outcome, and later response. Use `analyze-evolution-performance` for quantitative run results.
