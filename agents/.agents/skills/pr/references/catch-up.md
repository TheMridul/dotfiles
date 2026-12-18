# Catch up on an old thread

Get Mridul back into flow on an old thread with as little reading as possible, or clear it out if the work is no longer needed.

"Catch up" or "catch me up" is a yes for these, and only these: closing this thread's own PRs and issues, posting the handoff comment on a teammate's PR, rebasing and pushing with `--force-with-lease`, stopping what this thread started, and settling the thread on a drop. Never merge, and never close a teammate's PR or issue. Write every GitHub comment with [comments.md](comments.md).

## 1. Is the work still needed?

Read the thread first (`t3_thread_read` in T3), then fetch `origin` and check against live GitHub and the current default branch, not the thread's memory of them:

- Was our PR already merged or closed?
- Does the problem still exist on the default branch, or was it fixed, removed, or made moot by newer code?
- Is a teammate further along, with a merged fix or a further-along open PR?
- Is it still worth Mridul's attention?

Choose **DROP** only when the evidence is clear. If dropping is a close call, **CONTINUE**.

## 2A. DROP: close, notify, clean up, settle

1. **Close** this thread's open PRs and the issues it opened that are now obsolete, each with a one-line reason. If closing in favour of a teammate's open PR, leave the shared issue open for their PR to close.
2. **Notify:** when closing in favour of a teammate's open PR, comment on theirs: ours (link) was closed in favour of it, and ask them to tell Mridul directly if theirs won't merge.
3. **Clean up** what this thread started, only by its recorded handle: task ID, PID after checking its command line, `deadbeat remove <id>`, database or branch name. Never by port, process name or pattern. Leave shared data, anything without a handle, and Mridul's uncommitted files alone, and list them. In T3, `unwatch_pull_request` any PR this thread watches. Offer the `worktree-cleanup` skill for a leftover worktree rather than deleting it.
4. **Settle:** if every close and comment succeeded, make `t3_thread_organize` with `settle` the last tool call in T3, then give a short receipt with links. If anything failed, report the blocker and leave the thread unsettled.

## 2B. CONTINUE: modernize, then explain

1. **Modernize** with [modernize.md](modernize.md): look for conceptual conflicts since divergence, not just textual ones. If the goal holds but the code no longer fits, stop before pushing and name the smallest rewrite. Otherwise rebase (in a disposable worktree if the current one has Mridul's edits), check `git range-diff`, run focused checks, and push with `--force-with-lease=<branch>:<pre-rebase-sha>`. With no PR yet, rebase a clean local branch onto the fresh base and leave dirty edits untouched.
2. **Explain** in plain words that Mridul can scan in 15 seconds, with no commit log or diff walkthrough. Leave the thread unsettled.
   - **What this is:** one sentence on the problem and why it still matters.
   - **Where it is:** PR or issue link, what is built, rebase or rework state, live CI and review state, times in IST.
   - **What is left:** one to three bullets of real blockers or work.
   - **Next step:** one action or one decision, recommendation first.
