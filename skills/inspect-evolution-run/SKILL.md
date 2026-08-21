---
name: inspect-evolution-run
description: Inspect an unfamiliar meta-optimization artifact directory and reconstruct its layout, local method semantics, evidence coverage, and supported analyses. Use before specialized analysis when the input structure is unknown or has changed.
---

# Inspect Evolution Run

## Purpose

Map an unfamiliar run directory without assuming method-specific paths, filenames, or event schemas.

Write `<analysis-directory>/inspection.md` without modifying the source directory.

The inspection is the shared evidence map for later performance, lineage, and proposal-chain analysis.

It must not perform those specialized analyses.

Follow the user's requested output language.

## Meta-optimization model

A meta-optimizer improves an artifact that controls downstream task execution, such as a prompt, harness, program, workflow, or configuration.

The evolving artifact is represented by candidate versions.

A proposal is an optimizer action intended to create or modify a candidate.

An evaluation measures a candidate and may produce scores, costs, traces, errors, or other feedback.

History or an archive stores candidates that may be retained, revisited, compared, or used as sources for later proposals.

Selection determines which candidates become incumbents, archive members, or final outputs.

These are analytical roles, not required local objects.

A method may rename, merge, omit, or leave any role implicit, so infer local mappings only from reopenable evidence.

## Inputs

- Source directory containing one meta-optimization run or a clearly scoped run collection.
- Analysis directory for generated outputs.
- Optional research questions or scope limits.

## Required resources

Read the [semantic discovery guide](references/semantic-discovery.md) before inspecting the directory.

Use the [inspection report template](../../templates/inspection-report.md) for the report shape.

## Workflow

1. Confirm the exact source directory, analysis directory, and run scope.
2. Inventory paths, file types, and sizes cheaply before opening large artifacts.
3. Sample structured files before assuming their schema.
4. Locate evidence for settings, candidate identity, candidate material, evaluations, proposals, history, selection, cost, tokens, and validity.
5. Read local documentation or controlling source code when artifacts alone do not define a term.
6. Map local terms and files to the meta-optimization roles above with evidence and alternatives.
7. State whether performance, lineage, proposal-chain, and generalization analysis are fully supported, partially supported, or unsupported.
8. Record unresolved questions and the missing evidence that would answer them.

## Evidence rules

- Cite relative paths and precise locators.
- Separate observation from interpretation.
- Treat file names as search hints, not proof of semantic role.
- Do not borrow semantics from another optimizer.
- Do not claim that a missing artifact never existed.
- Do not scan complete large traces when targeted samples and indexes are sufficient.
- Do not copy secrets or long sealed-evaluation content into the report.

## Boundary and handoff

This skill owns directory discovery, local vocabulary, artifact roles, method reconstruction, and capability limits.

It may identify where scores, relations, or proposal events can be found, but it must not aggregate metrics, classify lineage relations, or extract proposal chains.

Finish when the report makes clear which specialized skill can run and which evidence it should read.
