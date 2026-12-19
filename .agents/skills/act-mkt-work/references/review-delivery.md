# Review delivery

Use `python3 scripts/review_delivery.py prepare --input <publication.json>` to validate and print the content digest. Input fields:

| Field | Value |
| --- | --- |
| `kind`, `host` | `gitlab` or `github`, logical host |
| `sourceProject`, `targetProject` | Verified namespace/repository paths, including fork identities |
| `sourceBranch`, `targetBranch` | Approved branch names |
| `expectedHeadSha`, optional `expectedTargetSha` | Full source SHA and verified stack-parent SHA |
| `title`, `description`, `draft` | Title and exact description from the [MR/PR format](../generic/review-format.md), with rendered proof, and draft boolean (default true) |
| `jiraTicket`, `repositoryTemplate` | Verified Jira issue key (null for direct work), and boolean for whether the applicable repository template is used |
| `evidence` | The checked evidence object for the source head; its evidence links must occur in template descriptions, or its rendered criteria table in fallback descriptions |

Other fields are rejected. `prepare` and `upsert` reject missing/stale/failed proof or a description without the required proof, so a new review cannot be created without it. Assignments and provider-specific metadata require separate verified host operations within the publication contract. The upsert helper never pushes, changes an existing review, merges or closes. An existing review's title and description are reconciled by `scripts/review_metadata.py` before `ready` or `done`, as required in the publish workflow.

`upsert --input <publication.json> [--journal <journal.json>]` is read-only: verify both projects and branch heads, paginate reviews, and reconcile the complete source/target tuple. For an authorized creation, save `{"digest":"<prepare output>","evidence":"<existing user authorization reference>"}` and add `--apply --approval <approval.json> --journal <journal.json>`. This records authorization already granted; it does not require another user confirmation. Keep the journal under task artifacts. The CLI locks it, records uncertainty before creation, verifies the returned review and preserves confirmed IDs. In managed proxy mode only, the known `Done by CodeMaster` audit suffix is permitted; every other body difference fails. After a timeout, rerun the same intent to reconcile; an uncertain write with no visible matching review requires investigation, never a blind retry. Closed or ambiguous matches and moved heads fail with exit 3.

For evidence, run `check-evidence --input <evidence.json> --expected-revision <source-sha>` before MR delivery, then `render-evidence --input <evidence.json> > <region.md>`. Input is `revision`, `environment`, `criteria[]` with every in-scope acceptance criterion (use its full text for the fallback table), and `scenarios[]` containing `scenario`, `status`, `observed`, `evidence` and `criteria[]` mapping it to those criteria. The check requires the exact source revision, a passing observed scenario with an HTTPS Markdown proof link for every listed criterion, and no failed/unexecuted scenario. It checks structure, not whether the declared criteria are complete or links actually open; the agent verifies both against the approved plan and hosted result. Use `render-evidence --by-criterion` for the fallback `Acceptance criteria | Proof` table. In repository templates, insert the verified proof in the intended section and use the rendered scenario table when it fits the template.

Provider contracts: [GitLab merge requests](https://docs.gitlab.com/api/merge_requests/), [GitHub pull requests](https://docs.github.com/en/rest/pulls/pulls). Each skill ships its own transport and state helpers.
