# Semantic Discovery

Use this guide to understand an unfamiliar meta-optimization directory without assuming a method-specific layout.

## Start cheaply

Begin with path, type, and size information.

Prefer rg --files for a fast file list, then use targeted find, file, du, and jq probes when they add information.

Avoid recursively printing large logs, databases, archives, or candidate trees.

For JSON and JSONL files, inspect the top-level type, keys, and a small number of records before writing a query.

For databases or binary state, first identify the format and look for repository code that reads it.

## Evidence roles to locate

Search for evidence that may play these roles:

| Role | Questions |
|---|---|
| Run settings | What method, task, models, seeds, budgets, and revisions were used? |
| Candidate identity | What changes over time, and how is one version distinguished from another? |
| Candidate material | Where are prompt, code, configuration, or state snapshots stored? |
| Evaluation | Which records connect a candidate to a metric, split, task set, or repetition? |
| Proposal | Which records show the optimizer choosing evidence or generating a change? |
| History or archive | Which artifacts describe retained, rejected, or revisitable candidates? |
| Selection | How is an incumbent, frontier member, or final candidate chosen? |
| Resource use | Where are USD, tokens, calls, runtime, or other budgets recorded? |
| Validity | Which artifacts record errors, timeouts, retries, partial evaluation, or invalid runs? |

These role names are analytical questions, not required local terms.

## Reconstruct local semantics

For each important local term, report:

- The local name.
- The inferred meaning.
- The evidence that supports the mapping.
- Any alternative interpretation.

Answer these method questions when evidence permits:

1. What artifact is being evolved?
2. What creates a new candidate?
3. What identifies content-equivalent candidates?
4. What counts as one iteration or proposal?
5. What feedback can the proposer see?
6. How are candidates evaluated and retained?
7. How is the final candidate selected?
8. Which failures prevent a candidate or run from being interpreted?

## Capability assessment

Use evidence availability to bound later work:

| Available evidence | Supported analysis |
|---|---|
| Settings and aggregate scores | Basic performance and cost |
| Candidate snapshots or diffs | Candidate change and possible editing bases |
| Parent records or proposer traces | Historical candidate relations |
| Per-task feedback | Failure attribution and targeted outcomes |
| Repetitions or same-content rescoring | Noise analysis |
| Independent held-out evaluation | Generalization and selection diagnostics |
| Later proposal history | Optimizer response |

Say not identifiable when required evidence is missing.

Do not fill gaps with assumptions borrowed from another optimizer.

## Reporting boundary

The inspection report should remain a map and method reconstruction.

It may identify promising examples, but it should not classify lineage or extract proposal chains.
