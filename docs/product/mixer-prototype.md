# Movie DNA Mixer prototype

Status: implemented, acceptance review open.
Issue: DAT-93. Parent feature: CM-001.
Build order: this is the mixer prototype. The React application waits for frontend integration.

## Viewer outcome

A person chooses traits from catalog films, sets a positive weight on each, and may set one runtime limit. The page lists every catalog title in one of three groups: ranked, removed by the constraint, or insufficient data. The numbers are the scoring module's raw total, maximum, and display score.

## Journey

1. Open the local page.
2. The specification demo is selected: three traits from Fixture North, weights 40, 35, and 25, runtime 90 to 140 minutes.
3. Read Fixture Harbor as compatibility score 88, weighted match 440 of 500.
4. Read Fixture Gale under removed titles. It has no score.
5. Read Fixture Drift under insufficient data. It has no score.
6. Switch to the project seed with the same three-trait shape, and no runtime limit. Every seed title is insufficient data, because no trait level has been drafted.

The synthetic titles are fixtures. They are labeled as fixtures. They are not claims about real films.

## Copy

- A ranked row says "Compatibility score" and "Weighted match", and shows raw and maximum.
- A removed row says it was removed before ranking. It is not given a rank or a zero score.
- An insufficient row says it is not ranked.
- The page says the score is a weighted match on rubric 0.1 and is not a probability of enjoyment.
- Pacing and realism stay ordinary traits. The prototype does not draw them as bars where a higher value is a better film.

## Acceptance criteria

1. The viewer can select one or more traits, a source film, a positive weight, and one optional runtime limit.
2. Ranked titles use `score_candidate`. The specification candidate returns raw 440, maximum 500, and display 88.
3. An unselected trait does not change that raw score.
4. A title that fails the runtime limit is listed as removed, with no rank and no score.
5. A selected trait with no reviewed level is insufficient data, not a partial score.
6. Proportional weights 8, 7, and 5 produce the same ratio as 40, 35, and 25.
7. Only films in the chosen catalog are returned. An unknown title is an error, not a recommendation.
8. The project seed mix returns all 26 films as insufficient data and no display score.
9. The page does not embed the specification score, and the server does not call a movie API.

## States

| State | What the viewer sees |
| --- | --- |
| Ranked | Rank number, title, year, compatibility score, raw, and maximum |
| Removed | Em dash instead of a rank, and the removal sentence |
| Insufficient data | Em dash instead of a rank, and the not-ranked sentence |
| No titles in a group | A sentence that the group is empty |
| Request rejected | The error text, and the previous groups are left as they were until a later success replaces them |

## What this slice does not do

It does not draft trait levels for real films. It does not add React, Tailwind, PostgreSQL, or an account. It does not explain each trait's contribution. That is CM-003.

## Security review

Reviewed with this slice on 7 December 2026. This note is not product acceptance.

Boundaries crossed: the local HTTP body, catalog selection, and text shown from stored titles.

Checks executed:

- `serve` binds `127.0.0.1` only.
- A body over 64,000 bytes is rejected. The pytest command covers that case.
- `catalog` must be `synthetic` or `seed`. An injected title in the JSON does not appear in the result.
- The page prints `statement`, title, and year from the response. It does not calculate a score.
- Searched `cinetrait/mixer.py`, `cinetrait/demo_server.py`, and `cinetrait/synthetic_catalog.py` for a movie API client. None is present.
- No secrets, emails, or watch history are in the new files.

Checks not run: account and cookie review, a dependency scanner, and a rate limit beyond the body cap. No new runtime dependency was added.

No security defect was opened.

## Data

Planned recommendation-relevance judgments are still unmeasured. They need the product owner.

Measured on 7 December 2026, separate from relevance:

```text
.venv/bin/python -c "from cinetrait.catalog import load_seed; from cinetrait.mixer import TraitChoice, run_mix; result = run_mix(load_seed(), (TraitChoice('narrative complexity', 'casablanca', 40), TraitChoice('emotional depth', 'the-godfather', 35), TraitChoice('psychological tension', 'psycho', 25))); print(len(result.rows), sum(row.display is not None for row in result.rows))"
```

Observed output: `26 0`.

The seed mix is not fit for ranking. Zero display scores means the titles were withheld, not that they matched at zero.

## Accessibility

Checked on the prototype page: every control is a native control with a visible text label, the result groups are headings, and status is written in words rather than color alone. Text is `#1a1a1a` on `#f7f4ef`, and the buttons are `#f7f4ef` on `#1a1a1a`. A contrast tool was not run. A full WCAG audit was not performed.
