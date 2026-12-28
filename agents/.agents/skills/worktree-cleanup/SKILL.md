---
name: worktree-cleanup
description: "Audit a repo's git worktrees and remove the ones that are merged, clean and unused, then clean up package, build and container caches (uv, pnpm, npm, Go, Gradle, podman and more). Use for worktree cleanup, pruning stale T3 worktrees, freeing disk space, or clearing a large ~/.cache."
---

# Worktree cleanup

Removing a worktree deletes files that no review will catch, so audit first, get a yes, and remove only what passed every check. Read the repo's own AGENTS.md rules on branches and worktrees; they win over this file.

If the request is only about caches, skip to step 5.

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

## 5. Caches

Do this after any worktrees are removed, because a removed worktree leaves its packages, builds and images behind in shared caches. Run the read-only audit:

```bash
~/.agents/skills/worktree-cleanup/scripts/cache-audit.py [--min MIB]
```

It prints one row per cache with its size, whether something is using it, and the tool's own cleanup command. Act by kind:

| Kind | Meaning | What to do |
|---|---|---|
| `prune` | The command drops only what nothing uses | Offer first: it costs little |
| `clear` | The command empties the cache, so the next install or build is slow and may need the network | Offer when the space is worth it |
| `expires` | The tool removes old entries itself | Leave it unless space is short |
| `unknown` | Not a package cache the script knows | Look inside and find what made it. Never clear it on its name alone |

Show the list with sizes and wait for a yes that names each cache. The size is not the gain: `prune` keeps what is in use, and compression and shared files make `du` read high. Say so, and report what `df` shows afterwards.

Re-run the audit just before acting, and skip any row whose `IN_USE` is `yes`. Use the printed command, not `rm`. Notes per cache:

- **uv.** `prune` waits for running `uv run` and `uvx` programs, so it can look stuck. Don't add `--force`. Existing virtualenvs keep working.
- **pnpm.** `prune` drops packages that no project on this machine still uses, which is what removed worktrees leave.
- **podman and docker.** Prune untagged images only. Never add `-a` or `--volumes`, and never remove a container or volume without a decision on that one: they can hold databases. If an agent sandbox blocks podman, give the user the command.
- **Gradle.** It has no cleanup command and drops entries unused for about 30 days. To go further, stop its daemons, then ask before removing one old version's folder under `~/.gradle/caches`.
- **Browser profiles, models and app data** in `~/.cache` are `unknown` on purpose. A model may be a long download, and a hand-made folder may be someone's only build output.

### Go

Go puts the checkout path in each compiled package's cache key, so every worktree stores its own copies. When the Go build cache is large, see where it came from (about 20 seconds for 120 GiB):

```bash
~/.agents/skills/worktree-cleanup/scripts/go-cache-audit.py [--top N]
```

Report `clearing frees`, not `shown size`. Then offer what applies:

- **Nothing.** Go drops entries unused for 5 days, checking at most once a day. If `expires by itself` covers most of the cache, the next Go command does the work.
- **Clear it** with `go clean -cache`, for every Go project at once. Downloaded modules stay. Never delete single entries by hand. If `running now` is not `none`, wait: removing files under a running build can break it.
- **Delete leftover build folders.** Only the `go-build<number>` folders the audit lists, and only those older than a day.
- **Stop the copies** with `-trimpath`, when the audit says `OFF`. Edits still add entries, so this slows growth and does not cap it. `go env -w` replaces the whole value, so keep the flags the audit printed: `go env -w GOFLAGS='<existing flags> -trimpath'`. First check that no test finds files through `runtime.Caller`, which stops returning real paths. Say that stack traces will show module paths and a debugger may need a path mapping. A non-empty `GOFLAGS` environment variable overrides this setting.

## Report

Disk space before and after, the worktrees removed, and each one held with its reason. For caches, each one cleaned and the space `df` shows it freed, and each one left with its reason.

Adapted from the worktree cleanup playbook in [pstack](https://github.com/cursor/plugins/tree/main/pstack) (MIT, Lauren Tan).
