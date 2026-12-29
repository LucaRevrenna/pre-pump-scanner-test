import unittest
from copy import deepcopy
from datetime import datetime, timezone, timedelta
import pandas as pd
from quality421 import checked
from recovery55 import new_watch, prepare, advance, overview


class Recovery(unittest.TestCase):
    def setUp(self):
        # 50 prior sessions: drawdown from 10 to 6, then a +8.5% bounce.
        closes = [10.0] * 30 + [9.5, 9.0, 8.5, 8.0, 7.5, 7.0, 6.8, 6.6,
                                  6.5, 6.4, 6.3, 6.2, 6.1, 6.2, 6.1, 6.0,
                                  6.0, 6.0, 6.0, 6.0, 6.51]
        self.bars = pd.DataFrame({"Open":closes,"High":closes,"Low":closes,
                                   "Close":closes,"Volume":[100000]*50+[280000]},
                                  index=pd.bdate_range("2026-09-01",periods=51))
        self.now = (self.bars.index[-1].to_pydatetime().replace(tzinfo=timezone.utc)
                    + timedelta(hours=22)).isoformat()
        self.start = "2026-09-01T00:00:00+00:00"
        self.meta = dict(symbol_key="TEST", classification_verified=True,
                         instrument_status="attivo", exchange_code="NMS",
                         currency="USD", name="Test", sector="Materiali")

    def watch(self, bars=None, meta=None, liquid=250000, now=None, started=None):
        d, flags = checked(self.bars if bars is None else bars)
        return new_watch("TEST", d, flags, self.meta if meta is None else meta,
                         liquid, now or self.now, started or self.start)

    def test_observation(self):
        r = self.watch()
        self.assertIsNotNone(r)
        self.assertEqual(r["first"]["rvol"], 2.8)
        self.assertEqual(r["first"]["drawdown_pct"], -40)
        self.assertAlmostEqual(r["first"]["change_pct"], 8.5)
        self.assertEqual(r["first"]["observed_at"], self.now)
        self.assertEqual(r["latest"]["sessions"], 0)
        self.assertNotIn("score", r)
        self.assertNotIn("qualified", r)
        self.assertIsNone(self.watch(started="2027-01-01T00:00:00+00:00"))

    def test_filters(self):
        self.assertIsNone(self.watch(liquid=99999))
        self.assertIsNone(self.watch(meta={**self.meta,"classification_verified":False}))
        self.assertIsNone(self.watch(meta={**self.meta,"instrument_status":"non confermato"}))
        self.assertIsNone(self.watch(meta={**self.meta,"symbol_key":"OTHER"}))
        bars = self.bars.copy()
        bars.loc[bars.index[-1],"Volume"] = 100000
        self.assertIsNone(self.watch(bars))
        bars = self.bars.copy()
        bars["Stock Splits"] = 0
        bars.loc[bars.index[-2],"Stock Splits"] = 2
        self.assertIsNone(self.watch(bars))
        self.assertIsNone(self.watch(self.bars.iloc[-30:]))
        bars = self.bars.copy()
        bars.loc[bars.index[-1],["Open","High","Low","Close"]] = 8
        self.assertIsNone(self.watch(bars))

    def future(self, n):
        idx = pd.bdate_range(self.bars.index[-1]+pd.offsets.BDay(), periods=n)
        c = [6.51*(1+0.02*(i+1)) for i in range(n)]
        d = pd.DataFrame({"Open":c,"High":c,"Low":c,"Close":c,"Volume":[50000]*n}, index=idx)
        return checked(pd.concat([self.bars,d]))

    def test_follow_through_low_volume_and_freeze(self):
        r = self.watch()
        original = deepcopy(r)
        b, flags = self.future(6)
        end = (datetime.fromisoformat(self.now)+timedelta(days=12)).isoformat()
        updated = advance(r,b,flags,end)
        self.assertEqual(r, original)
        self.assertEqual(updated["first"], original["first"])
        self.assertEqual(updated["status"],"active")
        self.assertAlmostEqual(updated["horizons"]["5"]["return_pct"],10)
        b, flags = self.future(12)
        end2 = (datetime.fromisoformat(self.now)+timedelta(days=24)).isoformat()
        final = advance(updated,b,flags,end2)
        self.assertEqual(final["status"],"completed")
        self.assertEqual(final["latest"]["sessions"],10)
        self.assertAlmostEqual(final["horizons"]["10"]["return_pct"],20)
        self.assertEqual(final["horizons"]["5"],updated["horizons"]["5"])
        self.assertEqual(advance(final,b,flags,end2),final)

    def test_block_and_missing(self):
        r = self.watch()
        b, flags = self.future(5)
        flags.loc[b.index[-1]] = True
        blocked = advance(r,b,flags,self.now)
        self.assertEqual(blocked["status"],"blocked")
        self.assertFalse(blocked["horizons"])
        b, flags = self.future(5)
        b.loc[self.bars.index[-1],"Close"] = 6.52
        self.assertEqual(advance(r,b,flags,self.now)["status"],"blocked")
        self.assertTrue(advance(r,b.iloc[-5:],flags,self.now)["stale"])

    def test_overview(self):
        r = self.watch()
        old = deepcopy(r)
        later = (datetime.fromisoformat(self.now)+timedelta(days=5)).isoformat()
        records = prepare({"TEST":r}, later)
        self.assertTrue(records["TEST"]["stale"])
        self.assertEqual(r, old)
        state = overview({"0":{"recoveries55":{"TEST":r},"updated":self.now},"1":{}},later)
        self.assertEqual(state["blocks"],1)
        self.assertEqual(state["total_blocks"],2)
        self.assertEqual(state["active"],0)
        self.assertTrue(state["records"]["TEST"]["stale"])
        long_after = (datetime.fromisoformat(self.now)+timedelta(days=46)).isoformat()
        self.assertEqual(prepare({"TEST":r},long_after),{})
        self.assertEqual(overview({"0":{}},self.now)["records"],{})


if __name__ == "__main__":
    unittest.main()
