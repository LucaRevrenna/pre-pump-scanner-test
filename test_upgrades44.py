import unittest
import pandas as pd
from upgrades44 import historical_rate, reconcile_split


class Upgrades(unittest.TestCase):
    def test_fx(self):
        s = pd.Series([0.9, 0.8], index=pd.to_datetime(["2026-12-14", "2026-12-15"]))
        self.assertEqual(historical_rate(s, pd.Timestamp("2026-12-15")), 0.9)

    def test_split(self):
        p = {
            "time": "2026-12-14",
            "qty": 10,
            "entry": 100,
            "last": 100,
            "peak": 100,
            "last_raw": 100,
        }
        q = {"time": "2026-12-15", "splits": {"2026-12-15": 2}, "open_raw": 50}
        self.assertTrue(reconcile_split(p, q))
        self.assertEqual(p["qty"] * p["entry"], 1000)
        self.assertTrue(reconcile_split(p, q))
        self.assertEqual(p["qty"], 20)

    def test_ambiguous(self):
        p = {"time": "2026-12-14", "last_raw": 100}
        self.assertFalse(
            reconcile_split(
                p, {"time": "2026-12-15", "splits": {"2026-12-15": 2}, "open_raw": 100}
            )
        )
