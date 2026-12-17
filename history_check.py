"""One real EUR series. Synthetic entry requests, no live trades."""

import os, tempfile, json
from contextlib import chdir
from unittest.mock import patch


def main():
    with tempfile.TemporaryDirectory() as root, chdir(root), patch.dict(
        os.environ, XDG_CACHE_HOME=root
    ):
        import market, portfolio
        from config42 import DEFAULT
        from quality421 import checked

        frame, bad = checked(
            market.Ticker("ENI.MI").history(
                period="1mo", interval="5m", auto_adjust=False
            )
        )
        import pandas as pd

        frame = frame.loc[
            frame.index + pd.Timedelta(minutes=5) <= pd.Timestamp.now(tz="UTC")
        ]
        rv = frame.Volume / frame.Volume.shift().rolling(20).mean()
        start = next(
            i
            for i in range(21, len(frame) - 3)
            if rv.iloc[i] >= 3
            and abs(frame.Close.iloc[i + 1] / frame.Close.iloc[i] - 1) < 0.01
        )
        dates = sorted({str(i.date()) for i in frame.index[start:]})
        assert len(dates) >= 3
        bars = []
        for t, r in frame.iloc[start:].iterrows():
            day = str(t.date())
            bars.append(
                dict(
                    session=day,
                    regular=True,
                    start=t.tz_convert("UTC").isoformat(),
                    time=(t + pd.Timedelta(minutes=5)).tz_convert("UTC").isoformat(),
                    dates=[x for x in dates if x <= day],
                    currency="EUR",
                    fx=1,
                    raw=r.Close,
                    eur=r.Close,
                    open_eur=r.Open,
                    high_eur=r.High,
                    low_eur=r.Low,
                    rvol=float(rv.loc[t]) if pd.notna(rv.loc[t]) else None,
                    unsafe=bool(bad.loc[t]),
                )
            )
        signals = [
            dict(
                symbol="ENI.MI",
                session=dates[0],
                proposed=(frame.index[start] - pd.Timedelta(minutes=n))
                .tz_convert("UTC")
                .isoformat(),
                entry=bars[0]["eur"] * 0.99,
                postmarket=bool(n),
            )
            for n in (1, 0)
        ]

        def run(state, rows):
            return portfolio.replay(
                state, {"ENI.MI": rows}, signals, rows[-1]["time"], DEFAULT
            )

        full = run({}, bars)
        half = run({}, bars[: len(bars) // 2])
        portfolio.persist_ledger(half)
        portfolio.load_ledger(half)
        assert run(half, bars[len(bars) // 2 :])["books"] == full["books"]
        counts = {
            k: len(b["open"]) + len(b["closed"]) for k, b in full["books"].items()
        }
        print(dates[0], dates[-1], len(dates), len(bars), counts)
        assert len(counts) == 11 and all(counts.values())


if __name__ == "__main__":
    main()
