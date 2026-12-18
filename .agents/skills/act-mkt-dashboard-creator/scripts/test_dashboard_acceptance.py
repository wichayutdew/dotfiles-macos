import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dashboard_acceptance import ACTB_3031, evaluate


def row(label, caller, context="shared-context"):
    return {"label": label, "sourcePage": f"{label}-page", "clientId": f"client-{caller}", "context": context, "caller": caller}


def ready(**overrides):
    base = {
        "approvedOrder": list(ACTB_3031),
        "rows": [{"title": title} for title in ACTB_3031],
        "controls": "human-readable-multi-select",
        "mapping": [row("Search bar", "web", "search-web"), row("Search bar", "ios", "search-ios"), row("Map", "web", "map-web")],
        "selected": ["Search bar"],
        "filters": {"whitelabel": "agoda", "platform": "web", "dc": "hk", "env": "prod"},
        "queries": [{"text": "agoda web hk prod", "applies": ["whitelabel", "platform", "dc", "env"]}],
        "navigation": {"clicks": True, "visits": True, "render": True},
        "clientAttemptsMixedWithServerReceipts": False,
        "dependencies": [
            {"name": "Yoda", "status": "verified"},
            {"name": "LLAMA", "status": "gap", "nextTrace": "trace the booking client id"},
        ],
        "layout": {
            "architectureFormat": "mermaid",
            "showsSelectedPath": True,
            "legend": "Request percentiles are distinct from percentiles of interval aggregates.",
        },
        "visualChecked": True,
        "runtimeChecked": False,
        "claimsRuntime": False,
        "unmappedUsesSharedTraffic": False,
    }
    base.update(overrides)
    return base


class DashboardAcceptanceTests(unittest.TestCase):
    def test_actb_3031_order_and_other_dashboard_order(self):
        result = evaluate(ready())
        self.assertEqual(result["errors"], [])
        self.assertTrue(result["verification"]["visual"])
        self.assertFalse(result["verification"]["runtime"])
        extra = ready(rows=[{"title": title} for title in ACTB_3031] + [{"title": "Placement inventory"}])
        self.assertTrue(any("approved order" in item for item in evaluate(extra)["errors"]))
        titled = ready()
        titled["rows"][0] = {"title": "Overall health placementId 4401"}
        self.assertTrue(any("internal id" in item for item in evaluate(titled)["errors"]))
        custom = ["Queue", "Workers"]
        other = ready(approvedOrder=custom, rows=[{"title": title} for title in custom])
        self.assertFalse(any("approved order" in item for item in evaluate(other)["errors"]))

    def test_multi_select_union_unmapped_gap_and_shared_context(self):
        both = ready(selected=["Search bar", "Map"])
        selection = evaluate(both)["verification"]["selection"]
        self.assertEqual(len(selection), 3)
        self.assertIn(("Map-page", "client-web", "map-web", "web"), selection)
        self.assertIn(("Search bar-page", "client-ios", "search-ios", "ios"), selection)
        unmapped = evaluate(ready(selected=["Missing"]))
        self.assertEqual(unmapped["verification"]["gaps"], ["Missing"])
        self.assertEqual(unmapped["verification"]["selection"], [])
        self.assertEqual(unmapped["errors"], [])
        shared = ready(selected=["Missing"], resolution="shared-traffic")
        self.assertTrue(any("explicit gap" in item for item in evaluate(shared)["errors"]))
        leaked = ready(mapping=[row("Search bar", "web", "shared"), row("Map", "ios", "shared")], resolution="context")
        self.assertTrue(any("another caller" in item for item in evaluate(leaked)["errors"]))
        isolated = ready(mapping=[row("Search bar", "web", "shared"), row("Map", "ios", "shared")])
        self.assertFalse(any("another caller" in item for item in evaluate(isolated)["errors"]))

    def test_navigation_client_server_and_dependency_gaps(self):
        missing = ready()
        missing["navigation"]["render"] = False
        missing["clientAttemptsMixedWithServerReceipts"] = True
        missing["dependencies"][1] = {"name": "LLAMA", "status": "gap"}
        messages = evaluate(missing)["errors"]
        self.assertTrue(any("render" in item for item in messages))
        self.assertTrue(any("server receipts" in item for item in messages))
        self.assertTrue(any("LLAMA" in item for item in messages))
        runtime = ready(claimsRuntime=True)
        self.assertTrue(any("runtime verification" in item for item in evaluate(runtime)["errors"]))

    def test_server_health_names_metrics_and_honest_percentiles(self):
        signals = {
            "success rate": {"title": "Search · success rate", "source": "query"},
            "mean latency": {"title": "Search · latency avg / P95 / P99", "source": "query"},
            "p95 latency": {"title": "Search · latency avg / P95 / P99", "source": "request"},
            "p99 latency": {
                "title": "Search · average latency",
                "source": "gap",
                "reason": "WhiteFalcon has no scoped percentile definition",
                "legendCalc": "p99",
                "legendPopulation": "interval averages in visible range",
            },
        }
        record = ready(serverHealth=[{"service": "Search", "signals": signals}])
        self.assertEqual(evaluate(record)["errors"], [])
        signals["p99 latency"]["legendPopulation"] = "request latency"
        self.assertTrue(any("interval-average population" in error for error in evaluate(record)["errors"]))
        signals["p95 latency"] = {"title": "Latency", "source": "legend"}
        self.assertTrue(any("request telemetry" in error for error in evaluate(record)["errors"]))
        self.assertTrue(any("service name" in error for error in evaluate(record)["errors"]))
        del signals["success rate"]
        self.assertTrue(any("success rate needs query telemetry" in error for error in evaluate(record)["errors"]))


if __name__ == "__main__":
    unittest.main()
