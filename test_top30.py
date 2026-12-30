import unittest
from datetime import datetime, timezone, timedelta
from top30 import ranking, evidence, summarize, latest_session, parse_directory

OPEN = datetime(2026,12,29,14,30,tzinfo=timezone.utc)
CLOSE = OPEN + timedelta(hours=6,minutes=30)
START = OPEN-timedelta(days=8)

def quote(symbol, pct, **extra):
    return dict(symbol=symbol,longName=symbol+" Corp",exchange="NMS",
                quoteType="EQUITY",regularMarketChangePercent=pct,
                regularMarketTime=CLOSE.timestamp(), regularMarketPrice=10, currency="USD", **extra)

class AuditTests(unittest.TestCase):
    def test_rank_no_minimum_threshold(self):
        rows,rejected = ranking([quote(f"S{i}",i+1) for i in range(40)],OPEN,CLOSE,{f"S{i}": True for i in range(40)})
        self.assertEqual(len(rows),30)
        self.assertEqual(rows[0]["symbol"],"S39")
        self.assertEqual(rows[-1]["return_pct"],11)
        self.assertEqual(rows[-1]["rank"],30)

    def test_exclusions_and_stale(self):
        stale = quote("STALE",60)
        stale["regularMarketTime"] = (OPEN-timedelta(days=1)).timestamp()
        etf = quote("FUND",90);etf["quoteType"]="ETF"
        directory = parse_directory("Symbol|Security Name|ETF|Test Issue\nA|A Corp Common Stock|N|N\nSTALE|Stale Corp|N|N\nCCGWW|Company Warrants|N|N\nW|Wayfair Common Stock|N|N\n")
        rows,rejected = ranking([quote("A",10),etf,stale,quote("CCGWW",500),quote("W",4),quote("UNKNOWN",600)],OPEN,CLOSE,directory)
        self.assertEqual([x["symbol"] for x in rows],["A","W"])
        self.assertEqual(rejected["quotazione fuori seduta"],1)
        self.assertEqual(rejected["strumento escluso o non presente nella directory"],2)
        with self.assertRaises(ValueError):
            parse_directory("not a directory")

    def test_original_only(self):
        d = {"history":[dict(symbol="A",proposed=(OPEN-timedelta(days=1)).isoformat(),
                              score=99,original_analysis={"score":42}),
                        dict(symbol="B",proposed=(OPEN+timedelta(minutes=1)).isoformat(),score=50),
                        dict(symbol="C",proposed=(CLOSE+timedelta(minutes=1)).isoformat(),score=80),
                        dict(symbol="D",proposed=(START-timedelta(days=1)).isoformat(),score=70)]}
        a=evidence("A",d,OPEN,CLOSE,START)
        self.assertEqual(a["signal"]["score"],42)
        self.assertEqual(a["category"],"intercettata_prima")
        self.assertEqual(evidence("B",d,OPEN,CLOSE,START)["category"],"segnalata_in_seduta")
        for s in ["C","D"]:
            self.assertEqual(evidence(s,d,OPEN,CLOSE,START)["category"],"copertura_non_dimostrata")

    def test_candidate_not_signal(self):
        broad=[{"at":(OPEN-timedelta(hours=2)).isoformat(),"covered":True,"candidate":{"score":50}}]
        r=evidence("A",{},OPEN,CLOSE,START,broad)
        self.assertEqual(r["category"],"candidato_generale")
        self.assertNotIn("signal",r)
        s=summarize([dict(r,quality="verificato"),dict(category="copertura_non_dimostrata",quality="verificato"),
                     dict(category="intercettata_prima",quality="non verificato")])
        self.assertEqual(s["coverage_denominator"],1)
        self.assertEqual(s["prior_confirmed"],0)
        self.assertEqual(s["capture_pct"],0)
        
    def test_prior_excludes_rally(self):
        import pandas as pd
        from top30 import preceding
        import sys,types
        # The real engine imports the market transport; isolated fixture uses
        # its production feature formula without creating a Yahoo session.
        fake=types.ModuleType("market")
        from unittest.mock import patch
        days=pd.bdate_range("2026-11-20",periods=27)
        close=[10+i*.1 for i in range(26)]+[15]
        frame=pd.DataFrame({"Open":close,"High":[x+.1 for x in close],"Low":[x-.1 for x in close],
                            "Close":close,"Volume":[100]*26+[10000],"Stock Splits":[0]*27},index=days)
        with patch.dict(sys.modules,{"market":fake, "requests":types.ModuleType("requests")}):
            r=preceding(frame,days,{"return_pct":20,"close":15,"session_quote":True})
        self.assertAlmostEqual(r["prior_return_pct"],(12.5/12-1)*100)
        self.assertEqual(r["max_rvol"],1)
        self.assertEqual(len(r["days"]),5)
        self.assertNotEqual(r["days"][-1]["date"],str(days[-1].date()))
        with patch.dict(sys.modules,{"market":fake, "requests":types.ModuleType("requests")}):
            invalid = preceding(frame,days,{"return_pct":80,"close":15,"session_quote":True})
            self.assertEqual(invalid["quality"],"non verificato")
            self.assertEqual(len(invalid["days"]),5)
            missing = preceding(frame.iloc[:-1],days,{"return_pct":20,"close":15,"session_quote":True})
            self.assertEqual(missing["quality"],"non verificato")
            self.assertEqual(len(missing["days"]),5)

if __name__ == "__main__":
    unittest.main()

