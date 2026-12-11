import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from telemetry_discovery import FAMILIES, evaluate


def receipt(family, **extra):
    item = {"family": family, "receipt": {"query": "sum(rate(example[5m]))", "access": "grafana", "lag": "1m", "joinQuality": "direct"}, "certifies": []}
    item.update(extra)
    return item


def ready():
    return {
        "families": [receipt(family) for family in FAMILIES],
        "alertable": ["server health"],
        "syntheticJourneys": ["search to reveal"],
        "gaps": ["user outcome is not joined"],
    }


class TelemetryDiscoveryTests(unittest.TestCase):
    def test_each_family_has_a_receipt_or_a_specific_reason(self):
        self.assertEqual(evaluate(ready()), [])
        missing = ready()
        missing["families"] = missing["families"][:-1]
        self.assertTrue(any("domain-messaging-reporting" in item for item in evaluate(missing)))
        replaced = ready()
        replaced["families"][0] = {"family": "whitefalcon-promql", "reason": {"kind": "access", "detail": "Grafana datasource whitefalcon is not granted in this workspace"}}
        self.assertEqual(evaluate(replaced), [])
        vague = ready()
        vague["families"][1] = {"family": "log-kestrel-loki", "reason": {"kind": "other", "detail": "later"}}
        self.assertTrue(evaluate(vague))

    def test_intraday_sample_cannot_certify_alert_or_outcome(self):
        record = ready()
        record["families"][2]["certifies"] = ["alert-latency"]
        self.assertTrue(any("intraday" in item for item in evaluate(record)))
        record["families"][2]["certifies"] = ["user-outcome"]
        self.assertTrue(any("user outcome" in item for item in evaluate(record)))
        record["families"][2]["certifies"] = []
        record.pop("gaps")
        self.assertTrue(any("gaps" in item for item in evaluate(record)))


if __name__ == "__main__":
    unittest.main()
