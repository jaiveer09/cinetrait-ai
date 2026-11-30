# Security requirements

## Secrets

- API keys, passwords, and tokens stay in environment variables or a local secret store.
- `.env` files are gitignored. An example file, when one exists, uses placeholders.
- Logs and tests do not print secrets.

## Data

- V1.0 is non-commercial. Do not add ads, payments, or a paid tier without a new decision and a data-license review.
- Movie text from a third party is not stored for model training.
- The first catalog is original project data plus factual titles and years.

## Accounts, when they exist

- Use a maintained authentication library or provider chosen in a later decision.
- Passwords, if the project stores them, are hashed by that library. The application does not invent a password hash.
- Session cookies are HTTP-only. Production cookies are secure.
- Authorization checks sit on the server for watchlist, history, and profile updates.

## Dependencies and delivery

- Add dependencies intentionally and record them in the lockfile.
- CI runs tests on pull requests once CI exists.
- Destructive database or deploy actions need explicit approval.

## Attribution and privacy

TMDB attribution is required only if TMDB is later approved. User emails and watch history are not written into public logs or sample datasets.
