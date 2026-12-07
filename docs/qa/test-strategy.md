# Test strategy

Testing starts with the first function, not after the UI exists.

## Levels

| Level | Tool | First use |
| --- | --- | --- |
| Scoring unit tests | pytest | With the scoring function |
| API tests | pytest, then Postman | When FastAPI exists |
| UI unit tests | Vitest | When React components exist |
| End-to-end | Playwright | When a user flow exists |
| Performance | k6 | When a stable target exists |

## Case types for the scorer

- Positive: the synthetic example scores 88.
- Negative: a title outside the catalog cannot be returned.
- Boundary: levels 0 and 5, a single selected trait, and the smallest positive weight.
- Edge: missing trait data, low confidence, a zero result on one trait, and weights that are proportional but not percentages.

## Algorithm versus catalog

Formula tests use synthetic films. Catalog reviews use real titles and stay labeled draft or reviewed. A passing formula test does not validate a draft annotation.

## Catalog seed

Catalog tests live in `tests/test_seed_catalog.py`. They do not assert a real film's trait level.

- Positive: the default seed loads 20 to 30 identity rows, and a synthetic reviewed row ranks through the scoring module.
- Negative: a level outside 0 through 5, an unknown trait, a plot field, and an unknown id are rejected.
- Boundary: levels 0 and 5, release year 1888 and the current year, and rationale length 1 and 400.
- Edge: an empty annotation list, a partial trait set, low confidence, and rationale text that must not change the score.

## Evidence

A test counts only after the command has been run in this environment. The report includes the command and the result. A test that was not run is listed as not run.

## Regression

Once a golden score exists, later changes re-run that case. Failures become defect-log entries.
