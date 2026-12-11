import argparse
import json
from pathlib import Path

FAMILIES = (
    "whitefalcon-promql",
    "log-kestrel-loki",
    "intraday-fe-analytics",
    "completed-fe-analytics",
    "domain-messaging-reporting",
)


def evaluate(record):
    errors = []
    seen = {item.get("family") for item in record.get("families") or []}
    for family in FAMILIES:
        if family not in seen:
            errors.append(f"{family} needs a query receipt or a specific access or applicability reason")
    for item in record.get("families") or []:
        receipt = item.get("receipt")
        reason = item.get("reason")
        if receipt:
            if not receipt.get("query") or not receipt.get("access"):
                errors.append(f"{item.get('family')} receipt must name the query and Grafana or SQL Lab access")
            if "lag" not in receipt or "joinQuality" not in receipt:
                errors.append(f"{item.get('family')} receipt must record lag and join quality")
        elif not reason or not reason.get("kind") or not reason.get("detail"):
            errors.append(f"{item.get('family')} needs a query receipt or a specific access or applicability reason")
        elif reason.get("kind") not in ("access", "applicability"):
            errors.append(f"{item.get('family')} reason must be access or applicability")
        if item.get("family") == "intraday-fe-analytics" and item.get("certifies"):
            certified = set(item["certifies"])
            if "alert-latency" in certified or "user-outcome" in certified:
                errors.append("an intraday sample does not certify alert latency or a linked user outcome")
    for key in ("alertable", "syntheticJourneys", "gaps"):
        if key not in record or not isinstance(record[key], list):
            errors.append(f"record {key} before proposing the dashboard")
    return errors


def main():
    parser = argparse.ArgumentParser(description="Check a bounded telemetry discovery matrix.")
    parser.add_argument("command", choices=("check",))
    parser.add_argument("--record", required=True)
    args = parser.parse_args()
    errors = evaluate(json.loads(Path(args.record).read_text()))
    print(json.dumps({"errors": errors}, indent=2))
    return 2 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
