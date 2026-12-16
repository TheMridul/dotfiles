---
name: tdd
description: "Write the failing test before the code. Use for an explicit TDD request, a new feature or logic change in a large codebase, or a bug with a cheap local test path. Skip when testing needs costly or unclear setup."
---

# TDD

Make the wanted behavior executable before changing production code: a focused test that fails before the change and passes after it.

- **Bug:** the test reproduces the bug. It is also the proof that the bug is real; without a failing run, report the bug as unproven.
- **Feature or logic change in a large codebase:** write the test for the new behavior first, from the caller's side, and confirm it fails because the behavior is missing, not because of a typo or a missing import. Then implement until it passes. For a feature with several behaviors, take them one at a time: one failing test, the code for it, then the next.

Do not force a test when it would be impractical. If the available test would require broad harness setup, brittle mocks, slow end-to-end infrastructure, production-only state, vague reproduction steps, or large unrelated fixture churn, skip adding a new test and use the closest useful verification instead.

## Workflow

1. **Understand the behavior.** Identify the intended behavior, current behavior, affected path, and smallest observable reproduction.
2. **Choose the narrowest executable check.** Prefer the closest unit, component, integration, or regression test already used for that codepath. If no practical test path is obvious, do not create one from scratch just to satisfy the workflow.
3. **Write the failing test first.** Add the smallest focused test that would have caught the bug. The test should encode intended behavior, not mirror the current implementation.
4. **Run the new test before fixing.** Confirm it fails for the intended reason. If it passes or fails for an unrelated reason, correct the test or reproduction before editing the implementation.
5. **Make it pass.** Make the smallest production change that satisfies the intended behavior while preserving nearby contracts.
6. **Rerun the regression test.** Confirm the test now passes.
7. **Run nearby validation.** Run relevant adjacent tests, type checks, lint, or scenario checks when the change has broader risk.

## If a Failing Test Is Impractical

Do not silently skip the regression step. Before fixing, explicitly explain why a failing test is impossible or not worth the cost, then choose the closest executable regression check available. Examples include a targeted script, manual reproduction command, browser automation, snapshot comparison, log assertion, or focused integration check.

Prefer no new test over a bad test. A bad test is one that mostly tests mocks, encodes current implementation details, depends on timing or unrelated global state, needs expensive infrastructure for a small fix, or would be deleted immediately after proving the fix.

## Guardrails

- Do not change tests merely to match a wrong implementation.
- Do not weaken existing assertions unless the expected behavior has genuinely changed and the reason is clear.
- Keep the regression test focused on the bug; avoid broad fixture churn or unrelated coverage expansion.
- Do not add tests when the practical signal is weak; use manual or scripted verification and say why.
- If the bug is flaky, make the test deterministic where possible and document the signal being locked down.
- If the bug exposes a broader class of failures, first land the focused regression path, then consider additional sibling coverage.

## Final Response

Report the evidence, not just the outcome:

- Name the failing-before test or executable check and the failure it produced.
- Name the passing-after test run and any nearby validation performed.
- If failing-before evidence could not be demonstrated, state why and describe the closest regression check used instead.

## Model quirks

For Astra, stop once the relevant regression and required adjacent checks pass. For Sonnet 5.5 at low effort and Haiku 5.5 at low or medium, require actual check output before accepting completion; a command that failed to start is not passing evidence. See [model quirks](../orchestrate/references/model-quirks.md) only when adapting the workflow for that model.
