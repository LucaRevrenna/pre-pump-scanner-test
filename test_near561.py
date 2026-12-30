import unittest
from copy import deepcopy
from near561 import observe

T0 = "2026-12-29T21:00:00+00:00"
NOW = "2026-12-29T22:00:00+00:00"
T1 = "2026-12-30T21:00:00+00:00"
LATER = "2026-12-30T22:00:00+00:00"

def row(**overrides):
    r=dict(symbol="SIM",symbol_key="SIM",name="Sim",exchange_code="NMS",
        instrument_status="attivo",currency="USD",classification_verified=True,
        price=10,quote_time=T0,score=55,rvol=4,turnover_eur=200000,qualified=False,
        signal=True,qualification_reasons=["Score inferiore a 60"],
        quote={"closed":True,"interval":"1d","time":T0,"currency":"USD","market":"NMS"})
    r.update(overrides)
    return r

class NearTests(unittest.TestCase):
    def test_no_operational_changes(self):
        d={"history":[{"symbol":"A"}],"paper":{"test":1}}
        original=deepcopy(d)
        self.assertEqual(len(observe(d,[row()],NOW)),1)
        self.assertEqual(d["history"],original["history"])
        self.assertEqual(d["paper"],original["paper"])
        self.assertEqual(observe(d,[row()],NOW),[])
        record=next(iter(d["monitor"]["near561"]["records"].values()))
        self.assertNotIn("latest",record)
        r=row(price=11,quote_time=T1)
        r["quote"]["time"]=T1
        observe(d,[r],LATER)
        record=next(iter(d["monitor"]["near561"]["records"].values()))
        self.assertAlmostEqual(record["latest"]["return_pct"],10)
        self.assertEqual(record["first"]["price"],10)

    def test_filters(self):
        for change in (dict(score=60),dict(score=49),dict(rvol=2),dict(turnover_eur=100),
                       dict(qualified=True),dict(classification_verified=False),
                       dict(qualification_reasons=["Score inferiore a 60","Rischio"]),
                       dict(quote_time=T1)):
            self.assertEqual(observe({},[row(**change)],NOW),[])

    def test_quarantine(self):
        d={}
        observe(d,[row()],NOW)
        r=row(price=30,quote_time=T1)
        r["quote"]["time"]=T1
        observe(d,[r],LATER)
        record=next(iter(d["monitor"]["near561"]["records"].values()))
        self.assertTrue(record["quarantine"])
        self.assertNotIn("latest",record)

if __name__=="__main__":
    unittest.main()
