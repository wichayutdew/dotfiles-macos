# Feature proof for work MRs

Use this guide when planning and verifying changed behavior. For each acceptance criterion, identify the real entry point, run an observable scenario at the proposed source revision, and retain a sanitized capture that a reviewer can open from the MR. Run the happy path and 1–2 relevant edge cases. Record inputs, environment, expected result, actual result and tested revision. Unit, functional and E2E tests support this observation but their pass summaries do not replace it.

| Changed surface | Real entry point and observation | Reviewer proof |
| --- | --- | --- |
| Backend API/service | Send an executable request through the service boundary and inspect status, relevant response fields and side effects. For compatibility or replacement behavior, send equivalent inputs to the existing and changed paths and explain the observed difference or parity. | Sanitized request and response, endpoint/environment, source revision and any relevant persisted result. |
| Web/frontend | Render and interact with the affected journey in a browser. Check the changed state plus relevant loading, empty or error behavior and viewport sizes when layout changes. | Labeled screenshots or short recording showing the component and outcome, with URL, viewport and revision. |
| Mobile | Exercise the affected journey on a simulator, emulator or device, including link entry when relevant. | Labeled screen captures or recording with app build/revision, device and OS. |
| CLI, worker or data pipeline | Invoke the actual command, job entry point or query on representative input and inspect the produced data or side effect. | Sanitized invocation, output/log excerpt and resulting artifact or before/after data sample with counts where relevant. |
| Documentation or configuration with no runnable product flow | Walk through the affected instruction or configuration consumer and observe its result. Explain why a product flow does not apply. | Steps, observed output and any relevant screenshot or command capture. |

For active experiments, force and confirm both variants under equivalent conditions and capture each. For retirement, identify the accepted rollout decision and winning arm. Trace flag reads through wrappers, defaults, configuration and shared consumers. Where available, compare the winning arm on the prior revision with the same input after removal. On the delivered head exercise every affected consumer with the gate absent, including older supported callers. Verify the losing branch and obsolete lookups are gone. If the environment or dependency needed for a required scenario is unavailable, establish another representative real entry point or keep the MR blocked. Do not turn a mock response, unexecuted checklist, CI link or waiver into a passing scenario. Recheck proof after a change invalidates the tested revision, inputs or environment.

Before MR creation, map every in-scope criterion to at least one passing observed scenario. Save the captures in the task artifacts and publish authorized reviewer-accessible copies or links. Put the scenario result and its link in the MR test/results section; read back the body and open the links. A local-only deliverable can keep proof local. Never publish credentials, customer data or other secrets in captures.

## Plan a change across boundaries

For a change with several callers, follow the criterion from its entry point through the component that owns the decision to each consumer. Search for the contract or field and its actual readers, including older supported versions. For each reachable path record the producer revision, consumer version, fixture, observable result and owner of the check. A missing fixture leaves that path unverified. Link evidence when excluding an unreachable caller.

Use these rows to choose editable repositories, read-only dependencies and delivery order. For a new response field, for example, exercise the new reader with the old response and the old reader with the new response when both can coexist. If independently deployed versions cannot interoperate, state the ordering constraint and the observation that establishes the prerequisite. For a reversible rollout, identify who can turn it off, what signal would trigger that decision, and how to tell that the previous behavior returned.

## Verify one journey across its consumers

For browser entry, OS links, initial-document claims or localized content, use [journey validation](journey-validation.md) to capture the first landing and verify the downstream selection.

1. Start from the normal entry point using a known fixture and save the original settings. Record the client build and server or asset revision that handled the request. For an embedded web view those versions can change independently. For indexing claims, inspect the initial document and the rendered view separately. For first-landing claims, capture the initial visible state before scrolling or navigating again.
2. Follow the same operation through the boundaries changed by the work. Carry an opaque test ID from the request to its visible result and, when telemetry is part of the criterion, to the received event. Check the event name, unit, expected count and collection window. If identifiers cannot be joined, report each observed boundary separately and leave the end-to-end claim open.
3. For a gated feature, hold the fixture, environment and eligibility constant across control and treatment. Confirm the effective branch where each consumer uses the value. Record the initial result before refreshing, retrying or correcting the UI. Record recovery as a separate run. Restore temporary overrides and confirm the prior state.
4. Compare the output with an independent expectation. For example, export a fixture containing two visible records. A successful response proves submission. Open the downloaded file, parse it, and compare its two record IDs and values with that fixture. If the change also promises a completion event, check receipt for the same export ID. A missing event leaves that criterion open even when the file is correct.

Link each result to the corresponding acceptance criterion and delivered revision. When a later commit, dependency, build or environment changes the exercised path, replace the affected evidence and retain the previous observation as history.
