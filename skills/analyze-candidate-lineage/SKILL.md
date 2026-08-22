---
name: analyze-candidate-lineage
description: Reconstruct evidence-backed historical candidate relations for selected targets in an inspected meta-optimization run. Use to distinguish editing bases, implementation reuse, idea reuse, negative reference, content equivalence, and unresolved influence.
---

# Analyze Candidate Lineage

## Goal

Explain which historical candidates influenced selected target candidates and how.

Read `<output>/inspection.md` first, then reopen candidate artifacts, events, proposer traces, and source files needed for lineage evidence. Do not modify the source run.

## Outputs

Write:

- `<output>/lineage.md`: self-contained report in the requested language;
- `<output>/assets/lineage-records.jsonl`: one schema-valid relation per line;
- `<output>/assets/lineage-nodes.csv`: nodes shown in the graph;
- `<output>/assets/lineage-edges.csv`: graph edges derived from the records;
- `<output>/assets/lineage.png`: candidate relation graph with English labels.

Validate each JSONL object against the [lineage record schema](../../schemas/lineage-record.schema.json). Use the [lineage report template](../../templates/lineage-report.md) as a minimum structure.

## Analysis unit

One record describes one source candidate, one target candidate, one relation, and one specific subject such as an editing base, mechanism, idea, or rejected failure pattern.

Create separate records when one source has different roles for different subjects. Do not create records for unsupported possibilities.

## Relation taxonomy

| Relation | Use only when |
|---|---|
| `content_equivalent` | A digest or direct comparison establishes identical behavioral content. |
| `editing_base` | The target was edited from the source workspace or artifact. |
| `implementation_reuse` | A concrete implementation or identifiable mechanism transferred from a source that was not the editing base. |
| `idea_reuse` | Proposer evidence connects a source strategy to the target without identifiable implementation transfer. |
| `negative_reference` | The target explicitly removes, avoids, or reverses a source mechanism. |
| `influence_unresolved` | Influence is established, but its specific role cannot be distinguished. |

Use the most specific supported relation. Prefer `editing_base` over reuse for content inherited through the editing base, and implementation reuse over idea reuse when code or a concrete mechanism transferred.

Similarity alone does not establish influence. Context visibility alone does not establish influence. A missing editing base does not establish fresh construction.

## Source retrieval

Do not compare every target with every historical candidate using an LLM. Shortlist sources from:

1. Declared or content-inferred parents.
2. Candidates opened, named, compared, copied, or cited during generation.
3. Distinctive shared implementation fragments.
4. Earlier candidates that introduced the same rare mechanism.

State the target selection, historical range considered, shortlist strategy, and unreadable or missing evidence.

If the user does not specify targets, select three to five consequential candidates that provide useful diversity, such as returned, accepted, rejected, early, late, or structurally distinct candidates. Do not claim exhaustive lineage from a pilot.

## CSV contracts

Write `lineage-nodes.csv` with this exact header:

```text
run,candidate,iteration,role,is_target
```

- `iteration` is a non-negative integer or empty when unavailable.
- `role` is `candidate`, `initial`, `final`, or `initial_final`.
- `is_target` is `true` or `false`.
- Include every source and target referenced by an edge.

Write `lineage-edges.csv` with this exact header:

```text
run,source,target,relation,subject,confidence
```

Every edge must correspond to one JSONL record. Reuse the same run and candidate aliases in the report, both CSV files, and graph.

## Structural interpretation

Derive a target summary only after relation extraction:

- Any `content_equivalent` record means content is unchanged relative to that source.
- One `editing_base` means a single implementation base.
- One editing base plus reuse records means a base with historical reuse.
- Multiple editing bases require direct evidence of multiple material bases.
- Fresh construction requires explicit blank or template creation.
- Otherwise report the origin as unresolved.

## Report

Keep `lineage.md` compact and understandable without reading `inspection.md`.

For each target, use exactly three bullets:

- **Origin:** structural interpretation and confidence;
- **Influences:** at most three consequential relations;
- **Interpretation:** what the target preserved, combined, or rejected.

Summarize cross-target patterns only when supported by multiple targets. Put complete relation rows and evidence in the assets, not the report. Define one short source-root alias and use no more than three concise evidence locators per subsection where possible.

## Graph

Render the graph with the bundled script:

```bash
python scripts/plot_lineage.py \
  --nodes <output>/assets/lineage-nodes.csv \
  --edges <output>/assets/lineage-edges.csv \
  --output <output>/assets/lineage.png
```

The graph shows source-to-target arrows. Edge color and line style encode the relation; opacity and width encode confidence. Node shape encodes candidate role, and target nodes have heavier borders. The script performs presentation only and must not infer relations.

Inspect the image for readable labels, correct arrow direction, relation legend, integer iteration ticks when available, and agreement with both CSV files.

## Evidence and confidence

- High confidence requires direct runtime, source, copy, digest, or proposer evidence.
- Medium confidence requires multiple consistent evidence items.
- Low confidence still requires reopenable evidence and an explicit uncertainty.

Keep observed facts, optimizer claims, and analyst inference distinct. Do not infer causal performance benefit from lineage.

## Completion boundary

Finish when the selected targets are covered, every JSONL record validates, every graph edge maps to a record, the report and graph agree, and unresolved origins remain explicit.

Use `analyze-proposal-chains` for optimizer reasoning and temporal response. Use `analyze-evolution-performance` for run-level metrics.
