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

## Required output

Validate every JSON record against the [lineage record schema](../../schemas/lineage-record.schema.json).

Use the [lineage report template](../../templates/lineage-report.md) as a minimum-content guide, not a rigid outline.

Each JSON record must describe one source candidate, one target candidate, one relation, one specific subject, and reopenable evidence.

The report must state the target scope, source-retrieval strategy and coverage, relation summary, representative evidence, structural interpretation, and unresolved origins.

Choose the report ordering and additional themes according to the strongest findings.

Do not create records for unsupported possibilities or add report sections with no analytical consequence.

## Unit of analysis

One lineage record describes one source candidate, one target candidate, and one specific subject.

The subject can be a mechanism, idea, file-level implementation, or failure pattern.

Do not force all influence between a pair of candidates into one record.

Create separate records when the same source has different roles for different subjects.

## Relation taxonomy

### `content_equivalent`

Use when the behavioral content of the source and target is identical.

Prefer a digest over the documented behavioral surface.

Do not use this relation solely because names, scores, or descriptions match.

### `editing_base`

Use when the target's editing process started from the source working tree or source artifact.

Strong evidence includes a declared parent, copy or checkout event, version-control base, or proposer action that opens the source as the editable workspace.

Code similarity alone is supporting evidence, not definitive proof.

This relation describes the generation process, so it can remain true even when most source files were rewritten.

### `implementation_reuse`

Use when the target incorporates a concrete implementation or identifiable mechanism from a source that is not its editing base.

Identify what was reused and where it appears in both candidates.

An abstractly similar goal is not implementation reuse.

### `idea_reuse`

Use when proposer evidence shows that the target adopts an abstract strategy from the source without identifiable implementation transfer.

The evidence must connect the source idea to the target design.

Similarity noticed only after generation is insufficient.

### `negative_reference`

Use when the target deliberately removes, avoids, or reverses a source mechanism because it was considered harmful or unsuccessful.

The source must function as an explicit contrast, not merely be an older poor candidate.

### `influence_unresolved`

Use when evidence shows that the source influenced the target, but available artifacts cannot distinguish editing base, implementation reuse, idea reuse, or negative reference.

Describe the ambiguity in the summary.

Do not use this relation for a merely plausible or visible source.

## Relation decision rules

For one source-target-subject relation, apply the most specific supported relation.

Use `editing_base` instead of `implementation_reuse` when the same subject was inherited through the editing base.

Use `implementation_reuse` instead of `idea_reuse` when an identifiable implementation transferred.

Use `negative_reference` when the target explicitly rejects the source subject, even if both candidates address the same goal.

Use `influence_unresolved` only after influence itself is established.

No emitted relation does not prove no historical relation.

## Source retrieval

Do not compare every target against every historical candidate with an LLM.

Build a sparse source shortlist in this order:

1. Explicit or content-inferred parent.
2. Candidates the proposer opened, named, compared, or copied.
3. Candidates cited in target source, comments, plans, or commit messages.
4. Candidates with distinctive shared implementation fragments.
5. Candidates that introduced the same rare mechanism.

Record shortlist methods, the number or range of historical candidates considered, unreadable artifacts, and coverage limitations.

Context visibility alone is not evidence of influence.

## Candidate-level structural interpretation

Derive structural summaries only after relation extraction:

| Evidence | Structural interpretation |
|---|---|
| At least one `content_equivalent` relation | Content unchanged relative to the named source |
| Exactly one `editing_base` | Single implementation base |
| Multiple `editing_base` relations | Multiple implementation bases |
| One `editing_base` plus reuse relations | Single base with historical reuse |
| No `editing_base` plus explicit blank or template creation | Fresh construction |
| No `editing_base` and incomplete origin evidence | Origin unresolved |

A missing editing base is not evidence of fresh construction.

## Edge cases

For a merge-like target, use multiple `editing_base` records only when more than one working implementation materially served as a base.

Use one `editing_base` plus `implementation_reuse` records when one workspace was primary and other candidates donated mechanisms.

Do not emit a relation merely because a candidate was visible in a full archive.

For identical content with different scores, emit `content_equivalent` and leave score variation to the performance analysis.

Do not create a semantic improvement relation from score movement.

## Confidence

- High means direct runtime or source evidence establishes the relation.
- Medium means multiple consistent evidence items support an inference.
- Low means limited evidence supports a plausible relation that remains worth recording as uncertain.

Low confidence still requires reopenable evidence.

## Workflow

1. Select a small representative target set, commonly three to five candidates for a new method.
2. Build and document a sparse historical source shortlist for each target.
3. Analyze one source-target-subject relation at a time.
4. Emit a record only when evidence supports influence or content equivalence.
5. Validate every record against the lineage schema.
6. Derive candidate-level structural interpretations from the emitted records and explicit origin evidence.
7. Write the report around the most consequential relations, retrieval limitations, and unresolved origins.
8. Scale to more candidates only when the retrieval strategy and relation definitions apply consistently.

## Boundary and completion

This skill owns historical source-to-target relations and candidate-level origin summaries derived from those relations.

It does not reconstruct the optimizer's complete reasoning chain, judge whether a proposal repaired an error, or aggregate performance.

Finish when the selected target scope is covered, every record is schema-valid and evidence-backed, and unresolved origins are stated explicitly.
