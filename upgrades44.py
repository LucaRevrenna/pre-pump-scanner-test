"""Historical FX and conservative corporate action reconciliation."""

import math
from fractions import Fraction
from datetime import date


def historical_rate(series, stamp, scale=1):
    # Daily FX bars are usable only after their full day has elapsed.
    eligible = series[series.index.date < stamp.date()].dropna()
    if eligible.empty or (stamp.date() - eligible.index[-1].date()).days > 5:
        raise ValueError("Cambio storico assente")
    rate = float(eligible.iloc[-1]) * scale
    if not math.isfinite(rate) or rate <= 0:
        raise ValueError("Cambio non valido")
    return rate


def reconcile_split(p, q):
    if p.get("status", "").startswith("Quarantena cambio"):
        return False
    stamp = q.get("session") or q["time"][:10]
    previous = p.get("last_session") or p.get("last_time", p["time"])[:10]
    try:
        for day in q.get("splits", {}):
            date.fromisoformat(day)
        ratios = {
            day: float(v) for day, v in q.get("splits", {}).items() if day <= stamp
        }
    except (ValueError, TypeError):
        return False
    if any(
        not math.isfinite(v) or v <= 0 or p.get("applied_splits", {}).get(day, v) != v
        for day, v in ratios.items()
    ):
        return False
    events = {
        d: float(v)
        for d, v in q.get("splits", {}).items()
        if previous < d <= stamp and d not in p.get("applied_splits", {})
    }
    if not events:
        return not p.get("status", "").startswith("Quarantena split")
    if q.get("gap") or q.get("unsafe"):
        return False
    # Require explicit per-event evidence when a series spans multiple actions.
    if len(events) > 1 or stamp not in events:
        for day, ratio in events.items():
            basis = q.get("split_basis", {}).get(day, {})
            prior, opening = basis.get("previous"), basis.get("open")
            if (
                not prior
                or not opening
                or not 0.8 <= opening * ratio / prior <= 1.2
                or 0.8 <= opening / prior <= 1.2
            ):
                return False
    factor = math.prod(events.values())
    # Compare frozen prior raw mark with new raw opening price. Never assume Yahoo basis.
    old = p.get("last_raw")
    new = q.get("open_raw")
    if (
        not old
        or not new
        or not 0.8 <= new * factor / old <= 1.2
        or 0.8 <= new / old <= 1.2
    ):
        return False
    quantity = Fraction(str(p["qty"])) * math.prod(
        Fraction(str(v)) for v in events.values()
    )
    if (
        not 0 < quantity < 10**308
        or float(quantity) == 0
        or not math.isfinite(factor)
        or factor <= 0
    ):
        return False
    p["qty"] = float(quantity)
    p["fractional_qty"] = float(quantity % 1)
    if len(events) > 1 or stamp not in events:
        p["reliability"] = "Rettifiche multiple, intervallo incompleto"
    for k in ("entry", "last", "peak", "trough", "entry_raw", "last_raw"):
        if p.get(k) is not None:
            p[k] /= factor
    p.setdefault("applied_splits", {}).update(events)
    return True


def split_evidence(daily):
    """Only observed adjacent quotes. Restated series cannot prove raw prices."""
    evidence = {}
    if "Stock Splits" not in daily:
        return evidence
    for i, ratio in enumerate(daily["Stock Splits"]):
        if not i or not ratio:
            continue
        previous, opening = float(daily.Close.iloc[i - 1]), float(daily.Open.iloc[i])
        if all(math.isfinite(x) and x > 0 for x in (previous, opening)):
            evidence[str(daily.index[i].date())] = {
                "previous": previous,
                "open": opening,
            }
    return evidence
