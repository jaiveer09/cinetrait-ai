# ADR-0003 — TMDB display metadata

- Status: Accepted
- Date: 10 December 2026
- Decision owner: Product owner

This record supersedes only the TMDB portion of [ADR-0002](0002-movie-data-boundary.md). It does not replace [0003-compatibility-scoring](0003-compatibility-scoring.md), which keeps that filename.

## Decision

CineTrait AI is a personal, non-commercial side project. TMDB may be used under its free non-commercial API license for display metadata only.

Allowed display fields are the TMDB id, title, year, runtime, genres, top cast, director, and poster images. Poster images are requested from TMDB's image host when a page is viewed. Poster files are not stored in the repository.

The app shows the TMDB logo and this notice: "This product uses the TMDB API but is not endorsed or certified by TMDB."

A cached TMDB record stores `fetched_at` and is refreshed when it is older than six months.

Ranking uses only this project's trait scores and the deterministic formula. TMDB text, including titles and overviews, is not sent to a language model. TMDB data is not embedded and is not an evaluation set.

The API key is read from `TMDB_API_KEY` or `TMDB_READ_ACCESS_TOKEN`. If neither is set, the demo uses the local seed and a placeholder instead of a poster. It does not crash.
