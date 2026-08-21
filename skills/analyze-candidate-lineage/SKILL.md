---
name: analyze-candidate-lineage
description: Classify evidence-backed relations from historical candidates to selected target candidates in an inspected meta-optimization run. Use for editing-base, implementation-reuse, idea-reuse, negative-reference, content-equivalence, and unresolved-influence questions.
---

# Analyze Candidate Lineage

## Purpose

Explain which historical candidates influenced selected target candidates and in what role.

Write records to `<analysis-directory>/lineage/records/*.json` and the synthesis to `<analysis-directory>/lineage/report.md`.

Do not modify the source directory.

Follow the user's requested output language for prose fields and reports.

## Inputs

- Source directory used by the current inspection.
- Analysis directory containing `inspection.md`.
- Target candidate range or a pilot selection rule.

If `inspection.md` does not identify candidate artifacts and available history, stop and rerun `inspect-evolution-run`.

For Git review, the user must choose an analysis directory inside a results worktree.

Do not initialize, commit, or push that results worktree without user authorization.

## Required resources

Read the [historical candidate relations guide](references/historical-candidate-relations.md) in full before classifying relations.

Validate each JSON record against the [lineage record schema](../../schemas/lineage-record.schema.json).

Use the [lineage report template](../../templates/lineage-report.md) for the report shape.

## Workflow

1. Select three to five representative targets for the first pass.
2. Build a source shortlist from explicit parents, proposer access, source references, content similarity, and distinctive shared mechanisms.
3. Analyze one source-target-subject relation at a time.
4. Emit a record only when evidence supports influence or content equivalence.
5. Validate every record against the schema.
6. Write the report with retrieval coverage, relation counts, representative cases, and unresolved origin questions.
7. Stop after the pilot so a reviewer can inspect the records and their cited evidence through a Git diff.

## Evidence rules

- Context visibility alone is not influence.
- A missing editing base is not evidence of fresh construction.
- Multiple relations may exist for the same source and target when subjects differ.
- Use influence_unresolved only when evidence supports influence but not its type.
- Keep relation evidence separate from performance outcome.

## Boundary and handoff

This skill owns historical source-to-target relations and candidate-level origin summaries derived from those relations.

It does not reconstruct the optimizer's complete reasoning chain, judge whether a proposal repaired an error, or aggregate performance.

Finish the pilot after three to five target candidates.

Scale only after ordinary Git review confirms that the source shortlist and relation labels are understandable for the local method.
