---
name: act-mkt-iterative-improvement
description: >
  Capture user corrections or recurring complaints about a skill or workflow's
  method as actionable GitLab/GitHub issues in that skill's source repository.
  Use when the user points out a repeated mistake, missing safeguard, or an
  ineffective step, or asks to remember a workflow lesson for improvement.
---

# Iterative improvement

Requires Python 3.9+, authenticated `glab` for GitLab or `gh` for GitHub, and Git
for source discovery.

Turn a concrete user correction into a durable, assessable improvement. Continue
the user's original task with the corrected behavior; issue capture should not
replace or delay that task. Capture useful corrections on the first occurrence,
without requiring the user to complain again. A normal application bug with no
skill-method lesson belongs in its application's workflow instead.

## Capture the lesson

1. Identify the skill actually used, the incorrect behavior, the user's intended
   outcome, and a short reproducible example or evidence reference. Distinguish a
   missing/incorrect skill instruction from an instruction the agent ignored.
   Do not present a suspected cause as verified or generalize a personal
   preference beyond the user's stated scope.
2. Resolve the **source skill repository**, using its installed source metadata,
   plugin manifest, or source checkout's Git remote. Installed caches and the
   application's current checkout may have different owners. Verify the skill's
   current source and path before attributing the issue. For this collection the
   source is `Activities/activities-marketing-tech/act-mkt` on GitLab. Do not guess
   the source of another collection; if unresolved, save a local draft and ask
   only for the missing repository.
3. Search open and closed issues and linked MRs/PRs for the same skill, symptom,
   and desired outcome, including issues without this skill's marker. Reuse an
   open issue's `problem_key` for repeat feedback. If a relevant legacy issue
   exists, add the structured lesson and marker there instead of creating a
   duplicate; the helper's `--issue` selects it. Check closed issues against the
   current implementation: a verified regression gets a new issue linked to the
   old one and a distinct problem key; do not blindly reopen completed work.
4. Prefer a CLI, script, lint/format rule, schema check, or regression check for
   deterministic behavior. Specify the input, command/check, expected result,
   and where it runs. For judgment-based behavior, state the goal, concrete
   decision method, representative examples, and observable evaluation rubric.
   A mixed improvement can contain both. “Be more careful” is not a solution.
5. Include achievable pass/fail acceptance criteria and the benefit. Attribute
   incidental repository problems separately, naming each repository and its
   deterministic measure (for example a lint rule, formatter, or repo-specific
   skill check). These side notes do not authorize arbitrary repository edits.

Use [the issue contract and input example](references/issue-contract.md).
Keep the title and all five sections concise. Include only the minimum evidence
needed; remove credentials, customer data, and private conversation details,
especially when the source repository is public.

## Publish and accumulate

This skill's normal use creates or updates an improvement issue when the user
invokes it or has authorized automatic feedback capture. Honor an explicit
draft-only request. Do not ask again for already-authorized publication.
An implicitly discovered skill alone does not grant new external-write permission;
without invocation or standing authorization, prepare the complete issue locally
before requesting publication. Never edit installed skills as a substitute for
fixing their maintained source.

Resolve `SKILL_DIR` to this installed skill directory. It works independently of
the repository root. Write the structured JSON to a local file, then:

```bash
python3 "$SKILL_DIR/scripts/improvement_issues.py" record --input /tmp/improvement.json
python3 "$SKILL_DIR/scripts/improvement_issues.py" record --input /tmp/improvement.json --apply
```

The first command previews the body without network access. The second checks all
issue pages for the stable problem marker, creates one issue or adds new evidence
to the matching open issue, and suppresses an identical repeat. To append to a
verified existing issue (including a legacy one), add `--issue 123`. Read its
current description and discussions first; comments supplement rather than
overwrite others' text. Never run concurrent publishers for the same repository
and problem: provider APIs do not offer an atomic uniqueness constraint.

Use `glab` for GitLab and `gh` for GitHub. In CodeMaster, preserve its authenticated
GitLab shim/proxy and use repository paths, not upstream hostname overrides.
Verify access with `glab api user` or `gh api user`; do not run GitLab login/status
flows to repair proxy authentication. Helpers send JSON via stdin, never shell
interpolation. After a timeout, query remote state before retrying a write. If
publication fails, preserve the complete local draft and report the blocker;
do not claim an issue exists.

Return the issue link, the lesson captured, and any unresolved attribution.
Recording that issue does not authorize a skill-source edit, a skill-change
commit, or a skill-change MR. Resume any independent original task. The issue
is the durable learning record; memory may index its link but never replaces it.

## Issue-only boundary

Feedback capture writes or updates the deduplicated issue and stops there.
A feedback-only request must not produce a skill-source diff or a skill-change
MR. The issue stays available for the bot that batches open improvement issues.

Use the normal implementation flow only when the user explicitly asks to
implement the change or open a merge request, including a standing
implementation run that names the issue. A request that gives feedback and also
says not to implement stays issue-only.

Classify the request before leaving feedback capture. Run this from any
directory; `$SKILL_DIR` is this skill's directory:

```bash
python3 "$SKILL_DIR/scripts/issue_only_boundary.py" check --request-file <request.txt>
```

Follow the printed route. `issue-only` requires an issue write and forbids a
source diff and an MR. `implement` allows the normal work flow and does not
block a separate explicit implementation request. Check the fixtures with:

```bash
python3 "$SKILL_DIR/scripts/issue_only_boundary.py" check --fixtures "$SKILL_DIR/scripts/fixtures/issue-only-boundary.json"
```
