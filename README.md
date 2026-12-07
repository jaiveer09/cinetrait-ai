# CineTrait AI

Beyond genres. Beyond recommendations.

CineTrait AI is a personal, non-commercial portfolio project: a cinematic intelligence platform for understanding taste, mixing specific traits from known films, and explaining why a catalog title matches.

The deterministic scoring function is in `cinetrait/scoring.py`. The local seed of film titles and years is in `cinetrait/data/seed.json`, validated by `cinetrait/catalog.py`. Trait levels are not filled yet. Decisions and standards remain the source of product context.

## Read this first

Future work should recover context from the documents, in this order:

1. [Project status](docs/product/status.md)
2. [Decision log](docs/decisions/README.md)
3. [Product requirements](docs/product/prd.md)
4. [Scoring specification](docs/ai/scoring-spec.md)
5. [Initialization plan](docs/engineering/phase-0-initialization.md)
6. [Agent Skills](docs/engineering/agent-skills.md)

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

Movie recommendations for the first scoring work come from original local data. External movie APIs, including TMDB, stay unused until written permission covers the intended use. The seed catalog spec is [docs/ai/seed-catalog.md](docs/ai/seed-catalog.md).

## Scoring tests

From the repository root, with Python 3.11:

```text
py -3 -m venv .venv
.venv\Scripts\python -m pip install -e ".[dev]"
.venv\Scripts\python -m pytest -q
```

The last run, on 7 December 2026, used `.venv/bin/python -m pytest -q` and reported 50 passed. The 30 November 2026 run reported 20 passed. Both runs are recorded in [traceability](docs/qa/traceability.md). Neither run is the acceptance review.
