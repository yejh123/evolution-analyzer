# Evolution Run Inspection

Status: Draft.

Purpose: Explain what the source directory contains, how the local meta-optimizer appears to work, and which analyses the available artifacts support.

## 1. Scope and provenance

| Field | Value |
|---|---|
| Source directory | <local path or logical name> |
| Analysis date | <ISO 8601 date> |
| Analyzer Git commit | <commit or uncommitted> |
| Skill | inspect-evolution-run |
| User questions | <questions or none> |
| Sensitive or sealed data read | <yes, no, or unknown> |

## 2. Directory overview

Describe the major directories, file types, sizes, and any formats that require special handling.

## 3. Evidence map

| Analytical role | Artifact path | Direct observation | Interpretation | Confidence |
|---|---|---|---|---|
| <role> | <relative path> | <what the artifact directly shows> | <inferred local meaning> | <high, medium, or low> |

## 4. Local method semantics

| Local term | Inferred meaning | Evidence | Remaining ambiguity |
|---|---|---|---|
| <term> | <meaning> | <path and locator> | <ambiguity or none> |

Explain:

- What evolves.
- How candidates are identified.
- What constitutes a proposal or iteration.
- What feedback the proposer can see.
- How candidates are evaluated and retained.
- How the final candidate is selected.
- How cost, tokens, errors, and partial runs are represented.

## 5. Analysis capabilities

| Analysis | Supported | Evidence available | Missing evidence |
|---|---|---|---|
| Performance | <yes, partial, or no> | <artifacts> | <missing artifacts> |
| Candidate lineage | <yes, partial, or no> | <artifacts> | <missing artifacts> |
| Proposal chains | <yes, partial, or no> | <artifacts> | <missing artifacts> |
| Noise or generalization | <yes, partial, or no> | <artifacts> | <missing artifacts> |

## 6. Unresolved questions

- <Question and evidence needed to answer it.>

## 7. Recommended next analysis

State which specialized skill should run next and why.
