import os, json, unittest, tempfile
from pathlib import Path
from unittest.mock import patch
from contextlib import chdir
from datetime import datetime
import pandas as pd
import audit501, dayzero, intraday, portfolio
from broad import partition
from ml42 import fit


def bars(start, n=1):
    return pd.DataFrame(
        dict(Open=10, High=11, Low=9, Close=10, Volume=100),
        index=pd.date_range(start, periods=n, freq="5min", tz="America/New_York"),
    )


class Patch501(unittest.TestCase):
    def test_zero_close(self):
        d = dict(experiment=dict(started="2026-12-17T20:48:29Z"))
        now = "2026-12-17T21:30Z"
        frame = bars("2026-12-17 15:45", 6)
        note, q = intraday.latest(frame, "NMS", now, d)
        self.assertFalse(q["pump"])
        self.assertEqual(q["end"], "2026-12-17T16:00:00-05:00")
        self.assertEqual(note["market"], "mercato chiuso")
        self.assertEqual(
            intraday.latest(frame[:1], "NMS", now, d)[0]["status"],
            "analisi non necessaria",
        )
        self.assertIsNone(intraday.latest(frame[:0], "NMS", now, d)[1])
        frame.loc[frame.index[2], "Volume"] = 0
        note, q = intraday.latest(frame, "NMS", now, d)
        self.assertTrue(q["end"].endswith("15:55:00-05:00"))
        dayzero.tick(d, datetime.fromisoformat(now))
        self.assertEqual(
            (d["experiment"]["full_sessions"], d["experiment"]["partial_sessions"]),
            (0, 1),
        )

    def test_open_dst(self):
        for date, utc in [("2026-03-06", "14:36"), ("2026-03-09", "13:36")]:
            result, q = intraday.latest(
                bars(date + " 09:30", 2), "NMS", date + "T" + utc + "Z", {}
            )
            self.assertEqual(result["market"], "aperto")
            self.assertTrue(q["end"].startswith(date + "T09:35"))
            self.assertIsNone(
                intraday.latest(bars(date + " 09:30"), "NMS", date + "T17:00Z", {})[1]
            )

    def test_hourly(self):
        f = pd.concat(
            [bars("2026-12-" + str(i) + " 09:30", 12) for i in [10, 11, 14, 15, 16, 17]]
        )
        h = f.iloc[::12].copy()
        h["Volume"] = 0
        self.assertEqual(intraday.reference_volume(h, f)[0], 1200)
        self.assertIsNone(intraday.reference_volume(h, f.iloc[1:])[0])

    def test_error(self):
        with tempfile.TemporaryDirectory() as tmp, chdir(tmp), patch.dict(
            os.environ, FAVORITES=""
        ), patch("intraday.identify", side_effect=intraday.yf.ProviderError("429")):
            dayzero.write(dayzero.DATA, dict(history=[], rows=[dict(symbol="TEST")]))
            intraday.main()
            status = dayzero.read(dayzero.DATA)["intraday_status"]
            self.assertEqual(status["status"], "fallita")
            self.assertEqual(status["details"]["TEST"]["error"], "429")

    def test_ml(self):
        pool = [
            dict(symbol="X", date=d, end=e)
            for d, e in [("1", "4"), ("2", "6"), ("4", "8")]
        ]
        self.assertEqual(list(audit501.independent(pool)), [pool[0], pool[-1]])
        with self.assertRaises(ValueError):
            audit501.diagnostics([dict(pool[0], origin="legacy")], "9")

    def test_gate(self):
        workflow = Path(".github/workflows/scan.yml").read_text()
        for gate in ("ENABLE_SCANS", "ENABLE_PAGES", "ENABLE_PUSH"):
            self.assertIn("vars." + gate, workflow)
        self.assertIn("github.ref == 'refs/heads/main'", workflow)
        self.assertIn(
            "vars.ENABLE_WATCHDOG == '1' && vars.ENABLE_SCANS == '1'",
            Path(".github/workflows/watchdog.yml").read_text(),
        )

    def test_snapshot(self):
        import subprocess

        if subprocess.run(
            ["git", "cat-file", "-e", "0d3146b"], stderr=subprocess.DEVNULL
        ).returncode:
            self.skipTest("storico Git assente")
        d = audit501.read("0d3146b", "data")
        self.assertEqual([x["symbol"] for x in d["history"]], ["TASK", "BEEP"])
        for h in d["history"]:
            self.assertLessEqual(h["signal_observed"], h["proposed"])
            from intelligence import compare
            import math

            r = dict(
                h,
                _vector=[
                    math.log1p(h["rvol"]),
                    h["change"] / 5,
                    h["week"] / 10,
                    h["compression"],
                    h["rsi"] / 25,
                ],
            )
            self.assertEqual(
                compare(r, audit501.read("0d3146b", "events42"))["prob"]["20"],
                h["comparison"]["prob"]["20"],
            )
            self.assertTrue(h["qualified"] and h["classification_verified"])
            self.assertEqual(
                round(
                    0.5 * h["technical_score"]
                    + 0.8 * h["news"]["score"]
                    + 0.3 * h["comparison"]["prob"]["20"]
                ),
                h["score"],
            )
        parts = audit501.read("0d3146b", "candidates")["parts"]
        for k, v in parts.items():
            self.assertTrue(
                all(partition(s, 4) == int(k) for s in v["covered_symbols"])
            )
        cov = audit501.coverage(
            d, parts, audit501.read("0d3146b", "universe")["symbols"]
        )
        self.assertEqual((cov["covered"], cov["remaining"]), (6443, 8070))
        p = audit501.read("0d3146b", "events42")
        self.assertEqual(fit(p, "2026-12-17")[1]["train"], 1128)
        a = audit501.diagnostics(p, "2026-12-17")
        self.assertEqual(a["overlap_excluded"], 6)
        self.assertEqual(a["folds"][-1]["train"], 1122)
        self.assertEqual(a["folds"][-1]["test"], 303)

    def test_ledger(self):
        d = dayzero.verify()
        if not d["experiment"]["started"]:
            self.skipTest("attesa")
        state = d["paper"]
        portfolio.load_ledger(state)
        if "ledger" not in state:
            self.skipTest("ledger non ancora creato")
        sig = state["ledger"]["signals"]
        keys = [
            k
            for k in sig
            if k.startswith("2026-12-17T21:30:19")
            and sig[k]["symbol"] in ("TASK", "BEEP")
        ]
        self.assertEqual(len(keys), 2)
        first = "2026-12-17T21:30:29+00:00"
        initial = dayzero.blank(state["config"])["paper"]
        initial["started"] = d["experiment"]["started"]
        sim = portfolio.replay(
            initial, {}, [sig[k] for k in keys], first, state["config"]
        )
        self.assertEqual(sum(b["cash"] for b in sim["books"].values()), 220000)
        for k, b in sim["books"].items():
            self.assertFalse(b["open"] or b["closed"])
            self.assertEqual(len(sim["waiting"][k]), 0 if k == "I" else 2)

    def test_rotation(self):
        parts = {
            "0": dict(updated="2026-12-18", covered_symbols=["0700.HK"], attempted=1),
            "1": dict(updated="2026-12-17", covered_symbols=["AAPL"], attempted=1),
        }
        result = audit501.coverage({"rows": []}, parts, ["700.HK", "AAPL"])
        self.assertEqual(
            (result["covered"], result["remaining"], result["attempted"]), (1, 1, 1)
        )

    def test_synthetic_next_session(self):
        from config42 import DEFAULT
        from execution43 import exit_bar

        h = dict(symbol="SIM", entry=10, proposed="2026-12-17T21:30:19+00:00")

        def bar(t, price, **extra):
            return dict(
                time=f"2026-12-18T14:{t}:00+00:00",
                raw=price,
                eur=price,
                session="2026-12-18",
                regular=True,
                rvol=4,
                **extra,
            )

        bars = [
            bar("35", 10.2, unsafe=True),
            bar("40", 10.2),
            bar("45", 10.1),
            bar("50", 10.0),
        ]
        now = bars[-1]["time"]
        sim = portfolio.replay({}, dict(SIM=bars), [h], now, DEFAULT)
        for k, b in sim["books"].items():
            if k == "I":
                self.assertFalse(b["open"])
                continue
            p = b["open"]["SIM"]
            self.assertEqual(p["entry_raw"], {"G": 10.1, "H": 10.0}.get(k, 10.2))
            self.assertAlmostEqual(p["entry"], p["entry_raw"] * 1.002)
            self.assertEqual(p["entry_fee"], 2.95)
            self.assertAlmostEqual(b["cash"] + p["cost"], 20000)
        again = portfolio.replay(sim, dict(SIM=bars), [h], now, DEFAULT)
        self.assertEqual(sim["books"], again["books"])
        self.assertIsNone(
            exit_bar(dict(entry=100, peak=100), dict(eur=90), dict(sl=5, trail=20))[0]
        )
        late = portfolio.replay(
            {}, dict(SIM=bars), [dict(h, proposed="2026-11-01T10:00:00Z")], now, DEFAULT
        )
        self.assertFalse(any(b["open"] for b in late["books"].values()))

    def test_pump(self):
        import datetime as dt

        class Now(datetime):
            @classmethod
            def now(cls, tz=None):
                return cls(2026, 12, 17, 15, 36, tzinfo=dt.timezone.utc)

        d = bars("2026-12-17 10:30", 1)
        h = pd.concat(
            [bars("2026-12-" + str(i) + " 09:30") for i in [10, 11, 14, 15, 16, 17]]
        )
        h.iloc[-1, h.columns.get_loc("Close")] = 11
        h.iloc[-1, h.columns.get_loc("Volume")] = 600
        with tempfile.TemporaryDirectory() as tmp, chdir(tmp), patch.dict(
            os.environ, FAVORITES=""
        ), patch("intraday.identify", return_value=dict(exchange_code="NMS")), patch(
            "intraday.yf.Ticker.history", side_effect=[d, h]
        ), patch(
            "intraday.datetime.datetime", Now
        ):
            dayzero.write(
                dayzero.DATA,
                dict(history=[], rows=[dict(symbol="SIM", qualified=True)]),
            )
            intraday.main()
            data = dayzero.read(dayzero.DATA)
            self.assertTrue(data["intraday"]["SIM"]["pump"])
            self.assertEqual(len(data["outbox"]), 1)
