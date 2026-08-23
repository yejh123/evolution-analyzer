---
name: analyze-candidate-lineage
description: Reconstruct evidence-backed implementation ancestry and direct historical influence across sequential, batched, population, island, migration, checkpoint, or event-only optimization runs. Use for candidate topology and branch reuse, not proposer reasoning chains.
---

# Analyze Candidate Lineage

## Goal and run boundary

Read `<output>/inspection.md` and `<output>/performance.md`, then reconstruct every recoverable candidate version and its direct historical influences without modifying source artifacts or other analysis outputs.

Define a run by one continuing causal search state. Sequential steps, batches, populations, and islands belong to the same run when their candidates, outcomes, selections, population or archive state, frontier state, or migrations can affect later decisions. A process restart or checkpoint restore preserves the run when it resumes that state. Split fresh forks or trials whose later decisions cannot affect each other; a shared immutable seed, copied context, method label, or seed label does not merge them.

Lineage describes historical influence, not proposer reasoning or performance causality.

## Outputs

Write:

- `<output>/lineage.md`;
- `<output>/assets/lineage-records.jsonl`;
- one node CSV and edge CSV per run;
- one or more English graph PNGs per run.

For one run use `lineage-nodes.csv`, `lineage-edges.csv`, and `lineage.png`; for multiple runs append a stable run alias. Paginated graphs append `-page-01`, `-page-02`, and so on. Validate records against [lineage-record.schema.json](../../schemas/lineage-record.schema.json) and use [lineage-report.md](../../templates/lineage-report.md) as the minimum report contract.

## Evidence and relations

Search every layer that can establish generation history, including outer and method events, population or island state, checkpoint manifests, commands, saved hypotheses, reports, and candidate source. Event-only versions remain valid nodes when no materialized candidate directory exists.

Record only direct influence. Use exact run-local version IDs for machine records, including every declared parent ID; aliases are display-only. Multiple `implementation_base` parents are allowed when multiple implementations directly contribute. Transitive inheritance appears through paths.

| Relation | Meaning | Required evidence |
|---|---|---|
| `implementation_base` | The target edits, copies, restores, migrates, or combines the exact source version as an implementation parent. | A parent, copy, checkout, restore, migration, patch-base, or explicit source-as-base record. |
| `mechanism_source` | The target transfers a distinctive mechanism from a source that is not an implementation base. | The source, transferred mechanism, and target use are identifiable. |
| `negative_example` | The target avoids a source behavior because of an observed failure. | The source, failure, and target response are identifiable. |

Context visibility, shared prompts or interfaces, chronology, code similarity, and a framework-inferred nearest neighbor do not establish influence. A failed implementation parent can also motivate a correction; keep the structural relation and explain the correction instead of duplicating the pair.

Use `high` confidence for an unambiguous named source or origin event. Use `medium` only when a unique recorded mechanism, observation, and target change resolve one source. Omit weaker possibilities, and leave unresolved origins as roots without implying fresh invention.

## Machine inventory

Inventory every recoverable version in the candidate and selected-output domains established by `inspection.md`, whether evaluated, invalid, partial, unevaluated, duplicated in content, or later discarded. Candidate artifacts, events, populations, archives, migrations, and checkpoints can establish those versions. Collapse only repeated observations of the same exact local identity.

Do not turn control-only state into lineage nodes unless the method also treats that state as a candidate or selected output, or the user explicitly requests it. Control-state changes can still be evidence for a direct influence edge between candidate versions.

An exact parent ID recovered only from a child or migration event still receives a node; mark unavailable attributes as unknown rather than replacing the ID or dropping the relation.

Use a run-local non-negative integer for `iteration`; it may represent an iteration, generation, batch, checkpoint order, or recovered event order, but define that display-coordinate mapping in the report. Preserve distinct versions with identical content and never describe their metric variation as an implementation improvement.

Node CSV header:

```text
run,candidate,display_alias,iteration,assessment_status,role,frontier,label,primary_metric
```

Keep the exact run-local version ID in `candidate`. Give every node a non-empty, run-unique `display_alias`; the plot uses this alias while edges and the candidate index retain exact IDs.

Keep assessment, selection role, and frontier membership orthogonal:

- `assessment_status` is `valid`, `partial`, `invalid`, or `unevaluated`;
- `role` is `candidate`, `initial`, `final`, or `initial_final`, where `final` means selected output and zero, one, or multiple selected outputs are allowed;
- `frontier` is `true` or `false`, independently of assessment and role.

`primary_metric` is a finite number in the metric's native scale or empty. It is the report-defined display summary for that candidate, not a replacement for assessment observations in the performance CSV. Define its name, direction, scale, and summary rule in the report. If a candidate has repeated assessments, state whether the display uses the latest valid value, mean, median, or another evidence-supported summary while retaining every observation in the performance CSV.

The plotter reads two legacy six-column headers for existing reports: the generic `primary_metric` form and the `dev_performance_pct` form. Their combined `status` deterministically normalizes as follows: `seed` to `valid,initial,false`; `unevaluated` to `unevaluated,candidate,false`; `invalid` to `invalid,candidate,false`; `partial` to `partial,candidate,false`; `evaluated` to `valid,candidate,false`; `frontier` to `valid,candidate,true`; and `final` to `valid,final,false`. Legacy `display_alias` defaults to the exact candidate ID. Do not emit either legacy form for new reports because they cannot express combined roles and states.

Edge CSV header:

```text
run,source,target,relation,confidence
```

Every edge maps to one JSONL record, every endpoint exists in that run's node CSV, and `source` and `target` preserve exact IDs rather than display aliases.

## Report and graphs

Keep the report self-contained and use the template's five sections. Write prose and headings in the user's requested language, but preserve schema enum values, literal IDs, and defined technical labels. State the cross-run conclusions before run details, keep chronology distinct from ancestry, and compare runs only when shared evidence supports the comparison.

For each run, embed every graph page and add a concise candidate index grouped by a useful causal unit such as phase, generation, batch, island, checkpoint, or branch. List every exact version ID once in the index with its exact implementation parent IDs or unresolved-root state, assessment status, role, frontier membership, primary metric, and graph page. Expand prose only for consequential branches, migrations, repairs, selections, and evidence limits.

Render each run with:

```bash
python scripts/plot_lineage.py --nodes <nodes.csv> --edges <edges.csv> --output <lineage.png> --subtitle "<run alias> | <method and task>" --metric-label "<metric name>"
```

The script paginates by candidate count and iteration span. An incoming source whose primary node is on any other page repeats as a labeled context node on the target page with its exact source page and original display coordinate; do not call it a prior-page source because it can come from a later page. Each version has one primary page. Keep the generated defaults unless inspection shows a page is still crowded; then lower `--max-nodes-per-page` or `--max-iteration-span`.

## Validation

Before finishing, verify that the machine inventory covers every recoverable version, every indexed version maps to a node and graph page, every direct edge has reopenable evidence and exact endpoints, every relation and confidence matches its carrier, and every graph page is readable at normal Markdown width. Reconcile all prose counts with the precise subsets they name and keep unresolved evidence explicit.
