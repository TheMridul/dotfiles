---
name: worktree-cleanup
description: "Audit a repo's git worktrees and remove the ones that are merged, clean and unused, then deal with the Go build cache they filled. Use for worktree cleanup, pruning stale T3 worktrees, freeing disk space used by worktrees, or a large ~/.cache/go-build."
---

# Worktree cleanup

Removing a worktree deletes files that no review will catch, so audit first, get a yes, and remove only what passed every check. Read the repo's own AGENTS.md rules on branches and worktrees; they win over this file.

If the request is only about the Go cache, skip to step 5.

## 1. Audit

Record `df -h ~`, then run the read-only audit from the repo, using the path this skill was loaded from:

```bash
~/.agents/skills/worktree-cleanup/scripts/worktree-audit.sh [-b origin/<base>] [repo-path]
```

It fetches the base branch, then prints one row per worktree. Pass `-b` when pull requests merge somewhere other than the default branch. Buckets:

| Bucket | Meaning |
|---|---|
| `candidate` | HEAD is in the base or in a merged pull request, nothing uncommitted, no process, no recent chat |
| `hold-in-use` | A running process has its working directory there, or Git has it locked |
| `hold-changes` | Uncommitted or untracked files |
| `hold-env` | An ignored `.env*` file that differs from the main checkout |
| `hold-open-pr` | Its branch has an open pull request |
| `hold-recent` | A Claude or Codex session ran a command in it, from any folder, in the last 4 days |
| `review` | Commits not shown to be merged, or a check that could not run |

`candidate` is advice, not permission.

## 2. Check the threads

The script cannot see T3 threads, and it misses a session that reached a worktree through a relative path. In T3 Code, list the project's unsettled threads with `t3_thread_list` (`settled: false`, every page). Map each to its checkout with `t3_worktree_list` and its `threadId`: the ref marked `current` carries the `worktreePath`. Hold every worktree that belongs to an unsettled, pinned, running or waiting thread, and the one you are working in. If you cannot map a thread, hold the candidates it might own.

Outside T3, ask which worktrees are still in use.

## 3. Ask

Show the removal list with sizes and the total, then the held ones with a reason each. Say that removal also deletes ignored files such as `node_modules` and build output. Wait for a yes that covers that list. For `review` and `hold-changes` rows, show the commits or the diff and get a decision on each one. Never fold them into the general yes.

## 4. Remove

Re-run the audit just before removing, because other agents may have started since. Skip any row that is no longer a candidate. Then, for each path:

```bash
git worktree remove <path>
```

Do not pass `--force` and do not `rm -rf` the directory. If Git refuses, something changed: hold that worktree and report it. Finish with `git worktree prune`.

Leave branches alone unless the user or the repo's rules say to delete them. The branch keeps the commits reachable. For a detached worktree, record its HEAD SHA before removing it.

## 5. Go build cache

Do this when the repo has a `go.mod`, after any worktrees are removed. Go puts the checkout path in each compiled package's cache key, so every worktree stores its own copies, and they stay behind when the worktree goes. Run the read-only audit (about 20 seconds for a 120 GiB cache):

```bash
~/.agents/skills/worktree-cleanup/scripts/go-cache-audit.py [--top N]
```

Report `clearing frees`, not `shown size`: btrfs compresses these files to about a quarter, so `du` and disktree overstate the gain. Then offer what applies, and wait for a yes that names each one:

- **Nothing.** Go drops entries unused for 5 days, checking at most once a day. If `expires by itself` covers most of the cache, the next Go command does the work.
- **Clear the cache** with `go clean -cache`. It empties the cache for every Go project, so each one's next build is slow once. It leaves downloaded modules alone; don't add `-modcache`. Never delete single entries by hand.
- **Delete leftover build folders.** The audit lists `go-build<number>` folders that killed builds left behind. Delete only listed ones older than a day.
- **Stop the copies** with `-trimpath`, when the audit says `OFF`. Checkouts with the same code then share entries. Edits still add new ones, so this slows growth and does not cap it. `go env -w` replaces the whole value, so keep the flags the audit printed: `go env -w GOFLAGS='<existing flags> -trimpath'`. First check that no test finds files through `runtime.Caller`, which stops returning real paths. Say that stack traces will show module paths and a debugger may need a path mapping. A `GOFLAGS` environment variable overrides this setting.

Re-run the audit just before clearing or deleting. If `running now` is not `none`, wait: removing files under a running build can break it.

## Report

Disk space before and after, the worktrees removed, and each one held with its reason. For the Go cache, what was cleared, the space `df` shows it freed, and whether `-trimpath` is on.

Adapted from the worktree cleanup playbook in [pstack](https://github.com/cursor/plugins/tree/main/pstack) (MIT, Lauren Tan).
