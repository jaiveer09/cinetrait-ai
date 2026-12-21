"""Mixer tests. Synthetic films are fixtures. The project seed is not a formula oracle."""

import json
import threading
from fractions import Fraction
from pathlib import Path
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import pytest

from cinetrait.catalog import load_seed
from cinetrait.demo_server import MixerHandler, mix_from_payload
from cinetrait.mixer import (
    MixError,
    TraitChoice,
    run_mix,
    specification_choices,
    specification_limits,
)
from cinetrait.scoring import Confidence, RankStatus, ReviewStatus, score_candidate, SelectedTrait
from cinetrait.synthetic_catalog import synthetic_catalog


def spec_result(**overrides):
    catalog, runtimes = synthetic_catalog()
    minimum, maximum = specification_limits()
    if "minimum_minutes" not in overrides and "maximum_minutes" not in overrides:
        overrides["minimum_minutes"] = minimum
        overrides["maximum_minutes"] = maximum
    return run_mix(catalog, specification_choices(), runtime_minutes=runtimes, **overrides)


def row(result, film_id):
    return next(item for item in result.rows if item.film_id == film_id)


def test_specification_candidate_returns_440_500_and_88():
    harbor = row(spec_result(), "fixture-harbor")
    assert harbor.status is RankStatus.RANKED
    assert harbor.raw == 440
    assert harbor.maximum == 500
    assert harbor.display == 88
    assert "probability" not in harbor.statement


def test_ranked_explanation_cites_stored_levels_and_sums_to_raw():
    harbor = row(spec_result(), "fixture-harbor")
    by_trait = {item.trait: item for item in harbor.contributions}
    assert set(by_trait) == {
        "narrative complexity",
        "emotional depth",
        "psychological tension",
    }
    complexity = by_trait["narrative complexity"]
    emotion = by_trait["emotional depth"]
    tension = by_trait["psychological tension"]
    assert (complexity.source_level, complexity.candidate_level, complexity.trait_match) == (5, 5, 5)
    assert complexity.weighted == 200
    assert complexity.mismatch is False
    assert "Fixture North" in complexity.reason
    assert (emotion.source_level, emotion.candidate_level, emotion.trait_match, emotion.weighted) == (
        5,
        4,
        4,
        140,
    )
    assert emotion.mismatch is True
    assert tension.weighted == 100
    assert sum(item.weighted for item in harbor.contributions) == harbor.raw == 440
    assert "probability" not in complexity.reason


def test_withheld_titles_explain_without_a_partial_score():
    result = spec_result()
    gale = row(result, "fixture-gale")
    drift = row(result, "fixture-drift")
    assert gale.contributions == ()
    assert gale.raw is None
    assert drift.contributions == ()
    assert drift.raw is None
    assert len(drift.uncertainty) == 1
    assert "draft" in drift.uncertainty[0] or "not reviewed" in drift.uncertainty[0]
    assert all("contributes" not in line for line in drift.uncertainty)


def test_unselected_humor_does_not_change_raw():
    result = spec_result()
    low = row(result, "fixture-humor-low")
    high = row(result, "fixture-humor-high")
    assert low.raw == high.raw == 440
    assert low.maximum == high.maximum == 500
    assert low.display == high.display == 88


def test_runtime_limit_is_inclusive_and_a_missing_runtime_is_removed():
    catalog, runtimes = synthetic_catalog()
    on_the_limit = run_mix(
        catalog,
        specification_choices(),
        runtime_minutes=runtimes,
        minimum_minutes=100,
        maximum_minutes=100,
    )
    assert row(on_the_limit, "fixture-harbor").status is RankStatus.RANKED
    assert row(on_the_limit, "fixture-harbor").display == 88
    assert row(on_the_limit, "fixture-gale").status is RankStatus.EXCLUDED
    assert all(item.film_id != "fixture-north" for item in on_the_limit.rows)

    missing = dict(runtimes)
    del missing["fixture-gale"]
    withheld = run_mix(
        catalog,
        specification_choices(),
        runtime_minutes=missing,
        minimum_minutes=90,
        maximum_minutes=140,
    )
    gale = row(withheld, "fixture-gale")
    assert gale.status is RankStatus.EXCLUDED
    assert gale.display is None
    assert "no stored runtime" in gale.statement
    assert row(withheld, "fixture-harbor").display == 88
    assert all(item.film_id != "fixture-north" for item in withheld.rows)


def test_failed_runtime_constraint_removes_the_title_before_ranking():
    result = spec_result()
    gale = row(result, "fixture-gale")
    harbor = row(result, "fixture-harbor")
    assert gale.status is RankStatus.EXCLUDED
    assert gale.rank is None
    assert gale.raw is None
    assert gale.display is None
    assert gale.reason == "constraint"
    assert "Left out" in gale.statement
    assert harbor.display == 88


def test_without_a_constraint_gale_ranks_with_harbor():
    result = spec_result(minimum_minutes=None, maximum_minutes=None)
    gale = row(result, "fixture-gale")
    assert gale.status is RankStatus.RANKED
    assert gale.raw == 440
    assert gale.display == 88


def test_draft_trait_is_insufficient_data_not_a_partial_score():
    drift = row(spec_result(), "fixture-drift")
    assert drift.status is RankStatus.INSUFFICIENT_DATA
    assert drift.rank is None
    assert drift.raw is None
    assert drift.display is None
    assert "Not ranked" in drift.statement


def test_proportional_weights_share_a_ratio():
    catalog, runtimes = synthetic_catalog()
    broad = run_mix(
        catalog,
        specification_choices(),
        runtime_minutes=runtimes,
        minimum_minutes=90,
        maximum_minutes=140,
    )
    narrow_choices = (
        TraitChoice("narrative complexity", "fixture-north", 8),
        TraitChoice("emotional depth", "fixture-north", 7),
        TraitChoice("psychological tension", "fixture-north", 5),
    )
    narrow = run_mix(
        catalog,
        narrow_choices,
        runtime_minutes=runtimes,
        minimum_minutes=90,
        maximum_minutes=140,
    )
    broad_harbor = row(broad, "fixture-harbor")
    narrow_harbor = row(narrow, "fixture-harbor")
    assert (broad_harbor.raw, broad_harbor.maximum, broad_harbor.display) == (440, 500, 88)
    assert (narrow_harbor.raw, narrow_harbor.maximum, narrow_harbor.display) == (88, 100, 88)
    assert Fraction(broad_harbor.raw, broad_harbor.maximum) == Fraction(
        narrow_harbor.raw, narrow_harbor.maximum
    )


def test_opposite_level_is_included_in_the_scoring_result():
    opposite = row(spec_result(), "fixture-opposite")
    assert opposite.raw == 300
    assert opposite.maximum == 500
    assert opposite.display == 60


def test_only_catalog_titles_are_returned_and_unknown_films_are_rejected():
    result = spec_result()
    assert {item.film_id for item in result.rows} == {
        "fixture-harbor",
        "fixture-gale",
        "fixture-drift",
        "fixture-humor-low",
        "fixture-humor-high",
        "fixture-opposite",
    }
    assert "fixture-north" not in {item.film_id for item in result.rows}
    catalog, runtimes = synthetic_catalog()
    with pytest.raises(MixError, match="unknown film ghost-title"):
        run_mix(
            catalog,
            (TraitChoice("humor", "ghost-title", 1),),
            runtime_minutes=runtimes,
        )


def test_draft_preview_matches_the_scoring_module():
    catalog = load_seed()
    preview = run_mix(
        catalog,
        (TraitChoice("narrative complexity", "casablanca", 40),),
        preview_drafts=True,
    )
    source = next(
        annotation
        for annotation in catalog.get("casablanca").annotations
        if annotation.trait == "narrative complexity"
    )
    psycho = next(
        annotation
        for annotation in catalog.get("psycho").annotations
        if annotation.trait == "narrative complexity"
    )
    expected = score_candidate(
        [
            SelectedTrait(
                "narrative complexity",
                source.level,
                40,
                psycho.level,
                Confidence.MEDIUM,
                ReviewStatus.REVIEWED,
            )
        ]
    )
    found = row(preview, "psycho")
    assert found.draft_preview is True
    assert (found.raw, found.maximum, found.display) == (
        expected.score.raw,
        expected.score.maximum,
        expected.score.display,
    )
    assert all(item.film_id != "casablanca" for item in preview.rows)
    plain = run_mix(catalog, (TraitChoice("narrative complexity", "casablanca", 40),))
    assert all(item.display is None and item.draft_preview is False for item in plain.rows)
    assert all(item.film_id != "casablanca" for item in plain.rows)


def test_project_seed_rows_are_insufficient_data_without_scores():
    catalog = load_seed()
    choices = (
        TraitChoice("narrative complexity", "casablanca", 40),
        TraitChoice("emotional depth", "the-godfather", 35),
        TraitChoice("psychological tension", "psycho", 25),
    )
    result = run_mix(catalog, choices)
    picked = {"casablanca", "the-godfather", "psycho"}
    assert len(result.rows) == 23
    assert {row.film_id for row in result.rows} == {film.film_id for film in catalog.films} - picked
    assert all(item.status is RankStatus.INSUFFICIENT_DATA for item in result.rows)
    assert all(item.rank is None and item.raw is None and item.display is None for item in result.rows)
    assert all(item.reason == "source_unreviewed" for item in result.rows)
    assert "Not ranked" in result.rows[0].statement


def test_invalid_mix_inputs_are_rejected():
    catalog, runtimes = synthetic_catalog()
    with pytest.raises(MixError, match="at least one trait"):
        run_mix(catalog, (), runtime_minutes=runtimes)
    with pytest.raises(MixError, match="unknown trait"):
        TraitChoice("box office", "fixture-north", 1)
    with pytest.raises(MixError, match="positive integer"):
        TraitChoice("humor", "fixture-north", 0)
    with pytest.raises(MixError, match="positive integer"):
        TraitChoice("humor", "fixture-north", True)
    with pytest.raises(MixError, match="duplicate trait"):
        run_mix(
            catalog,
            (
                TraitChoice("humor", "fixture-north", 1),
                TraitChoice("humor", "fixture-harbor", 2),
            ),
            runtime_minutes=runtimes,
        )
    with pytest.raises(MixError, match="minimum runtime cannot exceed maximum"):
        run_mix(
            catalog,
            (TraitChoice("humor", "fixture-north", 1),),
            minimum_minutes=120,
            maximum_minutes=90,
            runtime_minutes=runtimes,
        )


def test_ranked_rows_are_ordered_and_withheld_rows_have_no_rank():
    result = spec_result()
    ranked = [item for item in result.rows if item.status is RankStatus.RANKED]
    assert [item.rank for item in ranked] == list(range(1, len(ranked) + 1))
    assert ranked[0].display == 88
    assert [item.film_id for item in ranked if item.display == 88] == [
        "fixture-harbor",
        "fixture-humor-high",
        "fixture-humor-low",
    ]
    assert all(item.film_id != "fixture-north" for item in ranked)
    assert all(item.rank is None for item in result.rows if item.status is not RankStatus.RANKED)


def test_http_demo_returns_the_specification_score_and_a_removed_title():
    payload = _post(
        "/api/mix",
        {
            "catalog": "synthetic",
            "choices": [
                {"trait": choice.trait, "source_film_id": choice.source_film_id, "weight": choice.weight}
                for choice in specification_choices()
            ],
            "minimum_minutes": 90,
            "maximum_minutes": 140,
            "injected_title": "Ghost Title",
        },
    )
    assert "Ghost Title" not in json.dumps(payload)
    harbor = next(item for item in payload["rows"] if item["film_id"] == "fixture-harbor")
    gale = next(item for item in payload["rows"] if item["film_id"] == "fixture-gale")
    assert (harbor["raw"], harbor["maximum"], harbor["display"], harbor["status"]) == (
        440,
        500,
        88,
        "ranked",
    )
    assert gale["status"] == "excluded"
    assert gale["display"] is None
    assert gale["contributions"] == []
    assert "not a probability of enjoyment" in payload["notice"]
    traits = {item["trait"]: item for item in harbor["contributions"]}
    assert sum(item["weighted"] for item in harbor["contributions"]) == 440
    assert traits["emotional depth"]["mismatch"] is True
    assert "humor" not in traits


def test_http_seed_preview_ranks_drafts_and_labels_them():
    payload = mix_from_payload(
        {
            "catalog": "seed",
            "preview_drafts": True,
            "choices": [
                {"trait": "narrative complexity", "source_film_id": "casablanca", "weight": 40},
                {"trait": "emotional depth", "source_film_id": "the-godfather", "weight": 35},
                {"trait": "psychological tension", "source_film_id": "psycho", "weight": 25},
            ],
        }
    )
    assert len(payload["rows"]) == 23
    titles = {item["title"] for item in payload["rows"]}
    assert "Casablanca" not in titles
    assert "The Godfather" not in titles
    assert "Psycho" not in titles
    assert "Draft scores, pending owner review" in payload["notice"]
    ranked = [item for item in payload["rows"] if item["status"] == "ranked"]
    assert ranked
    assert all(item["draft_preview"] is True and item["display"] is not None for item in ranked)
    assert all(item["statement"] == f"Compatibility score {item['display']}." for item in ranked)
    assert all(len(item["uncertainty"]) <= 1 for item in ranked)
    withheld = mix_from_payload(
        {
            "catalog": "seed",
            "choices": [
                {"trait": "narrative complexity", "source_film_id": "casablanca", "weight": 40},
            ],
        }
    )
    assert all(item["status"] == "insufficient_data" and item["display"] is None for item in withheld["rows"])
    assert all(item["film_id"] != "casablanca" for item in withheld["rows"])


def test_favicon_does_not_404():
    server, port = _server()
    try:
        with urlopen(f"http://127.0.0.1:{port}/favicon.ico", timeout=5) as response:
            assert response.status == 204
    finally:
        server.shutdown()
        server.server_close()


def test_http_page_names_cinetrait_and_does_not_score_itself():
    page = _get("/")
    assert "<title>CineTrait AI</title>" in page
    assert "Mix your movie DNA" in page
    assert "Movie DNA Mixer" not in page
    assert "not a probability of enjoyment" in page
    assert "Draft scores, pending owner review" in page
    assert "440" not in page
    assert "Left out by a runtime limit" in page
    assert "score-mark" in page
    assert "row.display" in page
    assert "Why this score" in page
    assert "project seed" not in page.lower()
    assert "synthetic fixtures" not in page.lower()
    assert "specification demo" not in page.lower()
    assert "Search movies" in page
    assert "Select movies" in page
    assert "5 - abs" not in page
    assert "fonts.googleapis" not in page
    assert "cdn." not in page
    assert "raw /" not in page
    assert "* 100" not in page


def test_startup_message_names_cinetrait_ai():
    source = Path("cinetrait/demo_server.py").read_text(encoding="utf-8")
    assert "CineTrait AI at" in source
    assert "Movie DNA Mixer" not in source


def test_movies_picked_for_the_mix_are_not_recommended():
    result = spec_result()
    assert all(item.film_id != "fixture-north" for item in result.rows)
    catalog, runtimes = synthetic_catalog()
    mixed = run_mix(
        catalog,
        (
            TraitChoice("narrative complexity", "fixture-north", 40),
            TraitChoice("emotional depth", "fixture-harbor", 35),
        ),
        runtime_minutes=runtimes,
    )
    ids = {item.film_id for item in mixed.rows}
    assert "fixture-north" not in ids
    assert "fixture-harbor" not in ids
    assert "fixture-gale" in ids
    harbor = row(spec_result(), "fixture-harbor")
    assert (harbor.raw, harbor.maximum, harbor.display) == (440, 500, 88)


def test_http_mix_omits_movies_picked_for_the_mix():
    payload = _post(
        "/api/mix",
        {
            "catalog": "seed",
            "preview_drafts": True,
            "choices": [
                {"trait": "narrative complexity", "source_film_id": "casablanca", "weight": 40},
                {"trait": "emotional depth", "source_film_id": "the-godfather", "weight": 35},
                {"trait": "psychological tension", "source_film_id": "psycho", "weight": 25},
            ],
        },
    )
    ids = {item["film_id"] for item in payload["rows"]}
    assert ids.isdisjoint({"casablanca", "the-godfather", "psycho"})
    assert "citizen-kane" in ids
    ranked = [item for item in payload["rows"] if item["status"] == "ranked"]
    assert ranked
    assert all(len(item["uncertainty"]) == 1 for item in ranked)
    assert all("Weighted match" not in item["statement"] for item in ranked)


def test_page_has_plain_wording_and_a_searchable_movie_list():
    page = _get("/")
    lowered = page.lower()
    assert "project seed" not in lowered
    assert "synthetic fixtures" not in lowered
    assert "run the specification demo" not in lowered
    assert "weighted match 440" not in lowered
    assert "search movies" in lowered
    assert "movie-search" in page
    assert "poster, name, and year" in lowered
    assert "CineTrait AI" in page
    assert "Mix your movie DNA" in page


def test_http_rejects_an_unknown_catalog_and_an_oversized_body():
    with pytest.raises(HTTPError) as unknown:
        _post("/api/mix", {"catalog": "tmdb", "choices": []})
    assert unknown.value.code == 400
    server, port = _server()
    try:
        request = Request(
            f"http://127.0.0.1:{port}/api/mix",
            data=b"{" + b"a" * 70_000,
            method="POST",
        )
        with pytest.raises(HTTPError) as oversized:
            urlopen(request, timeout=5)
        assert oversized.value.code == 400
    finally:
        server.shutdown()
        server.server_close()


def _server():
    server = ThreadingHTTPServer(("127.0.0.1", 0), MixerHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, server.server_address[1]


def _get(path):
    server, port = _server()
    try:
        with urlopen(f"http://127.0.0.1:{port}{path}", timeout=5) as response:
            return response.read().decode("utf-8")
    finally:
        server.shutdown()
        server.server_close()


def _post(path, payload):
    server, port = _server()
    try:
        request = Request(
            f"http://127.0.0.1:{port}{path}",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(request, timeout=5) as response:
            return json.load(response)
    finally:
        server.shutdown()
        server.server_close()
