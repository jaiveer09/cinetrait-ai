# Phase 0 initialization

Updated: 30 November 2026.

## Completed in the local repository

- The repository lives at `C:\Users\jaive\OneDrive\Desktop\Career Development\CineTrait-AI`. See [ADR-0006](../decisions/0006-project-location.md).
- Decision log, product documents, scoring spec, rubric, test strategy, and security notes written.
- Cursor project rules added.
- Cursor CLI attribution flags set to false in the user CLI config.
- Global Git identity read and left unchanged: `jaiveer09`, `jaiveerkapadia18@gmail.com`.

## Remaining before application code

1. Confirm the commit email is attached to the GitHub account. This agent cannot see private GitHub emails until GitHub CLI is authenticated.
2. Install GitHub CLI if it is still missing, then complete its one-time login. That login needs the product owner.
3. Create the GitHub repository `cinetrait-ai` and push `main`. Prefer a private repository until the product owner asks for it to be public.
4. Confirm the desktop attribution control under Cursor or Grok Build settings, Source Control or Git and PRs, Attribution. Turn commit and pull-request attribution off if either is on.
5. Create the Linear project and import CM-001 through CM-013 when Linear access is available. V1.1 and V1.2 issues can exist in a later milestone and must not be scheduled into the current build.

## First build task after that

Implement the pure scoring function and the synthetic tests in the scoring specification. Do not install the web stack for that task. Do not call a movie API. Draft seed annotations, if started in the same task, remain `draft`.

## Explicitly not in Phase 0

Application screens, dependencies, Docker services, CI workflows, paid accounts, and the TMDB letter. The letter stays drafted in ADR-0002 until the product owner asks to send it.
