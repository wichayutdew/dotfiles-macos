# Review plan

Present the review in this order: advisory verdict (`no blocking issue found` or `blocking: <reason>`), five-pillar results, observable acceptance criteria, a small useful flow diagram, findings/interpretation, then the exact publication decision. The verdict is advisory. This skill never approves the MR. Keep the full evidence and technical publication ledger below as supporting detail in this saved artifact. In conversation, show the concise review and exact proposed comments, linking the artifact rather than dumping its internal fields. Preserve every material limit, action and anchor. Follow [Five-pillar review](review-pillars.md).

## Five-pillar report

| Pillar | Result | Evidence or limitation |
| --- | --- | --- |
| 1 Description match | <pass, issue, or not verified> | <claim table: matched, partial, not found, extra unrequested change, with file:line@SHA> |
| 2 Security | <pass, issue, or not verified> | <checks applied> |
| 3 Performance | <pass, issue, or not verified> | <checks applied> |
| 4 Design and data correctness | <pass, issue, or not verified> | <advisory nits, or a blocking data-correctness bug> |
| 5 Test gaps | <for example 5/7 covered> | <covered, partially covered, not covered, with test file:line@SHA> |

### Checks with no issue
<Each applicable check that found no issue.>

### Not verified
<What could not be verified, and why. Or None.>

### Unit tests
<Exact command and pass/fail, or why the tests were not run.>

### Advisory verdict
<`no blocking issue found` or `blocking: <reason>`.>

### Replies on threads this review started
<Per thread: whether the human reply addresses the concern, and the proposed follow-up reply or `resolve-ready`. Or None.>

### Intended decisions
<Comments the human rejected as intended decisions. Do not propose them again. Or None.>

## Acceptance criteria

| Criterion | Evidence / observed result | Status or limitation |
| --- | --- | --- |
| <supported behavior or explicit new contract> | <base/head evidence> | <confirmed failure, passes, or unverified> |

## Flow
<A small Mermaid diagram of the affected interaction when it clarifies the finding; otherwise omit.>

## Decision
<Plain-language interpretation, supporting/counter-evidence and what to publish. Include exact proposed comment text, destination and scope of approval. Identify each outstanding evidence request and any existing discussion covering it. Finish locally when there are no new publication actions.>

## Reviews
<Canonical MR URL, reviewed base/head, validated description and linked requirements, applicable consumer revisions/conditions, source coverage and limitations. List proof references with the scenarios and revision they cover, then outstanding evidence requests. For each required change: severity, `file:line@SHA` on the new side, trigger, baseline or explicit contract, impact, evidence with artifact/revision/environment checked, verification limits, fix guidance and exact proposed comment. For a test-gap block, name the missing scenario and the given/when/then test. For each optional nit, start the proposed wording with `nit:`, and include the location, repository example or maintenance cost, and suggested improvement. Identify relevant pre-existing observations. Report `no blocking issue found` when only nits remain and the intended behavior is verified.>

## Publication contract
<Host/project/review identity, expected head, GitLab diff refs when applicable, and concrete actions.json path. Or: None, with the no-action rationale.>

| id | type | path:line | body | marker |
| --- | --- | --- | --- | --- |
| <action-id> | <comment-type> | <anchor> | <exact-comment> | <stable-marker> |

<Read-only publication dry-run ledger when actions are planned; unresolved publication decisions and required authorizations.>
