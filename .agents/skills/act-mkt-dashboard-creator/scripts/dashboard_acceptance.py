import argparse
import json
import re
from pathlib import Path

from export_diff import read_export

ACTB_3031 = ["Overall health", "Reveal rate", "Navigation", "Client calls to server", "Server health"]
INTERNAL_ID = re.compile(r"\b(?:id|placementId|panelId)\b[:\s#-]*\d+|\b[A-Z]{2,}[-_][0-9]{3,}\b", re.I)
FILTERS = ("whitelabel", "platform", "dc", "env")
NATIVE_ALARM_SETTINGS = {
    "conditions", "lookBackPeriod", "consecutive", "missingDataAlert", "tags", "impactSummary", "oncallAction",
}


def check_rows(titles, approved_order):
    errors = []
    if list(titles) != list(approved_order):
        errors.append("top-level rows must match the approved order exactly")
    for title in titles:
        if INTERNAL_ID.search(title):
            errors.append(f"internal id in panel title: {title}")
    return errors


def resolve(mapping, selected, mode):
    tuples = []
    gaps = []
    for label in selected:
        matches = [row for row in mapping if row.get("label") == label]
        if not matches:
            gaps.append(label)
            continue
        tuples.extend(matches)
    if mode == "context" and tuples:
        contexts = {row.get("context") for row in tuples}
        tuples = [row for row in mapping if row.get("context") in contexts]
    if mode == "shared-traffic" and gaps:
        tuples = list(mapping)
    return {"tuples": tuples, "gaps": gaps}


def identity(row):
    return (row.get("sourcePage"), row.get("clientId"), row.get("context"), row.get("caller"))


def check_server_health(services):
    errors = []
    if not services:
        return ["server health needs at least one monitored service"]
    for service in services:
        name = service.get("service", "").strip()
        if not name:
            errors.append("server health needs a service name")
            continue
        signals = service.get("signals") or {}
        for signal in ("success rate", "mean latency", "p95 latency", "p99 latency"):
            item = signals.get(signal) or {}
            title = item.get("title", "").casefold()
            if name.casefold() not in title:
                errors.append(f"{name} {signal} needs the service name in its panel title")
            source = item.get("source")
            expected_source = "request" if signal.startswith(("p95", "p99")) else "query"
            if source == "gap" and item.get("reason", "").strip():
                if item.get("legendCalc"):
                    if expected_source != "request" or item["legendCalc"] != signal.split()[0]:
                        errors.append(f"{name} {signal} legend needs the matching percentile reducer")
                    if item.get("legendPopulation") != "interval averages in visible range":
                        errors.append(f"{name} {signal} legend needs its interval-average population")
                continue
            if source != expected_source:
                errors.append(f"{name} {signal} needs {expected_source} telemetry or a visible gap with a reason")
            if signal.split()[0] not in title or signal.split()[1] not in title:
                if signal != "mean latency" or "avg" not in title or "latency" not in title:
                    errors.append(f"{name} {signal} needs the signal in its panel title")
    return errors


def check_charts(charts):
    errors = []
    by_signal = {}
    for chart in charts or []:
        by_signal[chart.get("signal")] = chart
    success = by_signal.get("success rate") or {}
    if success.get("drawStyle") != "line" or not success.get("spanNulls"):
        errors.append("success rate uses connected lines")
    if success.get("unit") != "percent" or success.get("min") != 0 or success.get("max") != 100:
        errors.append("success rate uses a 0-100 percent axis")
    if success.get("legendMode") != "table" or set(success.get("calcs") or []) < {"min", "mean"}:
        errors.append("success rate table legend needs min and mean")
    latency = by_signal.get("latency") or {}
    if latency.get("drawStyle") != "line" or not latency.get("spanNulls"):
        errors.append("latency uses connected lines")
    if latency.get("legendMode") != "table" or set(latency.get("calcs") or []) < {"mean", "p95", "p99"}:
        errors.append("latency table legend needs mean, p95 and p99")
    if latency.get("percentileSource") == "interval-average":
        if latency.get("populationLabel") != "interval averages in visible range":
            errors.append("latency legend percentiles need their interval-average population")
        if latency.get("requestTailAlert"):
            errors.append("legend percentiles of interval averages do not qualify as request-tail alerts")
    return errors


def check_routing(routes, platform):
    errors = []
    expected = {
        "broken-journey": ("P0", "any-hour"),
        "partial-success": ("P1", "office-hours"),
        "latency-slo": ("P2", "none"),
    }
    seen = {}
    for route in routes or []:
        seen[route.get("kind")] = route
    for kind, (priority, calls) in expected.items():
        route = seen.get(kind) or {}
        if route.get("priority") != priority or route.get("calls") != calls:
            errors.append(f"{kind} routes to {priority} with calls {calls}")
        if kind == "latency-slo" and route.get("notify") is not True:
            errors.append("latency SLO notifies without a call")
        if kind == "broken-journey" and not str(route.get("evidence") or "").strip():
            errors.append("P0 needs observed customer-path evidence")
        platform_rule = (platform or {}).get(route.get("priority")) or {}
        if route.get("priority") and platform_rule.get("calls") != route.get("calls"):
            errors.append("display priority does not match platform escalation")
    return errors


def check_alarm_review(review):
    errors = []
    approved = {panel.get("id"): panel for panel in review.get("approvedPanels") or []}
    exported = review.get("exportedPanels") or []
    extra_alarm = [
        panel for panel in exported
        if panel.get("role") == "alarm" and panel.get("id") not in approved and not panel.get("approved")
    ]
    if extra_alarm:
        errors.append("duplicate alarm panel")
    alarms = review.get("alarms") or []
    if any(alarm.get("series") == "aggregate" and not alarm.get("approved") for alarm in alarms):
        errors.append("aggregate alarm series")
    expected = []
    for panel in exported:
        if panel.get("role") == "investigation":
            expected.extend((panel.get("id"), legend) for legend in panel.get("legends") or [])
    covered = [(alarm.get("panelId"), alarm.get("legend")) for alarm in alarms if alarm.get("series") == "direct"]
    if expected and sorted(covered) != sorted(expected):
        errors.append("alarm must cover each rendered legend once")
    defaults = review.get("savedDefaults") or {}
    temporary = review.get("temporaryFilters") or {}
    for key in ("placement", "platform", "dc"):
        if defaults.get(key) != "All":
            errors.append("saved monitoring defaults must be All")
            break
    if temporary and temporary == defaults:
        errors.append("saved monitoring defaults are distinct from temporary filters")
    split = review.get("percentileCharts") or {}
    if split.get("requestedSeparate") and set(split.get("charts") or []) != {"mean", "p95", "p99"}:
        errors.append("measured percentiles need separate charts")
    if split.get("population") == "interval-average" and split.get("requestTailAlert"):
        errors.append("legend percentiles do not qualify as request-tail alerts")
    p0 = review.get("p0") or {}
    if p0.get("enabled") and not p0.get("criticalEligible"):
        errors.append("P0 paging datasource is not eligible for critical alerting")
    if p0.get("enabled") and not p0.get("verifiedCustomerPath"):
        errors.append("P0 stays pending until the customer path is verified")
    handoff = review.get("handoff") or {}
    required = ("queryReplay", "legendReplay", "alarmEngine", "deployedConfig", "notificationDelivery")
    if any(key not in handoff for key in required):
        errors.append("handoff must separate query replay, legend replay, alarm execution, deployed configuration and notification delivery")
    return errors


def check_frontend_alerts(alerts):
    errors = []
    for alert in alerts or []:
        path = alert.get("path")
        name = alert.get("name") or path or "frontend alert"
        if path == "reuse-metric":
            if not alert.get("suitableMetric") or alert.get("duplicateProducer"):
                errors.append(f"{name} reuses a suitable metric without a duplicate producer event")
        elif path == "map-existing-event":
            if alert.get("suitableMetric"):
                errors.append(f"{name} reuses a suitable metric instead of mapping a new event")
            if not alert.get("sourceSample") or not alert.get("streamMapping") or not alert.get("streamTested") or alert.get("duplicateProducer"):
                errors.append(f"{name} needs a source sample, stream mapping, tested output, and no duplicate producer event")
        elif path == "missing-event":
            if not alert.get("producerChange") or not alert.get("emissionEvidence"):
                errors.append(f"{name} needs a producer change and emission evidence before WhiteFalcon mapping")
            if alert.get("streamMapping") and not alert.get("emissionEvidence"):
                errors.append(f"{name} maps a missing event before it fires")
        else:
            errors.append(f"{name} needs a reuse, map, or producer path")
        for field, label in (("page", "page"), ("component", "component"), ("platform", "platform")):
            if alert.get(f"{field}Available", True) and not str(alert.get(field) or "").strip():
                errors.append(f"{name} shows the {label}")
        if alert.get("arrival") and (not alert.get("sourcePlatformQueryable") or not alert.get("landingPlatformQueryable")):
            errors.append(f"{name} keeps source and landing platform independently queryable")
        unverified = not all(alert.get(key) for key in ("deploymentVerified", "liveSeries", "fresh", "expectedVolume", "evaluated"))
        if unverified and alert.get("enabled"):
            errors.append(f"{name} stays disabled until deployment, live series, freshness, volume, and evaluation are verified")
    return errors


def check_runtime(evidence, record):
    errors = []
    if evidence.get("surface") != "grafana":
        errors.append("runtime-ready claim needs the target Grafana renderer")
    if not evidence.get("exportDigest") or evidence.get("exportDigest") != evidence.get("claimedDigest"):
        errors.append("runtime evidence digest does not match the export")
    if evidence.get("panelError") or evidence.get("variableError"):
        errors.append("runtime evidence has a panel or variable error")
    if evidence.get("selectText") != evidence.get("replayedSelect"):
        errors.append("replayed query changed after the recorded SELECT")
    partitions = evidence.get("partitions")
    if isinstance(partitions, dict):
        if not partitions.get("millisecondsToSeconds"):
            errors.append("partition fixture covers milliseconds-to-seconds conversion")
        if not partitions.get("hourBoundary"):
            errors.append("partition fixture covers an hour boundary")
        if not partitions.get("midnightInTimezone"):
            errors.append("partition fixture covers midnight in the configured timezone")
        if partitions.get("sentinelFromRealDate"):
            errors.append("sentinel partition derived from a real selected date fails")
    result = evidence.get("resultClass")
    if result not in {"rows", "empty-valid", "resource-limit", "query-error"}:
        errors.append("empty results, resource limits, and query errors stay distinct")
    if record.get("profile") == "diagnostic":
        experiment = evidence.get("ab") or {}
        if not (experiment.get("armA", 0) > 0 and experiment.get("armB", 0) > 0 and experiment.get("differenceAttributed")):
            errors.append("A/B example needs eligible counts in both arms and an attributed difference")
        if experiment.get("zeroEligible") and experiment.get("classifiedAsUnassigned"):
            errors.append("zero outcomes with eligibility are distinct from unassigned events")
        if not str(experiment.get("reproduction") or "").strip():
            errors.append("passing example includes reproduction settings")
    elif record.get("approvedOrder") == ACTB_3031 and evidence.get("oncallSections") != 5:
        errors.append("on-call example retains its five scoped sections")
    diagram = evidence.get("diagram")
    if isinstance(diagram, dict):
        if diagram.get("htmlOnly"):
            errors.append("an HTML site cannot satisfy a Grafana JSON deliverable")
        elif not diagram.get("renderedInTarget"):
            errors.append("diagram format must render in the target")
    return errors


def evaluate(record):
    if record.get("profile") == "diagnostic":
        return {
            "errors": check_runtime(record.get("runtimeEvidence") or {}, record),
            "verification": {
                "visual": bool(record.get("visualChecked")),
                "runtime": bool(record.get("runtimeChecked")),
                "gaps": [],
                "selection": [],
            },
        }
    errors = []
    if "serverHealth" in record:
        errors.extend(check_server_health(record["serverHealth"]))
    titles = [row.get("title") for row in record.get("rows") or []]
    errors.extend(check_rows(titles, record.get("approvedOrder") or []))
    if record.get("controls") != "human-readable-multi-select":
        errors.append("component selection uses human-readable multi-select controls")
    mapping = record.get("mapping") or []
    selected = record.get("selected") or []
    mode = record.get("resolution") or "exact-tuple"
    resolved = resolve(mapping, selected, mode)
    exact = resolve(mapping, selected, "exact-tuple")
    if mode == "shared-traffic" and resolved["gaps"]:
        errors.append("an unmapped choice returns an explicit gap instead of shared traffic")
    exact_ids = {identity(row) for row in exact["tuples"]}
    leaked = [identity(row) for row in resolved["tuples"] if identity(row) not in exact_ids]
    if leaked:
        errors.append("a shared context must not leak another caller pair")
    filters = record.get("filters") or {}
    for query in record.get("queries") or []:
        for key in FILTERS:
            if key in (query.get("applies") or FILTERS) and filters.get(key) and filters[key] not in (query.get("text") or ""):
                errors.append(f"{key} does not flow into the query")
    navigation = record.get("navigation") or {}
    for kind in ("clicks", "visits", "render"):
        if not navigation.get(kind):
            errors.append(f"navigation must distinguish {kind}")
    if record.get("clientAttemptsMixedWithServerReceipts"):
        errors.append("client attempts and server receipts stay separate")
    for item in record.get("dependencies") or []:
        status = item.get("status")
        if status not in ("verified", "shared"):
            if status != "gap" or not item.get("nextTrace"):
                errors.append(f"{item.get('name')} needs verified telemetry, explicitly shared telemetry, or a named gap and next trace")
    layout = record.get("layout") or {}
    if layout.get("architectureFormat") not in ("mermaid", "picture"):
        errors.append("architecture uses a supported mermaid diagram or picture")
    if not layout.get("showsSelectedPath"):
        errors.append("architecture shows the selected request path and trace points")
    legend = (layout.get("legend") or "").lower()
    if "request percentile" not in legend or "interval aggregate" not in legend:
        errors.append("table legends distinguish request percentiles from percentiles of interval aggregates")
    verification = {
        "visual": bool(record.get("visualChecked")),
        "runtime": bool(record.get("runtimeChecked")),
        "gaps": list(resolved["gaps"]),
        "selection": [identity(row) for row in resolved["tuples"]],
    }
    if record.get("claimsRuntime") and not verification["runtime"]:
        errors.append("record runtime verification separately from the visual check")
    if "charts" in record:
        errors.extend(check_charts(record.get("charts")))
    if "customerImpact" in record:
        errors.extend(check_routing(record.get("customerImpact"), record.get("platformEscalation")))
    if "alarmReview" in record:
        errors.extend(check_alarm_review(record.get("alarmReview")))
    if "frontendAlerts" in record:
        errors.extend(check_frontend_alerts(record.get("frontendAlerts")))
    if "runtimeEvidence" in record:
        errors.extend(check_runtime(record.get("runtimeEvidence") or {}, record))
    elif record.get("claimsRuntime") and verification["runtime"]:
        errors.append("runtime-ready claim needs renderer evidence for the export")
    return {"errors": errors, "verification": verification}


def panel_models(dashboard, schema):
    if schema == "v2":
        return dashboard["elements"]

    models = {}

    def visit(panels, parent_rows=()):
        row = parent_rows
        for panel in panels:
            if panel.get("type") == "row":
                row = (*parent_rows, {key: value for key, value in panel.items() if key != "panels"})
                visit(panel.get("panels", []), row)
                continue
            panel_id = str(panel.get("id", ""))
            if not panel_id or panel_id in models:
                raise ValueError("classic export requires unique panel IDs")
            models[panel_id] = (panel, row)

    visit(dashboard["panels"])
    return models


def dashboard_model(export):
    dashboard = export.get("dashboard", export.get("spec", export))
    if isinstance(dashboard.get("elements"), dict):
        return dashboard, "v2"
    if isinstance(dashboard.get("panels"), list):
        return dashboard, "classic"
    raise ValueError("expected a classic or v2 Grafana dashboard export")


def required_renders(final, base, additional):
    dashboard, schema = dashboard_model(final)
    panels = panel_models(dashboard, schema)
    extra = set(additional)
    if extra - panels.keys():
        raise ValueError("affectedPanels contains an ID absent from the final dashboard")
    if base is None:
        return panels, set(panels), schema
    accepted, accepted_schema = dashboard_model(base)
    shared_keys = ("templating", "variables", "time", "timeSettings", "timezone", "weekStart",
                   "refresh", "annotations", "links", "layout", "preload")
    if schema != accepted_schema or any(dashboard.get(key) != accepted.get(key) for key in shared_keys):
        return panels, set(panels), schema
    previous = panel_models(accepted, schema)
    return panels, extra | {key for key, value in panels.items() if previous.get(key) != value}, schema


def has_native_threshold(alarm):
    return any(
        threshold is not None
        for condition in alarm.get("conditions") or []
        for severity in condition.get("evaluator", {}).get("severity", {}).values()
        for threshold in severity.get("params") or []
    )


def check_alarm_descriptions(name, evidence, panel_description, alarm_description, configuration):
    review = evidence.get("descriptionReview") or {}
    if not isinstance(review.get("claims"), dict) or review.get("mismatches") != []:
        return [f"alarm {name} needs a description review with no unresolved mismatches"]
    errors = []
    if (review.get("panelDescription") != panel_description
            or review.get("alarmDescription") != alarm_description):
        errors.append(f"alarm {name} description review does not match the saved descriptions")
    for field, described in review["claims"].items():
        value = configuration
        try:
            for key in field.split("."):
                value = value[int(key)] if isinstance(value, list) and key.isdecimal() else value[key]
        except (IndexError, KeyError, TypeError):
            errors.append(f"alarm {name} description references unavailable field {field}")
            continue
        if described != value:
            errors.append(f"alarm {name} description disagrees with saved field {field}")
    return errors


def check_delivery_alarms(record, panels, schema, digest):
    approved = record.get("approvedAlarms")
    saved = record.get("savedAlarms")
    if not isinstance(approved, dict) or not isinstance(saved, dict):
        return ["record approvedAlarms and savedAlarms, using empty objects when there are no alarms"]

    errors = []
    fields = ("panelId", "component", "engine", "placement", "scope", "trigger", "state", "route")
    profiles = record.get("profilesByComponent") or {}
    inline = set()
    for name in sorted(approved.keys() | saved.keys()):
        expected = approved.get(name, {})
        evidence = saved.get(name, {})
        if any(not str(expected.get(key) or "").strip() for key in fields):
            errors.append(f"alarm {name} needs an approved panel, owning component, engine, placement, scope, trigger, state and route")
            continue
        if any(expected[key] != evidence.get(key) for key in fields):
            errors.append(f"alarm {name} saved configuration differs from approval")
        profile = expected.get("profile")
        if "profile" not in expected or (profile is not None and (
                not isinstance(profile, dict) or not profile.get("id") or not profile.get("name"))):
            errors.append(f"alarm {name} needs an approved profile ID and name or an explicit null profile")
        else:
            component = expected["component"]
            if profile is not None and not any(
                entry.get("id") == profile["id"] and entry.get("name") == profile["name"] and entry.get("source")
                for entry in profiles.get(component, [])
            ):
                errors.append(f"alarm {name} profile is unverified for owning component {component}")
            if "profile" not in evidence or profile != evidence["profile"]:
                errors.append(f"alarm {name} saved profile differs from approval")
        settings = expected.get("settings")
        if not isinstance(settings, dict) or not settings:
            errors.append(f"alarm {name} needs approved engine settings")
        elif settings != evidence.get("settings"):
            errors.append(f"alarm {name} saved settings differ from approval")
        if evidence.get("exportDigest") != digest or not evidence.get("source"):
            errors.append(f"alarm {name} needs saved configuration evidence for the final export")
        panel_id = str(expected["panelId"])
        if panel_id not in panels:
            errors.append(f"alarm {name} refers to absent panel {panel_id}")
            continue
        panel = panels[panel_id][0] if schema == "classic" else panels[panel_id].get("spec", {})
        alarm_description = evidence.get("alarmDescription")
        configuration = {key: evidence.get(key) for key in (*fields, "profile", "settings")}
        if expected["placement"] == "inline":
            if schema == "classic":
                inline.add(panel_id)
                alarm = panel.get("alarm") or {}
                alarm_description = alarm.get("description") or ""
                configuration["settings"] = alarm
                configuration["component"] = alarm.get("componentName")
                configuration["state"] = {True: "active", False: "disabled"}.get(alarm.get("enabled"))
                if alarm.get("componentName") != expected["component"]:
                    errors.append(f"alarm {name} has the wrong component on panel {panel_id}")
                enabled = {"active": True, "disabled": False}.get(expected["state"])
                if enabled is None or alarm.get("enabled") is not enabled or not has_native_threshold(alarm):
                    errors.append(f"alarm {name} has no configured threshold or the wrong enabled state on panel {panel_id}")
                saved_profile = {"id": alarm.get("profileId"), "name": alarm.get("profileName")}
                if not any(saved_profile.values()):
                    saved_profile = None
                configuration["profile"] = saved_profile
                if saved_profile != profile:
                    errors.append(f"alarm {name} has the wrong profile on panel {panel_id}")
                if not isinstance(settings, dict) or not NATIVE_ALARM_SETTINGS <= settings.keys():
                    errors.append(f"alarm {name} needs conditions, lookback, streak, missing-data, routing tags, impact and on-call settings")
                elif any(alarm.get(key) != value for key, value in settings.items()):
                    errors.append(f"alarm {name} has different alert settings on panel {panel_id}")
        elif expected["placement"] == "companion":
            if not evidence.get("ruleDigest"):
                errors.append(f"alarm {name} needs the companion rule digest")
        else:
            errors.append(f"alarm {name} needs an inline or companion placement")
        if not isinstance(alarm_description, str):
            errors.append(f"alarm {name} needs the saved alarm description or an explicit empty string")
        else:
            errors.extend(check_alarm_descriptions(
                name, evidence, panel.get("description") or "", alarm_description, configuration,
            ))

    if schema == "classic":
        for panel_id, (panel, _) in panels.items():
            alarm = panel.get("alarm") or {}
            configured = alarm.get("enabled") or has_native_threshold(alarm)
            if configured and panel_id not in inline:
                errors.append(f"panel {panel_id} has a native alarm outside the approved alarm list")
    return errors


def evaluate_delivery(record, final, digest, base=None):
    panels, required, schema = required_renders(final, base, record.get("affectedPanels", []))
    errors = []
    pending = {}
    scope = record.get("scope") or {}
    if not scope.get("decision") or not scope.get("acceptance") or scope.get("openChoices") != []:
        errors.append("record the agreed scope and acceptance and resolve material open choices")
    if record.get("exportDigest") != digest:
        errors.append("delivery record digest does not match the final dashboard export")
    errors.extend(check_delivery_alarms(record, panels, schema, digest))

    records = record.get("renders") or {}
    for panel_id in sorted(required):
        render = records.get(panel_id) or {}
        if render.get("status") == "pending" and render.get("reason"):
            pending[panel_id] = render["reason"]
            continue
        if render.get("status") != "verified":
            errors.append(f"panel {panel_id} needs a render or an explicit pending reason")
            continue
        if render.get("surface") not in {"grafana-mcp", "grafana-browser"} or render.get("exportDigest") != digest:
            errors.append(f"panel {panel_id} needs a Grafana render of the final export")
        time_range = render.get("timeRange") or {}
        if not all(time_range.get(key) for key in ("from", "to")) or not isinstance(render.get("variables"), dict):
            errors.append(f"panel {panel_id} needs its reproduction time range and variables")
        if (not render.get("evidence") or render.get("panelError") is not False
                or render.get("variableError") is not False):
            errors.append(f"panel {panel_id} needs inspected render evidence without panel or variable errors")
    return {"errors": errors, "pendingRenders": pending, "requiredPanels": sorted(required),
            "ready": not errors and not pending}


def main():
    parser = argparse.ArgumentParser(description="Check a dashboard handoff or a profile-specific walkthrough.")
    parser.add_argument("command", choices=("check", "check-delivery"))
    parser.add_argument("--record", required=True)
    parser.add_argument("--final", type=Path, help="Final dashboard export for check-delivery.")
    parser.add_argument("--base", type=Path, help="Accepted dashboard export for a revision.")
    args = parser.parse_args()
    if args.command == "check-delivery" and args.final is None:
        parser.error("check-delivery requires --final")
    if args.command == "check" and (args.final is not None or args.base is not None):
        parser.error("dashboard export arguments are for check-delivery")
    try:
        if args.command == "check-delivery":
            record = read_export(Path(args.record))[0]
            final, digest = read_export(args.final)
            base = read_export(args.base)[0] if args.base is not None else None
            result = evaluate_delivery(record, final, digest, base)
        else:
            result = evaluate(json.loads(Path(args.record).read_text()))
    except (OSError, ValueError, AttributeError, TypeError) as error:
        parser.exit(2, f"{error}\n")
    print(json.dumps(result, indent=2))
    if result["errors"]:
        return 2
    return 1 if result.get("pendingRenders") else 0


if __name__ == "__main__":
    raise SystemExit(main())
