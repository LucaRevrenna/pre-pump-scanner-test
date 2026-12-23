"""Regression for the December BIO-B replay, entirely offline."""

from contextlib import chdir
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import pandas as pd

import broad
import engine
from storage import save


def frame(baseline):
    bars = pd.DataFrame(
        dict(Open=360.0, Close=360.0, Low=350.0, High=370.0, Volume=baseline),
        index=pd.bdate_range(end="2026-12-21", periods=45),
    )
    bars.iloc[-1, bars.columns.get_loc("Volume")] = 700
    return bars


class BroadRegression(unittest.TestCase):
    def setUp(self):
        self.enterContext(chdir(self.enterContext(tempfile.TemporaryDirectory())))
        self.enterContext(
            patch.dict(os.environ, SHARD="0", SHARDS="1", SCANNER_CHECKPOINT="0")
        )
        self.enterContext(
            patch(
                "broad.identify", return_value=dict(exchange_code="NYQ", currency="USD")
            )
        )
        self.enterContext(patch("market.complete", side_effect=lambda bars, *_: bars))
        self.enterContext(
            patch(
                "market.turnover", side_effect=lambda bars, *_: bars.Volume * bars.Close
            )
        )
        self.enterContext(patch("time.sleep"))
        self.good = frame(200.0)
        self.bad = frame(0.0)

    def test_denominator(self):
        bad = engine.features(self.bad)
        self.assertTrue(pd.isna(bad.rvol.iloc[-1]))
        self.assertFalse(engine.mask(bad).any())
        self.assertEqual(engine.features(self.good).rvol.iloc[-1], 3.5)
        with patch("identity.identify", return_value=dict(exchange_code="NYQ")), patch(
            "market.Ticker.history", return_value=self.bad
        ), self.assertRaisesRegex(ValueError, "RVOL non definito"):
            engine.analyze("BIO-B")

    def test_resume_past_bad_symbol(self):
        names = ["BIO-B"] + [f"C{i:02}" for i in range(60)]
        save("docs/universe.json", dict(symbols=names))

        def batch(group):
            return pd.concat(
                {s: self.bad if s == "BIO-B" else self.good for s in group}, axis=1
            )

        with patch(
            "market.batch_history", side_effect=[batch(names[:60]), TimeoutError()]
        ), self.assertRaisesRegex(RuntimeError, "60"):
            broad.main()
        cp = Path("archive/v5/broad_progress.json")
        progress = json.loads(cp.read_text())
        self.assertEqual(progress["offset"], 60)
        json.dumps(progress, allow_nan=False)
        with patch("market.batch_history", side_effect=batch) as fetch:
            broad.main()
            fetch.assert_called_once_with(names[60:])
        output = json.loads(Path("docs/candidates.json").read_text())
        self.assertEqual([x["symbol"] for x in output["parts"]["0"]["rows"]], names[1:])
        self.assertIn(
            "BIO-B: RVOL non definito", output["last_attempt"]["anomalies"][0]
        )
        self.assertFalse(cp.exists())

    def test_nonfinite_nested_observation(self):
        save("docs/universe.json", dict(symbols=["A", "B"]))
        save(
            "docs/data.json",
            dict(history=[], rows=[], cohorts={"t": {"A": {"status": "intatto"}}}),
        )

        def corrupt(groups, *args):
            groups["t"]["A"]["result"] = float("nan")

        with patch("cohorts.observe", side_effect=corrupt), patch(
            "market.batch_history",
            return_value=pd.concat({"A": self.good, "B": self.good}, axis=1),
        ), patch("broad.surge", side_effect=[{"invalid": [float("inf")]}, None]):
            broad.main()
        self.assertEqual(
            json.loads(Path("docs/data.json").read_text())["cohorts"]["t"]["A"],
            {"status": "intatto"},
        )
        output = json.loads(Path("docs/candidates.json").read_text())
        self.assertEqual(len(output["last_attempt"]["anomalies"]), 2)
        self.assertEqual(output["parts"]["0"]["rows"][0]["symbol"], "B")
