# CineTrait AI

Beyond genres. Beyond recommendations.

CineTrait AI is a personal, non-commercial portfolio project: a cinematic intelligence platform for understanding taste, mixing specific traits from known films, and explaining why a catalog title matches.

The deterministic scoring function is in `cinetrait/scoring.py`. The local seed of film titles and years is in `cinetrait/data/seed.json`, validated by `cinetrait/catalog.py`. Trait levels in the seed are drafts pending owner review. The CineTrait AI demo can preview them and calls the scoring function. Decisions and standards remain the source of product context.

## Read this first

Future work should recover context from the documents, in this order:

1. [Project status](docs/product/status.md)
2. [Decision log](docs/decisions/README.md)
3. [Product requirements](docs/product/prd.md)
4. [Scoring specification](docs/ai/scoring-spec.md)
5. [Initialization plan](docs/engineering/phase-0-initialization.md)
6. [Agent Skills](docs/engineering/agent-skills.md) — Lead Software Engineer, QA, and Product Owner

## Identity

| Item | Value |
| --- | --- |
| Product name | CineTrait AI |
| Repository name | cinetrait-ai |
| Tagline | Beyond genres. Beyond recommendations. |
| Category | Cinematic Intelligence Platform |
| Flagship | Movie DNA Mixer |
| License to operate | Personal, non-commercial portfolio |
| Location | `C:\Users\jaive\OneDrive\Desktop\Career Development\CineTrait-AI` |

The name is finalized. Naming risks were reviewed and accepted. See [ADR-0001](docs/decisions/0001-project-name.md).

## Current boundary

V1.0 features are CM-001 through CM-013. V1.1 and V1.2 stay out of implementation until the product owner approves them.

Movie recommendations for the first scoring work come from original local data. External movie APIs, including TMDB, stay unused until written permission covers the intended use. The seed catalog spec is [docs/ai/seed-catalog.md](docs/ai/seed-catalog.md). The mixer prototype spec is [docs/product/mixer-prototype.md](docs/product/mixer-prototype.md).

## CineTrait AI demo

From the repository root, after the scoring-test install:

```text
.venv/bin/python -m cinetrait.demo_server
```

Open http://127.0.0.1:8765/ . The page opens on Select movies. Search or scroll the list, mix traits, and read ranked matches. Movies picked for the mix stay out of the recommendations. Draft scores stay labeled. "Try a sample mix" uses made-up sample titles. The process binds to loopback only.

To show TMDB posters, set `TMDB_API_KEY` or `TMDB_READ_ACCESS_TOKEN` and refresh the local cache first:

```text
python -m cinetrait.tmdb_sync
python -m cinetrait.demo_server
```

Without a key, the same demo command still runs and uses a poster placeholder. Ranking does not read TMDB fields.

## Scoring tests

From the repository root, with Python 3.11:

```text
py -3 -m venv .venv
.venv\Scripts\python -m pip install -e ".[dev]"
.venv\Scripts\python -m pytest -q
```

Earlier runs reported 20 passed on 30 November 2026, 50 passed on 7 December 2026, and 67 passed later that day. After the CineTrait AI page revision and the draft seed annotations, `.venv/bin/python -m pytest -q` on 8 December 2026 reported 70 passed. Those runs are in [traceability](docs/qa/traceability.md). None of them is the acceptance review.
