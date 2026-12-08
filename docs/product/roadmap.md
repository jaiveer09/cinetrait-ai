# Release roadmap

Development follows the order in [project status](status.md). A later version is not implemented early unless the product owner approves that change.

## Remaining work

Updated 7 December 2026. This is the order for the next runs. V1.1 and V1.2 stay out of implementation.

1. **CM-005 owner review of the seed drafts.** Draft levels, medium confidence, and short original rationales are in the seed for all 26 films. The owner reviews them. Leave accepted values reviewed, and revise the rubric version where there is disagreement. Until that review, the demo may preview the drafts only with a pending-review label. The default rank still withholds them.
2. **CM-003 Explainable compatibility.** Show the per-trait contribution and reasons that cite stored fields only.
3. **CM-004 Recommendation trust checks.** Reject an unknown title, a broken constraint, and malformed output in a way the caller can see.
4. **CM-008 Movie discovery.** Browse the local catalog without running a mix.
5. **CM-009 Movie details.** Show the title, year, trait levels, review status, and confidence.
6. **CM-010 Registration and authentication.** The provider is still undecided. Secrets stay out of the repository.
7. **CM-011 Watchlist and favorites.**
8. **CM-012 Viewing history and ratings.**
9. **CM-002 Cinematic DNA.** Specify the profile update rule before implementing it.
10. **CM-006 Post-watch intelligence.** Apply a trait change only after the viewer confirms it.
11. **CM-007 Natural-language search.** Wait for a permitted text source. Do not add pgvector before that.
12. **CM-013 Internal quality dashboard.** Show measured evaluation rows only. It is not a public page.

The DAT-93 mixer prototype is implemented and waiting for acceptance. It is not listed above. The React application is still the later frontend integration, not this prototype.

The scoring function's acceptance review is still open. That review is a separate pass, not a new feature. Catalog growth past this seed waits until the rubric review is in use.

## V1.0 — Core product

| ID | Feature |
| --- | --- |
| CM-001 | Movie DNA Mixer |
| CM-002 | Cinematic DNA profiling |
| CM-003 | Explainable Compatibility Engine |
| CM-004 | Recommendation Trust Engine |
| CM-005 | Movie data enrichment pipeline |
| CM-006 | Post-Watch Intelligence |
| CM-007 | Natural language movie search |
| CM-008 | Movie discovery and browsing |
| CM-009 | Movie details |
| CM-010 | User registration and authentication |
| CM-011 | Watchlist and favorites |
| CM-012 | Viewing history and ratings |
| CM-013 | Internal AI quality dashboard |

## V1.1 — Cinematic exploration

| ID | Feature |
| --- | --- |
| CM-014 | Cinematic Exploration Journey |
| CM-015 | Personal viewing analytics |
| CM-016 | Spoiler-free review summaries |
| CM-017 | Advanced movie comparison |

## V1.2 — Social and collaborative features

| ID | Feature |
| --- | --- |
| CM-018 | Group movie recommendations |
| CM-019 | Shared Movie DNA combinations |
| CM-020 | Cinematic taste comparison |
| CM-021 | Shareable cinematic profiles |

## Catalog growth

Catalog size grows only after the rubric and review process are in use.

| Stage | Target size |
| --- | --- |
| Proof of concept | 20–30 films |
| Functional prototype | about 100 films |
| V1.0 beta | 300–500 films, if review quality holds |
| Later expansion | 1,000 or more films, as a separate decision |
