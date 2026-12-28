# T3 Code execution

Use this route when running inside T3 Code. Outside T3, keep the skill's native or CLI workflow. Host instructions take precedence over these defaults.

## Which tool

- Native subagents for same-provider work with inherited settings and no separate checkout. T3 `delegate_task` for another provider, another account, explicitly chosen settings, background work, or a separate checkout.
- Call `orchestrator_capabilities` once before the first delegation, and again only after an error. Pass `search` to find a model it left out of the short list (for example `search: "free"`). Use its real `providerInstanceId`s, models and option ids. Never switch account or provider silently, and never fall back to a shell CLI when T3 refuses.

## `delegate_task` fields

| Field | Use |
| --- | --- |
| `task` | The whole brief. The child gets no parent history. No secrets. |
| `title` | Short name for the child thread. |
| `role` | `implementation`, `research`, `review`, `design`, `test` or `general`. Match the slice. |
| `target.providerInstanceId` | The account. Each instance is its own login and quota, so this is how work goes to the personal or work subscription. |
| `target.model` | A model id from that instance's list. |
| `target.options` | Provider-specific settings. Effort is `effort` on Claude, `reasoningEffort` on Codex, `thought_level` on Antigravity and `variant` on OpenCode. Also `fastMode` (Claude), `serviceTier` (Codex). Given values override inherited ones. |
| `target.environmentId` | Run on another linked machine (`t3_environment_links`). |
| `isolation` | `worktree` for every writer: a fresh checkout from the parent commit, without uncommitted edits. `shared` (default) for read-only work. |
| `mode` | `async` (default). `wait` only when this turn cannot continue without the result; it waits at most 45 s. |
| `interactionMode` | `plan` makes a child plan before acting. It is not a read-only boundary. |
| `runtimeMode` | Omit unless Mridul asks for a supervised child. Narrow modes pause for approval; they are not read-only. |

### Gemini children

Gemini (Antigravity, or a Gemini model on OpenCode) has no auto-approval classifier, so it stalls on approvals unless it runs in full access. T3 refuses a child mode broader than the parent's (`runtime_mode_escalation_denied`), so pass `full-access` only when the parent already runs in it. Otherwise launch the Gemini child normally, then right away tell Mridul its link and that it needs switching to full access; Mridul switches it after it starts. Don't wait on that before launching other children, and never change the parent's or child's mode yourself.

## Running children

- Give each child a self-contained brief: intent, scope, source instruction paths, evidence, checks and the done condition. Children do the work themselves unless the brief allows delegation.
- Never create a child's checkout in the shell or ask the child to make one. With a dirty baseline, prefer read-only children and integrate in the parent.
- For read-only reviewers, forbid edits in the brief. A prompt rule is weaker than the CLI's enforced tool allowlist; say so rather than claiming read-only.
- Keep each `taskId` and returned link. Follow the tool's `next`: when completion wakes the parent, end the turn instead of polling, sleeping or adding a watcher. `task_cancel` a child you no longer need.
- Every new review or re-check is a new `delegate_task`, with the findings and objections in the brief, never a message into an old child thread. Create top-level threads only when Mridul asks for one.
- Inspect each returned diff and verify the integrated result. Isolated edits are not merged for you.
- Refer to child threads by their returned link, verbatim.

## Longer runs

- A multi-stage job that must survive restarts, wait days, wait on pull requests or ask for approval mid-run is a T3 workflow (`~/.t3/workflows/*.ts`, a Labs feature). Workflows launch agents on any provider instance with `agent(...)`, cap concurrency with pools, and journal every step. Read [t3-workflows.md](t3-workflows.md) before writing one. If `t3 workflow` says workflows are off, ask Mridul to turn them on in Settings → Labs; do not edit the settings yourself.
- In a workflow, `agent(...)` picks the account with `model: { instanceId, model, options }`, where `options` is `[{ id, value }]`. Wrap each account's agents in a pool named after the instance (`within("claude-dhanly", { limit: 2 }, ...)`) so no run can flood one subscription, and use `agent.try` to retry a failed slice on a second account.
- Stop a running workflow with `t3_workflow_stop`, which stops the workflow but not its thread.
- A single prompt on a timer is a scheduled task (`schedule_task`), not a workflow.
