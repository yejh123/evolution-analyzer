# Evolution Run Inspection

## 1. Overview

In one or two short paragraphs, explain:

- what experiment the directory represents;
- what worker artifact is optimized;
- which method performs the optimization;
- how many experimental units are in scope and how one unit is defined.

State the source directory, analysis date, and analyzer revision compactly.

## 2. Experimental settings

| Setting | Value | Evidence |
|---|---|---|
| Dataset and task | <value> | <path or code location> |
| Meta-optimization method | <value> | <path or code location> |
| Initial worker | <value> | <path or code location> |
| Proposer model | <value> | <path or code location> |
| Worker model | <value> | <path or code location> |
| Optimization seeds | <value> | <path or code location> |
| Search budget | <value> | <path or code location> |
| Selection metric | <value> | <path or code location> |
| Evaluation protocol | <value> | <path or code location> |
| Source revisions | <value> | <path or code location> |

Add, remove, or split rows when the local method uses different settings. If the input contains several configurations, use a compact settings matrix after defining the experimental unit.

## 3. Method execution

Summarize the implemented optimization loop in one sentence, then connect every stage to its concrete inputs and outputs:

```text
<input artifact or state>
  -> <implemented step>
  -> <output artifact or state>
  -> <next implemented step>
```

Use actual source-relative paths in the flow and table. If an output exists only in memory or in an event stream, label it explicitly.

| Step | Input artifacts or state | Operation | Output artifacts or state and next use |
|---|---|---|---|
| <implemented step> | <exact paths or runtime state> | <action and code location> | <exact paths or state, meaning, and next consumer> |

Explain only the stages implemented by this method. The table must make clear what feedback the optimizer can observe, what each step produces, how the output changes retained candidate state, and when the final worker is selected.

## 4. Directory structure

Show only the paths needed to understand the run:

```text
<run-directory>/
|-- <settings or summary>
|-- <runtime trace>
`-- <workspace or state>
    |-- <current worker>
    |-- <candidate history>
    `-- <selection state>
```

| Path | Persistent contents | Created or updated by |
|---|---|---|
| `<relative path>` | <what is stored> | <method step from Section 3> |

## 5. Key concepts

| Local term | Meaning in this experiment | Evidence |
|---|---|---|
| <term or identifier> | <concise local definition> | <path or code location> |

Define only concepts needed to understand this experiment.

## Interpretation limits

Include this section only when an unresolved issue materially affects the method description. Keep it to the smallest set of consequential limits.
