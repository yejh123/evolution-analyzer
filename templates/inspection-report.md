# <Method> on <task>: run inspection

## 1. Overview

### 1.1 Method and analysis unit

Open with a plain-language description of the downstream task, what evolves, how the optimizer changes it, and what one causally connected search unit means in this run. Name the finest recoverable version or state and the selected-output boundary before discussing files.

### 1.2 Scope and path conventions

State which runs, artifacts, and code are included, what inspection will and will not conclude, and why the chosen aliases are sufficient for the rest of the report.

- `ROOT`: `<full input path>`.
- `<search-unit aliases>`: <define only when needed>.
- `CODE`: `<optional source checkout>`.
- Evidence locators: JSON `#/field`, JSONL `#seq=N`, checkpoint `<identifier>`, code `:line`.

## 2. Key concepts

### 2.1 Version identity and search units

Define each version domain, candidate or output artifact, optimizer-control state, identity, aliases, initial state, retained state, search-unit connection rule, and selected-output terms used later. Distinguish materialized workspace artifacts, search-created candidates, formally submitted proposals, assessed states, and selected outputs when the artifacts expose those boundaries. State which domains enter downstream candidate inventories.

### 2.2 Order and lifecycle

Define native step, generation, batch, timestamp, or partial-order semantics separately from the integer display coordinate. Give each version one coordinate at first materialization, never reset it across resumes, allow one batch to share a coordinate, and keep it unchanged for repeated assessments. State that the coordinate does not imply causality.

## 3. Experimental settings

### 3.1 Task and evolving artifact

Explain the task, editable boundary, available version representations, and optional source evidence.

### 3.2 Search configuration

Explain the method, model or tool roles, budgets, retained state, resume behavior, stopping rule, and settings that affect interpretation.

### 3.3 Assessment and selection protocol

Explain what was assessed, under which workload or data slice, with which metric and repetitions, what the optimizer could observe, the validity boundary, and how zero, one, or multiple outputs could be selected. Describe a method frontier only when explicitly defined by the run.

## 4. Method execution

### 4.1 Nominal flow

Use a short numbered list of evidenced state transitions. Each step names its input, action, output, and next consumer.

### 4.2 Observed search state

Use one compact row per causally connected search unit and choose only columns that explain progress or validity.

| Search unit | Recovered versions or states | Assessments | Selected outputs | Search status |
|---|---:|---:|---:|---|
| <unit> | <value> | <value> | <value> | <status> |

Follow with only deviations or missing evidence that change interpretation.

## 5. Directory structure

### 5.1 Compact tree

```text
ROOT/
|-- <configuration, summary, or events>
|-- <version or checkpoint records>
|-- <assessment records>
`-- <retention or selection records>
```

### 5.2 Artifact responsibilities

- `<path>`: <what it stores, which version or search unit it belongs to, and why it matters>.

Group related artifacts and do not repeat the execution chronology.

## 6. Key conclusions and interpretation limits

State only conclusions or evidence boundaries that materially change how the run should be interpreted.
