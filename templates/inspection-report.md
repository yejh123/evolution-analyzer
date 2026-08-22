# <Method> on <task>: <configuration> run inspection

## 1. Overview

### 1.1 Experiment

Explain the downstream task, the evolving worker, and the meta-optimizer in plain language. Give the reader an intuitive model before implementation details.

Define the experimental unit and state the exact runs in scope. State what this report does not analyze when that boundary prevents confusion.

### 1.2 Scope and path conventions

- `ROOT`: `<full path to the single run or scoped collection>`.
- `<run aliases>`: <define only for a collection; omit for one run>.
- `CODE`: `<relevant source checkout, when used>`.
- Evidence locators: JSON `#/field`, JSONL `#seq=N`, text or code `:line`.

State the analysis date and analyzer revision only when useful for reproducibility.

## 2. Key concepts

### 2.1 Actors and candidate identity

- `<worker>`: <plain-language definition>.
- `<proposer or optimizer>`: <plain-language definition>.
- `<candidate name and stable identity>`: <explain the distinction>.
- `<retained history or archive>`: <what it stores and who reads it>.

### 2.2 Search lifecycle

- `<experimental unit>`: <complete search scope>.
- `<proposal attempt, iteration, or local equivalent>`: <relationship to the experimental unit>.
- `<retention, progress, or finalization term>`: <define only terms used later>.

At the end of this top-level section, cite no more than three representative evidence locators.

## 3. Experimental settings

### 3.1 Task and evolving artifact

- <Dataset, task, harness, and split protocol.>
- <Initial worker and a plain-language explanation of how it performs one task. Do not give only its local name.>
- <What is editable and what remains fixed.>
- <What train, dev, and test disclose, when applicable.>

### 3.2 Optimizer and models

- <Method entrypoint and important arguments.>
- <Proposer, worker, evaluator, or other model roles.>
- <Seeds, budgets, and execution settings that affect the protocol.>

### 3.3 Search and evaluation protocol

- <Search budget and stopping rule.>
- <Candidate validation and evaluation sequence.>
- <Retention, selection, and final submission rule.>

Across this top-level section, use at most nine bullets. End the section with one evidence line containing no more than three representative locators.

## 4. Method execution

### 4.1 Nominal flow

Use a numbered list of actual state transitions. Each item names the concrete input and action, then the output and its next consumer.

1. **<Step name>.** <Input artifact or state and action.> <Output artifact or state and next use.>
2. **<Step name>.** <Input artifact or state and action.> <Output artifact or state and next use.>

Use five to eight steps when that matches the method. Do not force stages that do not exist.

Give one representative evidence line for the entire top-level section and identify when code is only supporting context.

### 4.2 Observed run state

Use a table only when the values remain short. Choose columns from the discovered lifecycle:

| Unit | Attempts | Evaluated or retained | Invalid | Stop or final state |
|---|---:|---:|---:|---|
| <unit> | <value> | <value> | <value> | <status> |

For collections, use one row per experimental unit. For one iterative run, use one row for the whole run. Replace or omit columns that have no local meaning; never invent segments, checkpoints, or a retained population. Follow the table with at most three sentences about what the status does and does not establish.

## 5. Directory structure

### 5.1 Compact tree

```text
ROOT/
|-- <configuration or summary>
|-- <proposal or chronological records>
|-- <candidate or evolving-artifact store>
|-- <evaluation or feedback records>
`-- <final selection artifacts>
```

### 5.2 Artifact responsibilities

- `<path>`: <what it stores and why it matters>.
- `<path>`: <what it stores and why it matters>.

List at most seven artifacts or artifact groups needed to understand the method and run state. Do not repeat the chronology from Section 4. End the top-level section with no more than three representative evidence locators.

## 6. Key conclusions and interpretation limits

- <A direct conclusion or boundary that materially changes interpretation.>
- <A direct conclusion or boundary that materially changes interpretation.>

Keep at most three bullets and only consequential conclusions or limits. Do not explain a configuration label merely because its definition is absent. Omit the section when no consequential boundary exists. Cite no more than three representative evidence locators across the section.
