---
name: inspect-evolution-run
description: Inspect unfamiliar meta-optimization artifacts, recover their local version, search, assessment, and selection semantics, and document the run without assuming a directory layout or method vocabulary.
---

# Inspect Evolution Run

## Goal

Inspect an unfamiliar source path and write `<output>/inspection.md` without modifying the source. Explain what evolved, how search state changed, how versions were assessed, and what was selected. Stop before performance comparison, lineage classification, or proposal reasoning.

Open with the top-level headings `Overview` and `Key concepts` in that order and keep them in English for cross-report consistency. Use the requested language elsewhere, while preserving literal identifiers, schema values, and technical labels when translation would reduce traceability.

## Analysis model

- A **version** is the finest recoverable evolved state, whether materialized, checkpoint-only, or event-only. Source code is optional.
- A materialized artifact is not automatically a submitted candidate. Distinguish search-created candidate states, formally submitted proposals, assessed states, retained states, and selected outputs. A directory name alone proves only that the artifact exists.
- A **search unit** is a causally connected component of version production, retained state, assessment feedback, and selection. Resume connected state across processes, sessions, populations, or islands; do not merge independent trials because they share a seed or label.
- Separate candidate or output domains from optimizer-control state. Downstream inventories exclude control-only state unless it is also a candidate or selected output, or the user requests its evolution.
- Use content or the strongest stable recorded identity. Keep aliases separate and disclose unresolved collisions.
- Preserve native order and partial order separately from display order. Assign each version one non-negative integer display coordinate at first materialization; do not reset it across resumes, let one batch share a coordinate, and do not change it for repeated assessments. Spacing and adjacency are not causality.

## Discovery and reconstruction

Start with a shallow inventory, then inspect structured files, events, checkpoints, summaries, and selected-output references. Read implementation code only when needed to explain nominal behavior. Artifacts establish what happened; code can only explain what should happen.

Recover every evidenced version, search-unit connection, transition, resume, assessment protocol, retained set, termination, and selected output. Tie candidate status to a generation, adoption, assessment, retention, or selection record when possible. Keep search-local artifacts with no such record visible as unresolved workspace artifacts, but do not assign them proposal intent or mechanism. Define each assessment by subject, workload or slice, metric, direction, repetitions, optimizer visibility, validity boundary, and selection use. Do not assume named data stages, candidate directories, one selected output, or a frontier. Use "method frontier" only when the method defines one.

Explain nominal transitions before observed deviations. For each transition, identify its input, action, output, and next consumer. Keep search status separate from version assessment status.

## Report and validation

Follow [inspection-report.md](../../templates/inspection-report.md) as the minimum contract. Define the full source path once, then use short aliases. Cite representative reopenable evidence near semantic claims and distinguish observation, code-supported nominal behavior, inference, and unknowns. Omit inventory trivia, credentials, host details, and sealed assessment content.

Before finishing, reconcile search units, version domains, native order, display coordinates, assessment semantics, retained sets, selected-output cardinality, and evidence limits with the source artifacts.
