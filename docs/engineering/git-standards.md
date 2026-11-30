# Git and GitHub standards

## Identity

Commits use the existing global Git identity. On this machine, checked 30 November 2026, that identity is:

- Name: `jaiveer09`
- Email: `jaiveerkapadia18@gmail.com`

Do not change it without explicit product-owner approval. Before the first push, confirm the email is on the GitHub account. Association was not verifiable when this file was written.

## Attribution

- The author and committer are the identity above.
- Do not add Cursor, an agent, or a bot as author, committer, or co-author.
- Do not add a `Co-authored-by` trailer for an AI tool.
- Do not add a `Made-with: Cursor` trailer.
- Do not add an AI tool as a repository collaborator.
- Cursor CLI attribution is disabled in the user CLI config. Inspect `git log` after each agent commit anyway.
- Do not rewrite published history to change attribution.

The project documentation may say the work is AI-assisted. That statement stays in docs, not in Git authorship.

## Commits and branches

- `main` holds approved work.
- Feature work uses a branch named `cm-001-short-description` or `chore-short-description`.
- Commit messages say why the change exists, in normal technical prose.
- Do not commit secrets, API keys, `.env` files, or credential dumps.
- Do not force-push, and do not use destructive history commands, without explicit approval.
- Do not skip hooks unless the product owner explicitly approves that.

## Pull requests

A pull request summarizes the user-visible or engineering change, how it was tested, and any command that was actually run. Untested claims stay marked as not run.
