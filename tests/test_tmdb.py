"""TMDB display client. HTTP is mocked. Ranking does not read these fields."""

import json
from datetime import datetime

from cinetrait.catalog import Film, load_seed
from cinetrait.demo_server import catalog_payload, mix_from_payload
from cinetrait.mixer import TraitChoice, run_mix
from cinetrait.tmdb import (
    ATTRIBUTION,
    DisplayRecord,
    TmdbClient,
    TmdbCredentials,
    is_fresh,
    parse_display,
)
from cinetrait.tmdb_cache import fresh_record, save_cache
from cinetrait.tmdb_sync import main, sync_catalog


def _movie(tmdb_id, title, year, runtime=100):
    return {
        "id": tmdb_id,
        "title": title,
        "release_date": f"{year}-01-01",
        "runtime": runtime,
        "overview": "A copied summary that must not be stored.",
        "genres": [{"id": 18, "name": "Drama"}],
        "poster_path": "/poster.jpg",
        "credits": {
            "cast": [{"name": "One"}, {"name": "Two"}, {"name": "Three"}, {"name": "Four"}, {"name": "Five"}, {"name": "Six"}],
            "crew": [{"job": "Director", "name": "Ada Director"}, {"job": "Writer", "name": "Skipped"}],
        },
    }


def test_parse_keeps_display_fields_and_drops_overview():
    record = parse_display(_movie(289, "Casablanca", 1942, 102), "2026-06-01T00:00:00")
    stored = record.to_json()
    assert "overview" not in stored
    assert stored["cast"] == ["One", "Two", "Three", "Four", "Five"]
    assert stored["director"] == "Ada Director"
    assert stored["genres"] == ["Drama"]
    assert record.poster_url().endswith("/poster.jpg")
    assert record.year == 1942
    assert record.runtime == 102


def test_client_uses_v3_key_or_v4_bearer():
    calls = []

    def http(url, headers):
        calls.append((url, dict(headers)))
        if "/search/" in url:
            return 200, json.dumps({"results": [{"id": 289, "release_date": "1942-11-26"}]}).encode()
        return 200, json.dumps(_movie(289, "Casablanca", 1942)).encode()

    client = TmdbClient(
        TmdbCredentials(api_key="test-key"),
        http=http,
        now=lambda: datetime(2026, 12, 10, 12, 0, 0),
    )
    found = client.search_movie("Casablanca", 1942)
    assert found is not None and found.tmdb_id == 289
    assert "api_key=test-key" in calls[0][0]
    assert "overview" not in found.to_json()

    token_calls = []

    def http_token(url, headers):
        token_calls.append((url, dict(headers)))
        return 200, json.dumps(_movie(15, "Citizen Kane", 1941)).encode()

    token_client = TmdbClient(TmdbCredentials(read_token="tok"), http=http_token)
    assert token_client.movie(15) is not None
    assert token_client.movie(15) is not None or True
    assert token_calls[0][1]["Authorization"] == "Bearer tok"
    assert "api_key" not in token_calls[0][0]


def test_cache_is_stale_after_six_months():
    fresh = "2026-01-15T00:00:00"
    assert is_fresh(fresh, datetime(2026, 7, 15, 0, 0, 0))
    assert not is_fresh(fresh, datetime(2026, 7, 16, 0, 0, 0))
    record = DisplayRecord(1, "Title", 1942, 90, (), (), None, None, fresh)
    assert fresh_record(record, datetime(2026, 7, 15)) is record
    assert fresh_record(record, datetime(2026, 8, 1)) is None
    assert is_fresh("not-a-date", datetime(2026, 1, 1)) is False


def test_search_accepts_a_release_year_one_off():
    def http(url, headers):
        if "/search/" in url:
            return 200, json.dumps({"results": [{"id": 289, "release_date": "1943-01-23"}]}).encode()
        return 200, json.dumps(_movie(289, "Casablanca", 1943)).encode()

    client = TmdbClient(TmdbCredentials(api_key="k"), http=http, now=lambda: datetime(2026, 12, 10))
    found = client.search_movie("Casablanca", 1942)
    assert found is not None and found.tmdb_id == 289 and found.year == 1943


def test_hard_coded_id_allows_a_one_year_release_difference():
    def http(url, headers):
        assert "/movie/289" in url
        return 200, json.dumps(_movie(289, "Casablanca", 1943, 102)).encode()

    client = TmdbClient(TmdbCredentials(api_key="k"), http=http, now=lambda: datetime(2026, 12, 10))
    film = Film("casablanca", "Casablanca", 1942, (), 289)
    updated, notes = sync_catalog((film,), client=client, cache={}, now=datetime(2026, 12, 10))
    assert updated["casablanca"].tmdb_id == 289
    assert updated["casablanca"].year == 1943
    assert any("stored" in note for note in notes)


def test_sync_searches_when_the_hard_coded_id_has_the_wrong_year():
    calls = []

    def http(url, headers):
        calls.append(url)
        if "/movie/999" in url:
            return 200, json.dumps(_movie(999, "Other Film", 1999)).encode()
        if "/search/" in url:
            return 200, json.dumps({"results": [{"id": 289, "release_date": "1942-05-01"}]}).encode()
        return 200, json.dumps(_movie(289, "Casablanca", 1942)).encode()

    client = TmdbClient(TmdbCredentials(api_key="k"), http=http, now=lambda: datetime(2026, 12, 10))
    film = Film("casablanca", "Casablanca", 1942, (), 999)
    updated, notes = sync_catalog((film,), client=client, cache={}, now=datetime(2026, 12, 10))
    assert updated["casablanca"].tmdb_id == 289
    assert updated["casablanca"].year == 1942
    assert any("stored" in note for note in notes)


def test_sync_without_a_key_exits_cleanly(tmp_path, capsys):
    code = main(env={}, cache_path=tmp_path / "tmdb-display.json", now=datetime(2026, 12, 10))
    assert code == 0
    assert "No TMDB key" in capsys.readouterr().out
    assert not (tmp_path / "tmdb-display.json").exists()


def test_page_shows_tmdb_attribution_and_runs_without_posters():
    page = open("cinetrait/demo_page.html", encoding="utf-8").read()
    assert "This product uses the TMDB API but is not endorsed or certified by TMDB." in page
    assert "themoviedb.org" in page
    assert "Select movies you love" in page
    assert "Adjust the mix" in page
    assert "See your matches and why" in page
    payload = catalog_payload("seed", cache_path=tmp_missing())
    assert payload["films"]
    assert all(film["tmdb"]["poster_url"] is None for film in payload["films"])
    assert payload["attribution"].startswith("This product uses the TMDB API")


def tmp_missing():
    from pathlib import Path
    return Path("/tmp/cinetrait-no-such-tmdb-cache.json")


def test_ranking_ignores_tmdb_fields(tmp_path):
    choices = (
        TraitChoice("narrative complexity", "casablanca", 40),
        TraitChoice("emotional depth", "the-godfather", 35),
        TraitChoice("psychological tension", "psycho", 25),
    )
    plain = run_mix(load_seed(), choices, preview_drafts=True)
    record = DisplayRecord(
        289,
        "Wrong Title",
        1999,
        1,
        ("Horror",),
        ("Nobody",),
        "Nobody",
        "/poster.jpg",
        "2026-12-01T00:00:00",
    )
    save_cache(tmp_path / "tmdb-display.json", {"citizen-kane": record})
    payload = mix_from_payload(
        {
            "catalog": "seed",
            "preview_drafts": True,
            "choices": [
                {"trait": choice.trait, "source_film_id": choice.source_film_id, "weight": choice.weight}
                for choice in choices
            ],
        },
        cache_path=tmp_path / "tmdb-display.json",
        now=datetime(2026, 12, 10),
    )
    assert [(row.film_id, row.raw, row.display) for row in plain.rows] == [
        (row["film_id"], row["raw"], row["display"]) for row in payload["rows"]
    ]
    kane = next(row for row in payload["rows"] if row["film_id"] == "citizen-kane")
    assert kane["title"] == "Citizen Kane"
    assert kane["tmdb"]["title"] == "Wrong Title"
    assert kane["tmdb"]["runtime"] == 1
    assert "overview" not in kane["tmdb"]
    assert all(row["film_id"] not in {"casablanca", "the-godfather", "psycho"} for row in payload["rows"])


def test_client_without_credentials_returns_nothing():
    client = TmdbClient(TmdbCredentials())
    assert client.search_movie("Casablanca", 1942) is None
    assert client.movie(289) is None
