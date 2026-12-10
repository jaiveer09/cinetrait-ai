"""Fill or refresh the local TMDB display cache.

    python -m cinetrait.tmdb_sync

Ranking does not call this module. Without a key the command exits 0 and
leaves the demo on the local seed.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Mapping

from cinetrait.catalog import Film, load_seed
from cinetrait.tmdb import DisplayRecord, TmdbClient, TmdbError, credentials_from_env, years_close
from cinetrait.tmdb_cache import default_cache_path, fresh_record, load_cache, save_cache


def sync_catalog(
    films: tuple[Film, ...],
    *,
    client: TmdbClient | None,
    cache: dict[str, DisplayRecord],
    now: datetime,
) -> tuple[dict[str, DisplayRecord], list[str]]:
    """Return the updated cache and one status line per film."""
    updated = dict(cache)
    notes: list[str] = []
    for film in films:
        current = cache.get(film.film_id)
        fresh = fresh_record(current, now)
        if fresh is not None:
            notes.append(f"{film.title}: cache is fresh")
            continue
        if client is None:
            notes.append(f"{film.title}: no key, cache not refreshed")
            continue
        record = _fetch(client, film)
        if record is None:
            if current is not None:
                notes.append(f"{film.title}: refresh failed, kept the previous cache")
            else:
                notes.append(f"{film.title}: no display record")
            continue
        updated[film.film_id] = record
        notes.append(f"{film.title}: stored display metadata")
    return updated, notes


def _fetch(client: TmdbClient, film: Film) -> DisplayRecord | None:
    if film.tmdb_id is not None:
        record = client.movie(film.tmdb_id)
        if record is not None and years_close(film.year, record.year):
            return record
    return client.search_movie(film.title, film.year)


def main(
    env: Mapping[str, str] | None = None,
    *,
    cache_path: Path | None = None,
    now: datetime | None = None,
    http=None,
) -> int:
    credentials = credentials_from_env(env)
    path = cache_path or default_cache_path()
    moment = now or datetime.now()
    catalog = load_seed()
    cache = load_cache(path)
    client = None
    if credentials.present:
        client = TmdbClient(credentials, http=http, now=lambda: moment)
    else:
        print("No TMDB key is set. The demo will use the local seed without posters.")
    try:
        updated, notes = sync_catalog(catalog.films, client=client, cache=cache, now=moment)
    except TmdbError as exc:
        print(f"TMDB sync stopped: {exc}")
        return 0
    if credentials.present:
        save_cache(path, updated)
    for note in notes:
        print(note)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
