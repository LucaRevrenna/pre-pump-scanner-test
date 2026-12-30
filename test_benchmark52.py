import unittest
from copy import deepcopy
from datetime import timedelta
from benchmark52 import (Marks, stamp, paired, calculate, key, section, buy_hold,
                         dd, summarize, signal_metrics, completed_daily)

T0 = "2026-12-17T14:00:00+00:00"
T1 = "2026-12-18T16:00:00+00:00"
T2 = "2026-12-24T16:00:00+00:00"
NOW = "2026-12-24T20:00:00+00:00"

def fx(currency, when):
    return 1 if currency == "EUR" else (.9 if when <= stamp(T0) else .8)

def signal():
    return dict(symbol="SIM", proposed=T0, signal_observed=T0, signal_price=10,
                price=2, latest=15, latest_intraday_time=T1, currency="USD",
                classification_verified=True, qualified=True)

def marks():
    return Marks({T0:100, T1:104, T2:105,
                  "2026-12-24T21:00:00+00:00":999},
                 lambda when: when-timedelta(minutes=15))

class BenchmarkTest(unittest.TestCase):
    def test_asof_no_future_or_stale(self):
        m = marks()
        self.assertIsNone(m.at("2026-12-17T13:59:59+00:00"))
        self.assertEqual(m.at("2026-12-17T14:04:00+00:00")["price"],100)
        self.assertIsNone(m.at("2026-12-17T15:00:00+00:00"))
        self.assertEqual(m.at(T2)["price"],105)

    def test_same_interval_eur_not_technical(self):
        h = signal()
        m = marks()
        p = paired(h,m.at(T0),dict(time=T1,price=15),m,fx,stamp(NOW))
        self.assertAlmostEqual(p["stock_pct"],100*(12/9-1))
        self.assertAlmostEqual(p["swda_pct"],4)
        self.assertAlmostEqual(p["excess_pp"],100*(12/9-1)-4)
        self.assertIsNone(paired(h,m.at(T0),dict(time=T0,price=15),m,fx,stamp(NOW)))
        self.assertIsNone(paired(h,m.at(T0),dict(time=T2,price=15),m,fx,stamp(T1)))

    def test_preserve_history_and_books(self):
        h = signal()
        d = {"experiment":{"started":T0},"history":[h,dict(h,symbol="NO",qualified=False)],
             "paper":{"books":{"A":{"initial":20000,"cash":20500,"open":{},
                 "curve":[{"time":T1,"value":20500}]}}}}
        section(d)["stock"][key(h)] = {"horizons":{"5":{"time":T2,"price":18}}}
        old = deepcopy(d)
        calculate(d, marks(), fx, NOW)
        self.assertEqual(d["history"],old["history"])
        self.assertEqual(d["paper"],old["paper"])
        b=d["benchmark52"]
        self.assertEqual(b["summary"]["current"]["n"],1)
        self.assertEqual(b["summary"]["horizons"]["5"]["n"],1)
        self.assertEqual(b["summary"]["horizons"]["10"]["n"],0)
        self.assertIsNone(b["summary"]["horizons"]["10"]["median_excess_pp"])
        self.assertAlmostEqual(b["portfolios"]["A"]["stock_pct"],2.5)
        self.assertAlmostEqual(b["portfolios"]["A"]["swda_net_eur"],buy_hold(20000,100,104))
        self.assertIsNone(b["summary"]["monthly20"]["2026-12"]["mean_stock_pct"])

    def test_missing_and_split(self):
        h = signal()
        for change in (dict(stale=True),dict(split_blocked=True),
                       dict(signal_observed=T1),dict(currency=None)):
            current = signal_metrics(dict(h,**change),{}, {},marks(),
                                     lambda c,t: fx(c,t) if c else None, stamp(NOW))
            self.assertIsNone(current["current"])
        self.assertEqual(summarize([None])["total"],1)
        self.assertIsNone(summarize([None])["mean_excess_pp"])

    def test_horizon_frozen_without_later_bar(self):
        h = signal()
        stock={"horizons":{"5":{"time":T2,"price":18}}}
        original = signal_metrics(h,{},stock,marks(),fx,stamp(NOW))
        self.assertIn("5",original["horizons"])
        missing = Marks({T1:104},lambda t:t-timedelta(minutes=15))
        later=signal_metrics(h,original,stock,missing,fx,stamp(NOW))
        self.assertEqual(later["horizons"]["5"],original["horizons"]["5"])

    def test_completed_daily_ignores_invalid_open_session(self):
        import pandas as pd
        from datetime import timezone
        from types import SimpleNamespace
        days = pd.bdate_range("2026-12-28",periods=3)
        idx = days.tz_localize("UTC")
        calendar = SimpleNamespace(
            tz=timezone.utc, is_session=lambda d: pd.Timestamp(d) in days,
            session_close=lambda d: pd.Timestamp(d).tz_localize("UTC")+timedelta(hours=16),
            date_to_session=lambda d,direction: pd.Timestamp(d),
            previous_session=lambda d: d-timedelta(days=1))
        frame = pd.DataFrame(dict(Open=[100,101,None],High=[102,103,None],
            Low=[99,100,None],Close=[101,102,None],Volume=[20,30,None]),index=idx)
        done = completed_daily(frame,calendar,"2026-12-30T12:00:00+00:00")
        self.assertEqual(len(done),2)
        with self.assertRaises(ValueError):
            completed_daily(frame.iloc[:1],calendar,"2026-12-30T12:00:00+00:00")
        frame.loc[idx[1],"Close"] = None
        with self.assertRaises(ValueError):
            completed_daily(frame,calendar,"2026-12-30T12:00:00+00:00")

    def test_cost_and_drawdown(self):
        self.assertLess(buy_hold(20000,100,100),20000)
        self.assertLess(buy_hold(20000,100,110),22000)
        self.assertAlmostEqual(dd([100,120,90,110]),-25)

if __name__ == "__main__":
    unittest.main()

