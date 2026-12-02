---
name: project-setup
description: "Set up shared project instructions (AGENTS.md, .agents/) for a new or existing project, or write minimal project rules. Use for new-project scaffolding, adding AGENTS.md to a codebase, or 'just rules'."
---

# Project setup

Pick the mode that fits the request:

- **New project:** create the requested scaffold and AGENTS.md.
- **Existing project:** inspect the codebase, then add the missing instructions.
- **Just rules:** write a concise AGENTS.md only, with no design documents or plans.

## Every mode

Read the applicable AGENTS.md files first. Write a concise root AGENTS.md with only what changes how an agent should work here: real development and validation commands, non-obvious conventions, and layout. Check commands against the manifests. Include user preferences only when established, and keep them distinct from observed conventions.

Keep shared resources in the project's .agents/ and its memories in .agents/memory. Add an index only when there is something to index. User-wide skills belong in ~/.agents/skills and non-project memories in ~/.agents/memory. Do not create provider-specific instruction files.

Do not add automatic commits, per-response work limits, forced approval pauses, invented design bans, or a sample stack. Follow existing Git conventions. Ask only for a missing choice that changes the result and cannot be inferred. Finish the local setup without a separate approval; ask before outward actions under the applicable AGENTS.md rules. Report what was created and any command that could not be verified.

## New project

Use the stack, package manager, and constraints already given; do not impose others. When design or planning documents are requested, write docs/design.md and docs/plan.md at the depth needed, with completion checks. A checkbox does not authorize a commit or deployment. Run the relevant generated command, build, or configuration check.

## Existing project

Inspect package manifests, scripts, configuration, callers, and recent Git history before writing. Preserve existing conventions and instructions. Add docs/plan.md only when a plan is requested or the setup needs one, and describe the current scope rather than inventing features.

## Model quirks

Create only the requested setup files. See [model quirks](../claude-collab/references/model-quirks.md) when tuning for a model.
