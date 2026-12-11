---
name: dev-atlas-diagram
description: Create source-backed architecture and data-flow diagrams for merge requests or design discussions, with PNG previews and interactive HTML shared through Quick Share MCP.
---

# Atlas diagram

Create a readable architecture flow map and publish its interactive HTML through **Quick Share MCP**. For merge requests, put PNG previews first, followed by the hosted diagram and an HTML download. This skill provides authoring and sharing instructions; it bundles no renderer, JSON schema, build script or hosting wrapper.

Use [activity-search !3377](https://gitlab.agodadev.io/Activities/activity-search/-/merge_requests/3377) as a visual reference: a two-dimensional flow map with muted stage colors, equal-width curved connections, Current/Proposed views, source details and evidence panels. Adapt the content and interactions to the task; no fixed node model or DOM selectors are required. Reference artifact URLs and hashes are recorded in `PROVENANCE.json`.

## Author the diagram

1. Inspect the relevant implementation, callers and downstream consumers. Pin source links to inspected revisions. Distinguish current implementation, proposed changes, decisions and unverified boundaries. Connection widths describe dependencies; they must not imply measured traffic, probability or latency.
2. Discover the available Quick Share MCP tools. Tool prefixes depend on the client; use the operations `get_dashboard_guidelines`, `deploy_html`, `begin_file_deploy` and `begin_file_download` described below. Read the relevant authoring guidance, including Quick Share's `/docs` page for shared page UX and the required populated, page-specific future-agent source comment. Explicit user design requirements take precedence. A static architecture map needs no live data queries, report caches or charting library.
3. Author a task-specific, self-contained HTML file outside tracked product source unless the repository's docs policy calls for committing it. Keep static data, styles and interactions in that file so the downloadable copy works offline. Reuse supplied HTML when suitable. Create only the interactions useful to the explanation: Current/Proposed switching for comparisons; node hover/focus details, click-to-pin source links and Escape/close; pan/zoom/reset for a large map; changes and evidence panels. Keep source text available to keyboard users and render inspected text as text, not executable markup.
4. Open the file in a real browser using the available browser tool or `dev-playwright-cli`. Inspect each distinct view around 1440px and at a narrow viewport. Verify the interactions actually included, source-link targets, keyboard access, clipping and console errors. Test the downloaded file offline if promising an offline artifact. Report checks that could not run. Diagram screenshots document architecture; they are not proof of the underlying feature's runtime behavior.

## Publish with Quick Share MCP

Publish only when the task authorizes sharing. A local-only request ends with local PNG and HTML files. Quick Share handles hosting and sharing; do not add a repository-specific deployment or upload script.

- **New page, inline HTML:** call `deploy_html` with a task-specific `name`, the complete `html`, and a meaningful `title` and `description`. Use the returned page URL; do not construct one from a guessed hostname.
- **File upload or update:** call `begin_file_deploy` with `name` and `fileType: "html"`. Send the file's raw bytes in an HTTP PUT to its single-use `uploadUrl` before expiry. If the execution environment cannot access that URL, follow `continue_file_deploy` using the ticket as documented by the tool. Use this path for an existing deployment; retrieve its current source first and preserve unrelated content and its future-agent note.
- **Audience:** choose the access mode for the task's intended readers. Quick Share's `public` pages still require an Okta browser session; they are not anonymous public links. Use `restricted` with the intended viewers or `private` when appropriate. Preserve existing access on updates and report the effective audience and expiry returned by the service.
- **Verify:** inspect deployment warnings, open the returned hosted URL and exercise its interactions. An API success does not prove browser rendering or reviewer access. Report an authentication barrier if it prevents this check. If Quick Share is unavailable, deliver the local files and state that hosting was not verified; do not claim a shared URL exists.

Use live tool schemas and Quick Share's own guidance rather than copying its API implementation into this repository. When sharing in Slack is part of the task, also read `get_unfurl_guidelines`; a share-card preview does not replace the PNGs in an MR.

## PNG previews and HTML download

Capture a full-page PNG for each distinct view using browser automation. Close node details and reset pan/zoom before capture. Inspect the images for readable labels and cropped content. Keep the PNGs, hosted page and downloadable HTML on the same diagram revision.

For an MR, attach the PNGs through the environment's authenticated GitLab attachment support and use the returned image URLs. Attach the same self-contained HTML file as a durable download. If retrieving the published source, call `begin_file_download` with the deployment `name`, then GET its returned single-use `downloadUrl` before expiry; use `continue_file_download` only when direct access is unavailable. Verify that the retrieved file contains the expected diagram and opens interactively. Never put a single-use upload/download ticket in an MR as a permanent link.

Preserve the repository's MR template, required checks, existing evidence and managed-section rules. Use `dev-create-merge-request` for MR creation/description updates when available. A typical evidence block is:

```markdown
### Architecture diagram

**Current**

![Current architecture](<current-png-attachment-url>)

**Proposed**

![Proposed architecture](<proposed-png-attachment-url>)

[Open interactive diagram](<returned-quick-share-page-url>)

[Download interactive HTML](<html-attachment-url>) — open the downloaded file in a browser.

Illustrative architecture; source revisions and evidence limits are listed in the diagram.
```

Keep the PNGs expanded by default. Include only views that exist. Verify both the hosted page and HTML download links, and disclose any verification or attachment blocker. On revisions, redeploy the page, recapture affected PNGs and replace the HTML attachment together.

## Completion

Return the MR or artifact links, source revisions, Quick Share audience/expiry, and the checks that actually ran. Distinguish local rendering, hosted rendering and download verification. Do not present an untested hosted page or a share-card preview as completed verification.
