"""Pure compatibility score from stored trait levels.

The formula lives in docs/ai/scoring-spec.md. This module does not load a
catalog, call a language model, or fetch movie data.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Sequence

LEVEL_MIN = 0
LEVEL_MAX = 5


class Confidence(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class ReviewStatus(Enum):
    DRAFT = "draft"
    REVIEWED = "reviewed"


class RankStatus(Enum):
    RANKED = "ranked"
    INSUFFICIENT_DATA = "insufficient_data"
    EXCLUDED = "excluded"


class ExclusionReason(Enum):
    CONSTRAINT = "constraint"
    NOT_IN_CATALOG = "not_in_catalog"


def _require_level(value: int, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"{name} must be an integer from 0 through 5")
    if value < LEVEL_MIN or value > LEVEL_MAX:
        raise ValueError(f"{name} must be an integer from 0 through 5")
    return value


def _require_weight(value: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError("weight must be an integer")
    if value < 0:
        raise ValueError("weight must be zero or a positive integer")
    return value


def trait_match(candidate_level: int, source_level: int) -> int:
    """Closeness of two levels. Equal levels score 5. Opposite ends score 0."""
    candidate = _require_level(candidate_level, "candidate level")
    source = _require_level(source_level, "source level")
    return LEVEL_MAX - abs(candidate - source)


def display_score(raw: int, maximum: int) -> int:
    """Nearest integer of raw / maximum * 100, with halves away from zero.

    Python's round() uses ties-to-even, so the tie is resolved with integer
    arithmetic. Raw and maximum are non-negative, which makes away-from-zero
    the same as rounding a tie upward.
    """
    if isinstance(raw, bool) or not isinstance(raw, int):
        raise TypeError("raw must be an integer")
    if isinstance(maximum, bool) or not isinstance(maximum, int):
        raise TypeError("maximum must be an integer")
    if raw < 0 or maximum <= 0:
        raise ValueError("raw must be non-negative and maximum must be positive")
    if raw > maximum:
        raise ValueError("raw cannot exceed maximum")
    quotient, remainder = divmod(raw * 100, maximum)
    if remainder * 2 >= maximum:
        return quotient + 1
    return quotient


@dataclass(frozen=True)
class SelectedTrait:
    """One mix trait. Weight 0 means the trait was not selected."""

    name: str
    source_level: int
    weight: int
    candidate_level: int | None = None
    confidence: Confidence | None = None
    review_status: ReviewStatus | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("trait name is required")
        _require_level(self.source_level, "source level")
        _require_weight(self.weight)
        if self.candidate_level is not None:
            _require_level(self.candidate_level, "candidate level")
        if self.confidence is not None and not isinstance(self.confidence, Confidence):
            raise TypeError("confidence must be a Confidence value")
        if self.review_status is not None and not isinstance(self.review_status, ReviewStatus):
            raise TypeError("review status must be a ReviewStatus value")


@dataclass(frozen=True)
class RuntimeConstraint:
    minimum_minutes: int | None = None
    maximum_minutes: int | None = None

    def __post_init__(self) -> None:
        for label, value in (
            ("minimum runtime", self.minimum_minutes),
            ("maximum runtime", self.maximum_minutes),
        ):
            if value is None:
                continue
            if isinstance(value, bool) or not isinstance(value, int) or value < 0:
                raise ValueError(f"{label} must be a non-negative integer")
        if (
            self.minimum_minutes is not None
            and self.maximum_minutes is not None
            and self.minimum_minutes > self.maximum_minutes
        ):
            raise ValueError("minimum runtime cannot exceed maximum runtime")

    def allows(self, runtime_minutes: int | None) -> bool:
        if self.minimum_minutes is None and self.maximum_minutes is None:
            return True
        if runtime_minutes is None:
            return False
        if isinstance(runtime_minutes, bool) or not isinstance(runtime_minutes, int):
            raise TypeError("runtime must be an integer number of minutes")
        if runtime_minutes < 0:
            raise ValueError("runtime must be a non-negative integer")
        if self.minimum_minutes is not None and runtime_minutes < self.minimum_minutes:
            return False
        if self.maximum_minutes is not None and runtime_minutes > self.maximum_minutes:
            return False
        return True


@dataclass(frozen=True)
class Score:
    raw: int
    maximum: int
    display: int


@dataclass(frozen=True)
class ScoringOutcome:
    status: RankStatus
    score: Score | None
    reason: ExclusionReason | None = None


def _selected(traits: Sequence[SelectedTrait]) -> list[SelectedTrait]:
    names: set[str] = set()
    selected: list[SelectedTrait] = []
    for trait in traits:
        if trait.name in names:
            raise ValueError(f"trait {trait.name} is listed more than once")
        names.add(trait.name)
        if trait.weight > 0:
            selected.append(trait)
    if not selected:
        raise ValueError("at least one trait must be selected")
    return selected


def _usable(trait: SelectedTrait, *, preview_drafts: bool = False) -> bool:
    if trait.candidate_level is None:
        return False
    if trait.confidence not in (Confidence.MEDIUM, Confidence.HIGH):
        return False
    if trait.review_status is ReviewStatus.REVIEWED:
        return True
    return preview_drafts and trait.review_status is ReviewStatus.DRAFT


def score_candidate(
    traits: Sequence[SelectedTrait],
    *,
    runtime_minutes: int | None = None,
    runtime_constraint: RuntimeConstraint | None = None,
    in_catalog: bool = True,
    preview_drafts: bool = False,
) -> ScoringOutcome:
    """Rank one candidate, or refuse a rank when the title is ineligible.

    Hard exclusions run before the formula. A selected trait with no reviewed
    level, or with low confidence, produces insufficient data and no partial
    score. Weight 0 is ignored, including when that trait has no observation.

    preview_drafts lets a medium or high draft supply its level for an
    owner-review preview. The default remains to withhold drafts.
    """
    selected = _selected(traits)
    if not in_catalog:
        return ScoringOutcome(RankStatus.EXCLUDED, None, ExclusionReason.NOT_IN_CATALOG)
    if runtime_constraint is not None and not runtime_constraint.allows(runtime_minutes):
        return ScoringOutcome(RankStatus.EXCLUDED, None, ExclusionReason.CONSTRAINT)
    if any(not _usable(trait, preview_drafts=preview_drafts) for trait in selected):
        return ScoringOutcome(RankStatus.INSUFFICIENT_DATA, None, None)

    raw = 0
    weight_total = 0
    for trait in selected:
        assert trait.candidate_level is not None
        raw += trait.weight * trait_match(trait.candidate_level, trait.source_level)
        weight_total += trait.weight
    maximum = weight_total * LEVEL_MAX
    return ScoringOutcome(
        RankStatus.RANKED,
        Score(raw=raw, maximum=maximum, display=display_score(raw, maximum)),
        None,
    )
