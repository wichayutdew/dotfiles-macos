import argparse
import json
import re
from pathlib import Path

ACTB_3031 = ["Overall health", "Reveal rate", "Navigation", "Client calls to server", "Server health"]
INTERNAL_ID = re.compile(r"\b(?:id|placementId|panelId)\b[:\s#-]*\d+|\b[A-Z]{2,}[-_][0-9]{3,}\b", re.I)
FILTERS = ("whitelabel", "platform", "dc", "env")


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


def evaluate(record):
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
    return {"errors": errors, "verification": verification}


def main():
    parser = argparse.ArgumentParser(description="Check an on-call dashboard walkthrough.")
    parser.add_argument("command", choices=("check",))
    parser.add_argument("--record", required=True)
    args = parser.parse_args()
    result = evaluate(json.loads(Path(args.record).read_text()))
    print(json.dumps(result, indent=2))
    return 2 if result["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
