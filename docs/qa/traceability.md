# Traceability

The scoring tests below were written and run on 30 November 2026. That run is not an acceptance review. Command: `.venv\Scripts\python -m pytest -q` with Python 3.11.1 and pytest 9.2.0. Result: 20 passed.

| Feature | Decision | Test | Status |
| --- | --- | --- | --- |
| CM-001 | ADR-0003, scoring spec | `tests/test_scoring.py::test_synthetic_fixture_returns_440_500_and_88` | Run; acceptance review open |
| CM-001 | ADR-0003 | `tests/test_scoring.py::test_unselected_trait_does_not_change_raw` | Run; acceptance review open |
| CM-001 | ADR-0003 | `tests/test_scoring.py::test_opposite_levels_contribute_zero` | Run; acceptance review open |
| CM-001 | ADR-0003 | `tests/test_scoring.py::test_failed_runtime_constraint_yields_no_rank` | Run; acceptance review open |
| CM-001 | ADR-0003 | `tests/test_scoring.py::test_missing_selected_trait_is_insufficient_data_not_a_partial_score` | Run; acceptance review open |
| CM-001 | ADR-0003 | `tests/test_scoring.py::test_proportional_weights_share_a_ratio` | Run; acceptance review open |
| CM-001 | ADR-0003 | `tests/test_scoring.py::test_half_percentages_round_away_from_zero` | Run; acceptance review open |
| CM-001 | Scoring spec, caller-supplied catalog flag | `tests/test_scoring.py::test_title_outside_the_catalog_is_not_ranked` | Run; acceptance review open |
| CM-003 | PRD | Explanation cites stored fields only | Not written |
| CM-004 | PRD | Unknown title is rejected by the trust engine | Not written |
| CM-005 | ADR-0002, ADR-0005 | Seed file rejects a level outside 0–5 | Not written |

V1.1 and V1.2 rows are omitted until those versions are approved for work.
