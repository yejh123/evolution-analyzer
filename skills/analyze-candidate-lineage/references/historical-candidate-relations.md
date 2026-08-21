# Historical Candidate Relations

## Unit of analysis

One lineage record describes one source candidate, one target candidate, and one specific subject.

The subject can be a mechanism, idea, file-level implementation, or failure pattern.

Do not force all influence between a pair of candidates into one record.

## Relation definitions

### content_equivalent

Use when the behavioral content of target and source is identical.

Prefer a digest over the documented behavioral surface.

Do not use solely because names, scores, or descriptions match.

### editing_base

Use when the target's editing process started from the source working tree.

Strong evidence includes a declared parent, copy or checkout event, version-control base, or proposer action that opens the source as the editable workspace.

Code similarity alone is supporting evidence, not definitive proof.

### implementation_reuse

Use when the target incorporates a concrete implementation or identifiable mechanism from a source that is not its editing base.

Identify what was reused and where it appears in both candidates.

An abstractly similar goal is not implementation reuse.

### idea_reuse

Use when proposer evidence shows that the target adopts an abstract strategy from the source without identifiable implementation transfer.

The evidence should connect the source idea to the target design.

Similarity noticed only after generation is insufficient.

### negative_reference

Use when the target deliberately removes, avoids, or reverses a source mechanism because it was considered harmful or unsuccessful.

The source must function as an explicit contrast, not merely be an older poor candidate.

### influence_unresolved

Use when evidence shows that the source influenced the target, but available artifacts cannot distinguish editing base, implementation reuse, idea reuse, or negative reference.

Describe the ambiguity in the summary.

Do not use this label for every plausible but unsupported source.

## Source shortlist

Do not compare every target against every historical candidate with an LLM.

Build a sparse shortlist in this order:

1. Explicit or content-inferred parent.
2. Candidates the proposer opened, named, compared, or copied.
3. Candidates cited in target source, comments, plans, or commit messages.
4. Candidates with distinctive shared implementation fragments.
5. Candidates that introduced the same rare mechanism.

Record shortlist methods and coverage limitations in the report.

## Structural summary

Derive candidate-level structural summaries after relation extraction:

| Evidence | Summary |
|---|---|
| At least one content_equivalent relation | Content unchanged |
| Exactly one editing_base | Single implementation base |
| Multiple editing_base relations | Multiple implementation bases |
| One editing_base plus reuse relations | Single base with historical reuse |
| No editing_base plus explicit blank or template creation | Fresh construction |
| No editing_base and incomplete origin evidence | Origin unresolved |

No relation record does not prove no relation.

## Edge cases

### One source provides several roles

Create separate records when the subjects differ.

If the same subject could be both editing base and implementation reuse, prefer editing_base because it is the stronger and more specific relation.

### Rewritten target

A target can still have an editing_base even when most files were rewritten, because editing_base describes the generation process rather than retained line count.

### Merge-like target

Use multiple editing_base records only when more than one working implementation was materially used as a base.

Use one editing_base plus implementation_reuse records when one workspace was primary and other candidates donated mechanisms.

### Candidate visible in a full archive

Do not emit a relation unless a proposer action, source reference, or distinctive transferred content supports influence.

### Same code with different scores

Use content_equivalent and discuss score variation in the performance report.

Do not create a semantic improvement relation.

## Confidence

- High: direct runtime or source evidence establishes the relation.
- Medium: multiple consistent evidence items support an inference.
- Low: limited evidence supports a plausible relation that remains useful to review.

Low confidence still requires evidence.
