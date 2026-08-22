# Evolution Performance Analysis

## 1. Scope

State the source directory, analyzed runs, comparison question, inclusion rule, and exclusions.

Define the evidence boundary when online, development, held-out, or post-hoc evaluations coexist.

## 2. TL;DR

State the most important conclusions in direct language.

Include the direction and magnitude of the main performance result, the number of valid observations, and the strongest qualification needed to interpret it.

Do not summarize metrics that have no later analytical consequence.

## 3. Experimental settings

Describe the smallest comparable experimental unit and the settings required to interpret it.

Use a compact table and include only dimensions established by evidence.

| Dimension | Setting |
|---|---|
| Dataset or task | <value> |
| Evolved artifact | <value> |
| Meta-optimizer or proposer | <value> |
| Worker and evaluator | <value> |
| Initial candidate | <value> |
| Optimization seeds | <value> |
| Budget or stopping rule | <value> |
| Evaluation protocol | <value> |
| Candidate identity rule | <value> |
| Validity rule | <value> |

Add, remove, or rename rows when the local method uses different settings.

Distinguish an optimization seed from a seed candidate when both exist.

## 4. Main result

### Primary performance

Present one main table containing the primary performance metric at the smallest comparable setting before aggregation.

Name the metric and its direction explicitly in the column header.

| Setting | Seed | Initial <performance metric> | Final <performance metric> | Change | Performance outcome | Candidate identity | Validity |
|---|---:|---:|---:|---:|---|---|---|
| <setting> | <seed> | <value> | <value> | <paired change> | <improved, tied, declined, or unresolved> | <changed, content-equivalent, or unresolved> | <valid, partial, or invalid> |

Adapt the columns when the method does not expose an initial-to-final trajectory, but keep one clearly identified primary performance table.

Show the valid observation count in every aggregate row.

### Analysis

Explain the dominant performance pattern, important variation across settings or seeds, and whether score movement corresponds to candidate-content change.

Place each qualification beside the conclusion it limits.

## 5. Additional analysis

Add only subsections that materially change the interpretation of the main result.

Possible topics include cost and tokens, validity and failures, selection quality, measurement noise, generalization, checkpoint behavior, or setting-level heterogeneity.

Choose subsection names and ordering from the available evidence and the user's question.

Omit unsupported or inconsequential topics instead of filling every possible section.

## 6. Limitations

State the confounded settings, missing observations, incompatible metrics, identity uncertainty, or evidence gaps that bound the conclusions.
