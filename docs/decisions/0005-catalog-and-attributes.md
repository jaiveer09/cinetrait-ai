# ADR-0005 — Catalog and attribute strategy

- Status: Accepted
- Date: 30 November 2026

## Decision

Trait quality, consistency, and review status come before catalog size.

| Stage | Size | Gate |
| --- | --- | --- |
| Proof of concept | 20–30 films | Rubric used, every trait filled, status visible |
| Functional prototype | about 100 films | Rubric updated from the first review |
| V1.0 beta | 300–500 films | Only if review quality still holds |
| Later | 1,000 or more | A new decision after V1.0 |

## Annotation record

Each trait value stores:

- an integer level from 0 through 5
- confidence: low, medium, or high
- an original spoiler-safe rationale
- status: `draft` or `reviewed`
- method: `human` or `llm-assisted`
- rubric version

A low-confidence value stays out of the default ranking. An `llm-assisted` value stays `draft` until a person reviews it. Draft values are project annotations, not measured facts.

## Review process

1. Use the anchors in the [attribute rubric](../ai/attribute-rubric.md).
2. Annotate the 20–30 film seed.
3. The product owner reviews at least 10 films.
4. Disagreements revise the rubric and increment its version.
5. Scores keep the version they were made under.

Automated tests of the formula use synthetic films. Those tests do not depend on whether a real film’s draft score is convincing.

## Language model labeling

A model may draft scores only after the first human review has corrected the rubric. The first seed is drafted for review. It is not bulk-labeled by a model.
