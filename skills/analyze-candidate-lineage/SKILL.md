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

Preserved public interfaces, framework compatibility, similar code, or a source being read do not establish `implementation_base`. A framework-inferred nearest-content parent is only a shortlist clue unless the framework records stronger origin semantics. Use `mechanism_source` only for a distinctive algorithmic behavior, not shared interface requirements. A phrase such as "existing mechanism" plus code similarity is insufficient unless the source candidate is uniquely identified in the proposer record. Prefer `implementation_base` when a mechanism arrives through an established editing base. Do not add a second edge merely to restate inherited behavior. Omit low-confidence possibilities from the graph and explain consequential unresolved origins in the report.

## Records and CSV

Each JSONL record uses the schema fields `run`, `source`, `target`, `relation`, `description`, `evidence`, and `confidence`. Keep descriptions direct and understandable without reading source code. Use short reopenable evidence locators.

Write each node CSV with this exact header:

```text
run,candidate,iteration,status,label,dev_performance_pct
```

- `iteration` is a non-negative integer.
- `status` is `seed`, `invalid`, `partial`, `evaluated`, `frontier`, or `final`. Use `partial` when the candidate materialized and began evaluation but did not complete the requested evaluation boundary.
- `label` is a short English description of the candidate's main change.
- `dev_performance_pct` is a percentage from 0 to 100 or empty when unavailable.
- Include the seed and every discovered candidate in that run.

Write each edge CSV with this exact header:

```text
run,source,target,relation,confidence
```

Every edge must correspond to one JSONL record. Use `high` or `medium` confidence in the graph; keep weaker possibilities out of it.

## Report

Keep `lineage.md` self-contained for a reader who has not seen the evolved harness.

Use these exact top-level headings in every language: `Overview`, `Key concepts`, `Lineage analysis`, and `Interpretation boundary`. Explain the task, what the harness selects or produces, the run boundary, candidate, source, target, relation taxonomy, and graph encoding before presenting candidate details. Replace method-internal shorthand with direct behavior descriptions, or define it when unavoidable.

Under `Lineage analysis`, create one subsection per run:

1. Embed that run's graph and state what it covers.
2. Explain every candidate in iteration order with one concise bullet: direct implementation base, other direct influence, and main preserved or changed behavior.
3. State run-level conclusions as paragraphs that begin with a conclusion sentence and then cite supporting candidate relations.

Use the exact subsection headings `Every candidate` and `Run conclusions` for every run so independently generated reports remain structurally consistent.

When multiple runs support a common pattern, add a cross-run conclusion. Do not promote a one-run observation into a general pattern.

Use one short source-root alias and keep evidence locators concise. Link the complete records and graph CSV files in `assets/`.

## Graph

Render each run separately with the bundled script:

```bash
python scripts/plot_lineage.py \
  --nodes <nodes.csv> \
  --edges <edges.csv> \
  --output <lineage.png>
```

The graph is a topological view, not a performance causal graph. Source-to-target arrow color and style encode relation; node shape encodes status. Small graphs label each node with its main change and Dev performance. Dense graphs use only the candidate alias and Dev performance so the complete topology remains readable; explain the change in the report.

Inspect every image both at full size and at normal Markdown page width. Confirm that all candidates appear, labels are readable without browser zoom, arrows point from source to target, iteration ticks are integers, legends do not overlap, and graph content matches both CSV files.

## Evidence boundary

Keep observed copy or source facts, proposer claims, and analyst inference distinct. Lineage establishes historical influence, not whether that influence improved performance.

Finish only when every candidate is covered, every record validates, every graph edge maps to one record, each run has a separate readable graph, and unresolved roots remain explicit.

Use `analyze-proposal-chains` for proposer evidence, reasoning, outcome, and later response. Use `analyze-evolution-performance` for quantitative run results.
