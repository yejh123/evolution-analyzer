# <Method> on <task>: <candidate-lineage title in the requested language>

Keep the contract headings `Overview`, `Key concepts`, `Overall analysis`, `Lineage analysis`, and `Interpretation boundary` in English. Use the requested language for prose and evidence-driven subheadings. Keep schema enum values, literal IDs, and defined technical labels unchanged.

## 1. Overview

### 1.1 Scope and topology

Explain the task, what a node represents, shared-state run boundaries, candidate and selected-output domains established by inspection, included versions, source alias, and graph boundary. Identify control-only state excluded from the node inventory.

### 1.2 Provenance coverage

State how many versions and direct relations are recoverable per run, which evidence carriers support them, and why unresolved roots remain unresolved. Mention excluded control-state influence only when it changes the topology interpretation. Defer topology conclusions until Section 3.

## 2. Key concepts

Define version domains, candidate version, exact ID, display alias, implementation parent, other direct influence, unresolved root, relation taxonomy, confidence, native chronology, stable candidate display coordinate, assessment status, selection role, frontier or population state when relevant, primary metric, and graph encoding. State when one pair carries multiple evidenced relations.

Name the primary metric and define its direction, native scale, and candidate-level display-summary rule. If candidates have repeated assessments, explain the selected summary rule and confirm that the performance CSV retains every assessment observation.

## 3. Overall analysis

State the most consequential topology, migration or branch reuse, outcome response, selection timing, and provenance conclusions. Compare runs only where the evidence supports a shared pattern or meaningful difference.

## 4. Lineage analysis

Create one subsection per shared causal run.

### <run alias>

Embed every page in order.

![Candidate Lineage, page 1](assets/<lineage image or page 1>)

Explain page coverage and repeated off-page context nodes. For every repeated source label, preserve its primary page number and original display coordinate, including sources from a later page.

#### Candidate index

Group by the most useful causal unit, such as phase, generation, batch, island, checkpoint, or branch.

- **<group>:** `<exact ID> <- <exact implementation parent IDs or unresolved root>` (`<assessment_status>`; role `<role>`; frontier `<true or false>`; <primary metric or N/A>; page <n>); <repeat compact entries so every version appears exactly once>.

#### Run conclusions

**<Plain-language conclusion without unexplained IDs.>** <Support with exact versions, relations, mechanisms, outcomes, and the relevant evidence limit.>

Expand only consequential branches, migrations, repairs, selections, and unresolved evidence. When edges are sparse, analyze chronology separately from ancestry.

For multiple runs, close with a concise synthesis of common patterns and differences.

## 5. Interpretation boundary

State unresolved origins and evidence limits that change interpretation. Clarify that lineage is not performance causality, context visibility is not influence, and excluded control-only state is not a candidate unless the inspected method or user defines it as one. Link the JSONL records, every graph CSV, and the performance CSV that retains assessment observations.
