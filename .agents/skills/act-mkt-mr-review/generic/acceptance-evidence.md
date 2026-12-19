# Review evidence at an observable boundary

Start with what a user, caller or downstream reader can observe. If the change is internal, name its actual consumer and verify the changed invariant there. For example, a refactor preserving an external format can use contract checks against known inputs. A new screen capture would add little.

When a single success signal is doing double duty, try a counterexample. A job can return success and still export an empty file. If the criterion promises rows, inspect the delivered file for the known fixture. When the criterion promises only job acceptance, the receipt can close that row.

Use one row per material outcome in the existing review report. Keep three judgments visible:

- **Requirement.** Cite the stated criterion or design. For a scenario inferred from the change, name the assumption and ask for confirmation if it affects the verdict.
- **Implementation and test coverage.** Trace the trigger, gate, affected caller and assertion at the reviewed head. Look for a fixture whose input could make that assertion fail. Include eligible and excluded cases when the change depends on eligibility.
- **Observed result.** Record fixture, effective build/revision and variant, expected and observed outcome, and the evidence a reviewer can open. State what remains unverified. A single capture can serve several rows only when it actually shows each outcome.

| Changed boundary | Inspect the positive case | Choose a negative case the change can affect |
| --- | --- | --- |
| API or job | A representative request or invocation, returned status and relevant field or persisted effect. Check a real reader when the claim concerns consumption. | Empty input, retry, denied operation or rejected job. Check the promised status and whether a write occurred. |
| Visual interaction | Open the actual entry point in the affected viewport or client build. Capture the initial state and the action's visible result for the specified fixture. | Disabled variant, absent content, failed load or first arrival before corrective interaction. Verify the expected fallback. |
| Client and service together | Correlate client action, response and resulting display using the same fixture, revision pair and trace key. Record the effective variant at the consumer. | Exercise a supported older client, missing field or failed response where the contract changes. Inspect the resulting user state. |
| Event or report | Perform the qualifying action and find the corresponding event with its expected fields and count at the receiving boundary. | Exercise an ineligible action or retry. Before asserting absence or deduplication, confirm collector health with a positive control and wait for the documented ingestion window. |

For example, a new client confirmation banner may have a matching endpoint change, a passing service assertion, and a screenshot from an earlier build. Mark the service behavior with its own proof. Request the current client build, the same confirmation state and the visible result. Record a blocking defect if the reviewed path demonstrably renders the wrong state. An absent capture alone is an open proof request. A missing automated check can independently block when it covers a core or risky behavior under the [pillar rules](review-pillars.md).

For re-review, compare the previous head with the current head. Re-run the original trigger for each open defect and inspect consumers of changed interfaces. Reuse earlier observations only when their inputs, deployed components and affected behavior still match. Report severity from the demonstrated consequence and affected population. Link prior threads for the same root cause and record which items are fixed, still reproducible, newly found or awaiting evidence.
