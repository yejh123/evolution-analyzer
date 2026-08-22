# <Method> on <task>: proposal chains

## 1. Overview

### 1.1 Task and runs

Explain the task, what the evolving harness does, Train and Dev, included runs, candidate ranges, and source-root alias.

### 1.2 Reason visibility

State which proposer messages, commands, reports, and code changes are visible. Clarify that Recorded reason is not private chain of thought and that missing reasoning remains unidentified.

### 1.3 Overall analysis

Use conclusion-first paragraphs to analyze the common proposal workflow, validation workflow, evidence quality, reasoning quality, outcome alignment, next-proposer responses, and repeated cross-run patterns.

## 2. Key concepts

Define the task terms, candidate, proposer, Evidence, Recorded reason, Mechanisms, Outcome, Next-proposer response, Analyst critique, assertion status, and causal support in plain language.

## 3. Proposal chain analysis

### 3.1 <run alias>

![Proposal Chain Map](assets/<proposal map or first page>)

Embed later pages in order when the run is paginated.

Explain that one row is one candidate, arrows follow time, and Analyst critique is post-hoc.

Use a compact main table with at most five columns:

| Candidate | Main change | Outcome | Next response | Causal support |
|---|---|---|---|---|
| `<candidate>` | <direct behavior description> | <short result> | <short response> | <level> |

#### `<candidate>`: <short direct description>

**Process overview.** <What the proposer inspected, analyzed, proposed, materialized, and checked, in event order.>

- **Evidence:** <one or more consequential pre-generation facts used by the proposer>
- **Recorded reason:** <visible diagnosis and direction, or not identifiable>
- **Mechanisms:** <major intended and materialized behavior changes>
- **Outcome:** <candidate-aligned evaluation relevant to the claim>
- **Next-proposer response:** <explicit later reaction, or not identifiable>

**Analyst critique.** <Post-hoc judgment of evidence use, logical closure, causal support, and proposer weaknesses.>

Evidence: `<locator>`.

Repeat for every candidate in iteration order, then repeat the run subsection for each independent run.
Explain shared session workflow before the affected candidate sections and do not repeat generic visibility or validation boilerplate inside every candidate.
Evidence must state a proposer-visible input, while Recorded reason states the diagnosis or direction derived from it; never duplicate the same sentence across both fields.
Make Analyst critique candidate-specific and move repeated run-wide limitations to Overall analysis.

## 4. Interpretation boundary

State only consequential missing reasoning, missing response, evaluation granularity, and attribution limits. Link proposal records and graph CSV data in `assets/`.
