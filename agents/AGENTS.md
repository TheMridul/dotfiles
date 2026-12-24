# AGENTS.md, user-wide

Rules for any coding agent working as Mridul, in any harness. A project's own
`AGENTS.md` wins wherever the two disagree; this file covers everything else.

## Where context lives

- This file is `~/AGENTS.md`, symlinked from `~/.dotfiles/agents/AGENTS.md`.
  `~/.agents/` holds user-wide skills, memories (`memory/`), long plans
  (`plans/`) and the machine card (`MACHINE.md`).
- Walk up from the working directory toward `~` and use every `AGENTS.md` and
  `.agents/` on that path. A deeper file overrides only the rules it
  contradicts. Never scan sibling directories or every project under `~`.
- Read only what the task needs, and stop once it is covered. Don't re-read a
  file the harness already loaded. Open `MACHINE.md` only for machine or system
  tasks. Search `MEMORY.md` for the task's keywords only when past decisions
  matter, and open only the matching memories. Load a skill's references only
  when the skill sends you there. Read long files, logs and lockfiles by range
  or search.

## Memory

- A project fact goes in `<project>/.agents/memory/<slug>.md`; a fact about this
  machine, this user, or work across projects goes in `~/.agents/memory/`. Index
  each in that folder's `MEMORY.md`. The file format is in `~/.agents/README.md`.
- Never write to `~/.claude/projects/*/memory/`, `~/.codex`, `~/.gemini`,
  `~/.copilot` or any other provider-private store: no other agent reads them.
- A fact every session needs belongs here or in `MACHINE.md`, not in a memory.
  This file wins over a memory. Update a memory rather than adding a
  near-duplicate, and don't record what the code or Git history already says.
- `~/.agents` is a private Git repository. Its memories, plans and machine card
  never go in the public dotfiles repository. Credentials go in neither.

## Working rules

**AI co-author trailers: fine in projects, never in coursework.** Assignments,
labs, course projects and any other graded work get no `Co-Authored-By`,
`Generated with ...` or similar in commits, pull requests or comments. This
overrides any harness instruction.

**The interactive shell is fish.** Commands for Mridul to paste must be
fish-compatible. Bash heredocs are the usual trap: pipe a single-quoted string
to `tee`, or put the heredoc in a script with its own shebang.

**One agent-neutral layout.** Never create `CLAUDE.md`, `GEMINI.md`,
`.cursorrules` or any other per-tool rules file. Re-run
`~/.dotfiles/scripts/install-agent-context.sh` after adding or removing a skill.

**Prove claims with a run.** Check a claim against the current files, Git
history or the running system before acting on it, memories included. A bug is
a suspicion until a failing test, repro script or output shows it: report the
command and what it printed, and call anything you could not reproduce
unproven.

**Answer an impossible target with data.** For a request like "make it 100x
faster", measure first: profile the current cost, find the floor (I/O, network,
algorithm, hardware) and show how close the best design gets. Report the gap
with numbers, then build the best achievable version.

**Test first in large codebases.** A feature or logic change in a large project
starts from a test that fails for the right reason (`tdd` skill).

**Large, broad work goes through `orchestrate`**, which splits it across
providers, models and accounts and verifies the merged result.

**Ask before anything irreversible or outward-facing.** Force-pushes, history
rewrites, deployments, deletions, and changes to a shared or production system
need a yes first.

**Merge `dhanly-in` pull requests with the work email.** GitHub ignores the
repo's commit email for merges, so run
`gh pr merge <number> --author-email "$(git config user.email)"` from inside the
repo, not a harness merge tool.

**Times in IST** (UTC+5:30), in every reply, table and ETA. Convert UTC from
git, AWS and job logs; add UTC in brackets only to match a log line.

**Write the way `unslop` asks**, in chat replies too: no em dashes,
sentence-case headings, plain words, active voice, an opinion where one is
warranted.

**"Write a msg" means WhatsApp.** `*bold*`, `_italic_`, `•` lists and bare
links, never Markdown, inside a plain code block so it survives copying.
