# ADR-0007 — First draft of the seed annotations

- Status: Accepted
- Date: 8 December 2026

## Decision

The product owner asked for a first draft of trait levels for every film in the 26-film seed, so the local demo can show those titles and the owner can review the numbers.

Each value is `draft`, `llm-assisted`, medium confidence, and rubric 0.1. The rationales are original project text. No plot, review, or article from another movie source is stored.

ADR-0005 still holds: these drafts are not reviewed facts, a low-confidence or unreviewed value stays out of the default rank, and a value becomes `reviewed` only after a person accepts it. The demo may preview draft levels when it labels every such row "Draft scores, pending owner review." That preview is not the default rank.

DAT-78 stays open until the owner reviews the drafts. Disagreements revise the rubric version rather than silently rewriting old scores.
