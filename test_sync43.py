import unittest
from datetime import datetime, timezone
from schedule42 import plan
from sync43 import sync_history


class Test43(unittest.TestCase):
    def test_delay(self):
        self.assertIn(
            "run",
            plan(
                "schedule",
                "30 14,15 * * 1-5",
                datetime(2026, 12, 15, 16, 5, tzinfo=timezone.utc),
            ),
        )

    def test_rntz(self):
        d = {
            "history": [
                {
                    "symbol": "RNTZ",
                    "price": 3,
                    "proposed": "2026-12-15T08:03:27+00:00",
                    "latest_date": "2026-12-14",
                }
            ],
            "intraday": {
                "RNTZ": {"price": 3.3514, "timestamp": "2026-12-15T09:30:00-05:00"}
            },
        }
        sync_history(d)
        self.assertAlmostEqual(d["history"][0]["performance"], 11.7133333)
        self.assertEqual(d["history"][0]["price_source"], "intraday")
