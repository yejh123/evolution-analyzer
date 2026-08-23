# <Method> on <task>: <decision-chain title in the requested language>

Keep the contract headings `Overview`, `Key concepts`, `Overall analysis`, `Proposal chain analysis`, and `Interpretation boundary` in English. Use the requested language for prose and evidence-driven subheadings. Keep schema enum values, literal IDs, and defined technical labels unchanged.

## 1. Overview

### 1.1 Scope and decision boundary

Explain the task, optimizer type, evaluation boundaries, included searches, in-scope candidate/output domains, excluded control-only domains, and source alias. State which states were created or updated inside the analyzed search and which externally created states were excluded. Include initial population members when the search created them. If unresolved workspace artifacts are retained for complete coverage, distinguish them from formally submitted proposals and quantify them here.

### 1.2 Decision visibility

In plain language, quantify how many candidates preserve decision inputs, a recorded decision basis, an outcome, and an explicit later optimizer response. Explain what the artifacts preserve and why information is missing. Defer formal stage names and status labels until Key concepts.

## 2. Key concepts

Define the task terms, optimizer, candidate and version domains, exact machine identity, optional display alias, stable candidate display coordinate, five chain stages, Analyst critique, assertion status, and causal support in plain language. Explain that JSONL uses exact identities while tables and maps may use documented aliases. Optimizer can mean an agent, mutation operator, search algorithm, or human process.

## 3. Overall analysis

Use conclusion-first paragraphs to synthesize the common decision workflow, generation or update quality, outcome alignment, feedback closure, search direction, and final-selection evidence. Discuss shared batch or population behavior at its actual scope. The concepts needed by these conclusions must already be defined above.

## 4. Proposal chain analysis

Create one subsection per run. Keep its maps, complete candidate table, shared workflow, and selected detailed cards together.

![Proposal Chain Map](assets/<proposal map or first page>)

Embed later pages in order.

| Candidate | Main change | Outcome | Next optimizer response | Causal support |
|---|---|---|---|---|
| `<candidate>` | <direct behavior description> | <short aligned result> | <short explicit response> | <level> |

Include every candidate generated or updated inside the analyzed search. Exclude only states created outside the search. Explain shared batch, population, or session evidence and feedback once at their real scope, then state only candidate-specific differences in rows and cards. State why the selected cards are necessary for run-level conclusions.

Use `Not identifiable` for missing stages in the CSV and maps.

#### `<candidate>`: <short direct description in the requested language>

**Process overview.** <Candidate-specific event sequence and significance.>

- **Evidence.** <consequential pre-decision inputs or Not identifiable>
- **Recorded reason.** <saved diagnosis, objective, basis, or direction or Not identifiable>
- **Mechanisms.** <major intended and materialized changes>
- **Outcome.** <aligned validation, evaluation, cost, and search result>
- **Next optimizer response.** <explicit later repair, refinement, search-used archive action, parent reselection, population response, adaptive allocation, or Not identifiable>

**Analyst critique.** <Post-hoc judgment of the chain's logic, evidence use, and causal support.>

Evidence: `<locator>`.

Repeat only for chains that add analytical value beyond the complete table. For long runs, prefer the smallest set that establishes distinct patterns, transitions, failures, feedback closures, or selection decisions.

## 5. Interpretation boundary

State only consequential limits on decision visibility, response recovery, batch or population attribution, evaluation granularity, and causal support. Link the complete records and CSV in `assets/`.
