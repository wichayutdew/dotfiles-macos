# Verifying operational deliverables

Use the applicable check when the change produces a batch result, installed configuration, shared document or preview.

## Batch or asynchronous work

Validate the selected IDs and options with the real parser or dry run when available. Record the input count, unique count and expected destination. After an authorized submission, retain the operation ID. Reconcile each requested item with its terminal result or the artifact the consumer actually reads. Separate invalid inputs, duplicates, pending, failed and completed items. Before retrying partial work, look up the original operation and retry only items eligible under its idempotency contract.

Example: the input contains 12 rows and 10 unique keys. The job accepts 10 and publishes 8. Show the eight outputs, locate the other two by key and carry them forward. Resubmitting all 12 can repeat work and hides the two missing outputs.

## Installed or refreshed configuration

Identify the effective configuration at the consuming process, including its precedence, version and reload point. Exercise the original failing operation with a fresh session. A cached local success can coexist with a broken clean install or a different worker's stale configuration. Capture status, version and a sanitized response. Keep credentials out of the evidence. Record temporary overrides and restore them after verification.

## Documents, visuals and previews

| Deliverable | What the reviewer should be able to verify |
| --- | --- |
| Markdown or attachment bundle | Stage a copy with its relative assets. Check the rendered entry page, a nested link and an embedded asset from the review destination. Preserve any edits made at the destination since the last shared revision. |
| UI change | Capture the running feature at the relevant viewport and state. Give comparison images the same inputs and dimensions. Label design mockups and generated illustrations as design material. |
| Interactive chart or temporary app | Exercise the operator's main control and inspect its effect on the displayed data. Check the review URL from the intended access context and state any expiry. For archival use, retain a stable export with the inputs and selected settings. |

Match the destination, audience and posting identity to the user's authorization. Read back the actual message or review and open the linked artifact. On handoff, name the revision, successful observations, unresolved items and the next person or action needed.

## A repeated workflow failure

Compare the failing case with the workflow instructions and existing checks. A missing rule, an ignored rule and a stale example need different fixes. For a mechanical miss, identify an input and an observable check that fails before the change and passes after it. For a judgment error, give an independent reader the original situation and inspect the decision they reach. Keep recurring process issues in their owning project when reporting them is in scope.
