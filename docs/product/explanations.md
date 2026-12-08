# Explainable compatibility

Status: implemented, acceptance review open.
Issue: DAT-80. Feature: CM-003.

A ranked title shows the overall score and one line per selected trait. Each line cites the stored source level, the stored level on that title, the trait match from the scoring module, and the weight's contribution. The contributions add up to the raw score. An unselected trait is omitted.

A mismatch is a selected trait whose levels differ. The card says "Mismatch" and still shows the stored levels. It is not a second score.

Draft and medium-confidence values stay visible as uncertainty. A draft line says the level is pending owner review. Low confidence, a missing level, or a draft that is not being previewed removes the rank and does not show a partial contribution. A title removed by a runtime limit has no trait breakdown.

The page prints those sentences. It does not calculate them.

## Acceptance criteria

1. Fixture Harbor's three contributions are 200, 140, and 100, and they sum to raw 440.
2. Emotional depth on that title is marked a mismatch because the stored levels differ.
3. Humor is absent from the explanation when it was not selected.
4. Fixture Gale and Fixture Drift have no contribution lines and no raw score.
5. A seed preview explanation uses the stored draft rationale and says the level is a draft.
6. The page does not contain the scoring formula.
