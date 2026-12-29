"""Separate prospective recovery watch, based only on completed OHLCV bars.

No signals, trades, notifications or provider calls. The broad job supplies
verified identity, calendar-complete bars and the existing EUR turnover.
"""
from datetime import datetime, timedelta, timezone
from math import isfinite
from copy import deepcopy

MIN_PRIOR = 40
MAX_PRIOR = 60
WATCH_SESSIONS = 10
RETAIN_DAYS = 45


def stamp(value):
    try:
        dt = datetime.fromisoformat(value)
        return dt if dt.tzinfo else None
    except (TypeError, ValueError):
        return None


def number(value):
    try:
        result = float(value)
        return result if isfinite(result) else None
    except (ValueError, TypeError, OverflowError):
        return None


def pct(price, base):
    return round(100 * (price / base - 1), 4)


def prepare(previous, now):
    """Retain recent observations; mark unrefreshed active records stale."""
    when = stamp(now)
    out = {}
    for symbol, record in previous.items():
        first = stamp(record.get("first", {}).get("observed_at"))
        if not first or not when or not timedelta(0) <= when-first <= timedelta(days=RETAIN_DAYS):
            continue
        r = deepcopy(record)
        if r.get("status") == "active":
            r["stale"] = True
        out[symbol] = r
    return out


def new_watch(symbol, bars, bad, meta, turnover, observed, started):
    """A first observation, never backdated. Latest closed bar only."""
    now, origin = stamp(observed), stamp(started)
    if not now or not origin or now < origin or len(bars) < MIN_PRIOR + 1:
        return None
    if not meta.get("classification_verified") or meta.get("instrument_status") != "attivo":
        return None
    if meta.get("symbol_key") != symbol or not meta.get("exchange_code") or not meta.get("currency"):
        return None
    window = bars.iloc[-(MAX_PRIOR + 1):]
    if bad.reindex(window.index).fillna(True).any() or (window.Volume <= 0).any():
        return None
    if window.index[-1].date() < origin.date():
        return None
    c = window.Close
    prior = c.iloc[:-1]
    # The low predates the bounce; peak must precede the low.
    trough = prior.iloc[-10:].idxmin()
    before = prior.loc[prior.index < trough]
    if before.empty:
        return None
    peak = float(before.max())
    low = float(prior.loc[trough])
    price = float(c.iloc[-1])
    mean_volume = number(window.Volume.iloc[-21:-1].mean())
    turnover = number(turnover)
    if not mean_volume or mean_volume <= 0 or turnover is None or turnover < 100000:
        return None
    if not all(isfinite(x) and x > 0 for x in (peak, low, price)):
        return None
    rvol = float(window.Volume.iloc[-1]) / mean_volume
    drop = pct(low, peak)
    rebound = pct(price, low)
    change = pct(price, float(prior.iloc[-1]))
    # Thresholds are hypotheses for research, not calibrated probabilities.
    if not isfinite(rvol) or not (drop <= -20 and 5 <= rebound <= 25
                                  and 3 <= change <= 15 and rvol >= 1.5):
        return None
    day = str(window.index[-1].date())
    first = dict(observed_at=observed, date=day, price=price,
                 drawdown_pct=drop, rebound_pct=rebound, change_pct=change,
                 rvol=round(rvol, 3), turnover_eur=round(turnover, 2),
                 prior_sessions=len(prior), trough_date=str(trough.date()))
    return dict(symbol=symbol, name=meta.get("name") or symbol,
                currency=meta["currency"], exchange_code=meta["exchange_code"],
                sector=meta.get("sector"), industry=meta.get("industry"),
                status="active", stale=False, first=first,
                latest=dict(date=day, price=price, observed_at=observed,
                            sessions=0, return_pct=0.0, peak_pct=0.0, trough_pct=0.0),
                horizons={})


def advance(record, bars, bad, observed):
    """Follow subsequent closes, preserving first observation and matured horizons."""
    r = deepcopy(record)
    if r.get("status") != "active":
        return r
    start = r["first"]
    if not stamp(observed) or stamp(observed) < stamp(start["observed_at"]):
        return r
    offset = next((i for i, t in enumerate(bars.index)
                   if str(t.date()) == start["date"]), None)
    if offset is None:
        r["stale"] = True
        return r
    path = bars.iloc[offset:offset + WATCH_SESSIONS + 1]
    if (bad.reindex(path.index).fillna(True).any() or
        abs(float(path.Close.iloc[0]) / start["price"] - 1) > 1e-6):
        r.update(status="blocked", stale=True, reason="Split, anomalia o prezzo iniziale revisionato")
        return r
    if (path.Volume <= 0).any():
        r["stale"] = True
        return r
    sessions = len(path) - 1
    if sessions < r["latest"]["sessions"]:
        r["stale"] = True
        return r
    prices = path.Close
    r["latest"] = dict(date=str(path.index[-1].date()), price=float(prices.iloc[-1]),
                       observed_at=observed, sessions=sessions,
                       return_pct=pct(float(prices.iloc[-1]), start["price"]),
                       peak_pct=pct(float(prices.max()), start["price"]),
                       trough_pct=pct(float(prices.min()), start["price"]))
    for h in (5, 10):
        if sessions >= h:
            r["horizons"].setdefault(str(h), dict(date=str(path.index[h].date()),
                observed_at=observed, return_pct=pct(float(prices.iloc[h]), start["price"])))
    r.update(stale=False, status="completed" if sessions == WATCH_SESSIONS else "active")
    return r


def overview(parts, now):
    """Only materialize research from completed broad parts; no historical replay."""
    records, covered, updated = {}, 0, []
    when = stamp(now)
    for part in parts.values():
        if "recoveries55" not in part:
            continue
        covered += 1
        if stamp(part.get("updated")):
            updated.append(part["updated"])
        for symbol, r in part["recoveries55"].items():
            first = stamp(r.get("first", {}).get("observed_at"))
            if not first or not when or not timedelta(0) <= when-first <= timedelta(days=RETAIN_DAYS):
                continue
            if symbol in records and records[symbol]["first"]["observed_at"] >= r["first"]["observed_at"]:
                continue
            view = deepcopy(r)
            last = stamp(r.get("latest", {}).get("observed_at"))
            if view.get("status") == "active" and (not last or when-last > timedelta(days=4)):
                view["stale"] = True
            records[symbol] = view
    return dict(version=1, updated=max(updated, default=None), blocks=covered, total_blocks=len(parts),
                records=records, active=sum(r["status"] == "active" and not r["stale"] for r in records.values()),
                completed=sum(r["status"] == "completed" for r in records.values()))
