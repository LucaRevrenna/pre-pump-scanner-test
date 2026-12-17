import os, json, shutil, tempfile, unittest
from datetime import datetime, timezone, timedelta
from contextlib import chdir
from pathlib import Path
from unittest.mock import patch
import dayzero as z
import portfolio, run, schedule42
from config42 import load

ROOT = Path(__file__).resolve().parent


class DayZero(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.enterContext(chdir(folder.name))
        for f in ("dayzero.json", "config42.json"):
            shutil.copy(ROOT / f, f)
        self.now = datetime.now(timezone.utc)
        self.start = self.now - timedelta(days=1)
        z.write(z.DATA, z.blank(load()))
        for f, v in dict(
            candidates={"parts": {}}, quarantine433={}, optimizations=[], events42=[]
        ).items():
            z.write(z.DOC / (f + ".json"), v)
        z.seal()

    def test_empty(self):
        d = z.verify()
        for k in (
            "history",
            "rows",
            "pending",
            "secondary",
            "rejected",
            "cohorts",
            "outbox",
            "notification_guard",
            "windows",
            "optimization_history",
            "job_errors",
            "intraday_alerts",
            "price_registry",
            "deep_status",
        ):
            self.assertFalse(d[k])
        with patch("schedule42.subprocess.run") as job, self.assertRaises(ValueError):
            schedule42.main()
        job.assert_not_called()
        z.activate(self.start)
        d = z.verify()
        self.assertFalse(schedule42.due(self.start, d))
        books = d["paper"]["books"]
        self.assertEqual(set(books), set("ABCDEFGHIJK"))
        self.assertEqual(sum(b["cash"] for b in books.values()), 220000)
        self.assertEqual(d["paper"]["config"]["stake"], 1000)
        for b in books.values():
            for k in ("initial", "cash", "value"):
                self.assertEqual(b[k], 20000)
            for k in ("open", "closed", "pending", "seen"):
                self.assertFalse(b[k])
            self.assertEqual(
                b["curve"], [dict(time=self.start.isoformat(), value=20000)]
            )
        with self.assertRaises(ValueError):
            z.activate(self.now)
        with self.assertRaises(ValueError):
            z.prepare(ROOT)
        self.assertEqual(d, z.verify())
        z.tick(d, self.now)
        self.assertEqual(d["experiment"]["days"], 1)

    def test_tampering(self):
        z.write(z.ROOT / "broad_progress.json", {})
        with self.assertRaises(ValueError):
            z.activate(self.start)
        z.write(z.DOC / "optimizations.json", [dict(legacy=True)])
        with self.assertRaises(ValueError):
            z.verify()
        z.write(z.DATA, dict(history=[], rows=[]))
        with self.assertRaises(ValueError):
            z.seal()

    def test_scan(self):
        z.activate(self.start)
        for _ in range(2):
            portfolio.main()
        self.assertFalse(
            any(b["open"] for b in z.read(z.DATA)["paper"]["books"].values())
        )
        rows = [
            dict(
                symbol=s,
                date=self.now.date().isoformat(),
                qualified=True,
                score=70,
                rvol=4,
                price=10,
                quote_time=t.isoformat(),
            )
            for s, t in zip(
                "ABC", [self.start - timedelta(hours=1), self.now, self.now]
            )
        ]
        with patch.dict(os.environ, SYMBOLS="A,B,C", ENABLE_PUSH="0"), patch(
            "run.scan", return_value=(rows, [])
        ), patch("run.enrich_isin"), patch(
            "market.observation",
            side_effect=[
                dict(signal_price=10, signal_observed="2001-01-01T00:00:00Z"),
                dict(signal_price=10, signal_observed=self.now.isoformat()),
            ],
        ), patch(
            "market.Ticker.history", side_effect=ValueError("test")
        ):
            run.main()
        z.seal()
        d = z.verify()
        self.assertEqual([x["symbol"] for x in d["history"]], ["C"])
        self.assertEqual(len(d["outbox"]), 1)
        self.assertNotIn("A", [x["symbol"] for x in d["rows"]])

    def test_dispatch(self):
        z.activate(self.start)
        with patch.dict(
            os.environ,
            SCAN_EVENT="workflow_dispatch",
            SCAN_CRON="",
            SCANNER_CHECKPOINT="0",
        ), patch(
            "schedule42.subprocess.run", return_value=unittest.mock.Mock(returncode=0)
        ) as job:
            schedule42.main()
        self.assertTrue(job.called)
        d = z.verify()
        self.assertFalse(d["history"])
        self.assertTrue(all(z.after(d, t) for t in d["windows"]))
        self.assertEqual(len(d["optimization_history"]), 1)

    def test_calendar(self):
        stamp = datetime(2026, 1, 16, 20, tzinfo=timezone.utc)
        z.activate(stamp)
        data = z.verify()
        z.tick(data, datetime(2026, 1, 20, 20, tzinfo=timezone.utc))
        self.assertEqual(data["experiment"]["sessions"], 1)
        self.assertEqual(data["experiment"]["days"], 4)

    def test_manifest(self):
        lock = z.read(z.LOCK)
        self.assertEqual(lock["label"], z.LABEL)
        self.assertEqual(len(lock["sha256"]), 9)
        import subprocess

        if not subprocess.run(
            ["git", "cat-file", "-e", z.LEGACY], cwd=ROOT, stderr=subprocess.DEVNULL
        ).returncode:
            for name, expected in lock["sha256"].items():
                self.assertEqual(
                    z.hashlib.sha256(
                        subprocess.check_output(
                            ["git", "show", z.LEGACY + ":" + name], cwd=ROOT
                        )
                    ).hexdigest(),
                    expected,
                )
        pool = z.read(ROOT / "docs/events42.json")
        self.assertTrue(
            pool
            and all(
                x["origin"] == "financial-v5" and x["date"] < x["end"] for x in pool
            )
        )
