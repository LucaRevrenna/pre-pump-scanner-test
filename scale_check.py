"""Offline simulations on temporary copies only."""

from contextlib import chdir
from pathlib import Path
import tempfile, random, json, time, resource, datetime as dt, gzip, os
from unittest.mock import patch
import pandas as pd
import broad, portfolio
from config42 import DEFAULT
from storage import archive

ROOT = Path(__file__).resolve().parent


def universe():
    symbols = json.loads((ROOT / "docs/universe.json").read_text())["symbols"]
    template = pd.DataFrame(
        dict(Open=10, Close=10, Low=9, High=11, Volume=100000),
        index=pd.bdate_range("2026-01-01", periods=60),
    )

    def batch(names):
        return pd.concat({s: template for s in names}, axis=1)

    start = time.monotonic()
    with tempfile.TemporaryDirectory() as tmp, chdir(tmp), patch.dict(
        os.environ, SHARDS="4", SCANNER_CHECKPOINT="0"
    ), patch("market.batch_history", batch), patch("broad.time.sleep"):
        Path("docs").mkdir()
        Path("docs/universe.json").write_text(json.dumps(dict(symbols=symbols)))
        for i in range(4):
            os.environ["SHARD"] = str(i)
            broad.main()
        parts = json.loads(Path("docs/candidates.json").read_text())["parts"]
        assert not any(p["errors"] for p in parts.values())
        covered = [s for p in parts.values() for s in p["covered_symbols"]]
        from hygiene433 import eligible

        assert sorted(covered) == sorted(eligible(symbols))
        print(
            "offline",
            len(covered),
            time.monotonic() - start,
            resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            flush=True,
        )


def growth():
    rng = random.Random(52)
    with tempfile.TemporaryDirectory() as tmp, chdir(tmp):
        ledger = dict(bars={}, rules={})
        for i, date in enumerate(pd.bdate_range("2025-01-01", periods=252), 1):
            for j in range(78):
                t = (date + dt.timedelta(hours=14, minutes=5 * j)).isoformat()
                ledger["bars"][t] = {
                    str(k): dict(
                        time=t,
                        eur=rng.random() * 10,
                        raw=rng.random() * 10,
                        fx=0.9,
                        rvol=rng.random(),
                        high_eur=11,
                        low_eur=8,
                        session=str(date.date()),
                    )
                    for k in range(20)
                }
                ledger["rules"][t] = DEFAULT
            for j in range(3):
                archive(
                    "scans",
                    [
                        dict(
                            symbol=str(k),
                            price=rng.random(),
                            score=rng.random() * 100,
                            date=str(date.date()),
                        )
                        for k in range(145)
                    ],
                )
            if i in (21, 63, 126, 252):
                state = dict(ledger=ledger)
                portfolio.persist_ledger(state)
                portfolio.load_ledger(state)
                assert state["ledger"] == ledger
                files = list(Path("archive").rglob("*.gz"))
                print(
                    "months",
                    i // 21,
                    "bytes",
                    sum(p.stat().st_size for p in files),
                    "files",
                    len(files),
                    "bars",
                    i * 78 * 20,
                    flush=True,
                )


if __name__ == "__main__":
    growth()
    universe()
