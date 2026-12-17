"""Isolated pre-installation invariants."""

from contextlib import chdir
from datetime import datetime, timezone
from pathlib import Path
import tempfile, json, os, unittest
from unittest.mock import patch
import portfolio, storage, schedule42, antispam421
from upgrades44 import reconcile_split, split_evidence
from config42 import DEFAULT
import pandas as pd

ROOT = Path(__file__).resolve().parent


class Ready(unittest.TestCase):
    def setUp(self):
        folder = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(chdir(folder))

    def test_resume_and_correction(self):
        def bar(month, v):
            return dict(time=f"2026-{month:02}-02T15:00:00+00:00", raw=v, eur=v)

        rows = [bar(i, 10) for i in range(1, 12)]
        signals = [dict(symbol="SIM", proposed="2026-01-02T14:00:00+00:00")]

        def run(state, quotes):
            return portfolio.replay(
                state, quotes, signals, bar(12, 10)["time"], DEFAULT
            )

        state = run({}, {"SIM": rows})
        portfolio.persist_ledger(state)
        first_hash = state["ledger_hash"]
        portfolio.load_ledger(state, recent_from="2026-10-01")
        self.assertEqual(len(state["ledger"]["cold"]), 9)
        with patch("portfolio.update", wraps=portfolio.update) as update:
            latest = run(state, {"SIM": [bar(12, 13)]})
            self.assertEqual(update.call_count, 1)
        self.assertEqual(
            latest["books"], run({}, {"SIM": rows + [bar(12, 13)]})["books"]
        )
        portfolio.persist_ledger(latest)
        portfolio.load_ledger(latest)
        self.assertEqual(len(latest["ledger"]["bars"]), 12)
        restored = {"ledger_hash": first_hash}
        portfolio.load_ledger(restored)
        self.assertEqual(len(restored["ledger"]["bars"]), 11)
        late = dict(time="2026-02-02T15:30:00+00:00", eur=8, raw=8)
        self.assertEqual(
            run(state, {"SIM": [late]})["books"],
            run({}, {"SIM": rows + [late]})["books"],
        )

    def test_recover_multiple_days(self):
        now = datetime(2026, 3, 31, 16, tzinfo=timezone.utc)
        d = dict(
            history=[],
            deep_status=dict(
                last_success="2026-03-26T22:15:00+00:00", status="fallita"
            ),
        )
        missed = schedule42.due(now, d)
        self.assertEqual(len(missed), 8)
        self.assertEqual({w.utcoffset().total_seconds() for w in missed}, {3600, 7200})
        schedule42.record_slots(d, missed, now)
        self.assertFalse(any(x["recovered"] for x in d["windows"].values()))
        d["deep_status"].update(last_success=now.isoformat(), status="normale")
        schedule42.record_slots(d, missed, now)
        self.assertEqual(
            {x["observation"] for x in d["windows"].values()}, {now.isoformat()}
        )
        self.assertFalse(schedule42.due(now, d))
        self.assertEqual(d["history"], [])

    def test_multiple_splits(self):
        bars = pd.DataFrame(
            {
                "Open": [100, 50, 200],
                "Close": [100, 50, 200],
                "Stock Splits": [0, 2, 0.25],
            },
            index=pd.date_range("2026-01-05", periods=3),
        )
        pos = dict(time="2026-01-05", last_raw=100, entry=100, qty=3, cost=303)
        q = dict(
            time="2026-01-07",
            open_raw=200,
            splits={"2026-01-06": 2, "2026-01-07": 0.25},
        )
        before = pos.copy()
        self.assertFalse(reconcile_split(pos, q))
        self.assertEqual(before, pos)
        q["split_basis"] = split_evidence(bars)
        for _ in range(2):
            self.assertTrue(reconcile_split(pos, q))
        self.assertEqual(pos["qty"], 1.5)
        self.assertEqual(pos["fractional_qty"], 0.5)
        self.assertEqual(pos["entry"] * pos["qty"], 300)
        self.assertEqual(pos["cost"], 303)

    def test_publication(self):
        Path("docs").mkdir()
        Path("docs/debug.js").write_text("private")
        Path("docs/data.json").write_text(
            json.dumps(
                dict(
                    rows=[],
                    history=[],
                    manual42={"cash": 1},
                    api_key="test",
                    outbox={},
                    note="https://ntfy.sh/key person@example.com Bearer mock",
                )
            )
        )
        storage.publish_tree()
        self.assertEqual(list(Path(".site").iterdir()), [Path(".site/data.json")])
        result = json.loads(Path(".site/data.json").read_text())
        self.assertEqual(
            result, dict(rows=[], history=[], note="[redacted] [redacted] [redacted]")
        )

    def test_opt_in(self):
        with patch.dict(
            os.environ,
            ENABLE_PUSH="1",
            GITHUB_REF="refs/heads/main",
            GITHUB_ACTIONS="true",
            NTFY_TOPIC="a" * 32,
            COOLDOWN_SECONDS="86400",
        ):
            self.assertTrue(antispam421.enabled())
            for key, value in dict(
                GITHUB_REF="refs/heads/development-5.0",
                GITHUB_ACTIONS="false",
                NTFY_TOPIC="invalid/path",
                ENABLE_PUSH="0",
                COOLDOWN_SECONDS="-2",
            ).items():
                with patch.dict(os.environ, {key: value}):
                    self.assertFalse(antispam421.enabled())
        for name, flags in (
            ("scan", ("ENABLE_SCANS", "ENABLE_PAGES")),
            ("watchdog", ("ENABLE_SCANS", "ENABLE_WATCHDOG")),
        ):
            workflow = (ROOT / ".github/workflows" / (name + ".yml")).read_text()
            for flag in flags:
                self.assertIn("vars." + flag + " == '1'", workflow)

    def test_quarantine_release(self):
        p = dict(
            time="2026-01-05",
            last_raw=100,
            entry=100,
            qty=3,
            cost=303,
            status="Quarantena split",
        )
        q = dict(time="2026-01-07", open_raw=50, splits={"2026-01-06": 2})
        self.assertFalse(reconcile_split(p, q))
        q["split_basis"] = {"2026-01-06": dict(previous=100, open=50)}
        self.assertTrue(reconcile_split(p, q))
        self.assertEqual(p["qty"], 6)
        self.assertEqual(p["cost"], 303)

    def test_comparison_net(self):
        from cohorts import settlement, compare

        dates = pd.date_range("2026-01-02", periods=2)
        r = dict(
            top=True,
            volume=True,
            hit=False,
            after_spread=0,
            currency="USD",
            entry=10,
            close=10,
            stake=1000,
        )
        fx = {
            "USD": (
                pd.Series(
                    [1.0, 1.0, 2.0], index=pd.date_range("2026-01-01", periods=3)
                ),
                1,
            )
        }
        settlement(r, dates, fx)
        self.assertAlmostEqual(r["net_eur"], -5.9 - 99 * 0.04)
        self.assertAlmostEqual(
            compare({"t": {"A": r}})["top"]["mean_net_on_stake_eur"],
            r["net_eur"] / 1000,
        )
        self.assertIsNone(
            compare({"t": {"A": r, "B": dict(top=True)}})["top"][
                "mean_net_on_stake_eur"
            ]
        )

    def test_legacy_replay_base(self):
        before = portfolio.update({}, {}, [], "2026-03-10T12:00:00+00:00")
        now = before["updated"] = "2026-03-10T12:00:00+00:00"
        state = portfolio.replay(before, {}, [], now, DEFAULT)
        portfolio.persist_ledger(state)
        portfolio.load_ledger(state)
        self.assertEqual(state["ledger"]["base"]["books"], before["books"])
        self.assertEqual(state["books"], before["books"])
        self.assertEqual(len(state["books"]), 11)
