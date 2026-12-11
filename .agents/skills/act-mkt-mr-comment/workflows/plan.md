# Stage: plan

Read-only: reconcile current feedback with bound code, replies, checkpoint and user intent, then fill the [complete plan](../generic/plan-template.md). Preserve recovered paths/progress and prior publication IDs. Use prior gate feedback to revise this same artifact.

## Judge and scope

For each comment, explain the concern, interpretation, supporting/counter-evidence and `implement`, `decline` or `already-addressed` recommendation. Use the template's identity/schema fields rather than duplicating them here. Check the described feature and actual behavior; demonstrated regressions matter even if omitted from the description. Decline unsupported/out-of-scope changes concretely. Decline requested source/test comments; assess any underlying defect separately. New/reopened follow-up needs assessment, but an adequate confirmed reply needs no identical repost.

Compare maintainability nits with a representative repository implementation, boundary or helper. Name the fit/gap, reuse decision and owner; propose meaningful responsibilities/names/reuse while preserving callers. Keep nits optional and unrelated cleanup separate. CI failures/conflicts need specific evidence and a scoped fix, never an invented parent thread.

Missing test proof is actionable evidence work even with no edit. Check for an accessible current result first; otherwise plan scenario, revision, check and authorized destination in `publication.evidence`. Prefer existing test sections/managed regions. An unpublished review action uses a local handoff and no hosted reply without a real parent.

## Proposed patch

A code-changing plan links a unified diff saved under the task root `.artifacts/` before the plan is reviewed. Include the source and base SHA, repository-relative paths, `@@` ranges and `+/-` changes. Mark the patch proposed and not applied. Record its digest and refresh that digest when the proposal changes. Flag incomplete or unvalidated sections. Creating the patch does not mean the change was compiled or tested. A reply-only plan records an explicit `no-code` exemption instead of a patch.

Writing the patch is read-only toward the bound checkout: it must not modify the checkout, the index or the remote MR. The chat review leads with architecture, behavior, tradeoffs, verification and the decision, and links this evidence. Show the `+/-` diff in chat only when the reviewer asks for line changes.

```bash
python3 scripts/plan_evidence.py check --plan <record.json>
```

## Affected surfaces

Before editing, verifying, or describing a change to shared code, trace its production callers and list every endpoint entry point and functional fixture group. Record one row per discovered caller with the endpoint, reachability, pricing-identifier source, expected call condition, fixture evidence, and assertion status `verified`, `no_fixture`, `intentionally_excluded`, or `gap`. From this skill's root:

```bash
python3 scripts/surface_inventory.py check --record <inventory.json>
python3 scripts/surface_inventory.py check-scope --record <scope.json>
```

`check-scope` flags a selected-case assertion when the requirement is every non-skipped fixture-bearing case. Use the generic fixture-presence rule and list the no-fixture exceptions. A narrative or diagram that names one endpoint while other reachable callers exist fails `check` until those callers appear or are `intentionally_excluded` with code evidence. A passing suite does not establish coverage. Keep reachability separate from call-assertion coverage: a reachable endpoint with no fixture is `no_fixture`, not verified.

## Actions and approval

Group fixes by dependencies, verified prerequisites/remaining assumptions, affected consumers, owned paths and proportionate checks. Preserve active work. Scope each repository by its actual role: approved `primary`/`editable` paths may change, `reference` stays read-only. Added repositories require requirement/review identity and scope approval. Never create unrelated review branches. Source-branch write authority must be established; reviewer assignment alone is insufficient.

Use the template's execution appendix for local commands, per-repository Conventional Commit subject, verified source origin/existing branch, authorized non-force push and required CI. Honor local-only/no-commit restrictions. Recovery must name exact inherited resources; standalone preparation stays under the registered root. Resolve identity/collision decisions before approval; do not offer a second root as routine recovery.

Draft one brief decisive reply per actionable hosted implement/decline verdict, none for already-addressed entries. Preserve native parent/type and canonical review identity under [reply delivery](../generic/reply-delivery.md). Claims across repositories depend on every required delivery/check. Build `actions.json`, run `python3 scripts/publish_replies.py <actions.json>` read-only, and include exact final bodies, returned digest and stable journal path in the artifact. All preparation, validation, fixes and publication choices belong in this single approval gate.

Present acceptance criteria, useful flow, interpretation/recommendations, exact replies and material uncertainty per [conversation approval](../generic/approval-review.md). Incorporate corrections before approval. Revalidate newer heads; retain valid approval, but changed verdict/scope/actions need revised approval. New feedback is a separate delta, not implicit expanded authority.

`ready`: actionable plan/exact delivery ready for approval. `done`: no actionable delta or active delivery; report locally or monitor if babysitting, with no empty approval cycle. Retire obsolete closed/merged entries individually. `gaps`: stale/incomplete host evidence. `handoff`: transient read failure. `blocked`: unsafe identity, access or reply capability.

## Required response

# Completed

full plan/verdict/action ledger, approval identity or no-action rationale.

# Remaining

exact decisions/work, or None.
