# Compatibility scoring specification

Status: accepted for implementation. See [ADR-0003](../decisions/0003-compatibility-scoring.md).

## Inputs

For one mix:

- One or more selected traits.
- For each selected trait, a source level `s` from 0 through 5, taken from the chosen film, and a positive integer weight.
- For each candidate, a level `c` from 0 through 5 on every selected trait, plus review status and confidence.
- Zero or more hard constraints.

Unselected traits are omitted. A weight of zero means the trait was not selected.

## Per-trait match

```text
trait_match = 5 - abs(c - s)
```

`trait_match` is an integer from 0 through 5. Equal levels score 5. Levels at opposite ends score 0.

## Overall score

```text
raw = sum(weight * trait_match)
maximum = sum(weight) * 5
ratio = raw / maximum
display = nearest integer of (ratio * 100), halves away from zero
```

Tests compare `raw` and `maximum`, not only the displayed integer.

The display value is the compatibility score. Copy around it says it is a weighted match to the selected trait levels on this rubric.

## Eligibility

Apply hard constraints first. A failing title is not scored.

If a selected trait has no reviewed value, or its confidence is low, the title is not ranked. It is reported as insufficient data.

## Synthetic example

These films are fixtures, not judgments about real movies.

Selected mix:

| Trait | Source level | Weight |
| --- | --- | --- |
| Narrative complexity | 5 | 40 |
| Emotional depth | 5 | 35 |
| Psychological tension | 4 | 25 |

Candidate levels: complexity 5, emotional depth 4, psychological tension 5.

| Trait | Absolute difference | Trait match | Weight × match |
| --- | --- | --- | --- |
| Narrative complexity | 0 | 5 | 200 |
| Emotional depth | 1 | 4 | 140 |
| Psychological tension | 1 | 4 | 100 |

`raw = 440`. `maximum = 500`. Display score = 88.

The same candidate with any humor level still scores 88, because humor was not selected.

A candidate with complexity 0 against source 5 has trait match 0 on that trait.

## Required automated cases

- The synthetic example returns raw 440, maximum 500, and display 88.
- An unselected trait does not change `raw`.
- Opposite levels on one trait contribute 0 for that trait.
- A failed runtime constraint yields no rank.
- A missing selected trait yields insufficient data, not a partial score.
- Weights 40, 35, and 25 produce the same ratio as weights 8, 7, and 5.
