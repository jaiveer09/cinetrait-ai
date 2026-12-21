# CineTrait AI demo

Status: implemented, acceptance review open.
Issue: DAT-93, with the 10 December review fixes and the later cinema-page request.
Parent feature: CM-001.
Build order: this is the mixer prototype. The React application waits for frontend integration.

## Viewer outcome

A person searches or scrolls a movie list, picks films, chooses traits from those films, sets a positive weight on each, and may set one runtime limit. The page lists remaining catalog titles in one of three groups: matches, left out by the runtime limit, or not enough information. Movies picked for the mix do not appear in those groups. The numbers are the scoring module's raw total, maximum, and display score. The page shows the display score.

## Journey

1. Open the local page on Select movies.
2. Search or scroll. Each row shows a poster or placeholder, the name, and the year.
3. Pick one or more movies, then open Mix traits and set traits, weights, and an optional runtime limit.
4. Find matches. Read a ranked movie as a compatibility score. Open "Why this score" for the stored trait breakdown.
5. Confirm a movie outside the runtime limit is left out, with no score.
6. Confirm a movie with a missing reviewed trait is not ranked.
7. Try a sample mix. Fixture Harbor still scores 88. Fixture North, the picked sample title, is absent from the recommendations.

The sample titles are made-up examples. They are not claims about real movies.

## Copy

- A ranked row says "Compatibility score" and the display integer. Raw and maximum stay in the stored result and in tests.
- The score breakdown is behind "Why this score".
- Draft status appears once on the card as "Draft scores, pending owner review."
- Uncertainty is one line.
- A left-out row says it was left out. It is not given a rank or a zero score.
- An insufficient row says it is not ranked.
- The page says the score is a weighted match to the traits the viewer picked and is not a probability of enjoyment.
- The page title and header say CineTrait AI. The subtitle is "Mix your movie DNA".
- Developer labels such as "project seed", "synthetic fixtures", and "Run the specification demo" stay off the page.
- A ranked entry shows the display integer from the server as a large numeral. The page does not divide raw by maximum. That numeral is the compatibility score, not a trait level.

## Acceptance criteria

1. The viewer can select one or more traits, a source film, a positive weight, and one optional runtime limit.
2. Ranked titles use `score_candidate`. The specification candidate returns raw 440, maximum 500, and display 88.
3. An unselected trait does not change that raw score.
4. A title that fails the runtime limit is listed as left out, with no rank and no score.
5. A selected trait with no reviewed level is insufficient data, not a partial score.
6. Proportional weights 8, 7, and 5 produce the same ratio as 40, 35, and 25.
7. Only films in the chosen catalog are returned. An unknown title is an error, not a recommendation.
8. Movies picked for the mix are omitted from the result rows.
9. Without the preview flag, the movie-list mix returns the unpicked films as insufficient data and no display score.
10. The page does not embed the specification score, and the server does not call a movie API.

## States

| State | What the viewer sees |
| --- | --- |
| Ranked | Poster, title, year, the returned display score as a large numeral, one draft stamp when needed, and a collapsed "Why this score" |
| Left out | Poster, title, year, stamp "Left out", no score numeral, and the left-out sentence |
| Insufficient data | Poster, title, year, stamp "Not ranked", no score numeral, and the not-ranked sentence |
| No titles in a group | A sentence that the group is empty |
| Request rejected | The error text, and the previous groups are left as they were until a later success replaces them |

## Visual pattern

The local page is the design artifact. It keeps the hand-made printed look: off-white paper, ink text, one red, a serif for titles, and Courier for labels. Cinema details are a ticket-stub header, film-strip edges, and a velvet page surround. Each step sits in a light tinted block. No font or stylesheet is loaded from a network. No gradient, glow, or glass panel is used. Below 720 pixels the tabs and buttons stack, and the score sits under the title.

## What this slice does not do

It does not draft trait levels for real films. It does not add React, Tailwind, PostgreSQL, or an account.

## Security review

Reviewed with this slice on 7 December 2026. This note is not product acceptance.

Boundaries crossed: the local HTTP body, catalog selection, and text shown from stored titles.

Checks executed:

- `serve` binds `127.0.0.1` only.
- A body over 64,000 bytes is rejected. The pytest command covers that case.
- `catalog` must be `synthetic` or `seed`. An injected title in the JSON does not appear in the result.
- The page prints `statement`, title, and year from the response. The large numeral is the returned `display` integer. The page does not divide raw by maximum, and it does not load a font or script from a CDN.
- Searched `cinetrait/mixer.py`, `cinetrait/demo_server.py`, and `cinetrait/synthetic_catalog.py` for a movie API client. None is present.
- No secrets, emails, or watch history are in the new files.

Checks not run: account and cookie review, a dependency scanner, and a rate limit beyond the body cap. No new runtime dependency was added.

No security defect was opened.

## Data

Planned recommendation-relevance judgments are still unmeasured. They need the product owner.

## Accessibility

Checked on the earlier program page: trait choices are buttons with `aria-pressed`, film and weight controls have visible labels, result groups are headings, and draft, mismatch, removed, and not-ranked states are written out, not conveyed by color alone. The large score numeral is hidden from assistive tech because the statement already speaks the number. `:focus-visible` draws a red outline. `prefers-reduced-motion` straightens the stamp tilt.

Contrast was calculated with the WCAG relative-luminance formula. On 21 December 2026 the new section tints were included: ink on the ticket, mix, ranked, left-out, and held blocks is above 12:1; muted text on those blocks is above 8:1; red on those blocks is above 5.7:1. A full WCAG audit was not performed. A screenshot was not taken; the owner runs this page locally.
