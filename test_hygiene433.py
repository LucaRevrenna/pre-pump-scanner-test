import unittest
import pandas as pd
from hygiene433 import normalize, excluded, valid_isin
from quality421 import checked_recent
from sync43 import sync_portfolio_history


class Hygiene(unittest.TestCase):
    def test_symbols(self):
        self.assertEqual(normalize("700.hk"), "0700.HK")
        self.assertTrue(excluded("ABC-W"))
        self.assertFalse(excluded("MOG-B"))

    def test_isin(self):
        self.assertTrue(valid_isin("US0378331005"))
        self.assertFalse(valid_isin("US0378331006"))

    def test_suffix(self):
        d = pd.DataFrame(
            {k: [1.0] * 50 for k in ["Open", "High", "Low", "Close", "Volume"]},
            index=pd.date_range("2025-01-01", periods=50),
        )
        d.iloc[2, 0] = 0
        self.assertEqual(len(checked_recent(d)[0]), 47)
        d.iloc[-1, 0] = 0
        with self.assertRaises(ValueError):
            checked_recent(d)

    def test_sync(self):
        h = {
            "symbol": "X",
            "date": "2026-12-14",
            "proposed": "2026-12-14T12:00:00+00:00",
            "price": 10,
        }
        q = {"raw": 11, "time": "2026-12-15T12:00:00+00:00", "session": "2026-12-15"}
        sync_portfolio_history({"history": [h]}, {"X": [q]})
        self.assertAlmostEqual(h["performance"], 10)
