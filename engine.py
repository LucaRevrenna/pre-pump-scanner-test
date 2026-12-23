import pandas as pd
import numpy as np
import market as yf
import requests, os, json
from pathlib import Path
from quality421 import checked_recent, VERSION

DEFAULT = "FAMI, GME, AMC, KOSS, SNDL, BBAI, LUNR, OPEN, PLUG, BNGO, GNS, MULN, TTOO, ATER, NIO, 4DS.AX, DUG.AX, PLS.AX, 9984.T, 0700.HK, 9866.HK, 1211.HK, 1COV.DE, VNA.DE, NEL.OL, ITM.L, CWR.L, AFC.L, EOSE, QS, RGTI, QBTS, IONQ, SLS, ATOS, SAVA, ABCL, HUT, BITF, HIVE, HIVE.V, NUMI.TO, ACB.TO, TLRY, TIS.MI, GIG.MI, CY4.MI, SFT.MI, ALHGR.PA, ALNOV.PA, ALATA.PA"


def features(d):
    c = d.Close
    v = d.Volume
    baseline = v.shift().rolling(20).mean()
    relative = v.div(baseline.where(baseline > 0))
    r = c.pct_change()
    obv = (np.sign(c.diff()) * v).fillna(0).cumsum()
    delta = c.diff()
    up = delta.clip(lower=0).rolling(14).mean()
    dn = -delta.clip(upper=0).rolling(14).mean()
    return pd.DataFrame(
        {
            "price": c,
            "rvol": relative.where(np.isfinite(relative)),
            "change": r * 100,
            "week": c.pct_change(5) * 100,
            "turnover": c * v,
            "momentum20": c.pct_change(20) * 100,
            "money_flow20": (
                ((2 * c - d.High - d.Low) / (d.High - d.Low).replace(0, np.nan)) * v
            )
            .rolling(20)
            .sum()
            / v.rolling(20).sum().replace(0, np.nan),
            "obv": obv.diff(5),
            "rsi": (100 - 100 / (1 + up / dn.replace(0, np.nan)))
            .mask((dn == 0) & (up > 0), 100)
            .mask((dn == 0) & (up == 0), 50),
            "compression": (c.rolling(10).std() / c.rolling(20).std()),
            "entry": d.High.shift().rolling(10).max(),
            "low": d.Low.shift().rolling(5).min(),
        }
    )


def mask(f, rv=3, change=12):
    return (
        (f.rvol >= rv)
        & (f.change.between(-5, change))
        & (f.week.between(-20, 25))
        & (f.turnover >= 100000)
        & (f.price > 0)
    )


def analyze(symbol, rv=3, change=12):
    ticker = yf.Ticker(symbol)
    from identity import identify

    identity = identify(symbol)
    d = ticker.history(period="15y", auto_adjust=False, actions=True)
    d = yf.complete(d, identity["exchange_code"])
    missing = d.iloc[-1][["Open", "High", "Low", "Close", "Volume"]].isna()
    if missing.any():
        raise ValueError(
            f"OHLCV {d.index[-1].date()}: dati assenti {', '.join(missing.index[missing])}"
        )
    d, quality_bad = checked_recent(d)
    latest = float(d.Close.iloc[-1])
    latest_date = str(d.index[-1].date())
    if len(d) < 40:
        raise ValueError("Storico insufficiente")
    # remove windows around splits; raw prices used for actual levels
    f = features(d)
    if not np.isfinite(f.rvol.iloc[-1]):
        raise ValueError(
            "RVOL non definito: verificare i volumi delle 20 sedute precedenti"
        )
    f["turnover"] = yf.turnover(d, identity["currency"])
    split = d.get("Stock Splits", pd.Series(0, index=d.index)).ne(0)
    bad = quality_bad.reindex(d.index).rolling(21, min_periods=1).max().astype(bool)
    m = mask(f, rv, change) & ~bad
    a = f.iloc[-1]
    score = (
        min(25, max(0, a.rvol) * 4)
        + (20 if -2 <= a.change <= 8 else 0)
        + (20 if a.obv > 0 else 0)
        + (20 if a.compression < 0.8 else 0)
        + (15 if 40 <= a.rsi <= 70 else 0)
    )
    from intelligence import vector

    events = []
    samples = []
    last_pool = -100
    start_pool = d.index.searchsorted(d.index[-1] - pd.DateOffset(years=5)) + 21
    last = -100
    timing = {str(t): [] for t in [10, 20, 50, 100, 500, 1000]}
    for i in range(21, len(d) - 90):
        if not m.iloc[i] or quality_bad.iloc[i + 1 : i + 91].any():
            continue
        individual = i - last >= 90
        aggregate = i >= start_pool and i - last_pool >= 90
        if not (individual or aggregate):
            continue
        if individual:
            last = i
        if aggregate:
            last_pool = i
        base = d.Open.iloc[i + 1]
        future = d.High.iloc[i + 1 : i + 91] / base - 1
        if base <= 0:
            continue

        for t in timing if individual else ():
            ix = np.flatnonzero(future.values >= int(t) / 100)
            if len(ix):
                timing[t].append(int(ix[0] + 1))
        vec = vector(f.iloc[i])
        if aggregate and np.isfinite(vec).all():
            events.append(
                dict(
                    origin="financial-v5",
                    quality_version=VERSION,
                    symbol=symbol,
                    date=str(d.index[i].date()),
                    end=str(d.index[i + 90].date()),
                    v=vec,
                    down={
                        str(t): next(
                            (
                                int(j + 1)
                                for j in np.flatnonzero(
                                    (d.Low.iloc[i + 1 : i + 91] / base - 1).values
                                    <= -t / 100
                                )
                            ),
                            None,
                        )
                        for t in [10, 20, 30, 50]
                    },
                    hits={
                        str(t): next(
                            (
                                int(j + 1)
                                for j in np.flatnonzero(future.values >= t / 100)
                            ),
                            None,
                        )
                        for t in [10, 20, 50, 100, 500, 1000]
                    },
                )
            )
        if not individual:
            continue
        hits = np.flatnonzero(future.values >= 0.5)
        samples.append((float(future.max()), int(hits[0] + 1) if len(hits) else None))
    n = len(samples)
    probs = {
        str(t): (
            round(100 * sum(x[0] >= t / 100 for x in samples) / n, 1)
            if n >= 30 and (t < 500 or len(timing[str(t)]) >= 10)
            else None
        )
        for t in [20, 50, 100, 500, 1000]
    }
    times = [x[1] for x in samples if x[1] is not None]
    return dict(
        quality_version=VERSION,
        quote_time=yf.close_for(d.index[-1], identity["exchange_code"]).isoformat(),
        turnover_eur=float(a.turnover),
        experimental_features={
            "momentum20": float(a.momentum20),
            "money_flow20": float(a.money_flow20),
        },
        quote={
            "time": yf.close_for(d.index[-1], identity["exchange_code"]).isoformat(),
            "source": "Yahoo Finance",
            "market": identity["exchange_code"],
            "interval": "1d",
            "currency": identity["currency"],
            "closed": True,
        },
        latest_price=latest,
        latest_price_date=latest_date,
        _events=events,
        _vector=vector(a),
        **identity,
        horizon=90,
        timing={
            t: float(np.median(v)) if n >= 30 and len(v) >= 10 else None
            for t, v in timing.items()
        },
        onset_range=(
            [float(x) for x in np.percentile(timing["10"], [25, 75])]
            if n >= 30 and len(timing["10"]) >= 10
            else None
        ),
        symbol=symbol,
        date=str(d.index[-1].date()),
        price=float(a.price),
        week=float(a.week),
        rvol=float(a.rvol),
        change=float(a.change),
        score=round(score),
        signal=bool(m.iloc[-1]),
        entry=float(a.entry),
        low=float(a.low),
        n=n,
        prob=probs,
        days=float(np.median(times)) if n >= 30 and len(times) >= 10 else None,
        obv=bool(a.obv > 0),
        compression=float(a.compression),
        rsi=float(a.rsi),
    )


def scan(symbols, rv=3, change=12):
    rows = []
    errors = []
    for s in symbols:
        try:
            rows.append(analyze(s, rv, change))
        except Exception as e:
            errors.append(f"{s}: {e}")
    from intelligence import enrich

    return (enrich(rows) if rows else []), errors
