"""CineTrait AI catalog and scoring package."""

from cinetrait.catalog import (
    RUBRIC_TRAITS,
    RUBRIC_VERSION,
    AnnotationMethod,
    Catalog,
    CatalogError,
    Film,
    TraitAnnotation,
    load_seed,
    to_selected_trait,
)
from cinetrait.scoring import (
    Confidence,
    RankStatus,
    ReviewStatus,
    RuntimeConstraint,
    Score,
    ScoringOutcome,
    SelectedTrait,
    display_score,
    score_candidate,
    trait_match,
)

__all__ = [
    "AnnotationMethod",
    "Catalog",
    "CatalogError",
    "Confidence",
    "Film",
    "RUBRIC_TRAITS",
    "RUBRIC_VERSION",
    "RankStatus",
    "ReviewStatus",
    "RuntimeConstraint",
    "Score",
    "ScoringOutcome",
    "SelectedTrait",
    "TraitAnnotation",
    "display_score",
    "load_seed",
    "score_candidate",
    "to_selected_trait",
    "trait_match",
]
