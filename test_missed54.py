"""Isolated synthetic research tests: no network or operational writes."""
import copy
import gzip
import json
from pathlib import Path
import tempfile
import unittest
import pandas as pd
from missed54 import collect, evaluate, merge_pending, archived_broad_index, summarize


class FixtureCalendar:
    def __init__(self, dates):
        self.days = pd.DatetimeIndex(dates)
    def is_session(self, date):
        return pd.Timestamp(date) in self.days
    def session_open(self, date):
        return pd.Timestamp(date, tz="UTC") + pd.Timedelta(hours=14, minutes=30)
    def session_close(self, date):
        return pd.Timestamp(date, tz="UTC") + pd.Timedelta(hours=18)
    def previous_session(self, date):
        return self.days[self.days.get_loc(pd.Timestamp(date))-1]
    def sessions_in_range(self, a, b):
        return self.days[(self.days >= pd.Timestamp(a)) & (self.days <= pd.Timestamp(b))]


class Audit54(unittest.TestCase):
    def setUp(self):
        dates = pd.bdate_range(end="2026-12-24", periods=48)
        self.cal = FixtureCalendar(dates)
        self.bars = pd.DataFrame({"Close": [1.0]*47+[1.26],
                                  "Volume": [100.0]*47+[280.0]}, index=dates)
        self.f = pd.DataFrame(dict(price=self.bars.Close, rvol=[.6]*47+[2.8],
                                  change=[0.0]*47+[26.0], week=[0.0]*47+[26.0],
                                  rsi=50.0, obv=0.0, compression=.5), index=dates)
        self.bad = pd.Series(False,index=dates)
        self.data = {"experiment":{"started":"2026-12-17T10:00:00+00:00"},
                     "history":[], "monitor":{"coverage_history":{}},
                     "paper":{"books":{"A":{"initial":20000}}}}
        self.meta = {"name":"Fixture", "classification_verified":True,
                     "identity_version":2, "currency":"USD","exchange_code":"NMS"}
        self.broad = {"at":"2026-12-24T08:14:00+00:00","covered":True,"candidate":None}
        self.probe = collect("TEST54",self.bars,self.bad,self.f,
                             "2026-12-24T19:00:00+00:00",
                             self.data["experiment"]["started"],self.broad)[0]

    def test_collection_as_of_and_nonmutation(self):
        before=copy.deepcopy(self.data)
        self.assertEqual(self.probe["date"],"2026-12-24")
        self.assertEqual(self.probe["prior_features"][-1]["rvol"],.6)
        self.assertEqual(self.probe["event_rvol"],2.8)
        self.assertTrue(all(x["date"] < self.probe["date"] for x in self.probe["preceding"]))
        status, case=evaluate(self.probe,self.meta,self.cal,self.data)
        self.assertEqual(status,"verificata")
        self.assertEqual(case["category"],"solo_generale")
        self.assertIn("Volumi relativi sotto 1,5",case["reconstructed_broad_reasons"])
        self.assertIsNone(case["original"])
        self.assertEqual(before,self.data)
        self.assertEqual([],collect("TEST54",self.bars,self.bad,self.f,
                                   self.probe["observed_at"],None))
        json.dumps(case, allow_nan=False)

    def test_reject_provisional_split_gap_and_old_event(self):
        for changes, expected in [
            ({"observed_at":"2026-12-24T17:59:00+00:00"},"barra non conclusa"),
            ({"event_bad":True},"split o variazione sospetta"),
            ({"previous_date":"2026-12-22"},"seduta precedente mancante"),
        ]:
            with self.subTest(changes=changes):
                self.assertEqual(evaluate({**self.probe,**changes},self.meta,self.cal,self.data),(expected,None))
        self.data["experiment"]["started"]="2026-12-24T18:01:00+00:00"
        self.assertEqual(evaluate(self.probe,self.meta,self.cal,self.data),("prima del Giorno Zero",None))

    def test_no_lookahead_and_precise_recorded_categories(self):
        self.data["history"]=[{"symbol":"TEST54","proposed":"2026-12-24T18:01:00+00:00"}]
        p={**self.probe,"prior_broad":None}
        self.assertEqual(evaluate(p,self.meta,self.cal,self.data)[1]["category"],"copertura_non_dimostrata")
        self.data["history"].append({"symbol":"TEST54","proposed":"2026-12-24T16:00:00+00:00"})
        self.assertEqual(evaluate(p,self.meta,self.cal,self.data)[1]["category"],"segnalata_in_seduta")
        self.data["history"].append({"symbol":"TEST54","proposed":"2026-12-23T20:00:00+00:00"})
        self.assertEqual(evaluate(p,self.meta,self.cal,self.data)[1]["category"],"intercettata_prima")
        self.data["history"]=[]
        self.data["monitor"]["coverage_history"]["TEST54"]={
            "2026-12-23T21:00:00+00:00":{"date":"2026-12-23","score":32,"qualified":False,"reasons":["RVOL"]},
            "2026-12-24T19:00:00+00:00":{"date":"2026-12-24","score":80}}
        c=evaluate(p,self.meta,self.cal,self.data)[1]
        self.assertEqual(c["category"],"analizzata_senza_segnale")
        self.assertEqual(c["original"]["score"],32)
        self.assertEqual(c["original"]["reasons"],["RVOL"])

    def test_archive_queue_dedup_and_coverage(self):
        p={**self.probe,"prior_broad":None}
        state={}
        pending=merge_pending(state,{"0":{"daily_jumps54":[p,p]}})
        self.assertEqual(len(pending),1)
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); month=root/"2026-12";month.mkdir()
            with gzip.open(month/"source.json.gz","wt") as f:
                json.dump({"updated":self.broad["at"],"covered_symbols":["TEST54"],"rows":[]},f)
            index=archived_broad_index(pending,root)
        case=evaluate(p,self.meta,self.cal,self.data,index["TEST54"])[1]
        self.assertEqual(case["category"],"solo_generale")
        self.assertEqual(case["prior_broad"]["archive"],"source")
        state["cases"]["TEST54|2026-12-24"]=case
        pending.clear()
        merge_pending(state,{"0":{"daily_jumps54":[p]}})
        self.assertEqual(len(pending),0)
        self.assertEqual(summarize(state)["verified"],1)

    def test_missing_and_suspicious_prior_not_reconstructed(self):
        p={**self.probe,"prior_bad":True}
        case=evaluate(p,self.meta,self.cal,self.data)[1]
        self.assertEqual(case["prior_features"],[])
        self.assertIsNone(case["event_rvol"])
        self.assertEqual(case["technical_status"],"dati precedenti insufficienti")


if __name__=="__main__":
    unittest.main()
