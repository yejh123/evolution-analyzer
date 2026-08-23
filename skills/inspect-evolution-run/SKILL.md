---
name: inspect-evolution-run
description: Inspect unfamiliar meta-optimization artifacts, recover their local version, search, assessment, and selection semantics, and document the run without assuming a directory layout or method vocabulary.
---

# Inspect Evolution Run

## Goal and boundary

Reconstruct the input artifacts and write `<output>/inspection.md` without modifying the source. The report must explain what evolved, how search state changed, how versions were assessed, what was selected, and which evidence is unavailable. Write analyst-authored prose and headings in the requested language while preserving schema enums, literal identifiers, and defined technical labels when translation would reduce traceability.

Stop before quantitative comparison, lineage classification, or proposal reasoning. Use the requested output language and preserve literal identifiers when translation would make them ambiguous.

## Units and identity

- The analysis unit is the finest recoverable evolved version or state. It may be a directory, file, checkpoint, event-only state, or other immutable snapshot; source code is optional.
- A search unit is a causally connected component of version production, retained state, assessment feedback, and selection. Resumed or parallel sessions belong together when state connects them; equal seeds or run labels do not establish a unit.
- Distinguish candidate or output artifacts from optimizer-control state. If both evolve, define separate version domains. Downstream candidate inventories exclude control-only state unless the method also treats it as a candidate/output or the user explicitly requests its evolution; never compare metrics across incompatible domains.
- Identify versions by content or the strongest stable recorded identity. Keep aliases distinct from identities and record unresolved collisions.
- Preserve native step, generation, batch, timestamp, and partial-order information. Define an integer display coordinate for downstream tables and plots, but state that adjacency or equal spacing does not establish causality. Incomparable versions may share a coordinate.

## Discovery

Start with a shallow inventory, then probe structured files, event streams, checkpoints, summaries, and selected-output references. Read source implementations only when present and needed to explain behavior. Recorded artifacts establish what happened; source can explain nominal behavior but cannot replace run evidence.

Recover, when evidenced:

- the evolving artifact and editable state;
- search-unit boundaries, initial state, transitions, resumes, and termination;
- every recoverable version, including partial, failed, checkpoint-only, and event-only states;
- the assessment protocol, including subject, workload or data slice, metric, direction, repetitions, visibility, validity boundary, and use in retention or selection;
- retained sets and zero, one, or multiple selected outputs.

Do not assume named data stages, a centralized metric store, candidate directories, source snapshots, one selected output, or a frontier. Call a set a method frontier only when the artifacts define it as such.

## Method reconstruction

Explain the nominal state transitions before observed deviations. Each step should name its input, action, output, and next consumer, while allowing roles to be absent, merged, or event-only.

Keep search status separate from version assessment status. A completed search can contain partial or invalid assessments, and a useful selected output can come from an incomplete search.

## Report and evidence

Follow [inspection-report.md](../../templates/inspection-report.md) as a minimum-content contract. State facts once, keep directory responsibilities separate from chronology, and omit inventory trivia that does not change interpretation.

Write the full source path once, define short aliases, and cite representative reopenable locators near each semantic claim. Separate direct observations, source-supported nominal behavior, analyst inference, and unknowns. Do not expose credentials, host details, or sealed assessment content.

## Validation

Before finishing, verify that search units follow causal state connections, all recoverable version forms are admitted, native ordering is preserved, display coordinates make no causal claim, assessment stages use local semantics, selected-output cardinality is accurate, and no frontier or source artifact was invented.
