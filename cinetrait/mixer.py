"""Run one trait mix against a catalog.

The compatibility numbers come from cinetrait.scoring. This module chooses
catalog rows, applies one runtime limit, and refuses a rank when a selected
trait has no reviewed level. It does not call a movie API.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping, Sequence

from cinetrait.catalog import RUBRIC_TRAITS, Catalog, CatalogError, Film
from cinetrait.scoring import (
    Confidence,
    ExclusionReason,
    RankStatus,
    ReviewStatus,
    RuntimeConstraint,
    SelectedTrait,
    score_candidate,
)


class MixError(ValueError):
    """The mix cannot be run. No title was recommended."""


@dataclass(frozen=True)
class TraitChoice:
    """One selected trait, taken from a catalog film, with a positive weight."""

    trait: str
    source_film_id: str
    weight: int

    def __post_init__(self) -> None:
        if not isinstance(self.trait, str) or self.trait not in RUBRIC_TRAITS:
            raise MixError("unknown trait")
        if not isinstance(self.source_film_id, str) or not self.source_film_id.strip():
            raise MixError("source film is required")
        if isinstance(self.weight, bool) or not isinstance(self.weight, int) or self.weight <= 0:
            raise MixError("weight must be a positive integer")


@dataclass(frozen=True)
class MixRow:
    film_id: str
    title: str
    year: int
    status: RankStatus
    rank: int | None
    raw: int | None
    maximum: int | None
    display: int | None
    reason: str | None
    statement: str
    draft_preview: bool = False


@dataclass(frozen=True)
class MixResult:
    rows: tuple[MixRow, ...]
    notice: str


_SCORE_NOTICE = (
    "The compatibility score is a weighted match to the selected trait levels "
    "on rubric 0.1. It is not a probability of enjoyment."
)


def specification_choices() -> tuple[TraitChoice, ...]:
    """The three-trait mix from the scoring specification."""
    return (
        TraitChoice("narrative complexity", "fixture-north", 40),
        TraitChoice("emotional depth", "fixture-north", 35),
        TraitChoice("psychological tension", "fixture-north", 25),
    )


def specification_limits() -> tuple[int, int]:
    """Runtime window that keeps Harbor and removes Gale."""
    return (90, 140)


def run_mix(
    catalog: Catalog,
    choices: Sequence[TraitChoice],
    *,
    minimum_minutes: int | None = None,
    maximum_minutes: int | None = None,
    runtime_minutes: Mapping[str, int | None] | None = None,
    notice: str | None = None,
    preview_drafts: bool = False,
) -> MixResult:
    """Rank catalog films for one mix, or withhold a rank.

    Candidates are the films already in `catalog`. An unknown source film is
    an error, not a new title. A selected trait with no reviewed source level
    withholds every rank. No partial score is returned. preview_drafts uses
    draft levels for an owner-review preview and marks those rows.
    """
    selected = _choices(choices)
    constraint = _constraint(minimum_minutes, maximum_minutes)
    runtimes = runtime_minutes or {}
    sources = _source_levels(catalog, selected, preview_drafts=preview_drafts)
    source_is_draft = _sources_are_draft(catalog, selected)
    if any(level is None for level in sources.values()):
        rows = tuple(
            _unranked(film, "source_unreviewed", runtime_missing=film.film_id not in runtimes or runtimes[film.film_id] is None)
            for film in catalog.films
        )
        return MixResult(_ordered(rows), notice or _SCORE_NOTICE)

    built: list[MixRow] = []
    for film in catalog.films:
        runtime = runtimes.get(film.film_id)
        traits = [
            SelectedTrait(
                choice.trait,
                sources[choice.trait],
                choice.weight,
                *_observation(film, choice.trait),
            )
            for choice in selected
        ]
        outcome = score_candidate(
            traits,
            runtime_minutes=runtime,
            runtime_constraint=constraint,
            in_catalog=True,
            preview_drafts=preview_drafts,
        )
        draft_row = preview_drafts and (source_is_draft or _candidate_is_draft(film, selected))
        built.append(
            _from_outcome(
                film,
                outcome.status,
                outcome.score,
                outcome.reason,
                runtime is None,
                draft_preview=draft_row and outcome.status is RankStatus.RANKED,
            )
        )
    return MixResult(_ordered(tuple(built)), notice or _SCORE_NOTICE)


def _choices(choices: Sequence[TraitChoice]) -> tuple[TraitChoice, ...]:
    if not choices:
        raise MixError("at least one trait must be selected")
    seen: set[str] = set()
    selected: list[TraitChoice] = []
    for choice in choices:
        if not isinstance(choice, TraitChoice):
            raise MixError("each choice must name a trait, a source film, and a weight")
        if choice.trait in seen:
            raise MixError(f"duplicate trait {choice.trait}")
        seen.add(choice.trait)
        selected.append(choice)
    return tuple(selected)


def _constraint(minimum: int | None, maximum: int | None) -> RuntimeConstraint | None:
    if minimum is None and maximum is None:
        return None
    try:
        return RuntimeConstraint(minimum_minutes=minimum, maximum_minutes=maximum)
    except ValueError as exc:
        raise MixError(str(exc)) from exc


def _source_levels(
    catalog: Catalog,
    choices: Sequence[TraitChoice],
    *,
    preview_drafts: bool,
) -> dict[str, int | None]:
    levels: dict[str, int | None] = {}
    for choice in choices:
        try:
            film = catalog.get(choice.source_film_id)
        except CatalogError as exc:
            raise MixError(f"unknown film {choice.source_film_id}") from exc
        levels[choice.trait] = _usable_level(film, choice.trait, preview_drafts=preview_drafts)
    return levels


def _usable_level(film: Film, trait: str, *, preview_drafts: bool) -> int | None:
    for annotation in film.annotations:
        if annotation.trait != trait:
            continue
        if annotation.confidence not in (Confidence.MEDIUM, Confidence.HIGH):
            return None
        if annotation.status is ReviewStatus.REVIEWED:
            return annotation.level
        if preview_drafts and annotation.status is ReviewStatus.DRAFT:
            return annotation.level
        return None
    return None


def _sources_are_draft(catalog: Catalog, choices: Sequence[TraitChoice]) -> bool:
    for choice in choices:
        film = catalog.get(choice.source_film_id)
        if _status(film, choice.trait) is ReviewStatus.DRAFT:
            return True
    return False


def _candidate_is_draft(film: Film, choices: Sequence[TraitChoice]) -> bool:
    return any(_status(film, choice.trait) is ReviewStatus.DRAFT for choice in choices)


def _status(film: Film, trait: str) -> ReviewStatus | None:
    for annotation in film.annotations:
        if annotation.trait == trait:
            return annotation.status
    return None


def _observation(film: Film, trait: str) -> tuple[int | None, Confidence | None, ReviewStatus | None]:
    for annotation in film.annotations:
        if annotation.trait == trait:
            return annotation.level, annotation.confidence, annotation.status
    return None, None, None


def _from_outcome(
    film: Film,
    status: RankStatus,
    score,
    reason,
    runtime_missing: bool,
    *,
    draft_preview: bool,
) -> MixRow:
    if status is RankStatus.RANKED and score is not None:
        row = MixRow(
            film.film_id,
            film.title,
            film.year,
            RankStatus.RANKED,
            None,
            score.raw,
            score.maximum,
            score.display,
            None,
            "",
        )
        return MixRow(
            row.film_id,
            row.title,
            row.year,
            row.status,
            row.rank,
            row.raw,
            row.maximum,
            row.display,
            row.reason,
            _statement(row, runtime_missing, draft_preview=draft_preview),
            draft_preview,
        )
    if status is RankStatus.EXCLUDED:
        exclusion = "constraint" if reason is ExclusionReason.CONSTRAINT else "excluded"
        row = MixRow(
            film.film_id,
            film.title,
            film.year,
            RankStatus.EXCLUDED,
            None,
            None,
            None,
            None,
            exclusion,
            "",
        )
        return MixRow(
            row.film_id,
            row.title,
            row.year,
            row.status,
            row.rank,
            row.raw,
            row.maximum,
            row.display,
            row.reason,
            _statement(row, runtime_missing, draft_preview=False),
        )
    row = MixRow(
        film.film_id,
        film.title,
        film.year,
        RankStatus.INSUFFICIENT_DATA,
        None,
        None,
        None,
        None,
        "insufficient_data",
        "",
    )
    return MixRow(
        row.film_id,
        row.title,
        row.year,
        row.status,
        row.rank,
        row.raw,
        row.maximum,
        row.display,
        row.reason,
        _statement(row, runtime_missing, draft_preview=False),
    )


def _unranked(film: Film, reason: str, *, runtime_missing: bool) -> MixRow:
    row = MixRow(
        film.film_id,
        film.title,
        film.year,
        RankStatus.INSUFFICIENT_DATA,
        None,
        None,
        None,
        None,
        reason,
        "",
    )
    return MixRow(
        row.film_id,
        row.title,
        row.year,
        row.status,
        row.rank,
        row.raw,
        row.maximum,
        row.display,
        row.reason,
        _statement(row, runtime_missing, draft_preview=False),
    )


def _statement(row: MixRow, runtime_missing: bool, *, draft_preview: bool) -> str:
    if row.status is RankStatus.RANKED:
        score = (
            f"Compatibility score {row.display}. "
            f"Weighted match {row.raw} of {row.maximum}."
        )
        if draft_preview:
            return f"Draft score, pending owner review. {score}"
        return score
    if row.status is RankStatus.EXCLUDED:
        if runtime_missing:
            return (
                "Removed before ranking because a runtime limit was set "
                "and this title has no stored runtime."
            )
        return "Removed before ranking because the runtime limit was not met."
    if row.reason == "source_unreviewed":
        return "Not ranked. A selected film has no reviewed level for a chosen trait."
    return "Not ranked. A selected trait has no reviewed level on this title."


def _ordered(rows: tuple[MixRow, ...]) -> tuple[MixRow, ...]:
    ranked = [row for row in rows if row.status is RankStatus.RANKED]
    excluded = [row for row in rows if row.status is RankStatus.EXCLUDED]
    insufficient = [row for row in rows if row.status is RankStatus.INSUFFICIENT_DATA]
    ranked.sort(key=lambda row: (-(row.display or 0), row.title))
    excluded.sort(key=lambda row: row.title)
    insufficient.sort(key=lambda row: row.title)
    ordered: list[MixRow] = []
    for index, row in enumerate(ranked, start=1):
        ordered.append(
            MixRow(
                row.film_id,
                row.title,
                row.year,
                row.status,
                index,
                row.raw,
                row.maximum,
                row.display,
                row.reason,
                row.statement,
                row.draft_preview,
            )
        )
    ordered.extend(excluded)
    ordered.extend(insufficient)
    return tuple(ordered)
