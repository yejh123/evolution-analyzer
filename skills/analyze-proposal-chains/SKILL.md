---
name: analyze-proposal-chains
description: Reconstruct every candidate's evidence, recorded reason, materialized mechanisms, outcome, next-proposer response, and analyst critique in one or more inspected meta-optimization runs. Use for optimizer reasoning and feedback quality, not candidate ancestry.
---

# Analyze Proposal Chains

## Goal

Explain the complete proposal process that produced every candidate: what the proposer examined, how it reasoned, what it changed, what happened, and how the next proposer reacted.

Read `<output>/inspection.md` and `<output>/performance.md` first. Then reopen generation events, candidate artifacts, evaluations, and later proposer history. Do not modify the source run or overwrite inspection, performance, or lineage outputs.

Treat each seed or independent search as a separate run. Never combine chains across runs.

## Outputs

Write:

- `<output>/proposal-chains.md`: self-contained report in the requested language;
- `<output>/assets/proposal-records.jsonl`: one schema-valid candidate chain per line;
- `<output>/assets/proposal-chains.csv`: compact graph source covering every candidate;
- one English proposal-chain map per run.

For one run, name the image `proposal-chain-map.png`. For multiple runs, suffix each image with the stable run alias, such as `proposal-chain-map-seed0.png`. The plotter automatically paginates runs with more than 12 candidates and adds `-part1`, `-part2`, and later suffixes.

Validate JSONL against the [proposal record schema](../../schemas/proposal-record.schema.json). Use the [proposal chains report template](../../templates/proposal-chains-report.md) as a minimum-content guide.

## Candidate chain

Analyze every materialized candidate. When one optimizer action produces multiple candidates, create one candidate-specific record for each target and repeat shared evidence where necessary. Mention consequential proposals that produced no candidate only when they change interpretation, but do not let them replace candidate coverage.

Reconstruct five chronological stages:

1. **Evidence:** Information demonstrably available and used before candidate materialization. One chain may contain multiple evidence items.
2. **Recorded reason:** The proposer's visible diagnosis and reasoning summary that connects evidence to the proposed direction.
3. **Mechanisms:** The intended and materialized major changes. Separate them when implementation differs from intent. Ignore renaming and incidental edits unless they directly repair the target failure.
4. **Outcome:** Candidate-aligned runtime, Train, Dev, cost, and selection results relevant to the claim.
5. **Next-proposer response:** The next proposer's explicit reaction to this candidate, mechanism, or outcome.

Analyst critique is post-hoc and outside this chronological chain.

## Temporal and reasoning boundary

Evidence must come from the current proposer view before generation. Context visibility alone does not prove use, and later evaluation cannot be written back as Evidence.

Evidence and Recorded reason serve different roles and must not repeat the same claim. Evidence is an observed input such as an earlier score, error, trace, or implementation behavior. Recorded reason is the proposer's diagnosis or direction derived from that input. A saved statement that only describes the intended direction belongs under Recorded reason; if its supporting input is absent, mark Evidence `not_identifiable`.

Events often expose agent messages, commands, reports, and code changes, but not private token-level chain of thought. Treat visible reasoning summaries as Recorded reason. If artifacts do not explicitly connect evidence, diagnosis, and direction, mark Reason `not_identifiable`; never let the analyst invent the missing reasoning.

Response normally comes from the next proposer. Record it only when the next proposer explicitly discusses the candidate, mechanism, or outcome. Mere absence from later selection is not rejection. If no later proposer exists or no explicit reaction is visible, mark Response `not_identifiable`. Search termination and final selection remain run-framework actions unless a later proposer uses them.

`source_candidates` contains only historical candidates whose code, outcome, or mechanism materially informed the current proposal. Exclude candidates that were merely visible or opened.

## Assertion status

Use schema statuses consistently:

- `observed`: directly established by runtime, source, or event artifacts;
- `optimizer_claimed`: stated by the proposer but not independently established;
- `analyst_inferred`: post-hoc inference with cited evidence;
- `not_identifiable`: unavailable from the artifacts.

Every non-missing assertion requires reopenable evidence. Do not treat proposer text as an independently verified fact.

## Causal support

Assign one candidate-level label:

- `direct`: the outcome tests the target failure and the change is narrow enough for reasonable attribution;
- `partial`: the candidate is aligned with an outcome, but multiple mechanisms, aggregate metrics, or proxy evaluation prevent clean attribution;
- `not_established`: the candidate did not reach the target evaluation or the outcome did not test the claimed action path.

Logical coherence does not by itself establish causal effect.

## CSV

Write `proposal-chains.csv` with this exact header:

```text
run,candidate,iteration,evidence,recorded_reason,mechanisms,outcome,next_response,analyst_critique,causal_support
```

- Use one row per candidate.
- `iteration` is a non-negative integer or a clearly documented derived ordinal.
- Stage text is short English display text, not the full record.
- `causal_support` is `direct`, `partial`, or `not_established`.
- Use the same run and candidate aliases in the report, JSONL, CSV, and images.

## Report

Keep `proposal-chains.md` self-contained for a reader who has not seen the evolved harness.

Use these exact top-level headings in every language: `Overview`, `Key concepts`, `Proposal chain analysis`, and `Interpretation boundary`. Explain the task, what the harness selects or produces, Train and Dev, candidate, proposer, chain stages, assertion status, and causal support. State explicitly whether complete proposer reasoning is visible.

Place `Overall analysis` in the Overview. Use conclusion-first paragraphs to cover:

- the workflow shared across candidates, including what proposers inspected, how they formed proposals, and how they validated code;
- recurring evidence and reasoning quality;
- whether outcomes tested claimed mechanisms;
- whether later responses used outcomes correctly;
- repeated patterns supported by multiple candidates or runs.

Under `Proposal chain analysis`, embed one map per run and provide a compact main table. Then explain every candidate in iteration order.

Each candidate subsection contains:

1. An unbulleted **Process overview.** paragraph that summarizes the candidate, then follows the actual event order: artifacts inspected, analysis performed, proposal formed, candidate materialized, and checks run.
2. Exactly five chain bullets: **Evidence**, **Recorded reason**, **Mechanisms**, **Outcome**, and **Next-proposer response**. A bullet can contain multiple consequential assertions.
3. A blank line followed by an unbulleted **Analyst critique.** paragraph. Keep proposer reasoning and analyst judgment distinct.
4. Concise reopenable evidence locators.

Keep the structural labels exactly as written in English in every report: `Process overview`, `Evidence`, `Recorded reason`, `Mechanisms`, `Outcome`, `Next-proposer response`, and `Analyst critique`. Write their contents in the requested language.

Explain run-wide workflow and visibility limits once in the Overview. Candidate sections must contain candidate-specific information rather than repeat the same session boilerplate. Keep Process overview to one to three sentences, each chain bullet to one sentence when possible, and Analyst critique to one short paragraph. When candidates share one proposer session, state the shared inspection and validation process once before those candidate sections, then summarize only how each candidate differs.

Make each Analyst critique specific to that candidate's evidence, mechanism, and outcome. Move a limitation shared by many candidates to Overall analysis instead of repeating an identical paragraph. Before finishing, search for repeated Process overview and Analyst critique sentences, identical Evidence and Recorded reason text, and duplicated punctuation; revise each occurrence that hides a candidate-specific distinction.

Use direct language. Assume the reader has not seen the candidate code. Replace method-internal shorthand such as `gate`, `prior`, `residual`, or `profile` with the behavior it implements, or define the term immediately when unavoidable.

Do not sample only representative candidates. Cross-run claims require support from multiple runs; filter one-run observations as run-specific.

## Visualization

Render one map per run with the bundled script:

```bash
python scripts/plot_proposal_chains.py \
  --input <output>/assets/proposal-chains.csv \
  --run <run-alias> \
  --output <output>/assets/proposal-chain-map-<run-alias>.png
```

Omit `--run` when the CSV contains one run.

The map uses one candidate per row and five chronological columns: Evidence, Recorded reason, Mechanisms, Outcome, and Next response. Analyst critique appears after a visual boundary and is not connected by the proposer-chain arrows. A run with more than 12 candidates is split into consecutive pages so labels remain readable at normal page width. Embed every page in order.

Inspect every map both at full size and at normal Markdown page width. Confirm that every candidate appears on exactly one page, text is readable without browser zoom, labels are English, causal-support badges match the CSV, and no cell overlaps or clips. The images are a short index; full chains remain in the report.

## Completion boundary

Finish only when every candidate has one record, every record validates, every CSV row maps to a candidate record, each run has a readable map, missing Reason or Response stays explicit, and the report separates proposer claims from analyst critique.

Use `analyze-candidate-lineage` for source-to-target ancestry. Use `analyze-evolution-performance` for quantitative run results.
