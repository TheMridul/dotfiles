---
name: correct
description: "Find the mistakes agents keep repeating in a repo and block each one with structure, types, lint or tests before falling back to a written rule. Use for /correct, 'agents keep doing X', or a request to stop a recurring mistake."
---

# Correct

The same mistakes keep coming back in this repo. Change the repo so the next agent cannot make them, instead of adding another sentence it may not read.

Assume the next contributor sees only the files it opened, copies the nearest example, and takes the shortest path that passes the checks.

## 1. Find the mistake classes

Read the sources that record corrections: fix and revert commits, pull request review comments, AGENTS.md rules that read like scars, matching entries in `MEMORY.md`, and comments that explain a workaround. Search for the topic the user named first. Without one, take a recent window, such as the last two months, rather than the whole history.

Group what you find into classes. A class counts once it has happened twice, or once if the user just corrected it. Give each one its evidence: commit, pull request or thread. Drop any class you cannot back with evidence.

## 2. Pick the highest level that works

1. **Structure.** Give the state one owner and the task one supported way. Hide internals so the wrong import fails. Replace hand-synced lists with one source. Delete the dead code an agent would copy.
2. **Types, then lint or a CI check.** Make the bad state fail to compile. If it still compiles, add a check whose error names the function or file to use instead. If the bad pattern is already common, fail only on new uses.
3. **Tests.** Test the behavior. Fix or delete a test that still passes when the behavior breaks, or that fails when only the internals change.
4. **A written rule.** Only for judgment calls. Nothing fails when an agent skips it.

Prefer the checks the repo already runs to a new tool. A small script in the existing check command beats a new lint framework.

## 3. Agree on the scope

Show the classes ranked by how often they happened and what they cost, with the level chosen for each. If the user asked only for the analysis, stop there. Otherwise fix the top few, three at most unless the user names more. Ask first when a fix changes architecture, adds a dependency, or touches a shared CI configuration.

## 4. Fix and prove

Keep each class a separate change. Follow the repo's own branch and commit rules; this skill does not authorize a commit or push.

Prove each check against a real past mistake: reintroduce it, or run the check on the old commit in a scratch copy, and confirm it fails for the right reason. Then confirm the current tree passes. A check that has never failed is unproven, so say so. Run the same command locally and in CI.

An exception goes on the offending line with its reason, an expiry date, and the name of the person who approved it.

## 5. Shrink the written rules

Once a check enforces a rule, cut that rule in AGENTS.md to a short line naming the check, or delete it when the mistake is no longer possible. The file should get shorter. Keep rules that nothing enforces, and do not remove one the user wrote without saying so.

Keep a small table in the project's AGENTS.md that pairs each rule with what enforces it (`check`, test, type, or `none`). When the user corrects an agent and the rule was already in the table with `none`, that is a repeat: fix it at the highest level in the same change instead of rewording the rule.

## Report

For each class: the evidence, the level chosen, why a higher level did not work, and the output of the check failing on the old mistake. List the classes you found but left alone.

Adapted from `correct` in [pstack](https://github.com/cursor/plugins/tree/main/pstack) (MIT, Lauren Tan).
