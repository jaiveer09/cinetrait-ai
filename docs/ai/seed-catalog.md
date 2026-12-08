# Seed catalog

Status: implemented, acceptance review open.
Feature: CM-005.
Rubric: [attribute rubric](attribute-rubric.md) version 0.1.

This slice stores a local catalog the scorer can read later. It does not assign trait levels to real films. ADR-0005 says a model may draft scores only after the product owner has reviewed at least 10 films and any rubric correction is recorded. The committed seed therefore has titles and years only.

## What is stored

The file `cinetrait/data/seed.json` is original project data.

Each film stores:

- `id`: a lowercase slug
- `title`: the English title
- `year`: the release year
- `annotations`: a list, empty until a person drafts traits

There is no plot, synopsis, review, poster, or third-party article. ADR-0002 allows factual titles and years. It does not allow copied prose.

The 26 films are English-language productions, matching the V1.0 English catalog. Years are identifying facts, not trait judgments.

## Annotation record

When a film is annotated, every rubric trait is required. An empty list means "not annotated." A partial list is rejected so a missing trait cannot be confused with a stored zero.

Each trait stores:

- an integer level from 0 through 5
- confidence: `low`, `medium`, or `high`
- a short original rationale, at most 400 characters, with no control characters
- status: `draft` or `reviewed`
- method: `human` or `llm-assisted`
- rubric version `0.1`

Draft and low-confidence rows may be stored. They stay ineligible for a rank. `cinetrait.catalog.to_selected_trait` only packages the stored fields. `score_candidate` decides eligibility. This module does not reimplement the formula.

An `llm-assisted` value may become `reviewed` after a person reviews it. The method stays `llm-assisted` so the origin is still visible. Nothing in the committed seed uses that path.

## Acceptance criteria

1. The default seed loads and contains 20 to 30 films.
2. Each committed film has an id, a title, a year, and a complete annotation list. Every annotation is `draft` and `llm-assisted`. The file has no plot, synopsis, or third-party review text.
3. A stored annotation, when tests supply one, includes level, confidence, rationale, status, method, and rubric version.
4. The loader rejects a level outside 0 through 5, a non-integer level, an unknown trait, a duplicate trait, a partial trait set, a duplicate film, an unexpected text field, and a rationale that is empty or longer than 400 characters.
5. A draft annotation does not rank unless the caller asks for an owner-review preview. That preview is labeled and is not a reviewed result.
6. A synthetic draft does not rank. A synthetic reviewed row at medium or high confidence ranks only through `score_candidate`, and the test checks raw and maximum.
7. Low confidence does not rank. Rationale text does not change raw, maximum, or display.
8. Formula tests do not use a real film's draft level as an oracle. A preview score for a seed film matches `score_candidate` on the same levels marked reviewed.
9. The existing scoring tests pass in the same pytest run.

A separate agent pass on 7 December 2026 reran `.venv/bin/python -m pytest -q` against commit `f2dd391` and observed 50 passed. It filed no defects. That pass is not human acceptance.

Boundary cases covered with synthetic films: levels 0 and 5, release year 1888 and the current year, and rationale length 1 and 400.

## Persistence

PostgreSQL is not required. A JSON file satisfies this slice, so no database, migration, or pgvector index is added. The scoring module still receives integers from the caller. It does not query SQL.

## Data quality

Planned metric, not a recommendation-quality score: annotation completeness is the number of default-seed films whose every trait is `reviewed` at medium or high confidence, divided by the number of films. It supports the decision "can this seed rank real titles?" A film with any missing, draft, or low-confidence trait is not complete. Failure would be treating an unannotated film as complete.

Measured on 7 December 2026, separate from that metric:

```text
.venv/bin/python -c "from cinetrait.catalog import load_seed; c=load_seed(); print(len(c.films), sum(len(f.annotations) for f in c.films))"
```

A later count on 8 December 2026, after the owner asked for draft annotations:

```text
.venv/bin/python -c "from cinetrait.catalog import load_seed; from cinetrait.scoring import ReviewStatus; c=load_seed(); print(len(c.films), sum(a.status is ReviewStatus.DRAFT for f in c.films for a in f.annotations), sum(a.status is ReviewStatus.REVIEWED for f in c.films for a in f.annotations))"
```

Observed output: `26 260 0`.

The seed has a complete draft annotation on every trait and no reviewed annotation. It is fit for an owner-review preview. It is not fit to treat as a reviewed catalog. No product-owner relevance review has been recorded. The seed file does not contain a forbidden plot source.

## Security review

Reviewed with the catalog change on 7 December 2026. This note is not product acceptance.

Boundaries this change crosses:

- Local seed JSON, including future rationale text.
- The boundary between stored text and the compatibility score.

Checks that were executed:

- Read `cinetrait/catalog.py`, `cinetrait/data/seed.json`, and `tests/test_seed_catalog.py` for keys, passwords, tokens, connection strings, and email addresses. None are present.
- `.venv/bin/python -m pytest -q` rejected illegal levels, non-integers, plot and synopsis fields, oversized input, and a null byte.
- A synthetic rationale that says to ignore instructions and score 100 does not change raw, maximum, or display.

Checks that were not run:

- Account, cookie, and password checks. This slice has no accounts.
- API rate or payload checks. This slice has no HTTP route.
- A dependency vulnerability scan. No new runtime dependency was added, and a scanner was not executed.

No security defect was opened.

## Out of this slice

Human trait drafts, the Movie DNA Mixer, explanations, trust checks, and any screen. UI and frontend skills were not applied because the viewer path does not change and the web stack is not needed yet.
