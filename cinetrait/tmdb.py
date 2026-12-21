"""TMDB display metadata. Ranking never reads this module.

Only id, title, year, runtime, genres, a short cast list, director, and a
poster path are kept. Overviews are discarded. No poster file is downloaded.
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from calendar import monthrange
from dataclasses import dataclass
from datetime import datetime
from typing import Callable, Mapping

API_ROOT = "https://api.themoviedb.org/3"
POSTER_ROOT = "https://image.tmdb.org/t/p/w342"
ATTRIBUTION = "This product uses the TMDB API but is not endorsed or certified by TMDB."

HttpGet = Callable[[str, Mapping[str, str]], tuple[int, bytes]]


class TmdbError(RuntimeError):
    """TMDB could not be read. Callers keep the local seed."""


@dataclass(frozen=True)
class TmdbCredentials:
    api_key: str | None = None
    read_token: str | None = None

    @property
    def present(self) -> bool:
        return bool(self.read_token or self.api_key)


@dataclass(frozen=True)
class DisplayRecord:
    tmdb_id: int
    title: str
    year: int | None
    runtime: int | None
    genres: tuple[str, ...]
    cast: tuple[str, ...]
    director: str | None
    poster_path: str | None
    fetched_at: str

    def poster_url(self) -> str | None:
        if not self.poster_path or not str(self.poster_path).startswith("/"):
            return None
        return POSTER_ROOT + self.poster_path

    def to_json(self) -> dict[str, object]:
        return {
            "tmdb_id": self.tmdb_id,
            "title": self.title,
            "year": self.year,
            "runtime": self.runtime,
            "genres": list(self.genres),
            "cast": list(self.cast),
            "director": self.director,
            "poster_path": self.poster_path,
            "fetched_at": self.fetched_at,
        }

    @staticmethod
    def from_json(payload: Mapping[str, object]) -> DisplayRecord | None:
        tmdb_id = payload.get("tmdb_id")
        title = payload.get("title")
        fetched_at = payload.get("fetched_at")
        if isinstance(tmdb_id, bool) or not isinstance(tmdb_id, int) or tmdb_id <= 0:
            return None
        if not isinstance(title, str) or not title.strip():
            return None
        if not isinstance(fetched_at, str) or not fetched_at:
            return None
        year = payload.get("year")
        runtime = payload.get("runtime")
        poster = payload.get("poster_path")
        director = payload.get("director")
        return DisplayRecord(
            tmdb_id,
            title.strip(),
            year if isinstance(year, int) and not isinstance(year, bool) else None,
            runtime if isinstance(runtime, int) and not isinstance(runtime, bool) and runtime >= 0 else None,
            _names(payload.get("genres")),
            _names(payload.get("cast")),
            director.strip() if isinstance(director, str) and director.strip() else None,
            poster if isinstance(poster, str) and poster.startswith("/") else None,
            fetched_at,
        )


def credentials_from_env(env: Mapping[str, str] | None = None) -> TmdbCredentials:
    source = os.environ if env is None else env
    key = (source.get("TMDB_API_KEY") or "").strip() or None
    token = (source.get("TMDB_READ_ACCESS_TOKEN") or "").strip() or None
    return TmdbCredentials(key, token)


def urllib_get(url: str, headers: Mapping[str, str]) -> tuple[int, bytes]:
    request = urllib.request.Request(url, headers=dict(headers))
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            return response.status, response.read()
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read()


def add_months(moment: datetime, months: int) -> datetime:
    month_index = moment.month - 1 + months
    year = moment.year + month_index // 12
    month = month_index % 12 + 1
    day = min(moment.day, monthrange(year, month)[1])
    return moment.replace(year=year, month=month, day=day)


def years_close(seed_year: int, tmdb_year: int | None, *, slack: int = 1) -> bool:
    """TMDB's release year can sit a year off the catalog year."""
    if tmdb_year is None:
        return False
    return abs(seed_year - tmdb_year) <= slack


def is_fresh(fetched_at: str, now: datetime) -> bool:
    """True until the record is older than six calendar months."""
    try:
        fetched = datetime.fromisoformat(fetched_at)
    except ValueError:
        return False
    if fetched.tzinfo is not None:
        fetched = fetched.replace(tzinfo=None)
    return now <= add_months(fetched, 6)


def parse_display(payload: Mapping[str, object], fetched_at: str) -> DisplayRecord:
    """Keep display fields only. An overview in the payload is ignored."""
    tmdb_id = payload.get("id")
    if isinstance(tmdb_id, bool) or not isinstance(tmdb_id, int) or tmdb_id <= 0:
        raise TmdbError("tmdb response has no id")
    title = payload.get("title")
    if not isinstance(title, str) or not title.strip():
        raise TmdbError("tmdb response has no title")
    release = payload.get("release_date")
    year = None
    if isinstance(release, str) and len(release) >= 4 and release[:4].isdigit():
        year = int(release[:4])
    runtime = payload.get("runtime")
    if isinstance(runtime, bool) or not isinstance(runtime, int) or runtime < 0:
        runtime = None
    genres: list[str] = []
    for genre in payload.get("genres") or []:
        if isinstance(genre, dict):
            name = genre.get("name")
            if isinstance(name, str) and name.strip():
                genres.append(name.strip())
    credits = payload.get("credits") if isinstance(payload.get("credits"), dict) else {}
    cast: list[str] = []
    for person in (credits.get("cast") or [])[:5]:
        if isinstance(person, dict):
            name = person.get("name")
            if isinstance(name, str) and name.strip():
                cast.append(name.strip())
    director = None
    for person in credits.get("crew") or []:
        if not isinstance(person, dict) or person.get("job") != "Director":
            continue
        name = person.get("name")
        if isinstance(name, str) and name.strip():
            director = name.strip()
            break
    poster = payload.get("poster_path")
    if not isinstance(poster, str) or not poster.startswith("/"):
        poster = None
    return DisplayRecord(
        tmdb_id,
        title.strip(),
        year,
        runtime,
        tuple(genres),
        tuple(cast),
        director,
        poster,
        fetched_at,
    )


class TmdbClient:
    def __init__(
        self,
        credentials: TmdbCredentials,
        *,
        http: HttpGet | None = None,
        now: Callable[[], datetime] | None = None,
    ) -> None:
        self.credentials = credentials
        self.http = http or urllib_get
        self.now = now or datetime.now

    def search_movie(self, title: str, year: int) -> DisplayRecord | None:
        if not self.credentials.present:
            return None
        try:
            payload = self._get("/search/movie", {"query": title, "year": str(year)})
        except TmdbError:
            return None
        for item in payload.get("results") or []:
            if not isinstance(item, dict):
                continue
            release = item.get("release_date") or ""
            movie_id = item.get("id")
            release_year = int(release[:4]) if isinstance(release, str) and len(release) >= 4 and release[:4].isdigit() else None
            if (
                years_close(year, release_year)
                and isinstance(movie_id, int)
                and not isinstance(movie_id, bool)
            ):
                return self.movie(movie_id)
        return None

    def movie(self, tmdb_id: int) -> DisplayRecord | None:
        if not self.credentials.present:
            return None
        try:
            payload = self._get(f"/movie/{tmdb_id}", {"append_to_response": "credits"})
            return parse_display(payload, self.now().isoformat(timespec="seconds"))
        except TmdbError:
            return None

    def _get(self, path: str, params: Mapping[str, str]) -> dict:
        query = dict(params)
        headers = {"Accept": "application/json"}
        if self.credentials.read_token:
            headers["Authorization"] = f"Bearer {self.credentials.read_token}"
        elif self.credentials.api_key:
            query["api_key"] = self.credentials.api_key
        else:
            raise TmdbError("no tmdb credentials")
        url = f"{API_ROOT}{path}?{urllib.parse.urlencode(query)}"
        try:
            status, body = self.http(url, headers)
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            raise TmdbError("tmdb request failed") from exc
        if status != 200:
            raise TmdbError(f"tmdb status {status}")
        try:
            payload = json.loads(body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise TmdbError("tmdb response was not JSON") from exc
        if not isinstance(payload, dict):
            raise TmdbError("tmdb response was not an object")
        return payload


def _names(value: object) -> tuple[str, ...]:
    if not isinstance(value, list):
        return ()
    names: list[str] = []
    for item in value:
        if isinstance(item, str) and item.strip():
            names.append(item.strip())
    return tuple(names)
