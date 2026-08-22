---
name: inspect-evolution-run
description: Inspect an unfamiliar meta-optimization artifact directory and explain the experiment, local concepts, settings, method execution, directory structure, and interpretation limits. Use before specialized analysis when artifact semantics are unknown or have changed.
---

# Inspect Evolution Run

## Purpose

Reconstruct a meta-optimization experiment from an unfamiliar artifact directory and write `<analysis-directory>/inspection.md` without modifying the source.

The report must let a technically capable reader understand the experiment without prior project context. It explains what was run, how the method progresses, what each stage produces, and how the artifacts record that process.

Do not aggregate performance, classify candidate lineage, or reconstruct proposal reasoning.

Follow the user's requested language. Translate headings and prose, but preserve literal identifiers such as paths, event types, field names, method names, and model names.

## Meta-optimization in brief

A meta-optimizer improves a worker that performs a downstream task. The worker may be a prompt, program, harness, workflow, configuration, or a combination of these.

A common loop starts from an initial worker, observes evaluation feedback, proposes candidate workers, evaluates them, retains useful state, and selects a final worker. This is a reader's mental model, not a required implementation. Describe the stages that the artifacts and code actually support.

## Inputs

- A source directory containing one run or a scoped collection of comparable runs.
- An analysis directory for the generated report.
- Relevant method code or documentation when available.
- Optional research questions and scope limits.

## Required report structure

Use the [inspection report template](../../templates/inspection-report.md). Keep these six top-level sections in this order so independent agents produce comparable reports:

1. **Overview:** Use a descriptive title, then explain the task, evolving artifact, method, scope, and path aliases.
2. **Key concepts:** Define the actors, identities, retained state, and lifecycle terms needed later.
3. **Experimental settings:** State the task, worker, optimizer, models, seeds, budgets, revisions, and evaluation protocol.
4. **Method execution:** Separate the nominal algorithmic flow from observed failures, retries, or resumed segments.
5. **Directory structure:** Show the static artifact layout without repeating the chronological flow.
6. **Key conclusions and interpretation limits:** State only issues that materially change how the run should be understood.

Use the default subsections in the template when they fit. A method may need different subsection names, but preserve the information order and section responsibilities. Omit an empty observed-state subsection or interpretation-limits section rather than filling it with generic text.

The report is an explanatory synthesis, not an audit log. Include a fact only when it helps the reader answer one of the six section questions. Keep exhaustive evidence and event reconstruction out of the prose.

## Reader-centered style

Assume the reader understands software and experiments but does not know this repository or method.

- Start with a plain-language explanation before introducing local terminology or paths.
- Explain each important technical term at first use, then use it consistently.
- State an intuitive conclusion before implementation details.
- Prefer short paragraphs for explanation and bullets for definitions, settings, and artifact responsibilities.
- Use a table only when every cell is short and atomic. Never place paragraph-length explanations or evidence chains inside a table.
- Give one idea to each bullet or sentence. Remove details that do not change the reader's understanding.
- Preserve enough context to explain why an artifact or setting matters; concision must not turn the report into notes for an insider.

Use these default limits unless the input genuinely requires more:

- Overview: at most three short paragraphs plus path aliases.
- Key concepts: at most eight bullets in total.
- Experimental settings: at most nine bullets in total.
- Nominal flow: five to seven numbered steps.
- Observed state: one compact table followed by at most three sentences, with no per-run narrative.
- Artifact responsibilities: at most seven bullets.
- Conclusions and limits: at most three bullets.
- Evidence: at most one evidence line and three locators per top-level section, excluding the path-alias definitions.

Treat these limits as a compression default, not a reason to omit a consequential difference. If a limit must be exceeded, combine overlapping facts before adding detail.

Prioritize information in this order: the task and initial worker behavior, the editable artifact, optimizer and model roles, search and evaluation protocol, observed recovery state, and artifact responsibilities. Describe the initial worker's behavior in plain language; its local name alone is not an explanation.

Do not include candidate examples, individual event histories, raw revision hashes, dirty flags, containment details, or tier-name speculation. If unavailable source code materially limits the method reconstruction, state that once without listing hashes or environment metadata.

## Path and evidence conventions

Write the full source path once near the beginning, then define short aliases:

- Use `ROOT` for the scoped source directory.
- Use `s0`, `s1`, and so on for seed-indexed runs; otherwise use `r0`, `r1`, and so on.
- Use `CODE` for the relevant source checkout when code evidence is needed.

After defining aliases, cite source-relative paths only. Use these locator forms consistently:

- JSON: `s0/summary.json#/reason`.
- JSONL: `s0/trace/events-123-run.jsonl#seq=42`.
- Text or code: `CODE/path/file.py:120`.
- Directory evidence: `s0/workspace/history/`.

Group representative evidence into one short line at the end of each top-level section. Cite at most three locators there. Do not append paths to individual bullets or use evidence lines after every subsection. Use an event directory or file family for structural claims; cite an exact event only when its sequence is essential.

## Inspection workflow

### 1. Establish scope and aliases

- Confirm whether the input is one run or a comparable run collection.
- Define the experimental unit and distinguish it from a process attempt or resumed segment.
- Inventory paths, file types, and sizes without recursively printing large artifacts.
- Choose short path aliases before drafting the report.

Prefer `rg --files` for discovery. Sample JSON, JSONL, database, archive, and trace formats before assuming their schemas.

### 2. Reconstruct the implemented method

Read the method documentation, implementation, and run entrypoint when available. Trace the actual control flow through the roles that exist locally, such as initialization or recovery, feedback preparation, proposal and materialization, validation or evaluation, retention and selection, state persistence, and finalization.

These roles guide discovery but are not a fixed taxonomy. Merge absent or inseparable roles and add a method-specific stage only when it represents a distinct state transition.

For each reported step, identify:

- the input artifact or state and the action performed;
- the output artifact or state and its next consumer.

Use a numbered list instead of a wide table. If a step produces only an in-memory value or event, say so instead of inventing a file.

### 3. Verify nominal flow and observed execution separately

- Use settings and state files to confirm configuration.
- Use traces or events to confirm stage order, inputs, and outputs.
- Use candidate snapshots and score records to confirm identity and evaluation semantics.
- Use summaries only for fields whose meaning is supported by underlying artifacts.

Describe the reusable method flow first. Then summarize run-specific interruptions, retries, resumes, and completion state separately.

When run-state values are short, use a compact table such as `Run | Segments | Max attempted step | Latest checkpoint | Errors | Final status`. Adapt or omit columns that have no local meaning. Follow the table with no more than three sentences explaining the shared interpretation. Do not narrate each run after the table.

### 4. Map the directory statically

Show a compact tree containing only paths needed to understand the run. Explain the important files with short bullets.

Do not repeat the execution chronology, enumerate file counts, or list candidate examples unless one is necessary to establish a semantic boundary.

### 5. Write and reduce

- Keep definitions before settings and method details.
- Give the document a title that names the method, downstream task, and scoped configuration.
- Keep configured settings separate from observed outcomes.
- Keep nominal method behavior separate from runtime deviations.
- State each fact in one section only.
- Remove candidate names, event-by-event histories, and implementation trivia unless they support a consequential conclusion.
- Retain source revision, split, resume, identity, or visibility caveats when they affect interpretation.
- Delete repeated evidence paths and retain only the strongest representative source for each claim cluster.
- Check that every paragraph and bullet has a distinct job. Merge or delete it if the same point appears elsewhere.

Before completion, verify the six-section order, the default size limits, the path aliases, and the absence of performance, lineage, or proposal analysis. If the report is materially longer than the template's information budget, reduce it before delivery.

## Evidence rules

- Treat artifacts as the source of truth for the recorded run.
- Use available code as supporting context when its revision differs from the artifacts.
- Separate direct observation, code-supported behavior, and analyst interpretation.
- Treat filenames as discovery hints, not semantic proof.
- Report unknowns as unknown instead of borrowing semantics from another method.
- Do not expose credentials, internal host details, or sealed evaluation content.

## Completion boundary

The inspection is complete when a new reader can explain the experiment, its vocabulary, its configured protocol, the method's state transitions, the artifact layout, and the few boundaries that affect interpretation.

Stop before comparative metrics, semantic lineage classification, or proposal-chain reconstruction.
