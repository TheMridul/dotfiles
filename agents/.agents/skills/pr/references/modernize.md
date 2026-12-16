# Modernize an old PR, or catch up on an old thread

Modernize the idea, not just the branch. A clean rebase does not prove the PR still belongs.

## Check whether it is still needed

Fetch the base and the PR head, and record the pre-rebase head SHA. Read the PR's goal, reviews and full diff. Then check the base branch since divergence:

- Was the problem already solved, replaced, or made irrelevant?
- Did APIs, types, schemas or ownership boundaries change?
- Was the touched code deleted, moved or simplified on purpose?
- Is a teammate already further along (a merged fix, or a further-along open PR)?
- Would landing this restore old behavior or create two ways to do one thing?

## Choose before pushing

- **MODERNIZE:** the goal and shape still fit. Rebase onto the fetched base in a disposable worktree if the current one is dirty or busy. Resolve conflicts to keep the intent and the newer invariants. Check `git range-diff` and the final diff, run focused checks, and push with `--force-with-lease=<branch>:<pre-rebase-sha>`.
- **REWORK:** the goal holds but a mechanical rebase keeps the wrong design. Describe the smallest rewrite and stop, unless rework was asked.
- **DROP:** superseded, obsolete, or not worth the cost. Cite the evidence. Close our own PR, or comment on a teammate's, only with Mridul's yes. "Catch up" counts as a yes for closing this thread's own PRs and issues, never a teammate's. When dropping, stop processes this work started by their recorded task ID or PID only, never by port or name pattern, and in T3 unwatch the PR.

## Report

Lead with the disposition and the reason, then a 15-second summary:

- **What this is:** one sentence on the problem and why it still matters.
- **Where it is:** PR link, what is built, rebase state, live CI and review state.
- **What is left:** one to three bullets.
- **Next step:** one action or decision, recommendation first.
