# Evolution Analyzer

Evolution Analyzer is a skill-first toolkit for analyzing meta-optimization runs whose directory layout, file names, and event formats are unknown in advance.

A meta-optimizer improves an artifact that controls downstream task execution, such as a prompt, harness, program, workflow, or configuration.

It normally creates candidate artifacts, evaluates them, uses feedback and history to propose later candidates, and selects what to retain or return.

Individual methods may omit, rename, or combine these concepts, so the analyzer discovers their local meaning from artifacts instead of requiring a fixed directory schema.

## Workflow

1. Run `inspect-evolution-run` on the source directory.
2. Review `inspection.md` to confirm the local vocabulary, artifact map, and available evidence.
3. Run only the specialized skills needed for the research question.
4. Review semantic records through ordinary Git changes before scaling a pilot analysis.

The three specialized skills are independent after inspection and may run in any order.

Rerun inspection when the source directory changes materially or when a specialized skill discovers that an important artifact role was mapped incorrectly.

## Skill responsibilities

| Skill | Owns | Does not own |
|---|---|---|
| `inspect-evolution-run` | Directory discovery, local terminology, artifact roles, method reconstruction, and capability limits | Metric aggregation, lineage classification, or proposal-chain extraction |
| `analyze-evolution-performance` | Candidate-aware scores, cost, tokens, validity, selection, noise, and generalization | Historical influence or optimizer reasoning |
| `analyze-candidate-lineage` | Evidence-backed relations from historical candidates to a target candidate | Proposal reasoning, response, or performance attribution |
| `analyze-proposal-chains` | One proposal's evidence, reason, solution, outcome, and later response | Run-level aggregation or exhaustive historical lineage |

Skills may read the same artifacts, but they must not duplicate conclusions owned by another skill.

For example, a proposal card may record the score observed after one proposal, while the performance report owns aggregate score comparisons across the run.

## Outputs

All paths below are relative to a user-selected analysis directory.

| Skill | Required output | Optional output |
|---|---|---|
| `inspect-evolution-run` | `inspection.md` | None |
| `analyze-evolution-performance` | `performance.md` | Small supporting CSV tables |
| `analyze-candidate-lineage` | `lineage/report.md`, `lineage/records/*.json` | None |
| `analyze-proposal-chains` | `proposals/report.md`, `proposals/records/*.json`, `proposals/cards/*.md` | None |

Each skill follows the user's requested report language even though the reusable skill instructions are written in English.

## Contracts

The `schemas` directory contains the only two machine-readable contracts:

- `lineage-record.schema.json`
- `proposal-record.schema.json`

The schemas validate record shape, required evidence references, and closed semantic labels.

They do not establish that an interpretation is true.

Inspection and performance remain Markdown-first because their method-specific fields cannot be defined honestly before semantic discovery.

## Human review with Git

There is no review database, review schema, or custom review application.

An agent first writes a small pilot analysis on a Git branch in a repository chosen for analysis results.

A reviewer examines the JSON and Markdown diff, reopens the cited source evidence, and requests corrections as normal file changes.

Correction commits preserve what changed and why, and merging the reviewed branch records which version was accepted.

Unmerged or reverted changes remain visible in Git history without adding review state to every analysis record.

This workflow does not mean that source runs or local analyses are automatically tracked.

Raw runs, secrets, host details, and sealed evaluation content must remain outside this repository.

Use a separate private results repository when full analysis outputs need version control.

## Repository policy

Commit skills, schemas, templates, schema examples, and small sanitized pilot records only.

Do not commit raw run directories, complete traces, credentials, internal host information, or sealed evaluation content.
