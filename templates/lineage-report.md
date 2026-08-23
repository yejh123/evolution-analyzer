# <Method> on <task>: <candidate-lineage title in the requested language>

## 1. Overview

Explain the task, shared-state run boundaries, included versions, primary metric, source alias, and evidence availability.

## 2. Key concepts

Define version domains, candidate version, exact ID, implementation parent, other direct influence, unresolved root, relation taxonomy, confidence, run-local chronology, primary metric, frontier or population state when relevant, and graph encoding.

## 3. Overall analysis

State the most consequential topology, migration or branch reuse, outcome response, selection timing, and provenance conclusions. Compare runs only where the evidence supports a shared pattern or meaningful difference.

## 4. Lineage analysis

Create one subsection per shared causal run.

### <run alias>

Embed every page in order.

![Candidate Lineage, page 1](assets/<lineage image or page 1>)

Explain page coverage and repeated context nodes.

#### Candidate index

Group by the most useful causal unit, such as phase, generation, batch, island, checkpoint, or branch.

- **<group>:** `<exact ID> <- <exact implementation parent IDs or unresolved root>` (<status>; <primary metric or N/A>; page <n>); <repeat compact entries so every version appears exactly once>.

#### Run conclusions

**<Plain-language conclusion without unexplained IDs.>** <Support with exact versions, relations, mechanisms, outcomes, and the relevant evidence limit.>

Expand only consequential branches, migrations, repairs, selections, and unresolved evidence. When edges are sparse, analyze chronology separately from ancestry.

For multiple runs, close with a concise synthesis of common patterns and differences.

## 5. Interpretation boundary

State unresolved origins and evidence limits that change interpretation. Clarify that lineage is not performance causality and that context visibility is not influence. Link the JSONL records and every graph CSV in `assets/`.
