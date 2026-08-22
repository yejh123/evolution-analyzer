---
name: inspect-evolution-run
description: Inspect an unfamiliar meta-optimization artifact directory by locating artifacts semantically, then explain the experiment, settings, execution, and directory structure. Use before specialized analysis when layouts or method conventions are unknown.
---

# Inspect Evolution Run

## Goal

Reconstruct an unfamiliar meta-optimization experiment and write `<analysis-directory>/inspection.md` without modifying the source.

The report must let a technical reader with no repository context explain what evolved, how the method progressed, what each stage produced, and how the artifacts record that process. Do not analyze performance, candidate lineage, or proposal reasoning.

Write all analyst-authored headings, table labels, and prose in the requested output language. Preserve literal paths, field names, event types, method names, and model names.

## Mental model

A meta-optimizer improves a worker such as a prompt, program, harness, workflow, or configuration. A common loop evaluates an initial worker, proposes alternatives from visible feedback, evaluates them, retains useful state, and selects a final worker. This is a discovery aid, not a required implementation.

Infer these roles from artifact contents and control flow, not filenames:

- experiment boundary and stopping condition;
- persisted initial artifact, actual behavior, and editable boundary;
- proposer and the evidence visible to it;
- validation and evaluation, including split visibility;
- proposed, admitted, evaluated, retained, current, and final candidate roles that exist;
- progress, failure, and termination records;
- final selection and held-out evaluation, when present.

Roles may be absent, combined, or in memory. Several roles may refer to the same candidate. Explain and preserve the method's own vocabulary instead of renaming it to match another framework.

## Report contract

Use the [inspection report template](../../templates/inspection-report.md). Keep these six top-level sections in order:

1. **Overview:** Task, evolving artifact, method, scope, and path aliases.
2. **Key concepts:** Local actors, identities, retained state, and lifecycle terms.
3. **Experimental settings:** Task, initial artifact, optimizer, models, seeds, budgets, and evaluation protocol.
4. **Method execution:** Nominal state transitions followed by observed run state.
5. **Directory structure:** Static artifact layout without repeating the chronology.
6. **Key conclusions and interpretation limits:** Only consequential conclusions or boundaries.

Use the template's subsections when they fit. Preserve section responsibilities when local terminology requires different subsection names. Omit an empty observed-state or interpretation-limits subsection.

## Inspection workflow

### 1. Establish scope

- Decide whether the input is one run, a comparable run collection, or a container with one nested run.
- Define the experimental unit. Distinguish sessions, attempts, or resumed processes only when they exist.
- Inspect a shallow inventory before opening large artifacts.
- Use `ROOT` for the single run or collection root, collection aliases such as `s0` only when useful, and `CODE` for supporting source code.

Prefer `rg --files`. Probe JSON, JSONL, YAML, databases, archives, and event streams before assuming schemas.

### 2. Build a private semantic map

Map discovered artifacts to the roles in the mental model. Confirm each role from parsed fields, repeated record shape, or producing and consuming code. Names are discovery hints only.

Before writing, inspect these anchors when available:

- run configuration or summary;
- actual persisted initial artifact;
- one proposal or session record;
- one evaluation or feedback record;
- final selection record.

Report a missing anchor as unknown. Do not substitute a label or assumed convention. Do not add the private map as a report section.

### 3. Reconstruct the method

Read the relevant entrypoint, optimizer, evaluator, and finalizer when available. Follow actual state transitions. For every reported step, identify the input state, action, output state, and next consumer.

Merge roles that are inseparable. Add a method-specific step only for a distinct state transition. If a value exists only in memory or an event stream, say so instead of inventing a file.

### 4. Verify the observed run

- Confirm settings from configuration and state artifacts.
- Before marking a setting unknown, check the primary configuration, launch or start record, and persisted controller state.
- Confirm order from chronological records, numbered sessions, or state changes.
- Confirm candidate identity and evaluation semantics from candidate stores and evaluation records.
- Use summaries only for fields supported by underlying artifacts.

Describe nominal behavior before run-specific deviations. For a collection, use one compact status-table row per experimental unit. For a single iterative run, use one row for the whole run. Choose lifecycle counts that explain progress or validity. Omit raw RPC calls, file counts, and inapplicable concepts such as checkpoints or resumes.

### 5. Write and reduce

Prioritize the task and initial behavior, editable boundary, optimizer roles, evaluation protocol, observed state, and artifact responsibilities. The initial artifact's name or interface alone is not an explanation when its source or content is available.

State each fact once. Remove candidate examples, event-by-event histories, raw revision hashes, dirty flags, containment details, tier-name speculation, and implementation trivia unless one changes the interpretation.

## Style limits

The report is an explanation, not an audit log.

- Start in plain language and define technical terms at first use.
- Use short paragraphs for explanation and bullets for definitions, settings, and artifact roles.
- Use tables only when every cell is short and atomic. Shorten content hashes in tables and place qualifications in prose.
- Keep two or three overview paragraphs, at most eight concept bullets, nine setting bullets, five to seven execution steps, seven artifact bullets, and three conclusions.
- Follow the observed-state table with at most three interpretive sentences and no per-run narrative.
- If the report exceeds these defaults, merge overlapping facts before adding detail.

## Paths and evidence

Write the full source path once, then use aliases. Example locators:

- JSON: `ROOT/summary.json#/reason`.
- JSONL: `ROOT/events.jsonl#seq=42`.
- Text or code: `CODE/path/file.py:120`.
- Directory: `ROOT/candidates/`.

End each top-level section with at most one evidence line and three representative locators. Prefer a directory or file family for structural claims and an exact event only when its sequence matters.

Treat artifacts as the source of truth for the recorded run and code as support for implemented behavior. Separate direct observation, code-supported behavior, and interpretation. Report unknowns as unknown. Do not expose credentials, host details, or sealed evaluation content.

## Completion boundary

The inspection is complete when a new reader can explain the experiment, local vocabulary, protocol, state transitions, artifact layout, and consequential limits.

Stop before comparative metrics, semantic lineage classification, or proposal-chain reconstruction.
