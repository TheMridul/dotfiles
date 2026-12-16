# Babysit a PR

## Waiting

Never write a polling or `sleep` loop. One watcher per PR:

- **In T3 Code:** handle the current checks and comments first, then `watch_pull_request` and end the turn. `unwatch_pull_request` before handing off, blocking, or asking a question.
- **Outside T3:** run `../scripts/pr-wait <pr> [--repo owner/name] [--until ready|green|any-change]` (from this skill's folder) under a monitor. Exit 0 means ready or merged, 1 needs action, 2 bad input. It prints one line per real event.

If a wake needs no action, end the turn without posting "still waiting".

## Reviews and CI

- Act only on checks and comments newer than the latest push.
- Verify every bot finding against the code before changing anything, and reproduce a claimed bug before fixing it. Separate real breaks from CI flakes.
- Read `.macroscope/check-run-agents/*.md`, if present, before replying to Macroscope.
- CodeRabbit is advisory: fix real bugs it finds, never wait or hold a merge on it.
- Dismiss false positives and low-value asks with a written reason, then resolve the thread ([comments.md](comments.md)).
- Prefer deleting or narrowing code over adding guards or helpers.

## Base branch and merge

- `git fetch` and check the base before calling the PR ready. Rebase if it is `BEHIND` or `DIRTY`, or if new base commits touch this PR's files. `watch_pull_request` alerts on conflicts, not on `BEHIND`.
- If another PR makes this one obsolete, unwatch, report it, and ask before closing.
- Merge only if asked. Otherwise unwatch and report that it is ready.
