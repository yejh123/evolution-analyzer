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

Analyze every candidate produced by a proposer action. A framework-provisioned seed has no proposal chain: use it as comparison context, but do not create a proposal record, CSV row, map row, or candidate section for it. If one optimizer action produces multiple candidates, create one candidate-specific record for each target and repeat shared evidence in the records where necessary. Mention consequential proposals that produced no candidate only when they change interpretation, but do not let them replace generated-candidate coverage.

Before writing prose, reconcile separate counts for proposer actions, proposer-generated candidates, materialized candidates, invalid candidates, partial candidates, candidates that completed Train, candidates that completed Dev, frontier members, and returned candidates. These sets are not interchangeable.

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

`source_candidates` is broader than a lineage relation. A historical candidate used only as score, error, or trajectory evidence may belong here without becoming an `implementation_base`, `mechanism_source`, or `negative_example` edge. Reconstruct lineage independently with the stricter lineage taxonomy.

## Assertion status

Use schema statuses consistently:

- `observed`: directly established by runtime, source, or event artifacts;
- `optimizer_claimed`: stated by the proposer but not independently established;
- `analyst_inferred`: post-hoc inference with cited evidence;
- `not_identifiable`: unavailable from the artifacts.

Every non-missing assertion requires reopenable evidence. Do not treat proposer text as an independently verified fact.

## Causal support

Assign one candidate-level label:

- `direct`: the outcome tests the proposal's primary target on the relevant evaluation boundary and the change is narrow enough for reasonable attribution;
- `partial`: the candidate is aligned with an outcome, but multiple mechanisms, aggregate metrics, or proxy evaluation prevent clean attribution;
- `not_established`: the candidate did not reach the target evaluation or the outcome did not test the claimed action path.

Use the label conservatively for the proposal's main claimed effect. A Train-only trigger analysis is not direct support for a claimed Dev or deployment improvement. A runtime repair can be `direct` when the repair is the proposal's primary target, but the critique must not extend that label to an unchanged policy whose quality remains untested. When several consequential mechanisms change together, use `partial` unless the outcome isolates all claims needed for the main conclusion. Direct support may be positive or negative.

`direct` also requires evidence that the claimed action path was exercised or that the exact target failure disappeared. A narrow code diff that reaches Dev, followed only by an unchanged aggregate metric, is not `direct` when artifacts do not show whether the changed condition triggered or altered any decision. Use `partial` when the whole candidate was evaluated but path activation is unknown. Use `not_established` when the relevant boundary was not reached or the reported outcome does not test the claimed target at all.

Logical coherence, frontier admission, or selection as the best of many candidates does not by itself establish causal effect.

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
- Order candidates within each run by iteration and then by natural candidate number, such as `c9`, `c10`, `c24a`, and `c24b`. Use that same order in the main table, CSV, maps, and detailed cards.
- Prefer concrete English display labels. Replace vague phrases such as `prior evidence`, `historical improvement`, or `better reasoning` with the observable source, failure, behavior, or metric they summarize.

## Report

Keep `proposal-chains.md` self-contained for a reader who has not seen the evolved harness.

Write a specific report title that names the method and task in the requested language. Do not use a generic title such as `Proposal chain analysis`.

Use exactly these numbered top-level headings in every language: `## 1. Overview`, `## 2. Key concepts`, `## 3. Proposal chain analysis`, and `## 4. Interpretation boundary`. Do not omit the numbering or use an unnumbered variant. Explain the task, what the harness selects or produces, Train and Dev, candidate, proposer, chain stages, assertion status, and causal support. State explicitly whether complete proposer reasoning is visible.

Place `Overall analysis` in the Overview. Use conclusion-first paragraphs to cover:

- the workflow shared across candidates, including what proposers inspected, how they formed proposals, and how they validated code;
- recurring evidence and reasoning quality;
- whether outcomes tested claimed mechanisms;
- whether later responses used outcomes correctly;
- repeated patterns supported by multiple candidates or runs;
- how proposal direction, intervention isolation, and feedback closure changed over the search;
- whether selecting the maximum over many Dev candidates or a sealed final evaluation changes the apparent conclusion.

Begin each analytical paragraph in `Overall analysis` with a bold, plain-language conclusion sentence, followed by the supporting candidates, outcomes, and evidence limits. Workflow and scope descriptions that make no analytical claim need not be bold.

Keep optimizer-visible Dev outcomes separate from post-hoc sealed evaluation. A sealed result may inform Overall analysis and Analyst critique, but it is not proposer Evidence or Next-proposer response unless a later proposer actually observed it. When no matched sealed baseline exists, report that limit instead of claiming generalization improvement.

Under `Proposal chain analysis`, create one subsection per run. Keep that run's maps, complete candidate table, shared-session explanation, and detailed cards together before starting the next run. Do not put all run tables in one section and all cards in a later global section. Each table must have one substantive row for every proposer-generated candidate and state the main change, aligned outcome, explicit next response or its absence, and causal support. This table is the complete candidate analysis index, not a score inventory.

Choose the detail layout from the evidence, not from a fixed report length:

- Use **full-candidate mode** when a run has at most 12 generated candidates and most candidates have visible Evidence and Recorded reason. Explain every candidate with the full card below.
- Use **evidence-density mode** for longer runs or runs whose reasoning is mostly unavailable. Explain the shared proposer workflow once, keep every candidate in the main table and records, then write full cards only for material chains.

A material chain satisfies at least one of these conditions: it has explicit Evidence and Recorded reason; it fails or only partially evaluates; it changes the overall harness strategy; it becomes final or materially changes the frontier; it has an unusually large positive or negative outcome; it receives an explicit later response; or it forms part of a repeated mechanism sequence needed for a run-level conclusion. This is criterion-driven depth, not representative sampling. Briefly state the selection rule before the detailed cards.

For evidence-density mode, explicit Evidence and Recorded reason alone do not require a full card when they only justify a minor local variation and add nothing to a run-level conclusion. Treat an overall strategy change as a new top-level way of generating, selecting, or combining answers, not merely a different branch count, prompt role, parser, threshold, or fallback inside the same strategy. Prefer one full card at each consequential transition or feedback closure over cards for every intermediate variation. Every retained card must add analytical value beyond its main-table row.

When one proposer action creates multiple candidates, explain the shared inspection and validation process once before those candidates. Candidate cards then focus on candidate-specific direction, implementation, outcome, and critique. Do not repeat an unavailable Evidence or Reason sentence for every candidate when the same observability gap applies to the whole run.

Each candidate subsection contains:

1. An unbulleted **Process overview.** paragraph that summarizes the candidate, then follows the actual event order: artifacts inspected, analysis performed, proposal formed, candidate generated, and checks run.
2. Exactly five chain bullets: **Evidence.**, **Recorded reason.**, **Mechanisms.**, **Outcome.**, and **Next-proposer response.** A bullet can contain multiple consequential assertions.
3. A blank line followed by an unbulleted **Analyst critique.** paragraph. Keep proposer reasoning and analyst judgment distinct.
4. Concise reopenable evidence locators.

Keep the structural labels exactly as written in English in every detailed card: `Process overview`, `Evidence`, `Recorded reason`, `Mechanisms`, `Outcome`, `Next-proposer response`, and `Analyst critique`. Write the card heading and all explanatory contents in the requested language; candidate IDs may remain unchanged.

Write natural prose in the requested language. In Chinese prose, describe workflow actions directly instead of inserting untranslated verbs such as `materialized` or phrases such as `proposer-generated candidate`. Keep technical names only when they are artifact identifiers or defined concepts. Define a mixed-language metric unit once, then use one consistent form such as `上下文 token/题`.

Audit every prose quantity against the records and candidate outcomes. The number and the noun phrase naming its set must both match. `Graph nodes` includes framework seeds and incomplete nodes; do not use it to name a smaller set of selection-eligible or Dev-evaluated candidates. A failed or partial candidate without a Dev result must not be counted in a sentence about candidates sharing a Dev score. Prefer explicit phrases such as `completed Dev`, `failed before Dev`, or `completed Train only`; use `valid candidates` only when validity is defined and the counted set is exactly verified.

Process overview is a synthesis of the event order, not a concatenation of the Evidence and Recorded reason bullets. Paraphrase what happened without repeatedly quoting both fields or reusing a fixed frame such as "the saved record first states..., then narrows the direction to...". State generic file writing, syntax checks, and outer evaluation once at run level, then omit them from candidate cards. A card overview should focus on the candidate-specific upstream basis, implemented direction, consequential outcome, or later response. When the generation-time view is unavailable, say so once at run level rather than repeating it in every card. Do not manufacture inspected artifacts or analysis merely to fill every stage.

Explain run-wide workflow and visibility limits once in the Overview. Detailed cards must contain candidate-specific information rather than repeat the same session boilerplate. Keep Process overview to one to three sentences, each chain bullet to one sentence when possible, and Analyst critique to one short paragraph. When candidates share one proposer session, state the shared inspection and validation process once before those candidate sections, then summarize only how each candidate differs.

Make each Analyst critique specific to that candidate's evidence, mechanism, outcome, and claimed target. Move a limitation shared by many candidates to Overall analysis instead of repeating an identical paragraph. A selected Dev maximum supports association, not mechanism effectiveness; discuss sealed outcomes and selection noise when available. Before finishing, search for repeated Process overview and Analyst critique sentences, identical Evidence and Recorded reason text, and duplicated punctuation; revise each occurrence that hides a candidate-specific distinction.

Run a final prose-quality scan in the requested language. Rewrite awkward mixed-language workflow phrases, repeated quotation scaffolds, doubled closing punctuation such as `。”。`, and missing spaces between candidate aliases or Latin terms and Chinese text. Read every full card as continuous prose after the mechanical scan. Passing the schema and coverage checks is not sufficient when the report is hard to read.

The instruction names `full-candidate mode`, `evidence-density mode`, `material chain`, and `run-level workflow` are not report vocabulary. Translate or paraphrase them in the requested language. In Chinese output, scan for stray English connectors or descriptive phrases inside Chinese sentences; retain English only for defined schema labels, artifact identifiers, model names, metrics, and fixed structural labels.

Audit repeated phrase families, not only exact duplicate sentences. If three or more cards reuse the same process scaffold with candidate names or mechanisms substituted, move that scaffold to the run-level workflow and rewrite or remove the card text. Recheck that each remaining full card is necessary under the material-chain rule.

As a mandatory final check, extract every full card's complete `Process overview` paragraph and `Analyst critique` paragraph. No two full cards may contain an identical paragraph in either field. Shared-session facts belong in one run-level paragraph; each retained card must explain its own mechanism, outcome, or causal limitation.

Use direct language. Assume the reader has not seen the candidate code. Replace method-internal shorthand such as `gate`, `prior`, `residual`, or `profile` with the behavior it implements, or define the term immediately when unavoidable.

Do not omit generated candidates from the main table, records, CSV, or map. Cross-run claims require support from multiple runs; filter one-run observations as run-specific.

## Visualization

Render one map per run with the bundled script:

```bash
python scripts/plot_proposal_chains.py \
  --input <output>/assets/proposal-chains.csv \
  --run <run-alias> \
  --output <output>/assets/proposal-chain-map-<run-alias>.png \
  --subtitle "<method> | <task> | <run alias>"
```

Omit `--run` when the CSV contains one run.

The map uses one proposer-generated candidate per row and five chronological columns: Evidence, Recorded reason, Mechanisms, Outcome, and Next response. Analyst critique appears after a visual boundary and is not connected by the proposer-chain arrows. Do not add a framework seed row with an empty chain. A run with more than 12 candidates is split into consecutive pages so labels remain readable at normal page width. Embed every page in order. Keep the title, subtitle, column labels, and cell text in English. The subtitle must identify the method, task, and run. A paginated subtitle must describe row positions as `rows N-M of K`, not `candidates N-M`, because row ordinals may differ from candidate identifiers.

Inspect every map both at full size and at normal Markdown page width. Confirm that every candidate appears on exactly one page, text is readable without browser zoom, labels are English, causal-support badges match the CSV, and no cell overlaps or clips. The images are a short index; full chains remain in the report.

## Completion boundary

Finish only when every proposer-generated candidate has one record, every record validates, every CSV row maps to a candidate record, framework seeds are excluded, each run has one self-contained report subsection, the report/CSV/map/card candidate orders agree, each run has a readable map, missing Reason or Response stays explicit, and the report separates proposer claims from analyst critique. Reconcile all reported counts, status subsets, evaluation-boundary counts, and metric-availability claims with the records and CSV before finishing.

Use `analyze-candidate-lineage` for source-to-target ancestry. Use `analyze-evolution-performance` for quantitative run results.
