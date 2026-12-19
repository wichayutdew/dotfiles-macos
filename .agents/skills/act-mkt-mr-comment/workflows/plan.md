# Stage: plan

Read-only: reconcile current feedback with bound code, replies, checkpoint and user intent, then fill the [complete plan](../generic/plan-template.md). Preserve recovered paths/progress and prior publication IDs. Use prior gate feedback to revise this same artifact.

## Judge and scope

Use the [note-by-note feedback procedure](../generic/feedback-lifecycle.md#track-the-claim-and-the-reply-separately) to distinguish the underlying defect from its proposed remedy. Record supporting and contrary evidence and an `implement`, `decline` or `already-addressed` verdict for each actionable note in the plan template. A demonstrated regression matters even if omitted from the description. Decline requested source/test comments and assess the underlying defect. Reuse confirmed replies only after checking their continued applicability.

Compare a maintainability nit with a representative repository implementation. Keep supported nits optional. For a failed required job, [triage the first failing command](../generic/feedback-lifecycle.md#triage-a-failed-required-check) and record CI or conflict work under its own identity.

Missing test proof is actionable evidence work even with no edit. Check for an accessible current result first; otherwise plan scenario, revision, check and authorized destination in `publication.evidence`. Prefer existing test sections/managed regions. An unpublished review action uses a local handoff and no hosted reply without a real parent.

## Proposed patch

A code-changing plan links a unified diff saved under the task root `.artifacts/` before the plan is reviewed. Include the source and base SHA, repository-relative paths, `@@` ranges and `+/-` changes. Mark the patch proposed and not applied. Record its digest and refresh that digest when the proposal changes. Flag incomplete or unvalidated sections. Creating the patch does not mean the change was compiled or tested. A reply/evidence-only plan records `codeChanging: false` and `exemption: no-code`. Link the pinned evidence in place of a proposed diff.

Writing the patch is read-only toward the bound checkout: it must not modify the checkout, the index or the remote MR. The chat review leads with architecture, behavior, tradeoffs, verification and the decision, and links this evidence. Show the `+/-` diff in chat only when the reviewer asks for line changes.

```bash
python3 scripts/plan_evidence.py check --plan <record.json>
```

## Affected surfaces

Before editing, verifying, or describing a change to shared code, trace its production callers and list every endpoint entry point and functional fixture group. Record one row per discovered caller with the endpoint, reachability, source of the input or decision (`input_source`, e.g. the callback operation ID from the request), expected call condition, fixture evidence, and assertion status `verified`, `no_fixture`, `intentionally_excluded`, or `gap`. Existing pricing records can use `pricing_source`. From this skill's root:

```bash
python3 scripts/surface_inventory.py check --record <inventory.json>
python3 scripts/surface_inventory.py check-scope --record <scope.json>
```

`check-scope` flags a selected-case assertion when the requirement is every non-skipped fixture-bearing case. Use the generic fixture-presence rule and list the no-fixture exceptions. A narrative or diagram that names one endpoint while other reachable callers exist fails `check` until those callers appear or are `intentionally_excluded` with code evidence. A passing suite does not establish coverage. Keep reachability separate from call-assertion coverage: a reachable endpoint with no fixture is `no_fixture`, not verified.

## Actions and approval

Group fixes by dependencies, verified prerequisites/remaining assumptions, affected consumers, owned paths and proportionate checks. Preserve active work. Scope each repository by its actual role: approved `primary`/`editable` paths may change, `reference` stays read-only. Added repositories require requirement/review identity and scope approval. Never create unrelated review branches. Source-branch write authority must be established; reviewer assignment alone is insufficient.

Use the template's execution appendix for local commands, per-repository Conventional Commit subject, verified source origin/existing branch, authorized non-force push and required CI. Honor local-only/no-commit restrictions. Recovery must name exact inherited resources; standalone preparation stays under the registered root. Resolve identity/collision decisions before approval; do not offer a second root as routine recovery.

Draft one brief decisive reply per actionable hosted implement/decline verdict, none for already-addressed entries. Keep one sentence when practical, and two when the reason and the action both need to be visible. A required request pairs the reason with "please". An optional suggestion uses wording such as "Could we ...?" and stays optional. A completed fix names the action and the evidence. Do not use a bare imperative, filler, or a verification claim that does not cite the check. For those three intents, check `python3 scripts/reply_tone.py --intent <required-request|optional-suggestion|completed-fix> --text <reply.txt>`. A pure decline cites its reason and counter-evidence. Preserve the exact text for approval. Preserve native parent/type and canonical review identity under [reply delivery](../generic/reply-delivery.md). Claims across repositories depend on every required delivery/check. Only for actual hosted replies, build `actions.json`, run `python3 scripts/publish_replies.py <actions.json>` read-only, and include exact final bodies, returned digest and stable journal path in the artifact. All preparation, validation, fixes and publication choices belong in this single approval gate.

Present acceptance criteria, useful flow, interpretation/recommendations, exact replies and material uncertainty per [conversation approval](../generic/approval-review.md). Incorporate corrections before approval. Revalidate newer heads; retain valid approval, but changed verdict/scope/actions need revised approval. New feedback is a separate delta, not implicit expanded authority.

After approval, route by what remains. Code changes go to implement. An unobserved scenario goes to implement for evidence collection and then verify. For a reply or decline supported by [current proof of the published behavior](../generic/feedback-lifecycle.md#reuse-a-prior-observation), carry the approved action directly to deliver for live identity, parent and readback checks. A local-only explanation can finish with the verified rationale.

`ready`: actionable plan/exact delivery ready for approval. `done`: no actionable delta or active delivery; report locally or monitor if babysitting, with no empty approval cycle. Retire obsolete closed/merged entries individually. `gaps`: stale/incomplete host evidence. `handoff`: transient read failure. `blocked`: unsafe identity, access or reply capability.

Checkpoint the versioned verdict/action ledger and applicable approval or no-action rationale.
