"""Local film catalog and trait-annotation validation.

The compatibility formula stays in cinetrait.scoring. This module checks
original seed data against ADR-0005. It does not call a movie API, and it
does not assign trait levels.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import date
from enum import Enum
from pathlib import Path
from typing import Mapping

from cinetrait.scoring import Confidence, ReviewStatus, SelectedTrait

RUBRIC_VERSION = "0.1"
EARLIEST_FILM_YEAR = 1888
MAX_SEED_BYTES = 1_000_000
MAX_TITLE_LENGTH = 200
MAX_ID_LENGTH = 64
MAX_RATIONALE_LENGTH = 400

# Names and order match docs/ai/attribute-rubric.md, version 0.1.
RUBRIC_TRAITS = (
    "narrative complexity",
    "emotional depth",
    "psychological tension",
    "pacing",
    "humor",
    "romance",
    "cinematography",
    "character development",
    "realism",
    "atmosphere",
)

_ROOT_FIELDS = frozenset({"rubric_version", "films"})
_FILM_FIELDS = frozenset({"id", "title", "year", "annotations"})
_OPTIONAL_FILM_FIELDS = frozenset({"tmdb_id"})
_ANNOTATION_FIELDS = frozenset(
    {
        "trait",
        "level",
        "confidence",
        "rationale",
        "status",
        "method",
        "rubric_version",
    }
)


class CatalogError(ValueError):
    """The seed cannot be stored under the catalog rules."""


class AnnotationMethod(Enum):
    HUMAN = "human"
    LLM_ASSISTED = "llm-assisted"


@dataclass(frozen=True)
class TraitAnnotation:
    """One stored trait judgment. Draft and low confidence stay visible."""

    trait: str
    level: int
    confidence: Confidence
    rationale: str
    status: ReviewStatus
    method: AnnotationMethod
    rubric_version: str


@dataclass(frozen=True)
class Film:
    film_id: str
    title: str
    year: int
    annotations: tuple[TraitAnnotation, ...]
    tmdb_id: int | None = None


@dataclass(frozen=True)
class Catalog:
    rubric_version: str
    films: tuple[Film, ...]

    def get(self, film_id: str) -> Film:
        for film in self.films:
            if film.film_id == film_id:
                return film
        raise CatalogError(f"unknown film {film_id}")


def default_seed_path() -> Path:
    return Path(__file__).resolve().parent / "data" / "seed.json"


def to_selected_trait(
    annotation: TraitAnnotation,
    *,
    source_level: int,
    weight: int,
) -> SelectedTrait:
    """Package a stored observation for the scoring module.

    Eligibility stays in score_candidate. A draft or low-confidence row is
    still returned, so the caller can see why a rank was withheld.
    """
    return SelectedTrait(
        annotation.trait,
        source_level,
        weight,
        annotation.level,
        annotation.confidence,
        annotation.status,
    )


def load_seed(path: Path | None = None) -> Catalog:
    """Load and validate a seed file. The default file is the project seed."""
    seed_path = default_seed_path() if path is None else Path(path)
    if not seed_path.is_file():
        raise CatalogError(f"seed file not found: {seed_path}")
    raw = seed_path.read_bytes()
    if len(raw) > MAX_SEED_BYTES:
        raise CatalogError(f"seed file exceeds {MAX_SEED_BYTES} bytes")
    if b"\x00" in raw:
        raise CatalogError("seed file contains a null byte")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise CatalogError("seed file must be UTF-8") from exc
    return _catalog_from_payload(_parse_json(text))


def _parse_json(text: str) -> object:
    def pairs(seq: list[tuple[str, object]]) -> dict[str, object]:
        obj: dict[str, object] = {}
        for key, value in seq:
            if key in obj:
                raise CatalogError(f"duplicate key {key}")
            obj[key] = value
        return obj

    try:
        return json.loads(text, object_pairs_hook=pairs)
    except json.JSONDecodeError as exc:
        raise CatalogError("seed file is not valid JSON") from exc


def _catalog_from_payload(payload: object) -> Catalog:
    root = _object(payload, "seed")
    _reject_unexpected(root, _ROOT_FIELDS)
    _require_fields(root, _ROOT_FIELDS, "seed")
    if root["rubric_version"] != RUBRIC_VERSION:
        raise CatalogError(f"rubric version must be {RUBRIC_VERSION}")
    films_value = root["films"]
    if not isinstance(films_value, list) or not films_value:
        raise CatalogError("films must be a non-empty list")

    films: list[Film] = []
    seen_ids: set[str] = set()
    seen_titles: set[tuple[str, int]] = set()
    for item in films_value:
        film = _film_from_object(item)
        if film.film_id in seen_ids:
            raise CatalogError(f"duplicate film id {film.film_id}")
        title_key = (film.title.casefold(), film.year)
        if title_key in seen_titles:
            raise CatalogError(f"duplicate title and year {film.title} ({film.year})")
        seen_ids.add(film.film_id)
        seen_titles.add(title_key)
        films.append(film)
    return Catalog(RUBRIC_VERSION, tuple(films))


def _film_from_object(value: object) -> Film:
    film = _object(value, "film")
    _reject_unexpected(film, _FILM_FIELDS | _OPTIONAL_FILM_FIELDS)
    _require_fields(film, _FILM_FIELDS, "film")
    film_id = _film_id(film["id"])
    title = _plain_text(film["title"], f"{film_id}: title", MAX_TITLE_LENGTH)
    year = _year(film_id, film["year"])
    annotations = _annotations(film_id, film["annotations"])
    return Film(film_id, title, year, annotations, _tmdb_id(film_id, film.get("tmdb_id")))


def _annotations(film_id: str, value: object) -> tuple[TraitAnnotation, ...]:
    if not isinstance(value, list):
        raise CatalogError(f"{film_id}: annotations must be a list")
    # An empty list means the film has not been annotated. A partial list
    # would hide a missing trait, so any annotation must cover the rubric.
    if not value:
        return ()

    parsed: dict[str, TraitAnnotation] = {}
    for item in value:
        annotation = _annotation_from_object(film_id, item)
        if annotation.trait in parsed:
            raise CatalogError(f"{film_id}: duplicate trait {annotation.trait}")
        parsed[annotation.trait] = annotation
    missing = [trait for trait in RUBRIC_TRAITS if trait not in parsed]
    if missing:
        raise CatalogError(f"{film_id}: annotation set must include every rubric trait")
    return tuple(parsed[trait] for trait in RUBRIC_TRAITS)


def _annotation_from_object(film_id: str, value: object) -> TraitAnnotation:
    row = _object(value, f"{film_id}: annotation")
    _reject_unexpected(row, _ANNOTATION_FIELDS, film_id)
    _require_fields(row, _ANNOTATION_FIELDS, f"{film_id}: annotation")
    trait = row["trait"]
    if not isinstance(trait, str) or trait not in RUBRIC_TRAITS:
        raise CatalogError(f"{film_id}: unknown trait")
    if row["rubric_version"] != RUBRIC_VERSION:
        raise CatalogError(f"{film_id}: rubric version must be {RUBRIC_VERSION}")
    return TraitAnnotation(
        trait,
        _level(film_id, row["level"]),
        _enum_value(Confidence, row["confidence"], f"{film_id}: confidence"),
        _plain_text(row["rationale"], f"{film_id}: rationale", MAX_RATIONALE_LENGTH),
        _enum_value(ReviewStatus, row["status"], f"{film_id}: status"),
        _enum_value(AnnotationMethod, row["method"], f"{film_id}: method"),
        RUBRIC_VERSION,
    )


def _object(value: object, label: str) -> Mapping[str, object]:
    if not isinstance(value, dict):
        raise CatalogError(f"{label} must be an object")
    return value


def _reject_unexpected(
    obj: Mapping[str, object],
    allowed: frozenset[str],
    film_id: str | None = None,
) -> None:
    extra = sorted(set(obj) - allowed)
    if not extra:
        return
    prefix = f"{film_id}: " if film_id else ""
    raise CatalogError(f"{prefix}unexpected field {extra[0]}")


def _require_fields(obj: Mapping[str, object], required: frozenset[str], label: str) -> None:
    missing = sorted(required - set(obj))
    if missing:
        raise CatalogError(f"{label} is missing {missing[0]}")


def _tmdb_id(film_id: str, value: object) -> int | None:
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise CatalogError(f"{film_id}: tmdb id must be a positive integer")
    return value


def _film_id(value: object) -> str:
    if not isinstance(value, str):
        raise CatalogError("film id must be a string")
    film_id = value.strip()
    if not film_id:
        raise CatalogError("film id is required")
    if len(film_id) > MAX_ID_LENGTH or not _slug_ok(film_id):
        raise CatalogError("film id must be a lowercase slug")
    return film_id


def _slug_ok(film_id: str) -> bool:
    previous_dash = False
    if film_id[0] == "-" or film_id[-1] == "-":
        return False
    for character in film_id:
        if character == "-":
            if previous_dash:
                return False
            previous_dash = True
            continue
        if not ("a" <= character <= "z" or "0" <= character <= "9"):
            return False
        previous_dash = False
    return True


def _plain_text(value: object, label: str, limit: int) -> str:
    if not isinstance(value, str):
        raise CatalogError(f"{label} must be a string")
    text = value.strip()
    if not text:
        raise CatalogError(f"{label} is required")
    if len(text) > limit:
        raise CatalogError(f"{label} must be at most {limit} characters")
    if any(ord(character) < 32 or ord(character) == 127 for character in text):
        raise CatalogError(f"{label} contains a control character")
    return text


def _year(film_id: str, value: object) -> int:
    latest = date.today().year
    if (
        isinstance(value, bool)
        or not isinstance(value, int)
        or value < EARLIEST_FILM_YEAR
        or value > latest
    ):
        raise CatalogError(
            f"{film_id}: year must be an integer from {EARLIEST_FILM_YEAR} through {latest}"
        )
    return value


def _level(film_id: str, value: object) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0 or value > 5:
        raise CatalogError(f"{film_id}: level must be an integer from 0 through 5")
    return value


def _enum_value(enum_cls: type[Enum], value: object, label: str) -> Enum:
    if not isinstance(value, str):
        raise CatalogError(f"{label} must be a string")
    try:
        return enum_cls(value)
    except ValueError as exc:
        raise CatalogError(f"{label} is not recognized") from exc
