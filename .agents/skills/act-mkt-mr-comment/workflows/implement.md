# Stage: implement

Apply only approved implement verdicts in bound workspaces. Revalidate identity/head, dirty baselines and prior progress; use prepared-workspace `--check` per [task workspace](../generic/task-workspace.md). A changed launch cwd never authorizes a new root/branch. Reconstruct missing resources or prepare standalone editable worktrees only when explicitly included in the approved plan, at recorded paths; register newly owned resources and validate the resulting manifest/baselines before edits. Reply/evidence-only work needs no editable worktree.

Edit approved paths only in `primary`/`editable` cwd; references remain read-only. Apply repository guidance and the approved fix groups, exclusive ownership and testing rationale. Reuse established helpers and meaningful single-responsibility functions. Honor test mandates/waivers; do not add production hooks/UI solely for tests. The parent integrates and inspects combined changes, reusing valid results and rerunning invalidated checks.

After any approved preparation, implementation edits files and runs approved local checks only. Do not stage, commit, amend, push, fetch/pull, call host APIs or post replies. Never add source/test comments, including delegated fixes. Evidence-only work exercises the approved scenario or reuses valid same-revision proof; retain observed outcome, revision/environment and sanitized capture in task artifacts. Record unexecuted checks as outstanding.

Verify actual progress rather than trusting earlier “done” messages. Carry the complete publication contract, including declines/no-action entries, into verification.

`ready`: approved local changes/checks complete; delivery not run. `refresh`: changed source assumptions/scope/commands. `handoff`: transient local failure. `blocked`: no safe authorized implementation.

## Required response

# Completed

validated context, per-repository starting/ending HEAD, scoped diff versus baseline, command results/uncommitted state and approved contract; confirm no staging/commit/push/reply.

# Remaining

exact local work, or None.
