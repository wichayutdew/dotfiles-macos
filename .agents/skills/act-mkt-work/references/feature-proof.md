# Feature proof for work MRs

Use this guide when planning and verifying changed behavior. For each acceptance criterion, identify the real entry point, run an observable scenario at the proposed source revision, and retain a sanitized capture that a reviewer can open from the MR. Run the happy path and 1–2 relevant edge cases. Record inputs, environment, expected result, actual result and tested revision. Unit, functional and E2E tests support this observation but their pass summaries do not replace it.

| Changed surface | Real entry point and observation | Reviewer proof |
| --- | --- | --- |
| Backend API/service | Send an executable request through the service boundary and inspect status, relevant response fields and side effects. For compatibility or replacement behavior, send equivalent inputs to the existing and changed paths and explain the observed difference or parity. | Sanitized request and response, endpoint/environment, source revision and any relevant persisted result. |
| Web/frontend | Render and interact with the affected journey in a browser. Check the changed state plus relevant loading, empty or error behavior and viewport sizes when layout changes. | Labeled screenshots or short recording showing the component and outcome, with URL, viewport and revision. |
| Mobile | Exercise the affected journey on a simulator, emulator or device, including link entry when relevant. | Labeled screen captures or recording with app build/revision, device and OS. |
| CLI, worker or data pipeline | Invoke the actual command, job entry point or query on representative input and inspect the produced data or side effect. | Sanitized invocation, output/log excerpt and resulting artifact or before/after data sample with counts where relevant. |
| Documentation or configuration with no runnable product flow | Walk through the affected instruction or configuration consumer and observe its result. Explain why a product flow does not apply. | Steps, observed output and any relevant screenshot or command capture. |

For experiments, force and confirm both variants under equivalent conditions and capture each. If the environment or dependency needed for a required scenario is unavailable, establish another representative real entry point or keep the MR blocked. Do not turn a mock response, unexecuted checklist, CI link or waiver into a passing scenario. Recheck proof after a change invalidates the tested revision, inputs or environment.

Before MR creation, map every in-scope criterion to at least one passing observed scenario. Save the captures in the task artifacts and publish authorized reviewer-accessible copies or links. Put the scenario result and its link in the MR test/results section; read back the body and open the links. A local-only deliverable can keep proof local. Never publish credentials, customer data or other secrets in captures.
