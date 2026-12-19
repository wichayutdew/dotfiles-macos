#!/usr/bin/env python3
"""Inventory checks for a shared pricing-path change."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPTS = Path(__file__).resolve().parent
SKILL = SCRIPTS.parent
CHECKER = SCRIPTS / "surface_inventory.py"

sys.path.insert(0, str(SCRIPTS))
import surface_inventory as inventory


ENDPOINTS = [
    "Search",
    "Cross-sell Search",
    "Availability",
    "Cross-sell Availability",
    "Calendar",
    "Pricing route",
    "Prepare Booking",
]


def row(endpoint: str, assertion: str, fixture: str | None, reachable: bool = True) -> dict:
    return {
        "endpoint": endpoint,
        "reachable": reachable,
        "pricing_source": "shared pricing path",
        "expected_call": "fixture present" if fixture else "no soybean request fixture",
        "fixture": fixture,
        "assertion": assertion,
    }


def complete_record(narrative: str) -> dict:
    rows = []
    for endpoint in ENDPOINTS:
        if endpoint == "Calendar":
            rows.append(row(endpoint, "no_fixture", None))
        else:
            rows.append(row(endpoint, "verified", f"functional/{endpoint}"))
    return {"discovered_endpoints": ENDPOINTS, "rows": rows, "narrative": narrative}


class SurfaceInventoryTest(unittest.TestCase):
    def test_shared_path_lists_every_reachable_endpoint(self) -> None:
        narrative = ", ".join(ENDPOINTS)
        self.assertEqual(inventory.check_inventory(complete_record(narrative)), [])

    def test_callback_caller_uses_its_actual_input_source(self) -> None:
        callback = {
            "endpoint": "CompletionCallback",
            "reachable": True,
            "expected_call": "completed operation",
            "fixture": "callback/already-completed",
            "assertion": "verified",
        }
        record = {"discovered_endpoints": ["CompletionCallback"], "rows": [callback]}
        self.assertTrue(inventory.check_inventory(record))
        callback["input_source"] = "operation ID from the callback"
        self.assertEqual(inventory.check_inventory(record), [])

    def test_calendar_is_reachable_without_a_fixture(self) -> None:
        record = complete_record(", ".join(ENDPOINTS))
        calendar = next(item for item in record["rows"] if item["endpoint"] == "Calendar")
        self.assertTrue(calendar["reachable"])
        self.assertEqual(calendar["assertion"], "no_fixture")
        self.assertIsNone(calendar["fixture"])
        self.assertEqual(inventory.check_inventory(record), [])

    def test_search_only_narrative_fails(self) -> None:
        findings = inventory.check_inventory(complete_record("The diagram shows Search."))
        self.assertTrue(any("omits reachable callers" in finding for finding in findings))
        self.assertTrue(any("Calendar" in finding for finding in findings))

    def test_selected_cases_are_flagged(self) -> None:
        result = inventory.check_scope(
            {
                "requirement": "all_fixture_bearing",
                "proposal": {"mode": "selected_cases", "cases": ["TC-35", "TC-49", "TC-50"]},
                "fixture_groups": [
                    {"name": "Search", "has_fixture": True, "skipped": False},
                    {"name": "Calendar", "has_fixture": False, "skipped": False},
                ],
            }
        )
        self.assertFalse(result["ok"])
        self.assertTrue(result["flagged"])
        self.assertEqual(result["rule"], "generic fixture-presence")
        self.assertEqual(result["no_fixture_exceptions"], ["Calendar"])

    def test_generic_fixture_presence_passes(self) -> None:
        result = inventory.check_scope(
            {
                "requirement": "all_fixture_bearing",
                "proposal": {"mode": "fixture_presence"},
                "fixture_groups": [
                    {"name": "Search", "has_fixture": True, "skipped": False},
                    {"name": "Calendar", "has_fixture": False, "skipped": False},
                ],
            }
        )
        self.assertTrue(result["ok"])
        self.assertEqual(result["no_fixture_exceptions"], ["Calendar"])

    def test_cli_and_workflows(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "inventory.json"
            path.write_text(json.dumps(complete_record("The diagram shows Search.")), encoding="utf-8")
            completed = subprocess.run(
                [sys.executable, str(CHECKER), "check", "--record", str(path)],
                check=False,
                capture_output=True,
                text=True,
            )
        self.assertEqual(completed.returncode, 1)
        self.assertFalse(json.loads(completed.stdout)["ok"])
        for name in ("plan.md", "verify.md", "publish.md"):
            text = (SKILL / "workflows" / name).read_text(encoding="utf-8")
            self.assertIn("surface_inventory.py", text)


if __name__ == "__main__":
    unittest.main()
