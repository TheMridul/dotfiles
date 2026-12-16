# Full send and full stop

Take the task end to end with nobody watching. Assume this autonomy only when Mridul says "full send" or "full stop" (even a closing "Full stop.").

- **Full send** ends with a merged PR.
- **Full stop** ends with a PR ready for Mridul to merge. Never merge, enable auto-merge, enter a merge queue, push to the default branch, or delegate merging. Turn off existing auto-merge and leave any merge queue before starting and before each push.

## Permissions granted

- Commit, push, rebase, and `--force-with-lease` on this task's branch.
- Run whatever direct proof the change needs (browser, device, app, dev server) without asking first. Repo rules on how to test still apply.
- Full send only: merge once the gate passes, by the repo's normal method, never `--admin`.

Nothing else: production systems, data deletion and anything outside the task still need a yes.

## Steps

1. **Change:** branch off if on the default branch. Make the smallest change that solves the goal.
2. **Prove:** verify every change directly. Delete temporary repro tests unless they clear the repo's bar.
3. **File:** rebase onto the latest default branch and open a real PR ([file.md](file.md)). Attach screenshots when they help.
4. **Babysit:** follow [babysit.md](babysit.md). Prove each fix before pushing.
5. **Gate:** on the latest commit, all of these hold:
   - proof covers every change in the diff;
   - required checks are green and review bots finished, each finding fixed or dismissed with a reason;
   - no human review still requests changes;
   - the branch is up to date and mergeable (`BEHIND` or `DIRTY` means rebase and re-verify).
6. **Finish:** full send merges (with the `dhanly-in` email rule from the skill) and, with a merge queue or auto-merge, waits until GitHub shows it merged. Full stop confirms on GitHub that the PR is open, unmerged, not draft, auto-merge off, and stops watching.

## Pushback during full stop

If Mridul pushes back in any way while the PR is open, mark it WIP before investigating: `gh pr ready --undo`, prefix the title with `WIP:`, and confirm auto-merge is off. When resolved and pushed, remove `WIP:` and `gh pr ready` so CI and bots run again.

## Blocked

If you cannot prove the change, the gate cannot pass, the goal is ambiguous, the PR is obsolete, or the next step is out of scope, stop watching and ask with the question tool: the PR link, the blocker, and options with your recommendation first. Decide everything else yourself.

## Report

PR link, merge commit or head SHA, readiness state, proof, review outcome, the decisions you made on your own, and risks.
