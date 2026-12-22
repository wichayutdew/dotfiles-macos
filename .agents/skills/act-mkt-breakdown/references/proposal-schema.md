# Tracker proposal schema

Use schema version 2 for new Jira drafts. For the common draft structure, see [the version 1 executable fixture](../scripts/fixtures/backlog.json), replacing all fixture values with facts from the report and read-only tracker discovery. Incorporate current canonical edits into the JSON before generating the approval copy.

| Field | Required contract |
| --- | --- |
| `schemaVersion` | `2` for the Jira format below, or `1` for other trackers and existing approved drafts |
| `sourceReport` | Canonical `reference` and immutable `version` or digest |
| `destination` | `tracker` and at least one verified `workspace`, `team`, or `project` identity |
| `hierarchy` | Actual `epicType`, `storyType`, `parentField`, `descriptionField`, and `acceptanceCriteriaField` (use the verified dedicated field ID when applicable, or null to render the criteria in the description) |
| `identity.field` | Verified provider property/field that can persist and retrieve a unique operation marker; approval includes adding it to each item |
| `relationship` | Native: `representation: native`, exact `nativeType`, `prerequisiteRole`, `dependentRole`. Approved reference fallback: `representation: reference`, exact `field` and `heading` |
| `epic` | `title`, `flow`, nonempty `paths`, optional user-selected `metadata` |
| `epic.paths[]` | Unique `id`, `scenario`, `expected`, `stories` IDs. Multiple stories require `check: {name, location}`; an external launch prerequisite may instead identify `externalOwner` with empty `stories` |
| `stories[]` | Unique `S1`, `S2`, … `id`, `title`, `sections`, optional user-selected `metadata` |
| `dependencies[]` | `prerequisite`, `dependent` story IDs and explanatory `condition`; each directed edge once |
| `questions` | Optional array; unresolved questions block creation preparation |

- **Version 2 (Jira).** Use `[<service-name or service-slug>] <change>` with at most ten words after the prefix. `sections` contains exactly `Repositories`, `Problem(s) / Goal(s)`, `Benefit(s)`, and `Acceptance criteria(s)`. Use nonempty arrays of Git URLs, problem/goal paragraphs, benefit paragraphs, and criteria bullets respectively. The approval render and tracker payload use the [same Jira description](../generic/epic-and-stories.md#stories).
- **Version 1.** Use `[repository/service]Outcome` with at most ten outcome words. `sections` contains exactly `Repositories`, `Scope / goal`, `Things to do`, and `Acceptance criteria`, each a nonempty array of bullet text. Put a compact flow in the goal or changes when multiple services are involved. Criteria go to a verified dedicated tracker field when configured, otherwise to the fourth description section.

Use `{{S1.id}}` or `{{S1.url}}` in story content to reference a confirmed native identity. References add creation prerequisites. The epic keeps stable draft labels for children. Record external dependencies as story text or external-owner checks.

```bash
python3 "$SKILL_ROOT/scripts/backlog.py" propose --draft "$TASK_ROOT/breakdown.json"
```

`propose` checks structure, dependencies and story lint, then saves a versioned Markdown file beside the JSON. Use its returned path, warnings and full `draftDigest`. Errors exit 2 before writing. An identical retry reuses the file; differing bytes at the same path are preserved. Use `--output` for a fresh chosen path. Set `metadata.presentation` to `detail` for a requested longer form. Standalone `validate`, `lint` and `render` remain available.
