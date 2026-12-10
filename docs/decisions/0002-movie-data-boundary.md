# ADR-0002 — Movie-data boundary

- Status: Accepted
- Date: 30 November 2026
- Decision owner: Product owner

## Supersession

On 10 December 2026 the product owner allowed TMDB display metadata for this personal, non-commercial project. That part of this record is superseded by [0003-tmdb-display-metadata](0003-tmdb-display-metadata.md). Trait scores stay original. TMDB text is not sent to a model, embedded, or used as an evaluation set. The decision text below is the original record.

## Decision

The first compatibility engine uses original, locally maintained data. No external movie API is required for that work.

TMDB is not integrated. TMDB content is not used for prompts, embeddings, training, evaluation, or catalog text until written permission covers that specific use. Keeping factual metadata separate from AI processing is not treated as proof of compliance.

## What the scorer may use now

- Synthetic films in automated tests, with hand-calculated expected scores.
- A local seed of real film titles and years, which are identifying facts.
- Trait scores, definitions, and rationales written for this project, each with a review status.

Plot summaries, reviews, and posters from TMDB, IMDb, OMDb, Wikipedia, or Trakt are not copied into the repository.

## Sources considered

Compared from official pages on 30 November 2026.

| Source | Constraint that matters here | V1 decision |
| --- | --- | --- |
| Original project data | This project owns the annotations. | Use for the scorer and tests. |
| TMDB | Written terms restrict use in connection with an AI application, limit cache to six months, and require attribution. A staff reply on 31 March 2026 stated a commercial plan of $149 per month under $1 million in revenue. A 14 October 2026 staff reply about a different non-commercial app did not approve prompts, embeddings, or evaluation sets. | Wait for written answers. |
| Wikidata | Structured data is CC0. Other Wikimedia text is CC BY-SA 4.0. | Leading later candidate for ids, titles, years, and directors. Article prose and posters stay out until a separate decision. |
| IMDb non-commercial datasets | Personal use, and the data must not be republished as an online movie database. | Do not put these files in the repo. |
| OMDb | Public legal terms restrict indexing, archiving, derivative works, and commercial use. A daily quota was not verified. | Do not use as the catalog of record. |
| MovieLens | Research use, with citation, and no commercial use without permission. | Not a source of these cinematic traits. |
| Trakt | In-app recommendations are allowed. Catalog mirroring and dataset redistribution are not. Upstream description rights were not verified. | Not a catalog to copy. |
| TVmaze | CC BY-SA and television-focused. | Out of scope. |

No paid data plan is authorized.

## Draft clarification, unsent

The following can be sent to TMDB API support if a display catalog is needed. It has not been sent.

> Subject: Non-commercial portfolio app — please confirm which TMDB uses are allowed
>
> Hello TMDB API team,
>
> I am building a free, non-commercial student portfolio web application. It will have no ads, fees, paid tiers, or other revenue. I have not enabled a TMDB API key.
>
> I have read the API Terms of Use, including the restriction on using TMDB APIs or TMDB content in connection with a machine-learning or AI application, the six-month caching limit, the attribution requirements, and the commercial-use section.
>
> Could you confirm, yes or no, whether the free non-commercial license allows each of these:
>
> 1. Displaying factual TMDB metadata, such as id, title, year, runtime, genres, cast, and poster images, with the required attribution and with cached records refreshed within six months.
> 2. Storing original cinematic trait scores that my project creates, joined only by TMDB id.
> 3. Ranking those catalog titles with a deterministic formula that uses only those original scores, while TMDB data is used for display.
> 4. Sending TMDB title or overview text to a large language model so it can explain that deterministic result.
> 5. Creating embeddings from TMDB overviews or other TMDB text for search.
> 6. Using TMDB text in a test or evaluation set.
>
> I will not train or fine-tune a model on TMDB content. If any item above requires the commercial plan, please say so. I will not use the free key for a use you consider commercial.
>
> Thank you.

## Consequences

Local scoring, tests, and a small original seed can proceed at no API cost. Posters, large-catalog search, and metadata-accuracy evaluation wait on a permitted source.
