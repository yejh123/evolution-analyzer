---
name: inspect-evolution-run
description: Inspect an unfamiliar meta-optimization artifact directory and explain the experiment, method execution, directory structure, and local concepts. Use before specialized analysis when artifact semantics are unknown or have changed.
---

# Inspect Evolution Run

## Purpose

Reconstruct how a meta-optimization experiment was configured and executed from an unfamiliar artifact directory.

Write `<analysis-directory>/inspection.md` without modifying the source directory.

The report gives a new reader the context needed to understand the run. It does not aggregate performance, classify candidate lineage, or extract proposal chains.

Follow the user's requested output language. Translate headings and prose, but preserve literal identifiers such as filenames, event types, field names, and method names.

## Meta-optimization in brief

A meta-optimizer improves a worker that performs a downstream task. The worker may be a prompt, program, harness, workflow, configuration, or a combination of these.

The optimizer starts from an initial worker, observes evaluation feedback, proposes candidate workers, evaluates them, updates its retained candidate state, and selects a final worker. A concrete method may combine or omit these stages, so the report must describe the observed implementation instead of forcing this generic model onto the run.

## Inputs

- Source directory containing one run or a clearly scoped run collection.
- Analysis directory for generated output.
- Relevant method repository or documentation when available.
- Optional research questions and scope limits.

## Required report

Use the [inspection report template](../../templates/inspection-report.md) as a minimum-content guide.

Organize the report around five non-overlapping questions:

1. **Overview:** What experiment does this directory represent?
2. **Experimental settings:** Which dataset, method, models, seeds, budgets, revisions, and evaluation protocol define the experiment?
3. **Method execution:** What does each step read, do, produce, and pass to the next step?
4. **Directory structure:** Where are the persistent artifacts organized outside chronological order?
5. **Key concepts:** What do the important local terms and identifiers mean?

Add an interpretation-limits section only when a small number of unresolved issues materially changes how the report should be read.

## Inspection workflow

### 1. Establish scope

- Confirm whether the input is one run or a collection of comparable runs.
- Define the experimental unit precisely, such as one proposer model and optimization seed at one source revision.
- Inventory paths, file types, and sizes without recursively printing large artifacts.

Prefer `rg --files` for file discovery. Sample JSON, JSONL, database, archive, and trace formats before assuming their schemas.

### 2. Reconstruct the implemented method

Read the method documentation, implementation, and run entrypoint when available. Follow the actual control flow through:

1. worker initialization;
2. feedback made visible to the optimizer;
3. candidate proposal or mutation;
4. candidate materialization;
5. evaluation;
6. retained-state update and candidate selection;
7. final submission and held-out evaluation, when present.

For every implemented stage, identify its input artifacts or state, operation, output artifacts or state, and the next consumer of that output. If a stage produces only an in-memory value or event, say so instead of inventing a persistent file.

Identify the configured source revision. If the available code differs from the archived revision, use artifacts as evidence for the run and current code only as supporting context.

### 3. Verify the run against artifacts

- Use settings and state files to confirm configuration.
- Use traces or events to confirm the order, inputs, and outputs of runtime stages.
- Use candidate snapshots and score records to confirm identity and evaluation semantics.
- Use final summaries only for fields whose meaning is supported by the underlying artifacts.

Do not infer behavior from filenames alone. Distinguish implemented control flow from behavior directly observed in this run.

### 4. Map the directory to the method

Show a compact tree containing only the files and directories needed to understand the run.

For each displayed path, explain what it persistently contains and which runtime stage creates or updates it. Do not repeat the chronological flow in this section. Omit file counts, byte sizes, individual event examples, and candidate cases unless they change the interpretation of the method.

### 5. Write the report

- Lead with a one-paragraph explanation of the experiment and its optimization object.
- Present settings in a compact table before implementation details.
- Explain the method flow before the directory tree, using concrete artifact paths for each step's inputs and outputs.
- Define only terms that a new reader needs to understand the experiment.
- Attach evidence to the claim it supports instead of creating a separate evidence catalog.
- Remove details that do not support a conclusion about settings, execution, structure, or terminology.

## Evidence rules

- Cite source-relative artifact paths and precise code locations.
- Separate direct observation, source-code behavior, and analyst interpretation.
- Report an unknown value as unknown instead of borrowing semantics from another method.
- Do not expose credentials, internal host details, or sealed evaluation content.
- Keep any essential interpretation limits specific and actionable.

## Completion boundary

The inspection is complete when a new reader can explain what was run, how the method progresses, how the directory records that process, and what the local vocabulary means.

Stop before computing comparative metrics, assigning semantic lineage relations, or reconstructing proposal reasoning.
