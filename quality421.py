"""Conservative OHLC validation. Suspicious moves require independent verification."""

import numpy as np
import pandas as pd

VERSION = 421


def checked(d):
    if d.empty:
        raise ValueError("Dati assenti")
    d = d.sort_index().copy()
    if d.index.has_duplicates:
        raise ValueError("Date duplicate")
    cols = ["Open", "High", "Low", "Close", "Volume"]
    x = d[cols].apply(pd.to_numeric, errors="coerce")
    valid = (
        np.isfinite(x).all(axis=1)
        & (x.iloc[:, :4] > 0).all(axis=1)
        & (x.Volume >= 0)
        & (x.High >= x[["Open", "Close", "Low"]].max(axis=1))
        & (x.Low <= x[["Open", "Close", "High"]].min(axis=1))
    )
    if not valid.all():
        raise ValueError(f"OHLCV non valido {x.index[~valid][0]}")
    d[cols] = x
    ratio = x.Close / x.Close.shift()
    split = d.get("Stock Splits", pd.Series(0, index=d.index)).fillna(0).ne(0)
    bad = (ratio > 1.8) | (ratio < 0.55) | split
    return d, bad


def surge(d, liquidity=None):
    d, bad = checked(d)
    if len(d) < 21:
        return None
    ret = float((d.Close.iloc[-1] / d.Close.iloc[-21] - 1) * 100)
    if ret < 50:
        return None
    reason = (
        "Movimento estremo o split da verificare"
        if bad.iloc[-21:].any() or ret > 500
        else (
            "Liquidita insufficiente"
            if (liquidity if liquidity is not None else d.Close * d.Volume)
            .iloc[-21:]
            .median()
            < 100000
            else None
        )
    )
    return {
        "date": str(d.index[-1].date()),
        "start": str(d.index[-21].date()),
        "return": ret,
        "start_price": float(d.Close.iloc[-21]),
        "end_price": float(d.Close.iloc[-1]),
        "closes": {str(t.date()): float(v) for t, v in d.Close.iloc[-21:].items()},
        "window_high": float(d.High.iloc[-21:].max()),
        "window_low": float(d.Low.iloc[-21:].min()),
        "quality_version": VERSION,
        "quality_status": "quarantine" if reason else "screened",
        "reason": reason,
    }


def checked_recent(d):
    # Keep only the contiguous valid suffix; never bridge missing bars.
    if d.empty or d.index.has_duplicates:
        return checked(d)
    d = d.sort_index()
    x = d[["Open", "High", "Low", "Close", "Volume"]].apply(
        pd.to_numeric, errors="coerce"
    )
    valid = (
        np.isfinite(x).all(axis=1)
        & (x.iloc[:, :4] > 0).all(axis=1)
        & (x.Volume >= 0)
        & (x.High >= x[["Open", "Close", "Low"]].max(axis=1))
        & (x.Low <= x[["Open", "Close", "High"]].min(axis=1))
    )
    invalid = np.flatnonzero(~valid.to_numpy())
    if len(invalid):
        d = d.iloc[invalid[-1] + 1 :]
    if len(d) < 40:
        raise ValueError("OHLCV: meno di 40 barre valide consecutive")
    return checked(d)
