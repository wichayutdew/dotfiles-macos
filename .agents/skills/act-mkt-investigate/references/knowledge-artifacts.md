# Durable findings, architecture notes and runbooks

Use these formats when the requested result will be shared or used by someone continuing the investigation.

## Establish what a source can support

Start with the question, the component or population affected and the period in question. Search existing docs and decisions for the original terms, then follow their links to the primary records. Record source location, revision or observation time, and scope beside the claim. Use official, version-matched documentation for an external contract. Verify the installed version or current implementation when a remembered decision describes past behavior.

A meeting summary can point to a decision. For contested wording, find the dated transcript passage or recording timestamp and distinguish a participant's proposal from an accepted action. An old incident thread can suggest a probe. Confirm recovery against the failing signal before recording an effective remedy. If sources disagree, show what each establishes and what evidence would resolve the difference.

For a recurring incident review, name the event that selects records and the timezone and interval used. A review of escalations started this week and a review of tickets closed this week can contain different records. Account for each selected record, including duplicates, inaccessible evidence and cases with no reusable finding. Update an existing topic only when the evidence changes what a responder can do. An empty selection or unchanged evidence can end with a count and no new page.

## Pick the artifact the reader needs

| Request | Build from evidence | Final check |
| --- | --- | --- |
| Explain a system | Map the public entry point, producer, storage or event boundary, consumer, observable result and owners. Pin code or schema evidence for each edge. Distinguish a discovered dependency from a proposed one. | Trace one real input to its outcome and one failure to its owning boundary. Link stable definitions once. |
| Write a runbook | Start from a recognizable symptom. Give prerequisites, the first discriminating check, the healthy and failing observations, and the next branch for each. Include the conditions and authority for mitigation, recovery verification and escalation. | Walk a past incident or a representative fixture through the steps. Record what a responder can prove, any untested operation and the evidence needed by the next owner. |
| Hand off an investigation | Record the question, decision with supporting evidence, rejected explanations, outstanding uncertainty, owner and next probe. Link the dated source and canonical report version. | A new reader can continue at the next probe without rerunning completed work. Mark decisions still awaiting the user. |

## Updating an existing knowledge base

Find the canonical document, its local copy and the last synchronized version if one exists. Compare both sides to that baseline. Preserve reader edits if both changed and present unresolved conflicts before replacing either side. When a sync is requested, read back the destination revision and embedded links. Update an existing index or backlink when it is part of the documentation convention. If indexing a collection, include only accessible documents, retain their relative paths and flag dangling entries. A report accepted in chat can remain local until publication is authorized.
