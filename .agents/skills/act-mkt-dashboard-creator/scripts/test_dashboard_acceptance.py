import hashlib
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dashboard_acceptance import ACTB_3031, evaluate


class DashboardDeliveryTests(unittest.TestCase):
    def check(self, dashboard, record, base=None):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            final = root / "dashboard.json"
            final.write_text(json.dumps(dashboard))
            record_path = root / "delivery.json"
            record_path.write_text(json.dumps(record))
            command = [sys.executable, str(Path(__file__).with_name("dashboard_acceptance.py")),
                       "check-delivery", "--record", str(record_path), "--final", str(final)]
            if base is not None:
                accepted = root / "accepted.json"
                accepted.write_text(json.dumps(base))
                command.extend(("--base", str(accepted)))
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(result.stderr, "")
            return result.returncode, json.loads(result.stdout)

    def delivery(self, dashboard, panel_ids):
        digest = hashlib.sha256(json.dumps(dashboard).encode()).hexdigest()
        return {
            "scope": {"decision": "Approved dashboard scope", "acceptance": "Recorded acceptance", "openChoices": []},
            "exportDigest": digest,
            "approvedAlarms": {},
            "savedAlarms": {},
            "renders": {
                panel_id: {
                    "status": "verified", "surface": "grafana-mcp", "exportDigest": digest,
                    "timeRange": {"from": "now-2d", "to": "now"}, "variables": {},
                    "evidence": f"render for {panel_id}", "panelError": False, "variableError": False,
                }
                for panel_id in panel_ids
            },
        }

    def test_classic_delivery_checks_affected_server_and_feature_panels(self):
        unchanged = {"id": 2, "title": "Verified feature chart"}
        base = {"panels": [{"id": 1, "title": "Server latency"}, unchanged]}
        changed = {"id": 1, "title": "Server latency", "targets": [{"expr": "latency"}]}
        migrated = {"id": 3, "title": "Client errors"}
        final = {"panels": [changed, unchanged, migrated]}
        record = self.delivery(final, ["1", "3"])
        code, result = self.check(final, record, base)
        self.assertEqual((code, result["requiredPanels"]), (0, ["1", "3"]))
        record["scope"]["openChoices"] = ["Whether to add client errors"]
        code, result = self.check(final, record, base)
        self.assertEqual(code, 2)
        self.assertIn("resolve material open choices", result["errors"][0])

    def test_changed_filters_and_nested_panels(self):
        panels = [{"type": "row", "id": 1, "panels": [{"id": 2, "title": "Filtered job logs"}]},
                  {"id": 3, "title": "Spark latency"}]
        base = {"panels": panels, "templating": {"list": []}}
        final = {"panels": panels, "templating": {"list": [{"name": "env"}]}}
        code, result = self.check(final, self.delivery(final, ["2"]), base)
        self.assertEqual(code, 2)
        self.assertEqual(result["requiredPanels"], ["2", "3"])
        self.assertIn("panel 3 needs a render", result["errors"][0])

    def test_v2_diagnostic_pending_error_and_success(self):
        dashboard = {"spec": {"elements": {"table-1": {"kind": "Panel", "spec": {"id": 1}}}}}
        record = self.delivery(dashboard, ["table-1"])
        render = record["renders"]["table-1"]
        render["surface"] = "grafana-browser"
        self.assertEqual(self.check(dashboard, record)[0], 0)
        render["panelError"] = True
        self.assertEqual(self.check(dashboard, record)[0], 2)
        record["renders"]["table-1"] = {"status": "pending", "reason": "Preview unavailable"}
        code, result = self.check(dashboard, record)
        self.assertEqual((code, result["ready"]), (1, False))
        self.assertEqual(result["pendingRenders"], {"table-1": "Preview unavailable"})

    def test_rejects_stale_or_non_grafana_render(self):
        dashboard = {"panels": [{"id": 1, "title": "Server latency"}]}
        record = self.delivery(dashboard, ["1"])
        record["renders"]["1"]["exportDigest"] = "older-digest"
        self.assertEqual(self.check(dashboard, record)[0], 2)
        record["renders"]["1"].update(exportDigest=record["exportDigest"], surface="explore")
        self.assertEqual(self.check(dashboard, record)[0], 2)

    def test_scheduled_alarm_checks_inline_placement_trigger_and_state(self):
        condition = {
            "checkerType": {"type": "Count", "params": [3]},
            "seriesMatcher": "^failed run$",
            "type": "gt",
            "evaluator": {"severity": {"critical": {"params": [0.9]}}},
        }
        settings = {"conditions": [condition], "lookBackPeriod": 604800, "consecutive": True,
                    "missingDataAlert": False, "tags": [], "impactSummary": "Reports may accumulate.",
                    "oncallAction": "Check the failed runs."}
        profile = {"id": 3012, "name": "Activities MSE Spark"}
        native = {**settings, "enabled": False, "componentName": "activity-mse-job",
                  "profileId": profile["id"], "profileName": profile["name"],
                  "description": "Alert after three failed runs."}
        dashboard = {"panels": [{"id": 7, "alarm": native, "description": "Monitor completed cleanup runs."}]}
        record = self.delivery(dashboard, ["7"])
        record["profilesByComponent"] = {"activity-mse-job": [{**profile, "source": "existing MSE Spark alarm"}]}
        approved = {"panelId": "7", "component": "activity-mse-job", "engine": "whitefalcon", "placement": "inline",
                    "scope": "PROD TikTok", "trigger": "three distinct failed runs",
                    "state": "disabled", "route": "P2, notifications only",
                    "profile": profile, "settings": settings}
        record["approvedAlarms"]["cleanup"] = approved
        review = {"panelDescription": "Monitor completed cleanup runs.", "alarmDescription": native["description"],
                  "mismatches": [], "claims": {"settings.conditions.0.checkerType.params.0": 3}}
        record["savedAlarms"]["cleanup"] = {**approved, "source": "saved panel 7",
                                          "exportDigest": record["exportDigest"], "descriptionReview": review}
        self.assertEqual(self.check(dashboard, record)[0], 0)
        threshold = "settings.conditions.0.evaluator.severity.critical.params.0"
        review["claims"][threshold] = 0.8
        self.assertIn(f"alarm cleanup description disagrees with saved field {threshold}",
                      self.check(dashboard, record)[1]["errors"])
        review["claims"][threshold] = 0.9
        self.assertEqual(self.check(dashboard, record)[0], 0)
        review["claims"]["settings.conditions.0.checkerType.params.0"] = 1
        self.assertIn("alarm cleanup description disagrees with saved field settings.conditions.0.checkerType.params.0",
                      self.check(dashboard, record)[1]["errors"])
        review["claims"]["settings.conditions.0.checkerType.params.0"] = 3
        review["panelDescription"] = "Previous panel description"
        self.assertIn("alarm cleanup description review does not match the saved descriptions",
                      self.check(dashboard, record)[1]["errors"])
        review["panelDescription"] = dashboard["panels"][0]["description"]
        record["savedAlarms"]["cleanup"]["trigger"] = "one failed sample"
        self.assertIn("alarm cleanup saved configuration differs from approval",
                      self.check(dashboard, record)[1]["errors"])
        record["savedAlarms"]["cleanup"]["trigger"] = approved["trigger"]
        record["savedAlarms"]["cleanup"]["profile"] = {"id": 3012, "name": "Another profile"}
        self.assertIn("alarm cleanup saved profile differs from approval",
                      self.check(dashboard, record)[1]["errors"])
        record["savedAlarms"]["cleanup"]["profile"] = profile
        native["profileId"] = 3013
        self.assertIn("alarm cleanup has the wrong profile on panel 7",
                      self.check(dashboard, record)[1]["errors"])
        native["profileId"] = profile["id"]
        native["componentName"] = "activity-search"
        self.assertIn("alarm cleanup has the wrong component on panel 7",
                      self.check(dashboard, record)[1]["errors"])
        native["componentName"] = approved["component"]
        approved["component"] = "activity-marketing"
        record["savedAlarms"]["cleanup"]["component"] = approved["component"]
        self.assertIn("alarm cleanup profile is unverified for owning component activity-marketing",
                      self.check(dashboard, record)[1]["errors"])
        approved["component"] = native["componentName"]
        record["savedAlarms"]["cleanup"]["component"] = approved["component"]
        native["lookBackPeriod"] = 90000
        self.assertIn("alarm cleanup has different alert settings on panel 7",
                      self.check(dashboard, record)[1]["errors"])
        native["lookBackPeriod"] = settings["lookBackPeriod"]
        native["conditions"] = [{**condition, "checkerType": {"type": "Count", "params": [1]}}]
        self.assertIn("alarm cleanup has different alert settings on panel 7",
                      self.check(dashboard, record)[1]["errors"])
        native["conditions"] = settings["conditions"]
        native["enabled"] = True
        self.assertTrue(any("wrong enabled state" in error for error in self.check(dashboard, record)[1]["errors"]))
        dashboard["panels"][0].pop("alarm")
        self.assertTrue(any("no configured threshold" in error for error in self.check(dashboard, record)[1]["errors"]))

    def test_companion_alarm_requires_rule_evidence(self):
        dashboard = {"panels": [{"id": 2}]}
        record = self.delivery(dashboard, ["2"])
        alarm = {"panelId": "2", "component": "activity-marketing", "engine": "grafana-managed", "placement": "companion",
                 "scope": "PROD", "trigger": "current count below weekly median",
                 "state": "paused", "route": "P1, office hours", "profile": None,
                 "settings": {"noDataState": "KeepLast", "for": "0s"}}
        record["approvedAlarms"]["inventory"] = alarm
        evidence = {**alarm, "source": "companion provisioning file", "exportDigest": record["exportDigest"],
                    "alarmDescription": "", "descriptionReview": {
                        "panelDescription": "", "alarmDescription": "", "mismatches": [], "claims": {},
                    }}
        record["savedAlarms"]["inventory"] = evidence
        self.assertIn("alarm inventory needs the companion rule digest",
                      self.check(dashboard, record)[1]["errors"])
        evidence["ruleDigest"] = "companion digest"
        self.assertEqual(self.check(dashboard, record)[0], 0)
        evidence["settings"] = {"noDataState": "Alerting", "for": "0s"}
        self.assertIn("alarm inventory saved settings differ from approval",
                      self.check(dashboard, record)[1]["errors"])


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

    def test_chart_defaults_and_customer_impact_routing(self):
        charts = [
            {"signal": "success rate", "drawStyle": "line", "spanNulls": True, "unit": "percent", "min": 0, "max": 100, "legendMode": "table", "calcs": ["min", "mean"]},
            {"signal": "latency", "drawStyle": "line", "spanNulls": True, "legendMode": "table", "calcs": ["mean", "p95", "p99"], "percentileSource": "interval-average", "populationLabel": "interval averages in visible range"},
        ]
        routes = [
            {"kind": "broken-journey", "priority": "P0", "calls": "any-hour", "evidence": "failed navigation after click"},
            {"kind": "partial-success", "priority": "P1", "calls": "office-hours"},
            {"kind": "latency-slo", "priority": "P2", "calls": "none", "notify": True},
        ]
        platform = {"P0": {"calls": "any-hour"}, "P1": {"calls": "office-hours"}, "P2": {"calls": "none", "notify": True}}
        record = ready(charts=charts, customerImpact=routes, platformEscalation=platform)
        self.assertEqual(evaluate(record)["errors"], [])
        charts[0] = dict(charts[0], drawStyle="bars", min=None, max=None, calcs=["mean"])
        self.assertTrue(any("connected lines" in error for error in evaluate(record)["errors"]))
        self.assertTrue(any("0-100 percent axis" in error for error in evaluate(record)["errors"]))
        self.assertTrue(any("min and mean" in error for error in evaluate(record)["errors"]))
        charts[0] = {"signal": "success rate", "drawStyle": "line", "spanNulls": True, "unit": "percent", "min": 0, "max": 100, "legendMode": "table", "calcs": ["min", "mean"]}
        charts[1] = dict(charts[1], populationLabel="request latency", requestTailAlert=True)
        messages = evaluate(record)["errors"]
        self.assertTrue(any("interval-average population" in error for error in messages))
        self.assertTrue(any("do not qualify as request-tail alerts" in error for error in messages))
        routes[0] = dict(routes[0], priority="P0", calls="office-hours")
        self.assertTrue(any("does not match platform escalation" in error for error in evaluate(record)["errors"]))

    def test_alarm_identity_saved_scope_and_critical_source(self):
        review = {
            "approvedPanels": [{"id": 1}],
            "exportedPanels": [{"id": 1, "role": "investigation", "legends": ["cart success"]}],
            "alarms": [{"panelId": 1, "legend": "cart success", "series": "direct"}],
            "savedDefaults": {"placement": "All", "platform": "All", "dc": "All"},
            "temporaryFilters": {"platform": "mobile web"},
            "percentileCharts": {"requestedSeparate": True, "charts": ["mean", "p95", "p99"]},
            "p0": {"enabled": False, "criticalEligible": False, "verifiedCustomerPath": False},
            "handoff": {"queryReplay": True, "legendReplay": True, "alarmEngine": False, "deployedConfig": False, "notificationDelivery": False},
        }
        self.assertEqual(evaluate(ready(alarmReview=review))["errors"], [])
        review["exportedPanels"].append({"id": 9, "role": "alarm", "legends": ["cart success"]})
        review["alarms"].append({"panelId": 9, "legend": "cart success", "series": "aggregate"})
        review["savedDefaults"] = {"placement": "All", "platform": "mobile web", "dc": "All"}
        review["percentileCharts"] = {"requestedSeparate": True, "charts": ["mean"], "population": "interval-average", "requestTailAlert": True}
        review["p0"] = {"enabled": True, "criticalEligible": False, "verifiedCustomerPath": False}
        del review["handoff"]["notificationDelivery"]
        messages = evaluate(ready(alarmReview=review))["errors"]
        self.assertTrue(any("duplicate alarm panel" in error for error in messages))
        self.assertTrue(any("aggregate alarm series" in error for error in messages))
        self.assertTrue(any("saved monitoring defaults must be All" in error for error in messages))
        self.assertTrue(any("separate charts" in error for error in messages))
        self.assertTrue(any("do not qualify as request-tail alerts" in error for error in messages))
        self.assertTrue(any("not eligible for critical alerting" in error for error in messages))
        self.assertTrue(any("customer path is verified" in error for error in messages))
        self.assertTrue(any("handoff must separate" in error for error in messages))

    def test_frontend_alert_paths_stay_disabled_until_verified(self):
        alerts = [
            {"name": "coupon", "path": "reuse-metric", "suitableMetric": True, "duplicateProducer": False, "page": "hotel", "component": "coupon", "platform": "mobile", "arrival": True, "sourcePlatformQueryable": True, "landingPlatformQueryable": True, "enabled": False},
            {"name": "banner", "path": "map-existing-event", "suitableMetric": False, "sourceSample": True, "streamMapping": True, "streamTested": True, "duplicateProducer": False, "page": "home", "component": "banner", "platform": "web", "enabled": False},
            {"name": "countdown", "path": "missing-event", "producerChange": True, "emissionEvidence": True, "streamMapping": False, "page": "thankyou", "component": "countdown", "platform": "ios", "enabled": False},
        ]
        self.assertEqual(evaluate(ready(frontendAlerts=alerts))["errors"], [])
        alerts[0]["duplicateProducer"] = True
        alerts[1]["sourceSample"] = False
        alerts[2]["emissionEvidence"] = False
        alerts[2]["streamMapping"] = True
        alerts[2]["enabled"] = True
        alerts[2]["platform"] = ""
        messages = evaluate(ready(frontendAlerts=alerts))["errors"]
        self.assertTrue(any("coupon reuses a suitable metric" in error for error in messages))
        self.assertTrue(any("banner needs a source sample" in error for error in messages))
        self.assertTrue(any("countdown needs a producer change" in error for error in messages))
        self.assertTrue(any("countdown shows the platform" in error for error in messages))
        self.assertTrue(any("countdown stays disabled" in error for error in messages))

    def test_runtime_evidence_binds_the_final_export(self):
        evidence = {
            "surface": "grafana",
            "exportDigest": "digest-1",
            "claimedDigest": "digest-1",
            "selectText": "SELECT cohort, reveals",
            "replayedSelect": "SELECT cohort, reveals",
            "partitions": {"millisecondsToSeconds": True, "hourBoundary": True, "midnightInTimezone": "Asia/Bangkok", "sentinelFromRealDate": False},
            "resultClass": "rows",
            "oncallSections": 5,
            "ab": {"armA": 720, "armB": 733, "differenceAttributed": True, "zeroEligible": False, "reproduction": "campaigns=activities; 2026-11-10 19:10-19:40 Asia/Bangkok"},
            "diagram": {"renderedInTarget": True, "htmlOnly": False},
        }
        diagnostic = {"profile": "diagnostic", "visualChecked": True, "runtimeChecked": True, "runtimeEvidence": evidence}
        self.assertEqual(evaluate(diagnostic)["errors"], [])
        evidence["surface"] = "explore"
        evidence["claimedDigest"] = "stale"
        evidence["replayedSelect"] = "SELECT cohort, reveals,"
        evidence["panelError"] = True
        self.assertTrue(any("target Grafana renderer" in error for error in evaluate(diagnostic)["errors"]))
        self.assertTrue(any("digest does not match" in error for error in evaluate(diagnostic)["errors"]))
        self.assertTrue(any("changed after the recorded SELECT" in error for error in evaluate(diagnostic)["errors"]))
        self.assertTrue(any("panel or variable error" in error for error in evaluate(diagnostic)["errors"]))
        evidence.update(surface="grafana", claimedDigest="digest-1", replayedSelect=evidence["selectText"], panelError=False)
        evidence["partitions"]["sentinelFromRealDate"] = True
        evidence["partitions"]["hourBoundary"] = False
        evidence["resultClass"] = "unknown"
        evidence["ab"] = {"armA": 0, "armB": 3, "differenceAttributed": False, "zeroEligible": True, "classifiedAsUnassigned": True, "reproduction": ""}
        evidence["diagram"] = {"htmlOnly": True}
        messages = evaluate(diagnostic)["errors"]
        self.assertTrue(any("sentinel partition" in error for error in messages))
        self.assertTrue(any("hour boundary" in error for error in messages))
        self.assertTrue(any("stay distinct" in error for error in messages))
        self.assertTrue(any("both arms" in error for error in messages))
        self.assertTrue(any("distinct from unassigned" in error for error in messages))
        self.assertTrue(any("reproduction settings" in error for error in messages))
        self.assertTrue(any("HTML site cannot satisfy" in error for error in messages))
        oncall = ready(runtimeEvidence={
            "surface": "grafana",
            "exportDigest": "digest-1",
            "claimedDigest": "digest-1",
            "selectText": "SELECT 1",
            "replayedSelect": "SELECT 1",
            "resultClass": "empty-valid",
            "oncallSections": 4,
        })
        self.assertTrue(any("five scoped sections" in error for error in evaluate(oncall)["errors"]))
        self.assertEqual(evaluate(ready(claimsRuntime=True, runtimeChecked=True))["errors"][-1], "runtime-ready claim needs renderer evidence for the export")


if __name__ == "__main__":
    unittest.main()
