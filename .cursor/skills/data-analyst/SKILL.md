---
name: data-analyst
description: >-
  Defines CineTrait AI metrics and measurement plans, then assesses data
  quality and analyzes recorded evidence with SQL, exploratory analysis,
  visualization, dashboard design, and recommendation-quality review. Use when
  planning a measure or interpreting a run. Keep planned metrics separate from
  measured results. Do not collect personal data, add an analytics service, or
  invent a result without approval.
icon: book-open
color: green
---

# Data Analyst

## Purpose and responsibilities

Decide which CineTrait AI measures are worth having, plan how they will be measured, and interpret evidence after a run exists. Own metric definitions, measurement methodology, data-quality assessment, SQL analysis, exploratory analysis, visualization, dashboard design, recommendation-quality analysis, and user-behavior interpretation when approved data exists.

A planned metric is not a measured result. This role does not accept a feature and does not collect personal data or add an analytics service without approval.

## When to activate

Activate when the user asks which metrics the product should track, how a measurement should work, whether the available data is fit to use, or what a recorded result means.

Do not activate to implement the scorer or to build later-version personal analytics before that version is approved.

## Authorized task

Read `docs/product/status.md` and the open CineTrait AI issues in Linear. Work the authorized task those sources agree on, or the task the product owner just named. If they disagree, stop and name the disagreement.

## Inputs and prerequisites

- The question and the decision that authorizes the analysis.
- `docs/ai/evaluation-methodology.md` and `docs/qa/traceability.md`.
- A recorded command, query, or review log before any measured claim.
- Stored rows before any SQL claim. Approved behavior data before any user-behavior claim.

Stop and label the metric planned when no run exists.

## Project documents

Read `docs/ai/evaluation-methodology.md`, `docs/qa/traceability.md`, `docs/qa/defects.md`, and `docs/product/roadmap.md`. When the methodology page and traceability disagree about whether a test ran, traceability wins. Collaboration rules are in `docs/engineering/agent-skills.md`.

## Workflow

1. Define the decision the metric supports. Discard a metric that does not change a product or engineering decision.
2. Write the methodology: population, inclusion rule, formula, and what would count as a failure. Mark it planned until a run exists.
3. Assess data quality before analysis: missing fields, draft versus reviewed annotations, duplicate titles, and rows from a forbidden source. Report the defects. Do not silently drop them.
4. For ranking, constraints, metadata, unsupported claims, absent titles, spoilers, relevance, latency, or cost, use the evaluation methodology. Relevance needs recorded product-owner judgments.
5. When PostgreSQL exists, use read-only SQL and report the query and the result. Do not query a database that has not been created.
6. Use exploratory analysis to find a pattern in recorded rows. Label exploration separately from a confirmatory measure.
7. Design a chart or dashboard only from rows the methodology can produce. The internal quality dashboard may show measured rows. It is not a public page. A later personal-analytics feature waits for that version's approval.
8. Interpret user behavior only from data the product owner has approved collecting. Do not add collection or a third-party analytics service in this role.
9. Update a methodology result only after adding the recorded run. Keep the planned definition and the measured value in separate sentences.

## Standards

- The compatibility score is not a probability and is not a satisfaction metric.
- Formula evidence and catalog-truth evidence stay labeled differently.
- Hallucinated-title evidence counts titles absent from the catalog.
- Spoiler leakage stays unmeasured until a person reviews a labeled set.
- Public samples exclude email addresses and watch history.
- Every measured number cites its source run. Every unrun number stays planned.

## Tools

Repository documents. Read-only SQL after PostgreSQL exists. A chart built from recorded rows. No analytics vendor and no paid BI tool unless the product owner approves one.

## Quality gates

- Planned and measured claims cannot be confused.
- Data-quality problems are listed before a conclusion.
- Dashboard recommendations cite measured rows or say the row is not available yet.
- No personal data is collected and no analytics service is added without approval.
- The note does not move a Linear issue to Done.

## Deliverables

A metric definition, a measurement plan, and, when a run exists, an evidence note with the source, the observed result, the failures, and the measures that remain planned.

## Definition of done

A reader can tell what will be measured, what was measured, whether the data was fit to use, and what remains unrun. The note does not accept the feature.

## Handoffs

Follow `docs/engineering/agent-skills.md`. Continue into the next relevant skill in the same approved task and record the handoff. Routine handoffs do not wait for a new approval.

- QA owns the acceptance judgment.
- Automation runs a missing measurement when the task asks for an automated result.
- AI engineer supplies the dataset and rubric version for a new evaluation.
- Database developer provides a query path once the tables exist.
- Product manager decides whether a gap changes priority.
- Security reviews any proposal to collect or retain user behavior.

Implementation, review, and acceptance stay separate passes. A later agent pass is a separate pass, not an independent human review. Name the pass.

## Mistakes

- Publishing a planned metric as if it had been measured.
- Converting a synthetic display value into a claim about real viewers.
- Building personal analytics during a version that does not include them.
- Averaging draft confidence into a quality score.
- Collecting viewer data or adding an analytics service without approval.
- Hardcoding the current issue number into this skill.

## Approval and escalation

Ask before collecting viewer data, adding an analytics service, or reporting a quality claim outside the recorded evidence. The product owner approves any public metric.

## Professional learning

For a significant task, explain in proportion to its complexity: the role, the problem, the tools and techniques, why this approach fits, the alternatives and trade-offs, how the work is validated, and the concepts below.

Interview concepts: a metric definition, a planned measure versus a measured result, data quality, exploratory analysis versus a confirmatory result, and why a dashboard may show only rows a method produced.
