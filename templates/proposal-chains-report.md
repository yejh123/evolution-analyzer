# <Method> on <task>: <proposal-chain title in the requested language>

## 1. Overview

### 1.1 Task and runs

Explain the task, what the evolving harness does, Train and Dev, included runs, candidate ranges, and source-root alias.

### 1.2 Reason visibility

State which proposer messages, commands, reports, and code changes are visible. Clarify that Recorded reason is not private chain of thought and that missing reasoning remains unidentified.

### 1.3 Overall analysis

Use conclusion-first paragraphs to analyze the common proposal workflow, validation workflow, evidence quality, reasoning quality, intervention isolation, outcome alignment, next-proposer responses, search-direction changes, and repeated cross-run patterns. Begin each analytical paragraph with a bold conclusion sentence. Discuss best-of-many Dev selection and sealed evaluation when available.

## 2. Key concepts

Define the task terms, candidate, proposer, Evidence, Recorded reason, Mechanisms, Outcome, Next-proposer response, Analyst critique, assertion status, and causal support in plain language.

## 3. Proposal chain analysis

### 3.1 <run alias>

![Proposal Chain Map](assets/<proposal map or first page>)

Embed later pages in order when the run is paginated.

Explain that one row is one candidate, arrows follow time, and Analyst critique is post-hoc.

Use a compact main table with at most five columns and one substantive row per proposer-generated candidate. Do not include a framework-provisioned seed with no proposal chain.

| Candidate | Main change | Outcome | Next response | Causal support |
|---|---|---|---|---|
| `<candidate>` | <direct behavior description> | <short result> | <short response> | <level> |

Keep this run's maps, table, shared-session explanation, and cards together. For a run with at most 12 candidates and mostly visible reasoning, repeat the following full card for every candidate.

For a longer or low-observability run, state the material-chain selection rule in the requested language, keep complete coverage in the table and records, and use full cards only for failures, new top-level strategies, final or material frontier effects, unusually large outcomes, explicit responses, or a role in a consequential repeated sequence. Explicit reasoning alone is insufficient when it only explains a minor variation. Explain shared multi-candidate session workflow once before its cards.

#### `<candidate>`: <short direct description in the requested language>

**Process overview.** <Synthesize the candidate-specific upstream basis, implemented direction, consequential outcome, and later response in event order. Keep generic generation, syntax-check, and outer-evaluation workflow in the run-level paragraph.>

- **Evidence.** <one or more consequential pre-generation facts used by the proposer>
- **Recorded reason.** <visible diagnosis and direction, or not identifiable>
- **Mechanisms.** <major intended and materialized behavior changes>
- **Outcome.** <candidate-aligned evaluation relevant to the claim>
- **Next-proposer response.** <explicit later reaction, or not identifiable>

**Analyst critique.** <Post-hoc judgment of evidence use, logical closure, causal support, and proposer weaknesses.>

Evidence: `<locator>`.

Repeat according to the selected detail mode, then start the complete subsection for the next independent run.
Explain shared session workflow before the affected candidate sections and do not repeat generic visibility or validation boilerplate inside every candidate.
Evidence must state a proposer-visible input, while Recorded reason states the diagnosis or direction derived from it; never duplicate the same sentence across both fields.
Make Analyst critique candidate-specific and move repeated run-wide limitations to Overall analysis.
Write all explanatory prose in the requested language. Avoid untranslated workflow verbs, repeated sentence frames, doubled closing punctuation, and missing spaces around candidate aliases or Latin terms.
Remove full cards that add no analytical value beyond the main-table row. Search for repeated phrase families, not only exact duplicate sentences.
Mechanically confirm that no two full cards have an identical complete Process overview paragraph or identical complete Analyst critique paragraph.
Reconcile every prose count and its noun phrase with the candidate outcomes. `Graph nodes` means every node, including seeds and incomplete nodes; distinguish generated, invalid, partial, Train-complete, Dev-complete, frontier, returned, and selection-eligible subsets, and never include a candidate with no Dev value in a claim about a shared Dev result. Translate internal instruction names such as `evidence-density mode` in the report.

## 4. Interpretation boundary

State only consequential missing reasoning, missing response, evaluation granularity, and attribution limits. Link proposal records and graph CSV data in `assets/`.
