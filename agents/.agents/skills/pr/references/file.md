# File a PR

1. Check whether a PR for this branch already exists. If so, update it instead.
2. Review the diff against the base branch (usually `origin/main`) and confirm it matches the goal and nothing else.
3. Follow the repo's title conventions; look at recently merged PRs. Titles usually become commit messages. Say why the change matters, not what mechanism it uses:
   - Bad: `perf(server): negotiate permessage-deflate on the websocket`
   - Good: `perf(server): cut websocket frame size by 70%+ with gzipping`
4. Open the description with the problem in plain words, from the user's point of view, then the fix in a sentence or two. No implementation inventory:
   - Bad: "Removed implicit workspace carry-over from every new-thread entry point. Deleted buildContextualThreadOptions and the v1 sidebar's seed-context machinery."
   - Good: "My 'new worktree' default was ignored when starting new threads on existing worktrees. Now the preference always applies."
5. Add a short **Verification** section: the repro or check you ran and what it printed, or before and after captures. `Tests kept: none` when no permanent test cleared the bar.
6. Open a real PR, not a draft, so review bots run. If `gh pr create` hits the GraphQL limit: `gh api repos/<owner>/<repo>/pulls -f title=... -f head=... -f base=... -F body=@<file>`.
7. In T3 Code, link the PR. Continue with [babysit.md](babysit.md) only if asked to watch it.

Do not post a follow-up comment unless the request needs one ([comments.md](comments.md)).
