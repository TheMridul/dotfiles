---
name: interrogate
description: "Adversarially review a change, design or plan with independent reviewers; only findings proven by a run survive. Use for /interrogate, 'multi-model review', 'challenge this', and the fix-and-re-review loops 'sol loop' and 'council'."
---

# Interrogate

Use independent reviewers to try to break a code change, a design, or a plan. A finding survives only when a run proves it. Give them the same intent, diff, and rubric. Different models may expose different blind spots, but agreement is a lead to verify, not proof; a lone finding can still be the most serious one.

The deliverable is a synthesized verdict. Do NOT auto-apply changes, except in loop mode below.

## Execution in T3 Code

When running in T3 Code, read [T3 execution](../orchestrate/references/t3-code.md) before launching workers. That route replaces shell launch, manual worktree creation, polling, and session-resume instructions below; retain the task framing, review, synthesis, and verification requirements. Outside T3, keep the existing workflow.

## Step 1, Determine Scope

Identify what to review from context:

- If the user points at specific files or a diff, use that
- If on a feature branch, run `git diff main...HEAD` (or the appropriate base branch) for the full changeset
- If the user's message references recent work, gather the relevant files
- For a design or plan, reviewers prove findings by running a prototype or probing the current tree

Package the diff (or file contents) plus any surrounding context files the reviewers need to understand the code.

## Step 2, State the Intent

Before spawning reviewers, state the intent explicitly. What is this code trying to accomplish? Derive this from:

- The user's message
- Commit messages
- PR description if one exists
- The code itself

Write one clear paragraph. Reviewers challenge whether the work achieves the intent well. If intent is unclear, state a reasonable assumption and continue; ask only when the answer would change what should be reviewed.

## Step 3, Spawn Reviewers

Choose the smallest useful set, usually two reviewers for a focused change and more only when the change has distinct risk areas. Use the agent mechanism and model choices available in the current environment. Separate context matters more than filling a fixed roster.

Reviewers never edit the code under review. Give each one its own scratch directory or worktree for repro scripts and tests, including any uncommitted changes in scope, so it can run the real code. If a reviewer can only read, its findings start as unproven and you run the check in Step 4.

Runs stay local: no production or shared systems, live credentials, or real messages and payments.

Read [`reviewer-prompt.md`](reviewer-prompt.md) and fill in the template with:
1. The stated intent
2. The diff or file contents
3. The review rubric from [`rubric.md`](rubric.md)
4. The code-quality lens from [`code-quality-review.md`](code-quality-review.md)

The same filled template goes to all reviewers, so every reviewer applies the code-quality lens.

Each reviewer produces structured findings as described in the prompt template. Tell them to leave out anything they did not run, including style, naming and risks that need a future change to matter, and that no findings is a valid result.

## Step 4, Synthesize

As results come back, build a unified picture:

1. **Parse all findings** from the reviewers
2. **Check repeated findings** against the actual code. Repetition can help prioritize investigation, but does not establish correctness.
3. **Check lone findings** on their merits, especially for security and correctness.
4. **Deduplicate**. Different reviewers may describe the same issue differently. Merge findings that share a root cause and note which reviewers raised it.
5. **Prove what matters.** For every finding headed for Act on, rerun the reviewer's command yourself, or write the smallest failing test or script that shows the problem. If the run does not show the failure, dismiss the finding. If it cannot be run safely or cheaply, keep it out of Act on and label it unproven.
6. **Note disagreements**. If one reviewer flags something and another explicitly says the opposite, that's useful context for the verdict.

## Step 5, Lead Judgment

You are the lead reviewer, a pragmatic senior engineer, not a neutral aggregator.

Read [`lead-judgment.md`](lead-judgment.md) for the full framework. Reviewers only see a slice of the codebase. You have the full context (the goal, the constraints, the timeline, which tradeoffs were already considered). Use that context aggressively.

Categorize every finding using these buckets:

- **Act on**. Real issues affecting correctness, security, or maintainability given the actual goals, each shown by a run you repeated. These would block a real PR. For a maintainability issue, the run can be a search or count that shows the cost, such as the duplicated callers.
- **Consider**. Legitimate points, but you're not sure they outweigh the cost of addressing them right now, or serious ones nobody could prove. Mark those **unproven** and say what would prove them. Worth the user's attention.
- **Noted**. Technically valid but not actionable. Context-dependent, premature optimization, or low-impact given the current stage.
- **Dismissed**. Wrong, nitpicky, or missing context. Brief explanation why.

For each finding, include:
- Which reviewer(s) raised it
- The category (act on / consider / noted / dismissed)
- A one-line rationale for the categorization

## Output Format

Present the verdict in this structure:

### Intent
> [The stated intent paragraph from Step 2]

### Reviewers
- Reviewer [label]: [setup used], [N findings] (one bullet per reviewer)

### Act On
[Findings that should be addressed. For each: description, which reviewers raised it, why it matters, the command that proves it and the output it printed.]

### Consider
[Findings worth thinking about. For each: description, which reviewers raised it, tradeoff involved, and "unproven" where no run backs it.]

### Noted
[Valid but low-priority. Brief list.]

### Dismissed
[Rejected findings with brief rationale. This shows the user what was filtered out and why, so they can override your judgment if they disagree.]

### Agreement Map
[Where did reviewers agree, where did they diverge, and what does the pattern of agreement/disagreement tell us?]

## Loop mode: "sol loop" and "council"

Here the reviewers' findings get fixed and re-reviewed until they approve. Before round 1, address outstanding PR comments and run the repo's checks.

- **Sol loop:** one reviewer, GPT Sol on Codex (or the model Mridul names). Up to 3 rounds, 5 for security, auth, permissions, data loss or concurrency.
- **Council:** two reviewers from two other providers (for example GPT Sol and Gemini), or the models Mridul names. Each gives a score out of 10. "council N" means loop until every reviewer gives N/10. After launching a Gemini reviewer, give Mridul its link to switch it to full access each round; see [T3 execution](../orchestrate/references/t3-code.md#gemini-children).

Each round's brief: review only, no edits, commits, pushes, PR comments or subagents; the repo path, base SHA and diff command; intent; out-of-scope areas; check results. Ask for real bugs, broken callers and mismatches with intent, and for unneeded code, guards or low-value tests to delete. No style unless it hides a bug, and no test requests unless the reviewer names the realistic regression existing checks miss. Reply format: `VERDICT: APPROVE` or `CHANGES`, then one line per finding: `S1 [blocker|should|nit] file:line issue. Fix: ...`.

Handle findings with Step 4's proof rule. Agree: make the smallest fix and prove it. Disagree: reply with `file:line`, a test, or output. Nit or out of scope: decline in one line. Do not edit until every reviewer of the round has finished. Re-run checks and `git diff --shortstat <base>`; if the diff grew meaningfully from review, stop and ask Mridul.

Run another round only while a blocker or `should` is open, or behavior code changed since the last review. Each round is a fresh delegate with the original brief, what you fixed or disputed with evidence, and the diff since last round; reviewers mark each old ID `resolved` or `still open`. Stop early when a round has only nits. Hitting the round limit is not approval: summarize both sides in two or three lines and let Mridul decide.

Do not push during the loop. Report rounds, models, scores per round (write `no score` rather than inventing one), diff size before and after, declined findings, and whether you pushed. Put a council score table in the PR description, not a comment, when a PR is open.

## Model quirks

For Astra, request the independent review passes explicitly. For Sonnet 5.5, keep the review scoped to the diff and its edits inside the scratch copy. For Haiku 5.5, keep the brief bounded and require source evidence for each finding. Do not demand a minimum finding count. See [model quirks](../orchestrate/references/model-quirks.md) only when adapting the workflow for that model.
