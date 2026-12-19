# Browser, mobile and discovery journeys

Choose the checks that match the surface changed. Use stable fixtures and the user-authorized stopping point.

| Moment | What to do | What to retain |
| --- | --- | --- |
| Enter | For browser journeys, navigate through the normal discovery UI or the supplied URL. For a mobile link, tap it from an external surface and let the OS resolve it on the intended device and installed build. When startup state affects routing, test once with the app stopped and once already running. If normal resolution fails, a direct app launch can isolate handler registration from in-app routing. | Exact public entry route, target fixture, build, environment, process state, resolved handler and first visible result for each run. Preserve the original failed route alongside diagnostics. |
| Land | Inspect the target before scrolling, expanding or dismissing anything. For an expected highlight or selection, identify the exact item and whether it is visible within the initial viewport. | An initial screenshot or document snapshot, viewport or device, item ID, selected state and position. A later manual selection is a different observation. |
| Continue | Follow the selected item into the next surface. Check that the same ID, selected options, quantity, locale and applicable displayed values reach the downstream consumer. For mixed clients, record both the app and the independently deployed content revision. | Joined observations at the entry, interaction and terminal boundary. If the claim includes an event, correlate receipt with that interaction. For a form, stop at the requested boundary and distinguish a shown form from a submitted transaction. |
| Recheck | Repeat the affected negative or alternate path with the same input and one changed condition. Restore temporary overrides, selection and test state. | First failure, diagnostic rerun and final state as distinct observations, with revisions and variant at the consumer. |

## Initial document and rendered content

For an indexing or localization claim, capture the initial response and the rendered main content at the same URL. Compare status, canonical URL, language alternates, indexing directives, headings, structured-data parse results and user-visible sections where relevant. A parseable structured-data block proves syntax only. Assess required fields against the declared schema or policy. Use language-appropriate segmentation for content-length checks and record a missing policy explicitly. An item moved into a collapsed section and an item missing from the initial response are different findings.
