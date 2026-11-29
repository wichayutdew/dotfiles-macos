# Review plan

Present the review in this order: verdict, observable acceptance criteria, a small useful flow diagram, findings/interpretation, then the exact publication decision. Keep the full evidence and technical publication ledger below as supporting detail in this saved artifact. In conversation, show the concise review and exact proposed comments, linking the artifact rather than dumping its internal fields. Preserve every material limit, action and anchor.

## Acceptance criteria

| Criterion | Evidence / observed result | Status or limitation |
| --- | --- | --- |
| <supported behavior or explicit new contract> | <base/head evidence> | <confirmed failure, passes, or unverified> |

## Flow
<A small Mermaid diagram of the affected interaction when it clarifies the finding; otherwise omit.>

## Decision
<Plain-language interpretation, supporting/counter-evidence and what to publish. Include exact proposed comment text, destination and scope of approval. Identify each outstanding evidence request and any existing discussion covering it. Finish locally when there are no new publication actions.>

## Reviews
<Canonical MR URL, reviewed base/head, validated description, applicable consumer revisions/conditions, source coverage and limitations. List proof references with the scenarios and revision they cover, then outstanding evidence requests. For each required change: severity, path/line, trigger, baseline or explicit contract, impact, evidence with artifact/revision/environment checked, verification limits, fix guidance and exact proposed comment. For each optional nit, include the location, repository example or maintenance cost, suggested improvement and proposed wording. Identify relevant pre-existing observations. Report a pass when only nits remain and the intended behavior is verified.>

## Publication contract
<Host/project/review identity, expected head, GitLab diff refs when applicable, and concrete actions.json path. Or: None, with the no-action rationale.>

| id | type | path:line | body | marker |
| --- | --- | --- | --- | --- |
| <action-id> | <comment-type> | <anchor> | <exact-comment> | <stable-marker> |

<Read-only publication dry-run ledger when actions are planned; unresolved publication decisions and required authorizations.>
