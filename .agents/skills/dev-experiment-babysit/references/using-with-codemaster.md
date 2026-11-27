# Using with CodeMaster

Read only when this skill runs in CodeMaster. Local use does not require CodeMaster, Kallback or `ping-me`; use the read-only integrations configured in that environment.

## Evidence access

- Discover the tools exposed to the current workspace; inspect their schemas before querying. A tool available in another session may be absent here.
- Use available Calculon, SQL, metrics and logging integrations. The [Agoda source reference](agoda-sources.md) contains query leads, not guaranteed connections.
- If an integration or companion skill is absent, use another configured read-only source or supplied export. Report unavailable coverage instead of failing the whole assessment.

## Continuing a watch

- If `codemaster-ping-me` is available, follow it to discover Kallback topics and inspect existing registrations. Reuse a matching live wait.
- Verify that a documented topic or timer can resume this experiment check. GitLab/Jira event topics and a working `ping-me` executable do not establish analytics scheduling.
- Register only within the authorized cadence/horizon. Save the registration ID, trigger, task checkpoint and expiry; confirm the registration is active before promising future checks.
- If no suitable mechanism exists, complete the snapshot, save the next checks and state **unattended monitoring not armed**. Manual rechecks remain available.
- On resumption, load the checkpoint and compare with the last reported state. Use the host's documented silence mechanism for duplicate updates; do not assume every wake needs a notification.
