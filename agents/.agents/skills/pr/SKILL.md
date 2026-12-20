---
name: pr
description: "GitHub pull request work: file a PR, babysit it through CI and review bots, reply to review comments, modernize or rebase an old PR, 'catch up' or 'catch me up' on an old thread, take over someone else's PR, or 'full send' (to merged) and 'full stop' (to merge-ready). Read only the reference for the mode asked."
---

# Pull requests

Pick the mode and read only its reference.

| Say | Mode | Read |
| --- | --- | --- |
| "file a PR", "open a PR" | File a short, problem-first PR | [file.md](references/file.md) |
| "babysit", "watch this PR" | Watch CI and review bots, fix real findings | [babysit.md](references/babysit.md) |
| replying on GitHub | Any comment or review reply | [comments.md](references/comments.md) |
| "modernize", "rebase this PR" | Bring an old PR up to date, rework it, or drop it | [modernize.md](references/modernize.md) |
| "catch up", "catch me up" | Decide if an old thread still matters, then drop and settle it, or modernize and summarize it | [catch-up.md](references/catch-up.md) |
| "take over" | Finish someone else's PR, branch or thread | [takeover.md](references/takeover.md) |
| "full send", "full stop" | End to end, to merged or to merge-ready | [full-send.md](references/full-send.md) |

Rules for every mode:

- No AI attribution anywhere: no model or harness blurb in titles, descriptions, commits or comments (`~/AGENTS.md`).
- Merge `dhanly-in` PRs from inside the repo with `gh pr merge <n> --author-email "$(git config user.email)"`, never a harness merge tool. Merge only when asked, or under full send.
- Check titles, descriptions, comments and attachments for secrets and private details before posting.
- Prove every change before pushing it. Keep a permanent test only if it clears the repo's testing bar; otherwise say `Tests kept: none` and show the proof.
- Keep the PR small. If review fixes start growing it meaningfully, stop and check with Mridul.
- Times in reports are IST.
- If the GraphQL rate limit runs out (`gh api rate_limit --jq .resources.graphql`), use REST: `gh api repos/<owner>/<repo>/pulls/<n>` and `.../commits/<sha>/check-runs`.

Review loops before filing ("sol loop", "council") live in the **interrogate** skill.

Adapted from [tstack](https://github.com/t3dotgg/tstack) (MIT, Theo Browne).
