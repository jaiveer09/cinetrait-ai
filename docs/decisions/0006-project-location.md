# ADR-0006 — Project location

- Status: Accepted
- Date: 30 November 2026
- Decision owner: Product owner

## Decision

The whole CineTrait AI project lives at:

`C:\Users\jaive\OneDrive\Desktop\Career Development\CineTrait-AI`

This replaces the earlier plan to keep the repository outside OneDrive. The product owner wants career work in one folder and accepts the synchronization risk.

Future development uses this path. Do not move the repository back outside OneDrive unless the product owner asks.

## Sync limits

Git ignores generated folders, caches, local environments, build output, and secret files. The patterns are in `.gitignore`.

OneDrive does not read `.gitignore`. There is no project-level OneDrive ignore file. A machine-wide sync policy was not set, because that would change sync behavior outside this project.

Microsoft has announced that new `node_modules` folders will be excluded from OneDrive sync by default starting 14 December 2026. That behavior was not enabled from this repository, and it does not cover `.git`, virtual environments, or other caches.

The `.git` directory still syncs with the rest of the folder. That is the residual risk accepted with this decision.
