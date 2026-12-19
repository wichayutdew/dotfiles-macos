# Handling feedback against a moving source

## Track the claim and the reply separately

Read every page and every follow-up in the selected discussions. For each actionable note, retain the native thread/note ID, reviewed head, affected caller, claimed behavior and suggested change. Trace the caller with a concrete input and compare the outcome with its contract at the current candidate. Record the proposed disposition and evidence against the note. Multiple notes may share one proven cause and one fix while retaining their distinct follow-ups.

| What the evidence shows | Action |
| --- | --- |
| The defect is reachable and the suggestion preserves the contract | Plan the smallest correction and a regression check at the caller boundary. |
| The defect is real but the suggestion breaks another supported case | Demonstrate both inputs, decline that remedy and propose a verified alternative. |
| The reported behavior is intended, outside scope or already fixed | Cite the requirement or current check. For an old reply, confirm the result still holds on the current tree. Reuse the reply when it still answers the thread. |
| The defect cannot be established from available inputs | Name the missing fixture, head or observation. Record the evidence request locally or draft it for authorized publication. |

For example, a reviewer reports duplicate completion events and proposes suppressing all retries. Exercise an operation whose first attempt fails before completion and succeeds on retry. Redeliver its successful callback, then complete a different operation. Check exactly one completion for each logical operation, even when retries use different request IDs. Suppressing all retries would lose the first operation. A local patch after a prior reply can invalidate this observation even at the same remote SHA.

## Reuse a prior observation

Before treating feedback as addressed or delivering a reply from existing proof, identify what the reply claims. Compare the actual local candidate (including dirty changes) with the published source and the tree originally exercised. A behavior shown only by unpushed edits cannot be claimed for the hosted revision. Reopen the cited proof, verify its scenario, inputs and environment, and match the immutable run/artifact ID or content digest. An overwritten or inaccessible capture needs fresh evidence even if its URL and source SHA match. Route changed code assumptions to planning and missing evidence to collection.

## Triage a failed required check

Bind the run to the source head and, for a merge-result job, its target revision. Find the first failing command in the relevant job. Preserve its exit status, logs or artifact, inputs and earlier failed prerequisites.

| Evidence | Next step |
| --- | --- |
| A reproducible assertion, compile error or contract mismatch | Run the narrowest equivalent check on the candidate. If causality is unclear, run the same input and command on the base. Repair the demonstrated cause and rerun affected consumers. |
| A verified interruption before the check ran | Retry within existing authority and retain the original job and replacement result. A repeated failure needs diagnosis. |
| A manual, canceled or missing required job, or an unavailable log | Record the missing prerequisite and who can unblock it. Keep the check pending until it has an observed result. |
| Another source or target revision was tested | Fetch the current revisions and validate the affected checks against the tree that will be delivered. |

## Close the loop

Before pushing, compare the local candidate and target with the tested tree. After pushing, confirm the host shows the expected source and required results. Evidence-only work can finish on an unchanged revision. Read back the approved reply on its original thread, including its native ID, and verify reviewer access to linked proof. After a write timeout, look up the intended note by thread, author, content and receipt. An unconfirmed result stays pending and blocks another post.

For continuation, retain the last verified head, candidate changes, reply and job IDs, outstanding proof, uncertain writes and the next action. For example, if the fix has been pushed but CI is still running, resume at that run. A new head or changed local patch reopens the applicable checks. A reply and a green pipeline are separate observations from the reviewer's decision to resolve the discussion.

For an ongoing watch, bind notifications to the review or required run and reuse a matching live subscription. On wake, reread the current head, checks and discussions. Duplicate, delayed and out-of-order notifications can describe an already handled event. Resume the first unfinished action in the checkpoint. Stop monitoring when the requested endpoint is verified.
