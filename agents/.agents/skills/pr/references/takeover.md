# Take over existing work

Finish the original goal and keep the original contributors' credit. Do not defend an implementation just because another agent built it.

1. Read the source PR, branch or thread, including review findings and the user's later corrections. Resolve it to the actual code and current head, and account for uncommitted work. The handoff is context, not proof.
2. For a replacement PR, import the original commits onto a new branch and add your fixes as separate commits. Do an in-place or stacked continuation only when asked. Do not touch the original PR or unrelated work without permission.
3. Keep Git authorship and any human co-author trailers. Credit the original contributors and link the original PR in the description. If the work will be squashed, keep human credit in the merge commit with verified identities, never guessed emails.
4. Bring it up to date with [modernize.md](modernize.md). Rework only what the same goal needs; simplify without dropping intended behavior. Recheck the source PR before filing, since it may have moved.
5. Reproduce the original failure and run the real workflow. Green mocked tests do not prove the user experience works. Say what stays unverified.
6. File or update with [file.md](file.md), then [babysit.md](babysit.md). Merge or close the original only when authorized.

Report what you inherited, what you changed, how you verified it, how credit was kept, and any open decision.
