# AI evaluation methodology

Status: method only. No metric on this page has been measured. A number is added only after a recorded run.

## What will be measured

| Question | Method | Current result |
| --- | --- | --- |
| Ranking correctness | Synthetic fixtures with expected raw scores in the scoring spec | Not run. No implementation yet. |
| Constraint compliance | Cases that must be removed before ranking | Not run. |
| Metadata accuracy | Compare displayed facts with the permitted source | Blocked until a source is permitted. |
| Unsupported claims | Sample explanations and mark claims that lack a stored field | Not run. |
| Hallucinated titles | Count titles in model output that are absent from the catalog | Not run. The design target is zero, because ranking reads the catalog. |
| Spoiler leakage | A labeled set of safe and unsafe blurbs, reviewed by a person | Not run. The spoiler rubric is not written yet. |
| Recommendation relevance | Product-owner judgments on a fixed mix, recorded per title | Not run. |
| API latency | Timed runs of a named build and dataset | Not run. |
| Inference cost | Provider invoice or token log for a named run | Not run. No provider is selected. |

## Rules

- Report the date, dataset version, rubric version, and command.
- Keep failures in the result. Do not replace a failed run with an estimate.
- Separate algorithm tests from catalog-truth reviews. A correct formula can still sit on a draft trait score.
- The quality dashboard may show only rows produced by this method.
