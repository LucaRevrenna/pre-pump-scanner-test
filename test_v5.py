import os, json, unittest, tempfile, datetime as dt
from pathlib import Path
from unittest.mock import patch, Mock
from contextlib import chdir
from portfolio import replay, persist_ledger, load_ledger, legacy_audit
from config42 import DEFAULT
from market import request, ProviderError, failures
from antispam421 import enqueue, drain
from sync43 import mark, instant
from storage import save, public
from identity import identify


def t(h):
    return "2026-12-15T" + h + ":00+00:00"


def bar(h, v):
    return {"time": t(h), "eur": v, "raw": v}


class Isolated(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.enterContext(chdir(folder.name))
        self.enterContext(patch.dict(os.environ, {"NTFY_TOPIC": "mock"}))
        failures.clear()
        self.addCleanup(failures.clear)
        Path("docs").mkdir()

    def test_atomic(self):
        p = Path("docs/data.json")
        d = dict(history=[{"symbol": "A"}], rows=[])
        save(p, d)
        with self.assertRaises(ValueError):
            save(p, dict(history=[], rows=[]))
        self.assertEqual(json.loads(p.read_text()), d)

    def test_legacy(self):
        s = {
            "books": {
                "A": {
                    "curve": [bar("11:00", 10), bar("10:00", 10)],
                    "open": {},
                    "closed": [],
                }
            }
        }
        self.assertEqual(len(legacy_audit(s)["A"]["inversions"]), 1)

    def test_late(self):
        signals = [dict(symbol=x, proposed=t("09:00")) for x in "XY"]
        cfg = {**DEFAULT, "max_positions": 1}
        streams = {"X": [bar("10:00", 10), bar("11:00", 12)], "Y": [bar("10:15", 10)]}

        def run(state, quotes):
            return replay(state, quotes, signals, t("12:00"), cfg)

        one = run({}, streams)
        partial = run({}, dict(X=streams["X"]))
        persist_ledger(partial)
        load_ledger(partial)
        two = run(partial, dict(Y=streams["Y"]))
        self.assertEqual(one["books"], two["books"])
        self.assertFalse(two["books"]["A"]["open"])
        self.assertEqual(run(two, streams)["books"], one["books"])

    def test_breakout(self):
        q = [dict(bar("10:00", 11), rvol=4), bar("10:05", 12)]
        s = replay(
            {},
            dict(X=q),
            [dict(symbol="X", entry=10, proposed=t("09:00"))],
            t("11:00"),
            DEFAULT,
        )
        self.assertEqual(s["books"]["G"]["open"]["X"]["entry_raw"], 12)

    def test_clock(self):
        h = dict(proposed=t("09:00"), price=100)
        self.assertTrue(
            mark(h, 110, instant(t("12:00")), t("12:00")[:10], "daily", "1d")
        )
        self.assertFalse(mark(h, 101, instant(t("11:00")), t("11:00")[:10], "5m", "5m"))
        self.assertAlmostEqual(h["performance"], 10)

    def test_provider(self):
        with patch("market.time.sleep"), patch("market.yf.Ticker") as ticker:
            ticker.return_value.get_info.side_effect = TimeoutError()
            with self.assertRaisesRegex(ProviderError, "timeout"):
                identify("ABC")
            self.assertEqual(ticker.return_value.get_info.call_count, 3)

    def test_errors(self):
        with patch("market.time.sleep"):
            for code in (401, 403, 429, 503):
                failures.clear()
                with self.assertRaisesRegex(ProviderError, str(code)):
                    request("test", Mock(side_effect=RuntimeError(str(code))))
                if code == 429:
                    with self.assertRaisesRegex(ProviderError, "sospeso"):
                        request("test", lambda: 1)

    def test_instruments(self):
        with patch("market.yf.Ticker") as ticker:
            for name in [
                "ABC ETF",
                "ABC ETN",
                "ABC Warrant",
                "ABC Acquisition",
                "ABC Preferred Shares",
                "ABC Rights",
            ]:
                ticker.return_value.get_info.return_value = dict(
                    symbol="ABC",
                    quoteType="EQUITY",
                    longName=name,
                    industry="Tech",
                    exchange="NMS",
                    currency="USD",
                )
                with self.assertRaisesRegex(ValueError, "ESCLUSO"):
                    identify("ABC")

    def test_cache(self):
        with patch("market.yf.Ticker") as ticker:
            ticker.return_value.get_info.return_value = dict(
                symbol="ABC",
                quoteType="EQUITY",
                longName="ABC Computer",
                industry="Tech",
                exchange="NMS",
                currency="USD",
            )
            self.assertEqual(identify("ABC"), identify("ABC"))
            ticker.return_value.get_info.assert_called_once()

    def test_zero(self):
        import run

        p = Path("docs/data.json")
        old = dict(
            rows=[{"symbol": "Y"}],
            history=[],
            deep_status=dict(success=1, updated=t("10:00")),
        )
        save(p, old)
        with patch("run.scan", return_value=([], ["timeout"])), patch.dict(
            os.environ, {"SYMBOLS": "X"}
        ):
            run.main()
        d = json.loads(p.read_text())
        self.assertEqual(d["rows"], old["rows"])
        self.assertEqual(d["deep_status"]["last_success"], t("10:00"))
        self.assertEqual(d["deep_status"]["status"], "fallita")

    def test_outbox(self):
        rows = [dict(symbol=str(i), message="x", qualified=True) for i in range(10)]
        d = dict(rows=rows)
        enqueue(d, rows)
        enqueue(d, rows)
        self.assertEqual(len(d["outbox"]), 10)
        self.assertFalse(drain(d, Mock(side_effect=TimeoutError)))
        self.assertEqual(len(drain(d, Mock())), 3)
        self.assertFalse(drain(d, Mock()))
        self.assertNotIn("outbox", public(d))

    def test_expiry(self):
        d = {}
        now = dt.datetime.now(dt.timezone.utc)
        enqueue(d, [dict(symbol="A")], now=now - dt.timedelta(days=2))
        self.assertFalse(drain(d, Mock(), now))
        self.assertEqual(next(iter(d["outbox"].values()))["status"], "expired")

    def test_partition(self):
        from broad import partition

        self.assertEqual(partition("XYZ", 4), partition("XYZ", 4))
        self.assertTrue(0 <= partition("XYZ", 4) < 4)

    def test_windows(self):
        from schedule42 import due, windows

        self.assertEqual(
            len(
                due(
                    instant(t("23:30")),
                    {"deep_status": {"success": 0, "updated": t("23:10")}},
                )
            ),
            3,
        )
        self.assertFalse(
            due(instant(t("23:30")), {"deep_status": {"last_success": t("23:10")}})
        )
        self.assertTrue(any(x.hour == 23 for x in windows(instant(t("12:00")))))

    def test_news(self):
        from intelligence import classify

        self.assertEqual(classify("Company fails to obtain FDA approval"), "rischio")
        self.assertEqual(
            classify("May 10 contract approved"), "catalizzatore possibile"
        )

    def test_before(self):
        from validation5 import label, interval, metrics

        e = {"hits": {"20": 4}, "down": {"10": 2}}
        self.assertEqual(label(e, 20, 90, True), 0)
        self.assertEqual(label(e, 20, 90), 1)
        self.assertLess(interval(5, 10)[0], 50)
        self.assertGreater(metrics([0, 1], [0.1, 0.9], 0.5)["skill"], 0)

    def test_rare(self):
        from intelligence import compare

        events = [
            dict(
                symbol=str(i),
                end="2001",
                v=[0] * 5,
                hits={str(t): None for t in (10, 20, 50, 100, 500, 1000)},
                down={},
            )
            for i in range(60)
        ]
        c = compare(dict(symbol="A", date="2026", _vector=[0] * 5), events)
        self.assertIsNone(c["prob"]["500"])

    def test_early(self):
        from market import calendar

        cal = calendar("NMS")
        self.assertFalse(cal.is_session("2026-12-25"))
        self.assertEqual(
            cal.session_close("2026-11-27").tz_convert("America/New_York").hour, 13
        )

    def test_rule_freeze(self):
        from portfolio import update

        state = update(
            {},
            dict(X=bar("10:00", 100)),
            [dict(symbol="X", proposed=t("09:00"))],
            t("10:00"),
            strategies={"A": {"sl": 5, "trail": 15}},
        )
        update(
            state,
            dict(X=bar("10:05", 92)),
            [],
            t("10:05"),
            strategies={"A": {"sl": 1, "trail": None}},
        )
        self.assertEqual(state["books"]["A"]["open"]["X"]["rule"]["trail"], 15)

    def test_path(self):
        from execution43 import resolve

        first = dict(eur=99, open_eur=100, low_eur=99, high_eur=100)
        second = dict(eur=119, open_eur=119, low_eur=119, high_eur=120)
        q = dict(
            eur=119, open_eur=100, low_eur=99, high_eur=120, minutes=[first, second]
        )
        self.assertEqual(
            resolve(dict(entry=100, peak=100), q, dict(trail=10)), (None, 119)
        )

    def test_unavailable_news(self):
        from intelligence import news

        with patch("intelligence.yf.Ticker", side_effect=ProviderError()):
            self.assertEqual(news("A")["status"], "unavailable")

    def test_costs(self):
        s = replay(
            {},
            dict(X=[bar("10:00", 10), bar("11:00", 12)]),
            [dict(symbol="X", proposed=t("09:00"))],
            t("11:00"),
            DEFAULT,
        )
        for b in s["books"].values():
            self.assertAlmostEqual(
                b["value"],
                b["cash"] + sum(x["qty"] * x["last"] for x in b["open"].values()),
            )
            self.assertGreaterEqual(b["cash"], 0)
        trade = s["books"]["A"]["closed"][0]
        self.assertLess(trade["scenarios"]["prudenziale"], trade["profit"])
        self.assertAlmostEqual(trade["scenarios"]["ordinario"], trade["profit"])

    def test_tamper(self):
        s = replay({}, dict(X=[bar("10:00", 10)]), [], t("11:00"), DEFAULT)
        persist_ledger(s)
        s["ledger_hash"] = "0" * 64
        with self.assertRaises(FileNotFoundError):
            load_ledger(s)

    def test_nonmonitored(self):
        from missed43 import update_missed

        r = dict(
            symbol="A",
            date="2026-12-15",
            start="2026-12-01",
            quality_status="screened",
            start_price=10,
            end_price=16,
        )
        r["return"] = 60
        hits = update_missed({}, dict(a=dict(surges=[r, r])), t("12:00"))
        self.assertEqual(len(hits), 1)
        self.assertEqual(next(iter(hits.values()))["category"], "non_monitorata")
        d = dict(
            history=[
                dict(symbol="A", proposed="2026-12-14T13:00:00+00:00", signal_price=15)
            ]
        )
        self.assertEqual(
            next(iter(update_missed(d, dict(a=dict(surges=[r])), t("12:00")).values()))[
                "detail"
            ],
            "tardiva",
        )

    def test_calendar(self):
        from market import complete
        import pandas as pd

        idx = pd.DatetimeIndex(
            ["2026-12-10", "2026-12-14", "2026-12-15"], tz="America/New_York"
        )
        bars = pd.DataFrame({"Close": [1, 1, 1]}, index=idx)
        self.assertEqual(
            len(complete(bars, "NMS", pd.Timestamp("2026-12-15T20:00Z"))), 1
        )
        self.assertEqual(
            len(complete(bars, "NMS", pd.Timestamp("2026-12-15T22:00Z"))), 2
        )

    def test_pence(self):
        import pandas as pd
        from market import turnover

        d = pd.DataFrame(
            dict(Close=[100], Volume=[20]), index=pd.DatetimeIndex(["2026-12-15"])
        )
        with patch(
            "market.fx_series",
            return_value=(
                pd.Series(
                    [1.2, 2], index=pd.DatetimeIndex(["2026-12-14", "2026-12-15"])
                ),
                0.01,
            ),
        ):
            self.assertAlmostEqual(turnover(d, "GBp").iloc[0], 24)

    def test_offline(self):
        from antispam421 import notify

        with patch("requests.post") as send, patch.dict(
            os.environ, {"ENABLE_PUSH": "1", "GITHUB_REF": "refs/heads/development-5.0"}
        ):
            notify({}, [dict(symbol="X", message="test")])
            send.assert_not_called()

    def test_config(self):
        from config42 import load

        Path("config42.json").write_text('{"strategies":{"AB":{"tp":50}}}')
        with self.assertRaises(ValueError):
            load()

    def test_status(self):
        from hygiene433 import eligible

        save(
            "docs/universe.json",
            dict(symbols=["A", "B"], lifecycle={"A": {"status": "sospeso"}}),
        )
        self.assertEqual(eligible(["A", "B"]), ["B"])

    def test_failed_scan_145(self):
        import run

        p = Path("docs/data.json")
        save(p, dict(rows=[{"symbol": "A"}], history=[]))
        symbols = [str(i) for i in range(145)]
        with patch(
            "run.scan",
            return_value=([], [x + ": Yahoo metadata: 429" for x in symbols]),
        ), patch.dict(os.environ, {"SYMBOLS": ",".join(symbols)}):
            run.main()
        d = json.loads(p.read_text())
        self.assertEqual(d["deep_status"]["errors"], 145)
        self.assertEqual(d["rows"], [{"symbol": "A"}])
        self.assertFalse(json.loads(Path("docs/quarantine433.json").read_text()))

    def test_schedule_failure(self):
        import schedule42, subprocess

        save(
            "docs/data.json",
            dict(
                rows=[dict(symbol="X")],
                history=[],
                deep_status=dict(success=1, updated=t("10:00")),
            ),
        )
        with patch.dict(
            os.environ, dict(SCAN_EVENT="workflow_dispatch", SCAN_CRON="")
        ), patch(
            "schedule42.subprocess.run",
            return_value=subprocess.CompletedProcess("test", 1),
        ):
            schedule42.main()
        d = json.loads(Path("docs/data.json").read_text())
        self.assertEqual(d["deep_status"]["status"], "fallita")
        self.assertEqual(d["rows"][0]["symbol"], "X")
        self.assertTrue(d["job_errors"])
        self.assertTrue(d["next_scan"])

    def test_legacy_migration(self):
        from storage import archive
        import gzip

        old = json.loads((Path(__file__).parent / "docs/data.json").read_text())
        old.pop("experiment", None)
        p = Path("docs/data.json")
        p.write_text(json.dumps(old))
        before = json.loads(p.read_text())
        old["release"] = "5.0"
        old.pop("schema5", None)
        before.pop("schema5", None)
        before["release"] = "4.3.3"
        p.write_text(json.dumps(before))
        save(p, old)
        self.assertEqual(
            json.loads(
                gzip.decompress(
                    next(Path("archive/v5/legacy").rglob("*.gz")).read_bytes()
                )
            ),
            before,
        )
        self.assertEqual(json.loads(p.read_text())["paper"], before["paper"])

    def test_backoff(self):
        with patch("market.time.sleep") as wait:
            self.assertEqual(
                request("http", Mock(side_effect=[TimeoutError(), TimeoutError(), 3])),
                3,
            )
            self.assertEqual([x.args[0] for x in wait.call_args_list], [1, 2])

    def test_yahoo_ohlcv(self):
        import pandas as pd
        from engine import analyze

        bars = pd.DataFrame(
            dict(Open=[1.0], High=[1.0], Low=[1.0], Close=[float("nan")], Volume=[100]),
            index=pd.date_range("2026-12-15", periods=1),
        )
        with patch("identity.identify", return_value={"exchange_code": "NMS"}), patch(
            "market.Ticker"
        ) as tkr, patch("market.complete", return_value=bars):
            with self.assertRaisesRegex(ValueError, "Close"):
                analyze("ABC")

    def test_replay_different_timezones(self):
        a = bar("11:00", 20)
        a["time"] = "2026-12-15T12:00:00+01:00"
        state = replay(
            {},
            dict(X=[a, bar("10:00", 10)]),
            [dict(symbol="X", proposed=t("09:00"))],
            t("12:00"),
            DEFAULT,
        )
        self.assertEqual(state["books"]["A"]["closed"][0]["exit_time"], t("11:00"))

    def test_news_missing_blocks(self):
        from intelligence import enrich

        row = dict(
            symbol="ABC",
            date="2026-12-15",
            _events=[],
            _vector=[1] * 5,
            signal=True,
            score=100,
        )
        with patch("archive42.validate"), patch(
            "intelligence.compare", return_value=dict(sufficient=True, prob={"20": 90})
        ), patch(
            "intelligence.news",
            return_value=dict(status="unavailable", score=0, items=[]),
        ):
            self.assertFalse(enrich([row])[0]["qualified"])

    def test_swiss(self):
        from market import calendar

        self.assertEqual(calendar("EBS").name, "XSWX")

    def test_replay_recovered_unsafe(self):
        streams = dict(X=[dict(bar("10:00", 10), unsafe=True), bar("11:00", 12)])
        h = [dict(symbol="X", proposed=t("09:00"))]
        state = replay({}, streams, h, t("12:00"), DEFAULT)
        state = replay(state, dict(X=[bar("10:00", 10)]), h, t("12:00"), DEFAULT)
        self.assertEqual(state["books"]["A"]["closed"][0]["reason"], "Target")

    def test_book_invariant(self):
        with self.assertRaisesRegex(ValueError, "riconciliato"):
            save(
                "docs/data.json",
                dict(
                    history=[],
                    rows=[],
                    paper=dict(books=dict(A=dict(cash=100, value=99, open={}))),
                ),
            )

    def test_delayed_outbox(self):
        d = {"rows": [dict(symbol="X", qualified=True, date="2026-12-15")]}
        enqueue(
            d, [dict(symbol="X", kind="qualificato", date="2026-12-14", message="x")]
        )
        self.assertFalse(drain(d, Mock()))

    def test_replay_cutoff(self):
        h = [dict(symbol="X", proposed=t("09:00"))]
        s = replay(
            {}, dict(X=[bar("10:00", 10), bar("11:00", 15)]), h, t("12:00"), DEFAULT
        )
        earlier = replay(s, {}, h, t("10:10"), DEFAULT)
        self.assertFalse(earlier["books"]["A"]["closed"])
        self.assertIn("X", earlier["books"]["A"]["open"])

    def test_isolated_research(self):
        import pandas as pd
        from engine import features

        values = pd.Series(range(10, 31), dtype=float)
        d = pd.DataFrame(
            dict(Close=values, High=values + 1, Low=values - 1, Volume=100000)
        )
        observed = features(d).iloc[-1]
        self.assertAlmostEqual(observed.money_flow20, 0)
        self.assertAlmostEqual(observed.momentum20, 200)
        self.assertAlmostEqual(observed.rvol, 1)
