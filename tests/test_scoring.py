"""Synthetic tests for the compatibility formula. These are not film judgments."""

from fractions import Fraction

import pytest

from cinetrait.scoring import (
    Confidence,
    ExclusionReason,
    RankStatus,
    ReviewStatus,
    RuntimeConstraint,
    SelectedTrait,
    display_score,
    score_candidate,
    trait_match,
)


def reviewed(name, source, weight, candidate, confidence=Confidence.HIGH):
    return SelectedTrait(
        name,
        source,
        weight,
        candidate,
        confidence,
        ReviewStatus.REVIEWED,
    )


def fixture(weights=(40, 35, 25), humor=None):
    traits = [
        reviewed("narrative complexity", 5, weights[0], 5),
        reviewed("emotional depth", 5, weights[1], 4),
        reviewed("psychological tension", 4, weights[2], 5, Confidence.MEDIUM),
    ]
    if humor is not None:
        traits.append(
            SelectedTrait("humor", 1, 0, humor, Confidence.LOW, ReviewStatus.DRAFT)
        )
    return traits


def test_synthetic_fixture_returns_440_500_and_88():
    outcome = score_candidate(fixture())
    assert outcome.status is RankStatus.RANKED
    assert outcome.score is not None
    assert outcome.score.raw == 440
    assert outcome.score.maximum == 500
    assert outcome.score.display == 88


def test_same_inputs_are_reproducible():
    first = score_candidate(fixture())
    second = score_candidate(fixture())
    assert first == second


def test_unselected_trait_does_not_change_raw():
    baseline = score_candidate(fixture())
    with_low_humor = score_candidate(fixture(humor=0))
    with_high_humor = score_candidate(fixture(humor=5))
    assert baseline.score.raw == with_low_humor.score.raw == with_high_humor.score.raw == 440
    assert with_low_humor.score.maximum == 500


def test_opposite_levels_contribute_zero():
    assert trait_match(0, 5) == 0
    assert trait_match(5, 0) == 0
    outcome = score_candidate([reviewed("narrative complexity", 5, 40, 0)])
    assert outcome.score.raw == 0
    assert outcome.score.maximum == 200
    assert outcome.score.display == 0


def test_equal_levels_score_five_and_display_100():
    assert trait_match(0, 0) == 5
    assert trait_match(5, 5) == 5
    outcome = score_candidate([reviewed("pacing", 0, 1, 0)])
    assert outcome.score.raw == 5
    assert outcome.score.maximum == 5
    assert outcome.score.display == 100


def test_failed_runtime_constraint_yields_no_rank():
    bounds = RuntimeConstraint(minimum_minutes=90, maximum_minutes=120)
    outcome = score_candidate(fixture(), runtime_minutes=89, runtime_constraint=bounds)
    assert outcome.status is RankStatus.EXCLUDED
    assert outcome.reason is ExclusionReason.CONSTRAINT
    assert outcome.score is None


def test_runtime_boundaries_are_inclusive():
    bounds = RuntimeConstraint(minimum_minutes=90, maximum_minutes=120)
    assert score_candidate(fixture(), runtime_minutes=90, runtime_constraint=bounds).status is RankStatus.RANKED
    assert score_candidate(fixture(), runtime_minutes=120, runtime_constraint=bounds).status is RankStatus.RANKED
    above = score_candidate(fixture(), runtime_minutes=121, runtime_constraint=bounds)
    assert above.status is RankStatus.EXCLUDED
    assert above.score is None


def test_missing_runtime_fails_a_runtime_constraint():
    outcome = score_candidate(
        fixture(),
        runtime_minutes=None,
        runtime_constraint=RuntimeConstraint(maximum_minutes=120),
    )
    assert outcome.status is RankStatus.EXCLUDED
    assert outcome.score is None


def test_constraint_is_applied_before_missing_trait_data():
    traits = [
        reviewed("narrative complexity", 5, 40, 5),
        SelectedTrait("emotional depth", 5, 35, None, None, None),
    ]
    outcome = score_candidate(
        traits,
        runtime_minutes=10,
        runtime_constraint=RuntimeConstraint(minimum_minutes=90),
    )
    assert outcome.status is RankStatus.EXCLUDED
    assert outcome.score is None


def test_missing_selected_trait_is_insufficient_data_not_a_partial_score():
    traits = [
        reviewed("narrative complexity", 5, 40, 5),
        reviewed("emotional depth", 5, 35, 4),
        SelectedTrait("psychological tension", 4, 25, None, Confidence.HIGH, ReviewStatus.REVIEWED),
    ]
    outcome = score_candidate(traits)
    assert outcome.status is RankStatus.INSUFFICIENT_DATA
    assert outcome.score is None


@pytest.mark.parametrize(
    "trait",
    [
        SelectedTrait("emotional depth", 5, 35, 4, Confidence.LOW, ReviewStatus.REVIEWED),
        SelectedTrait("emotional depth", 5, 35, 4, Confidence.HIGH, ReviewStatus.DRAFT),
        SelectedTrait("emotional depth", 5, 35, 4, None, ReviewStatus.REVIEWED),
        SelectedTrait("emotional depth", 5, 35, None, Confidence.HIGH, ReviewStatus.REVIEWED),
    ],
)
def test_unusable_selected_trait_removes_the_rank(trait):
    outcome = score_candidate([reviewed("narrative complexity", 5, 40, 5), trait])
    assert outcome.status is RankStatus.INSUFFICIENT_DATA
    assert outcome.score is None


def test_medium_and_high_confidence_can_rank():
    traits = [
        reviewed("narrative complexity", 5, 8, 5, Confidence.MEDIUM),
        reviewed("emotional depth", 5, 7, 4, Confidence.HIGH),
    ]
    outcome = score_candidate(traits)
    assert outcome.status is RankStatus.RANKED
    assert outcome.score.raw == 8 * 5 + 7 * 4


def test_proportional_weights_share_a_ratio():
    broad = score_candidate(fixture((40, 35, 25)))
    narrow = score_candidate(fixture((8, 7, 5)))
    assert (broad.score.raw, broad.score.maximum, broad.score.display) == (440, 500, 88)
    assert (narrow.score.raw, narrow.score.maximum, narrow.score.display) == (88, 100, 88)
    assert Fraction(broad.score.raw, broad.score.maximum) == Fraction(narrow.score.raw, narrow.score.maximum)


def test_half_percentages_round_away_from_zero():
    half_percent = score_candidate(
        [
            reviewed("narrative complexity", 5, 39, 0),
            reviewed("emotional depth", 5, 1, 1),
        ]
    )
    two_and_a_half = score_candidate(
        [
            reviewed("narrative complexity", 5, 35, 0),
            reviewed("emotional depth", 5, 5, 1),
        ]
    )
    assert half_percent.score.raw == 1
    assert half_percent.score.maximum == 200
    assert half_percent.score.display == 1
    assert two_and_a_half.score.raw == 5
    assert two_and_a_half.score.maximum == 200
    assert two_and_a_half.score.display == 3
    assert display_score(440, 500) == 88
    assert display_score(0, 5) == 0
    assert display_score(5, 5) == 100


def test_title_outside_the_catalog_is_not_ranked():
    outcome = score_candidate(fixture(), in_catalog=False)
    assert outcome.status is RankStatus.EXCLUDED
    assert outcome.reason is ExclusionReason.NOT_IN_CATALOG
    assert outcome.score is None


def test_levels_outside_zero_through_five_are_rejected():
    with pytest.raises(ValueError):
        trait_match(6, 5)
    with pytest.raises(ValueError):
        trait_match(-1, 0)
    with pytest.raises(TypeError):
        trait_match(True, 1)


def test_invalid_mix_inputs_are_rejected():
    with pytest.raises(ValueError):
        score_candidate([])
    with pytest.raises(ValueError):
        score_candidate([reviewed("humor", 3, 0, 3)])
    with pytest.raises(ValueError):
        score_candidate(
            [reviewed("pacing", 2, 1, 2), reviewed("pacing", 4, 1, 4)]
        )
    with pytest.raises(ValueError):
        SelectedTrait("pacing", 2, -1, 2)
    with pytest.raises(ValueError):
        RuntimeConstraint(minimum_minutes=120, maximum_minutes=90)
