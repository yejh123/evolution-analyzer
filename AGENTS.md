# AGENTS

This repository contains skills and contracts for evidence-backed analysis of meta-optimization artifacts.

## Scope

- Treat the input directory as unknown until its contents establish the local semantics.
- Do not add method-specific adapters without a demonstrated repeated need.
- Keep performance, lineage, and proposal-chain analysis as separate skill responsibilities.
- Use inspection only for semantic discovery and capability assessment.
- Use performance only for quantitative outcomes, lineage only for historical candidate relations, and proposal chains only for proposal-scoped reasoning and response.
- Follow the user's requested output language.

## Evidence

- Distinguish directly observed facts, optimizer claims, analyst inferences, and missing evidence.
- Every high-confidence semantic claim must cite evidence that can be reopened.
- Do not infer fresh construction merely because no parent was found.
- Do not treat context visibility as evidence of influence.
- Do not expose credentials, internal host details, or sealed evaluation content.

## Skills

- Keep each SKILL.md self-contained for all guidance required on every invocation.
- Add a reference only for conditional material that is not needed on every invocation.
- Treat report templates as minimum-content guides rather than rigid outlines.
- Preserve explicitly required outputs while allowing evidence-driven optional sections and ordering.
- Do not duplicate schemas or templates inside skill directories.
- Add a script only after repeated deterministic work has caused a concrete reliability problem.
- Never encode semantic classification in a fixed script.

## Contracts

- Keep only lineage-record.schema.json and proposal-record.schema.json unless deletion would force the same contract to be reinvented in multiple skills.
- Use closed enums only for stable semantic categories.
- Validate examples whenever a schema changes.
- JSON Schema validation does not replace evidence review.

## Git

- Keep raw artifacts and local analyses out of the core repository.
- Use small, sanitized records for tests and pilots.
- Do not add an agent name as a commit co-author.
- Never use the en dash character.
- Write each documentation sentence on one line.
