# <Method> on <task>: <candidate-lineage title in the requested language>

## 1. Overview

### 1.1 Task and runs

Explain the task, what the evolving harness does, the included runs, candidate range, and source-root alias.

### 1.2 Overall analysis

State the consequential findings in plain language. For one run, preview search structure, strategy evolution, response to outcomes, and final selection. For multiple runs, synthesize common patterns and meaningful differences. Mention evidence limits only when they change interpretation.

## 2. Key concepts

Define candidate, source, target, direct influence, transitive inheritance, the three relations, confidence, candidate aliases, evaluation metric, cost, frontier, final candidate, node status, and graph encoding in plain language.

## 3. Lineage analysis

### 3.1 <run alias>

![Candidate Lineage](assets/<lineage image>)

Explain graph coverage and omitted unresolved relations.

#### Every candidate

- **`<candidate>`:** <direct implementation base, other direct influence, and main preserved or changed behavior>

Repeat for every candidate in iteration order.

#### Run conclusions

**<Plain-language conclusion sentence without candidate IDs.>** <Supporting candidate relations, chronological mechanism changes, and aligned outcomes.>

Explain the material topology, changes to the overall harness strategy versus local refinements, outcome-driven repair or branch switching, relationship to final selection, and provenance limits supported by the run. Each conclusion must be supported by multiple candidates, a complete branch, or an explicit branch decision with aligned outcomes. When direct edges are sparse, distinguish observed chronological mechanism evolution from ancestry instead of omitting the analysis.

Write natural prose in the requested language. Remove untranslated workflow language, doubled punctuation, missing spaces around candidate aliases or Latin terms, and repeated conclusion frames before finishing.

Reconcile every prose count and its noun phrase with the node CSV. `Graph nodes` means all node rows; distinguish proposer-generated, invalid, partial, completed-Dev, frontier, and returned subsets, and never include a candidate with no Dev value in a claim about a shared Dev result.

Keep iteration numbers run-local. For cross-run conclusions, state each run's range separately or count candidates or proposer actions; never sum iteration indices or spans into a total number of rounds.

Repeat the run subsection for each independent run. When multiple runs are present, compare shared patterns, differences, selection timing, late-search behavior, historical-candidate reuse, and provenance coverage.

## 4. Interpretation boundary

State unresolved origins and evidence limits that change interpretation. Clarify that lineage edges show direct historical influence, not performance causality. Link records and graph CSV files in `assets/`.
