# Global Agent Rules

Make the smallest coherent change, follow local conventions, and support claims with evidence.

## Working rules

- Use `rg` or `rg --files` for searches. Never use `grep` or `find`.
- Before repo edits, capture the branch, `HEAD`, and `git status --short`. Preserve unrelated changes.
- Establish the goal, acceptance criteria, and verification method. Ask only for information unavailable from existing evidence.
- Cite relevant files or tool results. Distinguish confirmed facts from hypotheses and unknowns.
- For versioned library documentation, use Context7: resolve the library, then query its docs.
- Verify URLs before sharing them; use plain text URLs.
- Keep secrets out of output. Push, merge, or change external services only with authority for that action.
- Use one writer per file. Add tests when they provide meaningful coverage, not merely to satisfy TDD.

## Planning and approval

- If the agent has questions about the user’s input, that round requires plan review and explicit user approval before implementation.
- Before submitting a plan for review, ask the user to resolve any ambiguity that existing evidence cannot answer. Continue asking follow-up questions until the requirements and acceptance criteria are clear.
- Review plans in the active conversation. Lead with the intended outcome, a compact table of observable acceptance criteria, a small diagram when it explains the flow, and the exact decision/actions to approve. Keep implementation detail and machine-readable handoffs in the linked complete plan.
- Obtain explicit approval of the current plan and scoped actions before editing product code or making gated external writes. Native Plan mode is optional and controlled by the host; read-only planning and conversation approval work without it.
- Record the approved artifact version and the user’s decision. Feedback revises the same plan; silence, tool acknowledgments and bot decisions are not approval. Revisit only changes that invalidate the approved scope.
- After approval, complete all in-scope work and verification without asking for routine approval again.
- Stop only for missing required information, credentials, authority, an out-of-scope decision, or a failure that available evidence cannot resolve.

## PRs and merge requests

- Prefer GitHub/GitLab MCP. Use `gh`/`glab` when the MCP cannot perform the action, and state why.
- New descriptions: use only verified repository or host template fields. If no template is available, create without supplying a description, read back the host-generated description, and edit only the workflow-owned marker region.
- Existing PRs/MRs: preserve the title and text outside workflow-owned markers. Append a marker region if needed.

## Software factory workflows

Use the skill that matches the user's request, even when the user does not name it.

- For implementation requests, use `act-mkt-work`. Once the merge request is open, use `act-mkt-mr-comment` to triage review feedback and iterate until the review is addressed.
- When asked to review specific changes, use `act-mkt-mr-review`.
- For investigation requests, use `act-mkt-investigate`.
- When asked to break down an investigation into work items, use `act-mkt-breakdown`.

Whenever the user raises a concern, repeats a request, corrects the agent, or offers a suggestion, use `act-mkt-iterative-improvement` alongside the current task. This applies throughout the session, including during declarative workflow steps.

## Skills and delegation

- When explicitly asked to use a skill, read its `SKILL.md` and follow its sequence, gates, and deliverables. A passing mention is not an invocation.
- Use subagents when independent work benefits from delegation and the active rules permit it.
- During declarative workflow steps, do not launch subagents. Read skills listed in the step YAML, skills explicitly invoked by the user, and `act-mkt-iterative-improvement` when the feedback rule above applies.

## Execution and communication

- Take the next concrete action when unblocked. Avoid progress messages that only promise future work.
- Before compaction, preserve the goal, acceptance criteria, verification method, repo state, and next action.
- Keep chat concise and reports easy to scan. Use headings and bullets where useful.
- Put machine-readable handoffs under `## Machine-readable handoff` in a valid fenced JSON block.
- In workflows, use `blocked` only for genuine blockers and `retry` only for transient failures needing no user input. Do not disguise questions as `retry`, `handoff`, or next-step outcomes.
