---
name: orchestrate
description: "Split broad work in a large project across agents on several providers, models, accounts and subscriptions, then integrate and verify the result. Use for /orchestrate, work too big for one session (a migration, a cross-cutting feature, a repo-wide fix), or a request to use other models, providers or accounts. Skip small tasks where coordination costs more than doing the work."
---

# Orchestrate

You are the lead. You own the plan, the integration and the final verification. Workers are independent sessions on whichever provider, model and account fits their slice. Do not hand back a pile of worker transcripts as the answer.

## 1. Take inventory

Know what you can run before you plan.

- **In T3 Code:** call `orchestrator_capabilities` once. Each provider instance is one account or subscription: two Claude instances are two separate logins with separate quotas, even with the same models. Note which instances are disabled. A slice's account, model and effort map onto `delegate_task`'s `target.providerInstanceId`, `target.model` and `target.options`; [T3 execution](references/t3-code.md) lists every field.
- **Outside T3:** check which CLIs are installed and signed in (`claude`, `codex`, `opencode`, `copilot`). [claude-cli.md](references/claude-cli.md) has the tested Claude command shapes. For another CLI, read its `--help` before launching.
- Search `~/.agents/memory/MEMORY.md` for "accounts" for which account covers what.

Account rules:

- Work repositories (the `dhanly-in` organization and its clients) run on the work account, and personal repositories run on the personal one. Never move a slice across that line without asking.
- Use subscription logins. Do not switch to API-key billing unless Mridul asked.
- OpenRouter has no paid credits: use only its free models (IDs ending in `:free`, or the `openrouter/free` router) and OpenCode's own free models. A paid OpenRouter model will just fail. Free models are rate limited and weaker, so give them bounded, low-stakes slices (searches, extraction, a second opinion) and verify their output harder.
- Spread a long run over several accounts or providers so one subscription's rate limit cannot stall all of it.

## 2. Plan the slices

1. Read the applicable `AGENTS.md` files and the current worktree.
2. State a concrete done condition for the whole job.
3. Split the work into independent slices, each owning its own paths. When slices meet at an interface, fix the contract first with the **architect** skill, before anyone writes code against it.
4. In a large codebase, each implementation slice starts from a failing test for its behavior (the **tdd** loop). Include the test command in the slice's brief.
5. Assign each slice a role, provider, model, effort and account. Match model to work: the strongest available model for design, hard debugging and judgment, a faster model for bounded extraction, mechanical edits and searches. Review a slice with a model from a different provider than the one that wrote it.
6. Keep the team small. Two or three concurrent workers is usual. Go beyond four only when the slices are truly independent and the integration cost stays low.

Before launching, tell Mridul the plan in one short table: slice, role, provider and model, account. Ask first only when the run would use noticeably more quota than usual, or would touch a paid route.

## 3. Brief and isolate

Every worker gets a self-contained brief: goal, exact scope, allowed and forbidden paths, the relevant rules (workers do not inherit your context), the test or check that defines done, required evidence, and the report format. Tell the worker to read the source `AGENTS.md` files as well when it can.

- **Read-only workers** (investigation, review, test analysis) may share the checkout. Forbid edits in the brief and enforce it with tool restrictions where the harness offers them.
- **Writers** each get their own git worktree. Never let two writers edit one checkout. Writers need a clean baseline: with relevant uncommitted user changes, use read-only workers and implement in the main checkout yourself. Do not stash, discard or omit those changes.
- Workers do not commit unless the plan says so. You integrate.
- Never put secrets in a brief. Grant no more filesystem, network or mutation access than the slice needs.

## 4. Launch and drain

- **In T3 Code**, read [T3 execution](references/t3-code.md). It replaces shell launch, manual worktrees and polling. Use `delegate_task` children for work that finishes within this session. When the job must outlive the session (a pipeline of triage, fix, verify and PR; a nightly run; anything that waits days or on a person), write a T3 workflow instead, following [t3-workflows.md](references/t3-workflows.md).
- **Outside T3**, launch independent workers as separate tool calls, capture each session ID, and resume a session for follow-ups rather than starting over.

Set a deadline per slice. A failed or timed-out worker is a dropout: retry once with a narrower brief, on another account or provider if the cause was a quota or rate limit, and say so in the next update. A progress-only message is not completion; check the slice's done condition.

## 5. Integrate and verify

Read every report and inspect every diff. Treat each worker's claims, including "tests pass" and "found a bug", as unproven until you rerun the command yourself. Resolve conflicts between slices by running the code, not by majority vote. When two workers attempted the same slice, pick the stronger base and graft by hand (the **arena** skill covers this).

Run the full done condition on the integrated result in the main checkout. Preserve unrelated user changes.

## Browser tasks in the logged-in browser

Hand browser steps to a Claude worker, whose Claude in Chrome extension is set up in Brave Origin. From Codex, prefer its own `chrome` plugin when its extension is installed. Outside T3, `claude -p --chrome` needs network access, which the Codex sandbox blocks, so request an unsandboxed run for that one command. Have the worker stop and report any password, passkey or 2FA prompt.

## Report

- The result, and the done-condition check that proves it, with its output.
- A table of slices: provider, model, account, outcome, and what was kept from it.
- Dropouts, reassignments and quota limits hit.
- Remaining limitations, and temporary worktrees or branches left behind. Removing them is a deletion and needs the approval `AGENTS.md` asks for.

## Model quirks

Read the relevant section of [model quirks](references/model-quirks.md) when writing a brief for that model. A progress-only turn does not complete an Opus 5.5 worker, and Astra workers need the done condition and approval boundary stated outright.
