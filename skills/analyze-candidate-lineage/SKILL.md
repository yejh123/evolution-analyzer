---
name: analyze-candidate-lineage
description: Reconstruct evidence-backed implementation ancestry and direct historical influence across sequential, batched, population, island, migration, checkpoint, or event-only optimization runs. Use for candidate topology and branch reuse, not proposer reasoning chains.
---

# Analyze Candidate Lineage

## Goal and outputs

Read `<output>/inspection.md` and `<output>/performance.md`, then reconstruct every recoverable candidate version and its direct historical influences without modifying source artifacts or other reports. Reuse inspection's causal search units and candidate/output domains. Lineage is historical influence, not proposer reasoning or performance causality.

Write `<output>/lineage.md`, `<output>/assets/lineage-records.jsonl`, one node and edge CSV per search unit, and one or more English graph PNGs per search unit. Use stable run suffixes when multiple units exist and `-page-01` style suffixes when paginated. Validate JSONL with [lineage-record.schema.json](../../schemas/lineage-record.schema.json) and follow [lineage-report.md](../../templates/lineage-report.md).

## Evidence and taxonomy

Search events, population or island state, checkpoints, commands, saved hypotheses, reports, and candidate artifacts. Record only direct influence using exact run-local version IDs. Event-only parents remain nodes, multiple implementation parents are allowed, and transitive inheritance appears through paths.

| Relation | Meaning | Required evidence |
|---|---|---|
| `implementation_base` | The target edits, copies, restores, migrates, or combines the source implementation. | An explicit parent, copy, checkout, restore, migration, or patch-base record. |
| `mechanism_source` | The target transfers a distinctive mechanism without using the source as its implementation base. | The source, transferred mechanism, and target use are identifiable. |
| `negative_example` | The target avoids source behavior because of an observed failure. | The source, failure, and target response are identifiable. |

Visibility, shared context, chronology, code similarity, and framework-inferred nearest neighbors do not establish influence. Use `high` confidence for an unambiguous named source or origin event. Use `medium` only when a unique recorded mechanism, observation, and target change resolve one source. Omit weaker possibilities and leave unresolved origins as roots. One source-target pair may carry multiple relation types when each has distinct evidence.

## Machine inventory

Include every version in the candidate/output domains, whether evaluated, partial, invalid, unevaluated, content-duplicated, discarded, or only recoverable from events. Collapse only repeated observations of the same exact local identity. Exclude control-only state, but allow it as evidence for an edge. Preserve exact IDs in machine files and use unique aliases only for display.

Node CSV:

```text
run,candidate,display_alias,iteration,assessment_status,role,frontier,label,primary_metric
```

Keep assessment, selection, and frontier orthogonal. `assessment_status` is `valid`, `partial`, `invalid`, or `unevaluated`; `role` is `candidate`, `initial`, `final`, or `initial_final`; `frontier` is Boolean. `primary_metric` reuses the performance report's chosen measure and unit as a finite display summary or stays empty. Reuse inspection's candidate display coordinate, preserve every raw assessment in the performance CSV, and state the summary rule for repeated assessments.

Edge CSV:

```text
run,source,target,relation,confidence
```

Every unique source-target-relation edge must map to one JSONL record and exact node IDs in the same search unit.

## Report, graph, and validation

Preserve the report's opening order: `Overview`, `Key concepts`, then Section 3 `Overall analysis`. Keep those headings in English and use the requested language elsewhere. State cross-unit conclusions before per-unit details, distinguish chronology from ancestry, and index every exact version once with parents or unresolved-root status, assessment, role, frontier, metric, and graph page. Expand only consequential branches, migrations, repairs, selections, and evidence limits.

```bash
python scripts/plot_lineage.py --nodes <nodes.csv> --edges <edges.csv> --output <lineage.png> --subtitle "<run alias> | <method and task>" --metric-label "<metric name>"
```

The plotter paginates dense runs and repeats off-page sources as labeled context nodes. Inspect every page at normal Markdown width and lower page limits only when needed.

Before finishing, reconcile all recoverable versions, exact IDs, display coordinates, node states, direct edges, evidence locators, report counts, graph pages, and unresolved origins with the source artifacts and other analysis outputs.
