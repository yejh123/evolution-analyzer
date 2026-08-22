# <Method> on <task>: candidate lineage

## 1. Overview

### 1.1 Task and runs

Explain the task, what the evolving harness does, the included runs, candidate range, and source-root alias.

### 1.2 Overall analysis

State the dominant branch structure, main reuse pattern, and consequential evidence limit. Use conclusion-first paragraphs supported by multiple candidates or runs.

## 2. Key concepts

Define candidate, source, target, direct influence, transitive inheritance, the three relations, confidence, node status, and graph encoding in plain language.

## 3. Lineage analysis

### 3.1 <run alias>

![Candidate Lineage](assets/<lineage image>)

Explain graph coverage and omitted unresolved relations.

#### Every candidate

- **`<candidate>`:** <direct implementation base, other direct influence, and main preserved or changed behavior>

Repeat for every candidate in iteration order.

#### Run conclusions

**<Conclusion sentence.>** <Supporting candidate relations and evidence.>

Repeat only for material conclusions.

Repeat the run subsection for each independent run. Add cross-run conclusions only when multiple runs support them.

## 4. Interpretation boundary

State unresolved origins and evidence limits that change interpretation. Clarify that lineage edges show direct historical influence, not performance causality. Link records and graph CSV files in `assets/`.
