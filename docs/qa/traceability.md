# Traceability

The scoring tests below were written and run on 30 November 2026. Command: `.venv\Scripts\python -m pytest -q` with Python 3.11.1 and pytest 9.2.0. Result: 20 passed.

The full suite was run again on 7 December 2026 after the seed catalog was added. Command: `.venv/bin/python -m pytest -q` with Python 3.12.3 and pytest 9.2.0. Result: 50 passed. Neither run is an acceptance review.

A separate agent pass on 7 December 2026 reran that command against commit `f2dd391` and again observed 50 passed. It found no defects. That pass is not human acceptance and does not close the issue.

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
| CM-003 | PRD | `tests/test_mixer.py::test_ranked_explanation_cites_stored_levels_and_sums_to_raw` | Run 8 December 2026; acceptance review open |
| CM-004 | PRD | Unknown title is rejected by the trust engine | Not written. Deferred while TMDB display metadata is the current slice. |
| CM-005 | ADR-0002, ADR-0005 | `tests/test_seed_catalog.py::test_level_outside_0_through_5_is_rejected` | Run 7 December 2026; acceptance review open |
| CM-005 | ADR-0002, ADR-0005 | `tests/test_seed_catalog.py::test_default_seed_identity_is_titles_and_years_only` | Run 7 December 2026; acceptance review open |
| CM-005 | ADR-0002 | `tests/test_seed_catalog.py::test_default_seed_file_has_no_third_party_text` | Run 7 December 2026; acceptance review open |
| CM-005 | ADR-0005 | `tests/test_seed_catalog.py::test_non_integer_level_is_rejected` | Run 7 December 2026; acceptance review open |
| CM-005 | ADR-0005 | `tests/test_seed_catalog.py::test_partial_trait_set_is_rejected` | Run 7 December 2026; acceptance review open |
| CM-005 | ADR-0005 | `tests/test_seed_catalog.py::test_draft_annotation_does_not_rank` | Run 7 December 2026; acceptance review open |
| CM-005 | ADR-0003, ADR-0005 | `tests/test_seed_catalog.py::test_reviewed_observation_uses_the_scoring_module` | Run 7 December 2026; acceptance review open |
| CM-005 | ADR-0005, scoring spec | `tests/test_seed_catalog.py::test_low_confidence_reviewed_observation_is_insufficient_data` | Run 7 December 2026; acceptance review open |
| CM-005 | Security review | `tests/test_seed_catalog.py::test_rationale_text_does_not_change_the_score` | Run 7 December 2026; acceptance review open |
| CM-005 | ADR-0005 | `tests/test_seed_catalog.py::test_unknown_film_is_rejected` | Run 7 December 2026; acceptance review open |

The other cases in `tests/test_seed_catalog.py` ran in the same 7 December command: boundary levels, unknown and duplicate traits, rationale length, unexpected text fields, duplicate films, year bounds, llm-assisted status, malformed files, and rubric order. Acceptance review is open for those too.

The mixer tests below first ran on 7 December 2026 in `.venv/bin/python -m pytest -q` with Python 3.12.3 and pytest 9.2.0. Result: 67 passed. The same command on 8 December 2026, after the CineTrait AI page revision and the draft seed annotations, reported 70 passed. Neither run is an acceptance review.

| Feature | Decision | Test | Status |
| --- | --- | --- | --- |
| CM-001 | ADR-0003, scoring spec, DAT-93 | `tests/test_mixer.py::test_specification_candidate_returns_440_500_and_88` | Run 7 December 2026; acceptance review open |
| CM-001 | ADR-0003, DAT-93 | `tests/test_mixer.py::test_unselected_humor_does_not_change_raw` | Run 7 December 2026; acceptance review open |
| CM-001 | ADR-0003, DAT-93 | `tests/test_mixer.py::test_failed_runtime_constraint_removes_the_title_before_ranking` | Run 7 December 2026; acceptance review open |
| CM-001 | ADR-0003, DAT-93 | `tests/test_mixer.py::test_draft_trait_is_insufficient_data_not_a_partial_score` | Run 7 December 2026; acceptance review open |
| CM-001 | ADR-0003, DAT-93 | `tests/test_mixer.py::test_proportional_weights_share_a_ratio` | Run 7 December 2026; acceptance review open |
| CM-001 | ADR-0003, DAT-93 | `tests/test_mixer.py::test_only_catalog_titles_are_returned_and_unknown_films_are_rejected` | Run 7 December 2026; acceptance review open |
| CM-001 | ADR-0005, DAT-93 | `tests/test_mixer.py::test_project_seed_rows_are_insufficient_data_without_scores` | Run 7 December 2026; acceptance review open |
| CM-001 | DAT-93 | `tests/test_mixer.py::test_http_demo_returns_the_specification_score_and_a_removed_title` | Run 7 December 2026; acceptance review open |
| CM-001 | DAT-93 | `tests/test_mixer.py::test_http_seed_mix_lists_every_film_as_insufficient_data` | Run 7 December 2026; acceptance review open |
| CM-001 | DAT-93 | `tests/test_mixer.py::test_http_page_names_cinetrait_and_does_not_score_itself` | Run 8 December 2026; acceptance review open |

The same command also ran the ordering, invalid-input, unconstrained-Gale, opposite-level, and favicon cases in `tests/test_mixer.py`. Acceptance review is open for those too.

A manual page pass on 7 December 2026 opened http://127.0.0.1:8765/ . Fixture Harbor showed "Compatibility score 88. Weighted match 440 of 500." Fixture Gale showed "Removed before ranking because the runtime limit was not met." After "Show the project seed", the ranked section said "No title was ranked" and Casablanca said "Not ranked. A selected film has no reviewed level for a chosen trait." That pass is not human acceptance.

A separate agent pass the same day reran `.venv/bin/python -m pytest -q` and observed 67 passed. It found no defects and did not repeat the browser pass. That pass is not human acceptance and does not close DAT-93.

CM-003 explanation tests ran on 8 December 2026 in `.venv/bin/python -m pytest -q` with Python 3.12.3 and pytest 9.2.0. Result: 72 passed. This run is not an acceptance review.

TMDB display tests ran on 10 December 2026 in the same command. Result: 80 passed. HTTP calls are mocked. This run is not an acceptance review.

| Feature | Decision | Test | Status |
| --- | --- | --- | --- |
| TMDB display | ADR-0003 display record | `tests/test_tmdb.py` | Run 10 December 2026; acceptance review open |

| Feature | Decision | Test | Status |
| --- | --- | --- | --- |
| CM-003 | PRD, scoring spec | `tests/test_mixer.py::test_ranked_explanation_cites_stored_levels_and_sums_to_raw` | Run 8 December 2026; acceptance review open |
| CM-003 | PRD | `tests/test_mixer.py::test_withheld_titles_explain_without_a_partial_score` | Run 8 December 2026; acceptance review open |

The three-skill process change on 21 December 2026 did not add formula tests. The full suite was rerun after that docs change. Command: `.venv/bin/python -m pytest -q` with Python 3.12.3 and pytest 9.2.0. Result: 72 passed. This run is not an acceptance review.

The 10 December review fixes and cinema demo page added mixer and page cases. Command: `.venv/bin/python -m pytest -q` with Python 3.12.3 and pytest 9.2.0. Result: 85 passed. This run is not an acceptance review.

| Feature | Decision | Test | Status |
| --- | --- | --- | --- |
| CM-001 | Owner review, 10 December 2026 | `tests/test_mixer.py::test_movies_picked_for_the_mix_are_not_recommended` | Run 21 December 2026; acceptance review open |
| CM-001 | Owner review, 10 December 2026 | `tests/test_mixer.py::test_http_mix_omits_movies_picked_for_the_mix` | Run 21 December 2026; acceptance review open |
| CM-001 | Owner review, 10 December 2026 | `tests/test_mixer.py::test_page_has_plain_wording_and_a_searchable_movie_list` | Run 21 December 2026; acceptance review open |

V1.1 and V1.2 rows are omitted until those versions are approved for work.
