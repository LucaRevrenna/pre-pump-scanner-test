import unittest
from execution43 import exit_bar
from portfolio import replay
from config42 import DEFAULT
from sync43 import sync_history


class FinalTests(unittest.TestCase):
    def test_intrabar_target(self):
        self.assertEqual(
            exit_bar(
                {"entry": 10, "peak": 10},
                {"eur": 10, "high_eur": 12, "low_eur": 9.5},
                {"tp": 10, "sl": 10},
            ),
            ("Target", 11),
        )

    def test_ambiguous(self):
        self.assertEqual(
            exit_bar(
                {"entry": 10, "peak": 10},
                {"eur": 10, "high_eur": 12, "low_eur": 8},
                {"tp": 10, "sl": 10},
            ),
            ("Stop", 9),
        )

    def test_gap(self):
        self.assertEqual(
            exit_bar(
                {"entry": 10, "peak": 10},
                {"eur": 8, "open_eur": 8},
                {"tp": 10, "sl": 10},
            ),
            ("Stop", 8),
        )

    def test_empty(self):
        self.assertEqual(
            len(replay({}, {}, [], "2026-12-15T10:00:00+00:00", DEFAULT)["books"]), 11
        )

    def test_split_sync(self):
        h = {
            "symbol": "X",
            "price": 10,
            "date": "2026-12-14",
            "proposed": "2026-12-14T09:00:00+00:00",
        }
        sync_history(
            {
                "history": [h],
                "intraday": {
                    "X": {
                        "price": 100,
                        "timestamp": "2026-12-15T09:00:00+00:00",
                        "split_dates": ["2026-12-15"],
                    }
                },
            }
        )
        self.assertNotIn("performance", h)
