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

Include every recoverable version from candidate artifacts, events, populations, archives, migrations, and checkpoints, whether evaluated, invalid, partial, unevaluated, duplicated in content, or later discarded. Collapse only repeated observations of the same exact local identity.

An exact parent ID recovered only from a child or migration event still receives a node; mark unavailable attributes as unknown rather than replacing the ID or dropping the relation.

Use a run-local non-negative integer for `iteration`; it may represent an iteration, generation, batch, checkpoint order, or recovered event order, but define that mapping in the report. Preserve distinct versions with identical content and never describe their metric variation as an implementation improvement.

Node CSV header:

```text
run,candidate,iteration,status,label,primary_metric
```

Use `seed`, `unevaluated`, `invalid`, `partial`, `evaluated`, `frontier`, or `final`. `primary_metric` is a finite number in the metric's native scale or empty; define its name, direction, and scale in the report. The plotter also reads the legacy `dev_performance_pct` header.

Edge CSV header:

```text
run,source,target,relation,confidence
```

Every edge maps to one JSONL record, every endpoint exists in that run's node CSV, and `source` and `target` preserve exact IDs rather than display aliases.

## Report and graphs

Keep the report self-contained and use the template's five sections. State the cross-run conclusions before run details, keep chronology distinct from ancestry, and compare runs only when shared evidence supports the comparison.

For each run, embed every graph page and add a concise candidate index grouped by a useful causal unit such as phase, generation, batch, island, checkpoint, or branch. List every exact version ID once in the index with its exact implementation parent IDs or unresolved-root state, status, primary metric, and graph page. Expand prose only for consequential branches, migrations, repairs, selections, and evidence limits.

Render each run with:

```bash
python scripts/plot_lineage.py --nodes <nodes.csv> --edges <edges.csv> --output <lineage.png> --subtitle "<run alias> | <method and task>" --metric-label "<metric name>"
```

The script paginates by candidate count and iteration span. Incoming sources from earlier pages repeat as labeled context nodes on the target page, while each version has one primary page. Keep the generated defaults unless inspection shows a page is still crowded; then lower `--max-nodes-per-page` or `--max-iteration-span`.

## Validation

Before finishing, verify that the machine inventory covers every recoverable version, every indexed version maps to a node and graph page, every direct edge has reopenable evidence and exact endpoints, every relation and confidence matches its carrier, and every graph page is readable at normal Markdown width. Reconcile all prose counts with the precise subsets they name and keep unresolved evidence explicit.
