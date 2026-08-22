# Evolution Analyzer

Evolution Analyzer is a skill-first toolkit for analyzing meta-optimization runs whose directory layout, file names, and event formats are unknown in advance.

A meta-optimizer improves an artifact that controls downstream task execution, such as a prompt, harness, program, workflow, or configuration.

It normally creates candidate artifacts, evaluates them, uses feedback and history to propose later candidates, and selects what to retain or return.

Individual methods may omit, rename, or combine these concepts, so the analyzer discovers their local meaning from artifacts instead of requiring a fixed directory schema.

## Workflow

1. Run `inspect-evolution-run` on the source directory.
2. Review `inspection.md` to confirm the local vocabulary, artifact map, and available evidence.
3. Run `analyze-evolution-performance` to establish candidate identities and outcomes.
4. Run `analyze-candidate-lineage`, `analyze-proposal-chains`, or both for the required semantic analysis.

Lineage and proposal-chain analysis are independent of each other, but both use the inspection and performance outputs as their starting context.

Rerun inspection when the source directory changes materially or when a specialized skill discovers that an important artifact role was mapped incorrectly.

Each `SKILL.md` contains all guidance required on every invocation.

Shared schemas remain separate because they are machine contracts, and shared templates remain separate because they define output artifacts.

See [`example/`](example/) for a complete four-skill output.

## Skill responsibilities

| Skill | Owns | Does not own |
|---|---|---|
| `inspect-evolution-run` | Directory discovery, local terminology, artifact roles, method reconstruction, and capability limits | Metric aggregation, lineage classification, or proposal-chain extraction |
| `analyze-evolution-performance` | Candidate-aware scores, cost, tokens, validity, selection, noise, and generalization | Historical influence or optimizer reasoning |
| `analyze-candidate-lineage` | Every candidate's direct implementation base, mechanism sources, explicit negative examples, and run topology | Proposal reasoning, response, or performance attribution |
| `analyze-proposal-chains` | Every candidate's evidence, recorded reason, mechanisms, outcome, next response, and analyst critique | Run-level aggregation or candidate ancestry |

Skills may read the same artifacts, but they must not duplicate conclusions owned by another skill.

For example, a proposal record may contain the score observed after one proposal, while the performance report owns aggregate score comparisons across the run.

## Outputs

All paths below are relative to a user-selected analysis directory.

| Skill | Required output | Optional output |
|---|---|---|
| `inspect-evolution-run` | `inspection.md` | None |
| `analyze-evolution-performance` | `performance.md`, `assets/performance-points.csv`, `assets/performance-by-iteration.png` | `assets/performance-vs-cost.png` when aligned candidate cost exists |
| `analyze-candidate-lineage` | `lineage.md`, `assets/lineage-records.jsonl`, per-run node CSV, edge CSV, and lineage PNG | None |
| `analyze-proposal-chains` | `proposal-chains.md`, `assets/proposal-records.jsonl`, `assets/proposal-chains.csv`, and one or more proposal-chain PNGs per run | None |

Each skill follows the user's requested report language even though the reusable skill instructions are written in English.

Templates define minimum required content rather than a fixed outline.

Skills may adapt optional sections, ordering, examples, and secondary metrics to the user's question and available evidence.

## Contracts

The `schemas` directory contains the only two machine-readable contracts:

- `lineage-record.schema.json`
- `proposal-record.schema.json`

The schemas validate record shape, required evidence references, and closed semantic labels.

They do not establish that an interpretation is true.

Inspection and performance remain Markdown-first because their method-specific fields cannot be defined honestly before semantic discovery.

## Repository policy

Commit skills, schemas, templates, schema examples, and small sanitized pilot records only.

Do not commit raw run directories, complete traces, credentials, internal host information, or sealed evaluation content.
