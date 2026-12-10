"""Local page for one mix. Scores are computed in the mixer, not in the browser.

Bind address is loopback only. The process does not call a movie API.
"""

from __future__ import annotations

import json
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

from cinetrait.catalog import RUBRIC_TRAITS, load_seed
from cinetrait.mixer import (
    MixError,
    TraitChoice,
    specification_choices,
    specification_limits,
)
from cinetrait.mixer import run_mix
from cinetrait.synthetic_catalog import synthetic_catalog
from cinetrait.tmdb import ATTRIBUTION
from cinetrait.tmdb_cache import default_cache_path, fresh_record, load_cache

MAX_BODY_BYTES = 64_000
PAGE_PATH = Path(__file__).resolve().parent / "demo_page.html"

_SEED_NOTICE = (
    "Draft scores, pending owner review. These levels were written for this "
    "project and are not reviewed facts. The compatibility score is a weighted "
    "match to selected trait levels on rubric 0.1. It is not a probability of "
    "enjoyment."
)
_FIXTURE_NOTICE = (
    "These titles are synthetic fixtures, not real films. "
    "The compatibility score is a weighted match to the selected trait levels "
    "on rubric 0.1. It is not a probability of enjoyment."
)


def _page_bytes() -> bytes:
    return PAGE_PATH.read_bytes()


def demo_request() -> dict[str, Any]:
    minimum, maximum = specification_limits()
    return {
        "catalog": "synthetic",
        "choices": [
            {
                "trait": choice.trait,
                "source_film_id": choice.source_film_id,
                "weight": choice.weight,
            }
            for choice in specification_choices()
        ],
        "minimum_minutes": minimum,
        "maximum_minutes": maximum,
    }


def catalog_payload(
    name: str,
    *,
    cache_path: Path | None = None,
    now: datetime | None = None,
) -> dict[str, Any]:
    catalog, _runtimes = _catalog(name)
    moment = now or datetime.now()
    cache = load_cache(cache_path or default_cache_path())
    return {
        "name": name,
        "attribution": ATTRIBUTION,
        "traits": list(RUBRIC_TRAITS),
        "films": [
            {
                "id": film.film_id,
                "title": film.title,
                "year": film.year,
                "tmdb_id": film.tmdb_id,
                "tmdb": _public_display(fresh_record(cache.get(film.film_id), moment), film.tmdb_id),
            }
            for film in catalog.films
        ],
    }


def mix_from_payload(payload: Any, *, cache_path: Path | None = None, now: datetime | None = None) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise MixError("mix must be an object")
    name = payload.get("catalog")
    catalog, runtimes = _catalog(name if isinstance(name, str) else "")
    raw_choices = payload.get("choices")
    if not isinstance(raw_choices, list):
        raise MixError("choices must be a list")
    choices: list[TraitChoice] = []
    for item in raw_choices:
        if not isinstance(item, dict):
            raise MixError("each choice must name a trait, a source film, and a weight")
        try:
            choices.append(
                TraitChoice(
                    item.get("trait"),
                    item.get("source_film_id"),
                    item.get("weight"),
                )
            )
        except MixError:
            raise
        except TypeError as exc:
            raise MixError("each choice must name a trait, a source film, and a weight") from exc
    minimum = _optional_minutes(payload.get("minimum_minutes"), "minimum runtime")
    maximum = _optional_minutes(payload.get("maximum_minutes"), "maximum runtime")
    preview_drafts = payload.get("preview_drafts") is True
    notice = _FIXTURE_NOTICE if name == "synthetic" else _SEED_NOTICE
    result = run_mix(
        catalog,
        choices,
        minimum_minutes=minimum,
        maximum_minutes=maximum,
        runtime_minutes=runtimes,
        notice=notice,
        preview_drafts=preview_drafts,
    )
    moment = now or datetime.now()
    cache = load_cache(cache_path or default_cache_path())
    displays = {
        film.film_id: _public_display(fresh_record(cache.get(film.film_id), moment), film.tmdb_id)
        for film in catalog.films
    }
    return {
        "notice": result.notice,
        "attribution": ATTRIBUTION,
        "rows": [
            {
                "film_id": row.film_id,
                "title": row.title,
                "year": row.year,
                "status": row.status.value,
                "rank": row.rank,
                "raw": row.raw,
                "maximum": row.maximum,
                "display": row.display,
                "reason": row.reason,
                "statement": row.statement,
                "draft_preview": row.draft_preview,
                "contributions": [
                    {
                        "trait": item.trait,
                        "source_film": item.source_film,
                        "source_level": item.source_level,
                        "candidate_level": item.candidate_level,
                        "weight": item.weight,
                        "trait_match": item.trait_match,
                        "weighted": item.weighted,
                        "confidence": item.confidence,
                        "review_status": item.review_status,
                        "rationale": item.rationale,
                        "mismatch": item.mismatch,
                        "reason": item.reason,
                    }
                    for item in row.contributions
                ],
                "uncertainty": list(row.uncertainty),
                "tmdb": displays.get(row.film_id, _public_display(None, None)),
            }
            for row in result.rows
        ],
    }


def _public_display(record, fallback_id: int | None) -> dict[str, Any]:
    """Display fields only. They are not passed to the scorer."""
    if record is None:
        return {
            "tmdb_id": fallback_id,
            "title": None,
            "year": None,
            "runtime": None,
            "genres": [],
            "cast": [],
            "director": None,
            "poster_url": None,
        }
    return {
        "tmdb_id": record.tmdb_id,
        "title": record.title,
        "year": record.year,
        "runtime": record.runtime,
        "genres": list(record.genres),
        "cast": list(record.cast),
        "director": record.director,
        "poster_url": record.poster_url(),
    }


def _catalog(name: str):
    if name == "synthetic":
        return synthetic_catalog()
    if name == "seed":
        return load_seed(), {}
    raise MixError("catalog must be synthetic or seed")


def _optional_minutes(value: Any, label: str) -> int | None:
    if value is None or value == "":
        return None
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise MixError(f"{label} must be a non-negative integer")
    return value


class MixerHandler(BaseHTTPRequestHandler):
    server_version = "CineTraitMixer"

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/":
            self._send(200, "text/html; charset=utf-8", _page_bytes())
            return
        if parsed.path == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
            return
        if parsed.path == "/api/demo-request":
            self._send_json(200, demo_request())
            return
        if parsed.path == "/api/catalog":
            name = parse_qs(parsed.query).get("name", ["synthetic"])[0]
            try:
                self._send_json(200, catalog_payload(name))
            except MixError as exc:
                self._send_json(400, {"error": str(exc)})
            return
        self._send_json(404, {"error": "not found"})

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path != "/api/mix":
            self._send_json(404, {"error": "not found"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0") or "0")
        except ValueError:
            self._send_json(400, {"error": "request body must be JSON"})
            return
        if length < 0 or length > MAX_BODY_BYTES:
            self._send_json(400, {"error": "request body is too large"})
            return
        raw = self.rfile.read(length)
        try:
            payload = json.loads(raw.decode("utf-8"))
            body = mix_from_payload(payload)
        except (UnicodeDecodeError, json.JSONDecodeError):
            self._send_json(400, {"error": "request body must be JSON"})
            return
        except MixError as exc:
            self._send_json(400, {"error": str(exc)})
            return
        self._send_json(200, body)

    def log_message(self, format: str, *args: Any) -> None:
        return

    def _send(self, status: int, content_type: str, body: bytes) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _send_json(self, status: int, payload: dict[str, Any]) -> None:
        self._send(status, "application/json; charset=utf-8", json.dumps(payload).encode("utf-8"))


def serve(host: str = "127.0.0.1", port: int = 8765) -> None:
    server = ThreadingHTTPServer((host, port), MixerHandler)
    print(f"CineTrait AI at http://{host}:{port}/")
    server.serve_forever()


if __name__ == "__main__":
    serve()
