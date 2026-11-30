# ADR-0004 — Technology stack

- Status: Accepted as the preliminary stack
- Date: 30 November 2026

## Decision

Use the following when the feature that needs them is being built. Do not add a technology only because it is on this list.

| Concern | Choice |
| --- | --- |
| Frontend | React and TypeScript |
| Styling | Tailwind CSS |
| Backend | Python and FastAPI |
| Database | PostgreSQL |
| Vector search | pgvector, when natural-language search needs it |
| AI calls | A provider-independent interface |
| Backend tests | pytest |
| Frontend tests | Vitest |
| End-to-end tests | Playwright |
| API checks | Postman, when the API exists |
| Performance | k6, when there is a deployed or stable local target |
| Containers | Docker |
| CI | GitHub Actions |
| Issues | Linear |
| Source control | GitHub |
| Editor | Cursor |

## Deferred

The LLM provider, embedding model, authentication provider, movie-data provider, and host stay undecided until requirements and costs are compared. No paid subscription is authorized.

## First implementation cut

The compatibility function and its tests do not need a database, a web framework, or a model. PostgreSQL arrives with persistent users and catalog queries. pgvector arrives with semantic search. Authentication arrives after the mixer can run locally.

## Cost stance

Local development stays on free tooling. The TMDB commercial plan quoted by TMDB staff at $149 per month is not authorized.
