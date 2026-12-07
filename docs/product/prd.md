# CineTrait AI — V1.0 requirements

Status: approved scope, not yet implemented. Updated 30 November 2026.

## Problem

Viewers can name films they love and still be unable to say which qualities they want again. Genre filters and “more like this” lists collapse those qualities into one similarity number.

## Product outcome

A viewer builds a weighted mix of traits taken from known films, applies constraints, and receives ranked catalog titles with a reproducible score and an explanation grounded in stored attributes.

## Users and constraints

- Movie enthusiasts and casual viewers.
- English-language interface and catalog for V1.0.
- One taste profile per account.
- The mixer can be demonstrated before an account exists. Saving a profile requires an account.
- Personal, non-commercial use: no ads, fees, or paid tiers while the project depends on free data terms.
- Accessibility target: WCAG 2.2 AA for the shipped interface.
- The internal quality dashboard is for development, not for the public audience.

## Global acceptance rules

These apply to every recommendation feature:

- The ranked title exists in the verified catalog.
- The score matches the [scoring specification](../ai/scoring-spec.md) for the same inputs.
- Traits the viewer did not select do not change the score.
- A failed hard constraint removes the title before ranking.
- A missing reviewed value on a selected trait places the title in an insufficient-data group instead of the ranked list.
- The interface calls the number a compatibility score and does not describe it as a probability of enjoyment.
- Unsupported or unverified statements are labeled.

## V1.0 features

### CM-001 Movie DNA Mixer

A viewer selects one or more films, chooses a trait from each, and sets a positive weight. The system ranks catalog titles by the scoring specification.

Acceptance:

- Given the synthetic example in the scoring spec, the displayed score is 88.
- Changing an unselected trait on a candidate does not change the score.
- A constraint match is removed before any rank is assigned.
- Weights do not need to sum to 100. They are normalized by the formula.

### CM-002 Cinematic DNA

The account holds an evolving profile over the same traits. Ratings, explicit preferences, and confirmed post-watch feedback are the inputs. The update rule is specified before it is implemented, and unconfirmed extracted text does not change the profile.

### CM-003 Explainable Compatibility Engine

Each ranked title can show the overall score, the per-trait contribution, reasons tied to stored values, mismatches, relevant catalog fields, and uncertainty when confidence is low or data is missing.

### CM-004 Recommendation Trust Engine

The primary control is retrieval from the catalog. Checks also cover duplicate titles, broken constraints, spoiler-risk text, and malformed model output. A failure is visible. It does not silently become a successful recommendation.

### CM-005 Movie data enrichment

Enrichment adds original trait annotations under [ADR-0005](../decisions/0005-catalog-and-attributes.md). It does not import a third-party plot corpus. An external metadata provider requires its own decision after permission is established.

The first slice is the local seed of titles and years and the annotation validator in [the seed catalog spec](../ai/seed-catalog.md). That file does not yet contain trait levels.

### CM-006 Post-Watch Intelligence

The viewer writes natural-language feedback. The system proposes structured trait changes. The profile updates only after the viewer confirms the proposal.

### CM-007 Natural language movie search

A text query resolves to catalog titles or trait constraints. Results still pass through the catalog and the trust checks. Semantic search waits until pgvector is needed and a permitted text source exists.

### CM-008 Movie discovery and browsing

The viewer can browse the local catalog without running a mix.

### CM-009 Movie details

A title page shows the catalog record, trait levels, review status, and confidence.

### CM-010 Registration and authentication

Accounts support the profile, watchlist, and history. The auth provider is chosen in a later decision. Secrets stay out of the repository.

### CM-011 Watchlist and favorites

A signed-in viewer can save and remove titles.

### CM-012 Viewing history and ratings

A signed-in viewer can record a watch and a rating. Those events are eligible inputs to Cinematic DNA.

### CM-013 Internal AI quality dashboard

Developers can see evaluation results produced by real runs. The dashboard does not display invented metrics.

## Explicitly out of V1.0

CM-014 through CM-021. See the [roadmap](roadmap.md).

## Demo definition of done

A reviewer can mix three traits, read a score that matches the specification, see why the title matched, and see a title withheld by a constraint. That demo can use the local seed. It does not require a live movie API.
