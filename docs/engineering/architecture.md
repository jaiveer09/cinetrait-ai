# Architecture boundaries

This is the accepted shape. Detailed schemas are written with the feature that needs them.

```text
catalog records and trait annotations
        |
        v
hard constraints
        |
        v
deterministic scorer  ----> explanation layer
        |
        v
trust checks and uncertainty labels
```

Until a task needs PostgreSQL, catalog rows live in `cinetrait/data/seed.json` and are validated by `cinetrait/catalog.py`. The loader rejects an illegal trait record. It does not calculate a compatibility score.

`cinetrait/mixer.py` is the only mix entry point. It calls `score_candidate` and does not reimplement the formula. The local page in `cinetrait/demo_server.py` displays that result. It is loopback-only and is not the later React application.

- The scorer reads stored levels. It does not call a language model.
- The explanation layer may use a model later. Its claims must point at stored fields.
- The catalog is the only source of recommended titles.
- PostgreSQL stores users, catalog rows, and annotations when persistence starts.
- pgvector is added for semantic search, not for the first score.
- External movie metadata is behind an interface that is currently unimplemented.

The scoring formula is specified in [the scoring spec](../ai/scoring-spec.md).
