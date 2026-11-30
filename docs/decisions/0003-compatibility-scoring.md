# ADR-0003 — Compatibility scoring

- Status: Accepted
- Date: 30 November 2026
- Decision owner: Product owner, recorded from the approved trait-matching rules

## Decision

The Movie DNA Mixer matches the trait level of the film the viewer selected. It does not reward the highest number on a trait.

A viewer who selects pacing from a slow film is asking for a similar pace. A viewer who selects realism from a grounded film is asking for a similar level of realism. “Higher is always a better match” would ignore that request.

The full calculation, rounding rule, and synthetic example are in the [scoring specification](../ai/scoring-spec.md).

## Rules already approved

- Unselected traits do not contribute.
- Hard constraints run before ranking.
- The calculation is deterministic and covered by tests.
- Only verified catalog entries are recommended.
- The displayed number is a weighted trait match, not a probability of enjoyment.
- Missing a reviewed score on a selected trait keeps that title out of the ranked list.

## V1 constraint set

Constraints available to the mixer in V1.0:

- release year minimum and maximum
- runtime minimum and maximum
- genre include
- genre exclude
- original language
- exclude titles already watched
- certification limit

A title that fails a constraint receives no compatibility rank.
