"""No external calls. Every writable path is in a temporary directory."""

import os, signal, json, unittest, sys, tempfile, subprocess, gzip
from pathlib import Path
from unittest.mock import patch, Mock
from contextlib import chdir
from datetime import datetime, timezone, timedelta
import pandas as pd
import market, portfolio, cohorts, schedule42, recovery
from storage import save, archive
from config42 import DEFAULT
from upgrades44 import reconcile_split
from quality421 import checked, surge
from intelligence import news, classify
from missed43 import update_missed
from identity import identify, venue

ROOT = Path(__file__).resolve().parent
UTC = timezone.utc


class Acceptance(unittest.TestCase):
    def setUp(self):
        root = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(chdir(root))
        self.enterContext(
            patch.dict(os.environ, SCANNER_CHECKPOINT="0", ENABLE_PUSH="0")
        )
        Path("docs").mkdir()

    def test_calendar_slots(self):
        for date, shift in [("2026-01-12", 1), ("2026-07-13", 2)]:
            day = datetime.fromisoformat(date).replace(tzinfo=UTC)
            for h, m in schedule42.HOURS:
                cron = "30 14,15 * * 1-5" if m == 30 else "7 6,7,21,22 * * 1-5"
                self.assertIn(
                    "run",
                    schedule42.plan(
                        "schedule", cron, day.replace(hour=h - shift, minute=m + 8)
                    ),
                )
            self.assertIn(
                "monitor",
                schedule42.plan(
                    "schedule",
                    "5 16,17 * * 0",
                    day.replace(hour=18 - shift, minute=5) - timedelta(days=1),
                ),
            )
            for cron, h, m, task in [
                ("0 19,20 * * 1-5", 21 - shift, 0, "postmarket"),
                ("15 0,1 * * 2-6", 2 - shift, 15, "postmarket_verify"),
                ("11 3 * * 0", 3, 11, "universe"),
            ]:
                self.assertIn(
                    task,
                    schedule42.plan("schedule", cron, day.replace(hour=h, minute=m)),
                )
        for code in market.CODES:
            self.assertTrue(market.calendar(code).is_session("2026-12-15"))

    def test_runner_kill(self):
        save("docs/universe.json", {"symbols": [f"S{i}" for i in range(65)]})
        body = """
import broad,os,signal,pandas as pd
def batch(names):
    if os.getenv('KILL')=='1' and len(names)<60:os.kill(os.getpid(),signal.SIGKILL)
    if os.getenv('KILL')=='0':assert len(names)==5
    frame=pd.DataFrame(dict(Open=1,Close=1,High=1,Low=1,Volume=1),index=pd.bdate_range('2026-01-01',periods=22))
    return pd.concat({s:frame for s in names},axis=1)
broad.market.batch_history=batch
broad.time.sleep=lambda n:None
broad.main()
"""
        for mode in ("1", "0"):
            p = subprocess.run(
                [sys.executable, "-c", body],
                env=dict(
                    os.environ, PYTHONPATH=str(ROOT), SHARD="0", SHARDS="1", KILL=mode
                ),
                timeout=45,
            )
            if mode == "1":
                self.assertEqual(p.returncode, -signal.SIGKILL)
                self.assertEqual(
                    json.loads(Path("archive/v5/broad_progress.json").read_text())[
                        "offset"
                    ],
                    60,
                )
            else:
                self.assertEqual(p.returncode, 0)
                self.assertEqual(
                    json.loads(Path("docs/candidates.json").read_text())[
                        "last_attempt"
                    ]["count"],
                    65,
                )

    def test_workflow(self):
        y = (ROOT / ".github/workflows/scan.yml").read_text()
        for key in [
            "cancel-in-progress: false",
            "group: scanner",
            "vars.ENABLE_PUSH || '0'",
            "secrets.NTFY_TOPIC",
            "actions/deploy-pages",
            "needs: scan",
            "refs/heads/main",
            "actions: read",
            "python storage.py",
            "vars.COOLDOWN_SECONDS",
        ]:
            self.assertIn(key, y)
        with patch("recovery.subprocess.run") as git, patch.dict(
            os.environ,
            GITHUB_ACTIONS="true",
            GITHUB_REF="refs/heads/development-5.0",
            SCANNER_CHECKPOINT="1",
        ):
            recovery.checkpoint("archive/v5/broad_progress.json")
            git.assert_not_called()
            os.environ["GITHUB_REF"] = "refs/heads/main"
            recovery.checkpoint("archive/v5/broad_progress.json")
            self.assertEqual(git.call_count, 3)
        now = datetime.now(UTC)
        for age, expected in [(1, True), (-1, False), (12, False)]:
            s = dict(
                status="parziale", last_success=(now - timedelta(hours=age)).isoformat()
            )
            self.assertEqual(recovery.healthy(dict(deep_status=s), now), expected)
            s["incomplete_broad"] = True
            self.assertFalse(recovery.healthy(dict(deep_status=s), now))

    def test_all_archives(self):
        for path in [*sorted((ROOT / "docs").glob("*.json")), ROOT / "config42.json"]:
            obj = json.loads(path.read_text())
            archive(path.stem, obj)
            self.assertEqual(
                json.loads(
                    gzip.decompress(
                        next(Path("archive/v5", path.stem).rglob("*.gz")).read_bytes()
                    )
                ),
                obj,
            )
            save(Path("docs") / path.name, obj)
            self.assertEqual(json.loads((Path("docs") / path.name).read_text()), obj)

    def test_venues(self):
        from identity import SUFFIX

        for code, suffix in SUFFIX.items():
            venue("XYZ." + suffix, code)
            with self.assertRaises(ValueError):
                venue("XYZ.ZZ", code)
        for status in ("sospeso", "rinominato", "delistato"):
            save(
                "docs/universe.json",
                dict(symbols=["SIM"], lifecycle={"SIM": dict(status=status)}),
            )
            with patch("identity.yf.Ticker") as client, self.assertRaisesRegex(
                ValueError, status
            ):
                identify("SIM")
            client.assert_not_called()

    def test_cache(self):
        d = pd.DataFrame(
            {"Close": [1.0]}, index=pd.date_range("2026-12-15", periods=1, tz="UTC")
        )
        for s in ["SIM", "USDEUR=X"]:
            with patch("market.yf.Ticker") as factory:
                factory.return_value.history.return_value = d
                for i in range(2):
                    self.assertEqual(market.Ticker(s).history().Close.iloc[0], 1)
                self.assertEqual(factory.return_value.history.call_count, 1)

    def test_news(self):
        now = datetime.now(UTC).isoformat()
        raw = [
            dict(title=t, pubDate=now, link=url)
            for t, url in [
                ("Acme Labs contract approved", "https://www.sec.gov/x"),
                ("Acme Labs contract approved!", ""),
                ("Acme Realty contract", "https://sec.gov.evil.test"),
                ("A contract", "javascript:alert(1)"),
                ("Acme Labs non approvato", "https://sec.gov.evil.test"),
                ("Acme Labs potrebbe ottenere un contratto", ""),
            ]
        ]
        with patch("intelligence.yf.Ticker") as client:
            client.return_value.get_news.return_value = raw
            result = news("A", "Acme Labs Inc")
        self.assertEqual(result["score"], 0)
        self.assertEqual(
            [x["related"] for x in result["items"]], [True, False, False, True, True]
        )
        self.assertEqual(sum(x["official"] for x in result["items"]), 1)
        self.assertEqual(result["items"][-1]["label"], "indiscrezione")
        self.assertEqual(classify("Company denies bankruptcy"), "neutro")

    def test_split(self):
        p = dict(time="2026-01-02", qty=10, entry=10, last_raw=10)
        q = dict(time="2026-01-05", open_raw=100)
        for ratio in (-1, 0, float("inf"), "bad", 2):
            self.assertFalse(reconcile_split(p, dict(q, splits={"2026-01-05": ratio})))
        self.assertFalse(reconcile_split(p, dict(q, splits={"2026-01-03": 0.1})))
        self.assertTrue(reconcile_split(p, dict(q, splits={"2026-01-05": 0.1})))
        self.assertEqual(p["qty"], 1)
        self.assertEqual(p["entry"], 100)
        self.assertFalse(reconcile_split(p, dict(q, splits={"2026-01-05": 0.2})))

    def test_cohorts(self):
        d = {}
        day = "2026-01-05T16:00:00+00:00"
        rows = [
            dict(symbol=s, exchange_code="NMS", qualified=True, rvol=i)
            for i, s in enumerate("ABCD")
        ]
        cohorts.freeze(d, rows, day)
        cohorts.freeze(d, rows[::-1], day)
        dates = market.calendar("NMS").sessions_in_range("2026-01-05", "2026-02-13")
        for s in "ABCD":
            frame = pd.DataFrame(
                dict(
                    Open=10,
                    High=16,
                    Low=9,
                    Volume=100000,
                    Close=16 if s in "AD" else 10,
                ),
                index=dates,
            )
            bars, bad = checked(frame)
            cohorts.observe(
                d["cohorts"], s, bars, bad, datetime(2026, 1, 7, tzinfo=UTC)
            )
            self.assertNotIn("hit", d["cohorts"][day][s])
            cohorts.observe(
                d["cohorts"], s, bars, bad, datetime(2026, 2, 14, tzinfo=UTC)
            )
            self.assertEqual(d["cohorts"][day][s]["start"], "2026-01-06")
        stats = cohorts.compare(d["cohorts"])
        self.assertEqual(stats["top"]["fp"], 2)
        self.assertEqual(stats["top"]["recall"], 0.5)
        self.assertEqual(stats["all"]["fn"], 0)

    def test_timing(self):
        dates = market.calendar("NMS").sessions_in_range("2026-01-05", "2026-02-13")[
            :21
        ]
        bars = pd.DataFrame(
            dict(
                Open=10, High=17, Low=9, Volume=100000, Close=[10] * 18 + [15, 16, 16]
            ),
            index=dates,
        )
        event = dict(surge(bars), symbol="X", exchange_code="NMS")
        for i, expected in [(0, "anticipata"), (4, "tempestiva"), (19, "tardiva")]:
            d = {
                "history": [
                    dict(
                        symbol="X",
                        proposed=str(dates[i].date()) + "T15:00:00+00:00",
                        signal_price=10,
                    )
                ]
            }
            e = next(
                iter(
                    update_missed(d, {"0": dict(surges=[event])}, "2026-02-20").values()
                )
            )
            self.assertEqual(e["detail"], expected)
            self.assertEqual(e["lead_sessions_to_50"], 19 - i if i <= 18 else -1)

    def test_eleven(self):
        dates = market.calendar("NMS").sessions_in_range("2026-01-05", "2026-06-15")[
            :95
        ]
        for end in (7, 10, 22):
            bars = []
            for i, day in enumerate(dates):
                v = [10.2, 10.1, 10, 10][i] if i < 4 else end
                bars.append(
                    dict(
                        time=str(day.date()) + "T15:05:00+00:00",
                        session=str(day.date()),
                        regular=True,
                        fx=1,
                        raw=v,
                        eur=v,
                        rvol=4,
                        dates=[str(x.date()) for x in dates[: i + 1]],
                    )
                )
            signals = [
                dict(
                    symbol="X",
                    proposed="2026-01-05T14:30:00+00:00",
                    session="2026-01-05",
                    entry=10,
                    postmarket=post,
                )
                for post in (True, False)
            ]
            signals[0]["proposed"] = "2026-01-05T14:31:00+00:00"

            def run(state, rows):
                return portfolio.replay(
                    state, {"X": rows}, signals, rows[-1]["time"], DEFAULT
                )

            full = run({}, bars)
            partial = run({}, bars[:3])
            portfolio.persist_ledger(partial)
            portfolio.load_ledger(partial)
            self.assertEqual(run(partial, bars[3:])["books"], full["books"])
            self.assertEqual(len(full["books"]), 11)
            for k, b in full["books"].items():
                self.assertEqual(len(b["closed"]), 1, k)
                x = b["closed"][0]
                self.assertAlmostEqual(b["cash"], b["initial"] + x["profit"])
                self.assertAlmostEqual(
                    x["gross_profit"]
                    - x["spread_cost"]
                    - x["entry_fee"]
                    - x["exit_fee"],
                    x["profit"],
                )
                if k == "H":
                    self.assertEqual(x["time"], bars[2]["time"])
                if k == "I":
                    self.assertEqual(x["exit_time"], bars[1]["time"])
                if end == 10 and k != "I":
                    self.assertEqual(x["reason"], "Scadenza")

    def test_priority_retry(self):
        from antispam421 import drain, enqueue

        now = datetime.now(UTC)
        with patch.dict(os.environ, NTFY_TOPIC="mock", COOLDOWN_SECONDS="120"):
            d = {"rows": [dict(symbol=s, qualified=True, date="D") for s in "ABCDE"]}
            events = [
                dict(
                    symbol=s,
                    kind=k,
                    message=s,
                    date="D",
                    urgent=k in ("pump", "rischio"),
                )
                for s, k in zip(
                    "ABCDE", ["pre-allerta", "qualificato", "report", "pump", "rischio"]
                )
            ]
            enqueue(d, events, now=now)
            fail = Mock(side_effect=RuntimeError)
            self.assertEqual(drain(d, send=fail, now=now), [])
            send = Mock()
            ids = drain(d, send=send, now=now)
            self.assertEqual(
                {d["outbox"][i]["kind"] for i in ids[:2]}, {"pump", "rischio"}
            )
            drain(d, send=send, now=now)
            self.assertEqual(send.call_count, 5)
            self.assertTrue(all(x["status"] == "sent" for x in d["outbox"].values()))

    def test_old_ledger_and_tamper(self):
        import hashlib

        ledger = {"bars": {}, "rules": {}}
        raw = json.dumps(ledger).encode()
        key = hashlib.sha256(raw).hexdigest()
        root = Path("archive/v5")
        root.mkdir(parents=True)
        (root / f"replay-{key}.json.gz").write_bytes(gzip.compress(raw))
        state = {"ledger_hash": key}
        portfolio.load_ledger(state)
        self.assertEqual(state["ledger"], ledger)
        state["ledger"] = {"bars": {"2026-01-05": {}}, "rules": {"2026-01-05": {}}}
        portfolio.persist_ledger(state)
        next((root / "sessions").glob("*.gz")).write_bytes(gzip.compress(b"{}"))
        with self.assertRaises(ValueError):
            portfolio.load_ledger(state)

    def test_quote_resume(self):
        from universe_check import measure

        symbols = [str(i) for i in range(35)]

        def fetch(batch):
            if len(batch) == 20:
                raise KeyboardInterrupt
            return [dict(symbol=s, quoteType="FUND") for s in batch]

        with self.assertRaises(KeyboardInterrupt):
            measure(Path("."), symbols, fetch, lambda n: None)
        stats = measure(
            Path("."),
            symbols,
            lambda b: [dict(symbol=s, quoteType="ETF") for s in b],
            lambda n: None,
        )
        self.assertEqual(stats["counts"]["other_type"], 35)
        self.assertEqual(stats["calls"], 3)

    def test_quote_fields(self):
        from sync43 import mark

        h = dict(
            proposed="2026-12-14T20:00:00+00:00",
            price=8,
            signal_price=9,
            executable_price=10,
            exchange="MIL",
            currency="EUR",
        )
        self.assertTrue(
            mark(
                h,
                11,
                datetime(2026, 12, 15, 12, tzinfo=UTC),
                "2026-12-15",
                "portfolio_5m",
                "5m",
            )
        )
        self.assertAlmostEqual(h["executable_return"], 10)
        self.assertAlmostEqual(h["signal_return"], 100 * (11 / 9 - 1))
        self.assertEqual(
            h["quote"],
            dict(
                time="2026-12-15T12:00:00+00:00",
                market="MIL",
                currency="EUR",
                interval="5m",
                closed=True,
                source="portfolio_5m",
            ),
        )

    def test_horizons(self):
        from missed43 import follow

        e = dict(
            reference=10,
            date="2026-01-01",
            first_seen="2026-01-01T22:00:00+00:00",
            horizons={},
            peak=0,
            trough=0,
        )
        follow(
            e,
            {
                str(x.date()): 10 + i
                for i, x in enumerate(pd.bdate_range("2026-01-02", periods=90))
            },
        )
        self.assertEqual(set(map(int, e["horizons"])), {1, 5, 10, 20, 30, 60, 90})

    def test_quarantine_recovery(self):
        from hygiene433 import record_errors, eligible

        for _ in range(2):
            record_errors(["SIM: NON VERIFICATO: nome"], ["SIM"])
        self.assertEqual(eligible(["SIM"]), [])
        q = json.loads(Path("docs/quarantine433.json").read_text())
        self.assertEqual(q["SIM"]["count"], 2)
        q["SIM"]["until"] = "2025-01-01"
        save("docs/quarantine433.json", q)
        self.assertEqual(eligible(["SIM"]), ["SIM"])
        record_errors([], ["SIM"])
        self.assertEqual(json.loads(Path("docs/quarantine433.json").read_text()), {})

    def test_isin_outage(self):
        from identity import enrich_isin

        row = dict(symbol="SIM", score=67)
        with patch(
            "market.Ticker.get_isin", side_effect=market.ProviderError("timeout")
        ):
            enrich_isin(row)
        self.assertEqual(row, dict(symbol="SIM", score=67))

    def test_sector(self):
        from intelligence import enrich

        rows = [
            dict(
                symbol=s,
                date="2026-12-15",
                _events=[],
                _vector=[1] * 5,
                signal=False,
                score=60,
                week=i,
                sector="retail",
            )
            for i, s in enumerate("AB")
        ]
        with patch("archive42.validate"), patch(
            "intelligence.compare", return_value=dict(sufficient=False)
        ):
            result = enrich(rows)
        self.assertEqual(result[0]["experimental_features"]["relative_week"], -1)

    def test_limit_cross_endpoint(self):
        with patch.dict(market.failures, {}, clear=True):
            with self.assertRaises(market.ProviderError):
                market.request("history", Mock(side_effect=RuntimeError("429")))
            other = Mock()
            with self.assertRaises(market.ProviderError):
                market.request("news", other)
            other.assert_not_called()

    def test_selective(self):
        import intraday

        rows = [dict(symbol=f"S{i}") for i in range(35)]
        save("docs/data.json", dict(history=[dict(symbol="H")], rows=rows))
        with patch.dict(os.environ, FAVORITES="F,S1"), patch(
            "intraday.identify", side_effect=ValueError("test")
        ) as identity:
            intraday.main()
        self.assertEqual(
            {a.args[0] for a in identity.call_args_list},
            {f"S{i}" for i in range(30)} | {"F", "H"},
        )
        self.assertEqual(identity.call_count, 32)

    def test_secondary(self):
        import run

        today = datetime.now(UTC).date().isoformat()
        rows = [
            dict(
                symbol=s,
                date=today,
                qualified=True,
                score=70,
                rvol=4,
                price=10,
                quote_time="",
            )
            for s in "ABCDE"
        ]
        save("docs/data.json", dict(rows=[], history=[]))
        with patch.dict(os.environ, SYMBOLS="A,B,C,D,E"), patch(
            "run.scan", return_value=(rows, [])
        ), patch("run.enrich_isin"), patch(
            "market.observation", return_value={"signal_price": 10}
        ), patch(
            "market.Ticker.history", side_effect=ValueError("test")
        ):
            run.main()
        d = json.loads(Path("docs/data.json").read_text())
        self.assertEqual(d["secondary"], ["D", "E"])
        self.assertEqual(len(d["history"]), 3)
        self.assertEqual(len(d["outbox"]), 3)
        self.assertEqual(d["history"][0]["original_analysis"], rows[0])

    def test_markers(self):
        day = "2026-01-05"
        h = dict(
            symbol="SIM",
            name="Azienda",
            isin="US0378331005",
            proposed=day + "T09:00:00+00:00",
        )
        bars = [
            dict(
                time=day + f"T{hour}:00:00+00:00",
                raw=price,
                eur=price,
                fx=1,
                currency="EUR",
            )
            for hour, price in enumerate([10, 10.5, 9.9, 12, 17], 10)
        ]
        trade = portfolio.replay({}, {"SIM": bars}, [h], bars[-1]["time"], DEFAULT)[
            "books"
        ]["A"]["closed"][0]
        self.assertEqual(trade["isin"], h["isin"])
        self.assertEqual(trade["name"], h["name"])
        self.assertEqual(trade["signal_time"], h["proposed"])
        self.assertEqual(trade["time"], bars[0]["time"])
        self.assertEqual(trade["trough"], 9.9)
        self.assertAlmostEqual(trade["peak"], trade["exit"])
        self.assertEqual(trade["post_sale_max"], 17)
        self.assertEqual(trade["exit_fx"], 1)
