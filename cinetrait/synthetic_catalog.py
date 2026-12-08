"""Synthetic films for the mixer demo. These are fixtures, not real titles."""

from cinetrait.catalog import (
    RUBRIC_TRAITS,
    RUBRIC_VERSION,
    AnnotationMethod,
    Catalog,
    Film,
    TraitAnnotation,
)
from cinetrait.scoring import Confidence, ReviewStatus


def _annotations(
    levels: dict[str, int],
    *,
    drafts: frozenset[str] = frozenset(),
) -> tuple[TraitAnnotation, ...]:
    rows: list[TraitAnnotation] = []
    for trait in RUBRIC_TRAITS:
        rows.append(
            TraitAnnotation(
                trait,
                levels.get(trait, 3),
                Confidence.HIGH,
                "Synthetic fixture note.",
                ReviewStatus.DRAFT if trait in drafts else ReviewStatus.REVIEWED,
                AnnotationMethod.HUMAN,
                RUBRIC_VERSION,
            )
        )
    return tuple(rows)


def _film(film_id: str, title: str, levels: dict[str, int], *, drafts: frozenset[str] = frozenset()) -> Film:
    return Film(film_id, title, 1999, _annotations(levels, drafts=drafts))


def synthetic_catalog() -> tuple[Catalog, dict[str, int]]:
    """Return the fixture catalog and a runtime for every fixture film.

    Harbor matches the scoring specification's candidate. Gale has the same
    trait levels and a runtime outside the specification demo's limit.
    """
    harbor = {
        "narrative complexity": 5,
        "emotional depth": 4,
        "psychological tension": 5,
    }
    films = (
        _film(
            "fixture-north",
            "Fixture North",
            {
                "narrative complexity": 5,
                "emotional depth": 5,
                "psychological tension": 4,
            },
        ),
        _film("fixture-harbor", "Fixture Harbor", harbor),
        _film("fixture-gale", "Fixture Gale", harbor),
        _film(
            "fixture-drift",
            "Fixture Drift",
            harbor,
            drafts=frozenset({"emotional depth"}),
        ),
        _film("fixture-humor-low", "Fixture Humor Low", {**harbor, "humor": 0}),
        _film("fixture-humor-high", "Fixture Humor High", {**harbor, "humor": 5}),
        _film(
            "fixture-opposite",
            "Fixture Opposite",
            {
                "narrative complexity": 0,
                "emotional depth": 5,
                "psychological tension": 4,
            },
        ),
    )
    runtimes = {
        "fixture-north": 110,
        "fixture-harbor": 100,
        "fixture-gale": 80,
        "fixture-drift": 100,
        "fixture-humor-low": 100,
        "fixture-humor-high": 100,
        "fixture-opposite": 100,
    }
    return Catalog(RUBRIC_VERSION, films), runtimes
