# Review delivery

Use `python3 scripts/review_delivery.py prepare --input <publication.json>` to validate and print the content digest. Input fields:

| Field | Value |
| --- | --- |
| `kind`, `host` | `gitlab` or `github`, logical host |
| `sourceProject`, `targetProject` | Verified namespace/repository paths, including fork identities |
| `sourceBranch`, `targetBranch` | Approved branch names |
| `expectedHeadSha`, optional `expectedTargetSha` | Full source SHA and verified stack-parent SHA |
| `title`, `description`, `draft` | Conventional Commit title, exact template body, boolean (default true) |

Other fields are rejected. Assignments and provider-specific metadata require separate verified host operations within the publication contract. The helper never pushes, changes an existing title/body, merges or closes.

`upsert --input <publication.json> [--journal <journal.json>]` is read-only: verify both projects and branch heads, paginate reviews, and reconcile the complete source/target tuple. For an authorized creation, save `{"digest":"<prepare output>","evidence":"<existing user authorization reference>"}` and add `--apply --approval <approval.json> --journal <journal.json>`. This records authorization already granted; it does not require another user confirmation. Keep the journal under task artifacts. The CLI locks it, records uncertainty before creation, verifies the returned review and preserves confirmed IDs. In managed proxy mode only, the known `Done by CodeMaster` audit suffix is permitted; every other body difference fails. After a timeout, rerun the same intent to reconcile; an uncertain write with no visible matching review requires investigation, never a blind retry. Closed or ambiguous matches and moved heads fail with exit 3.

For evidence, run `render-evidence --input <evidence.json> > <region.md>`. Input is `revision`, `environment` and `scenarios[]` containing `scenario`, `status`, `observed`, and `evidence`. Status is `passed`, `failed`, `pending`, `unverified` or `waived`; executed outcomes require proof. The renderer escapes table cells and emits exactly `Scenario | Result`. The agent still verifies the observations, evidence access and required coverage. Feed the result to `update-managed-region.sh` for the permitted body update.

Provider contracts: [GitLab merge requests](https://docs.gitlab.com/api/merge_requests/), [GitHub pull requests](https://docs.github.com/en/rest/pulls/pulls). Each skill ships its own transport and state helpers.
