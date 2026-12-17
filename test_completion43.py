import unittest
from portfolio import replay
from config42 import DEFAULT
from missed43 import update_missed, follow


class Completion(unittest.TestCase):
    def test_replay(self):
        def t(h):
            return f"2026-12-15T{h}:00:00+00:00"

        h = {"symbol": "X", "proposed": t("09")}
        bars = {
            "X": [
                {"time": t("10"), "eur": 10},
                {"time": t("11"), "eur": 12},
                {"time": t("12"), "eur": 9},
            ]
        }
        s = replay({}, bars, [h], t("13"), DEFAULT)
        self.assertEqual(s["books"]["A"]["closed"][0]["reason"], "Target")
        self.assertEqual(len(s["books"]["A"]["closed"]), 1)
        replay(s, bars, [h], t("13"), DEFAULT)
        self.assertEqual(len(s["books"]["A"]["closed"]), 1)

    def test_missed(self):
        d = {
            "updated": "2026-12-01T10:00:00+00:00",
            "rows": [
                {"symbol": "X", "date": "2026-12-01", "classification_verified": True}
            ],
        }
        update_missed(d, {}, d["updated"])
        r = {
            "symbol": "X",
            "start": "2026-12-01",
            "date": "2026-12-15",
            "quality_status": "screened",
            "end_price": 15,
            "return": 50,
        }
        a = update_missed(
            d, {"0": {"surges": [r, {**r, "symbol": "Y"}]}}, "2026-12-15T20:00:00+00:00"
        )
        self.assertEqual(a["X|2026-12-15"]["category"], "mancata")
        self.assertEqual(a["Y|2026-12-15"]["category"], "non_monitorata")
        follow(a["X|2026-12-15"], {"2026-12-16": 18})
        self.assertAlmostEqual(a["X|2026-12-15"]["horizons"]["1"], 20)
