"""Prospective research only: candidates rejected solely by the score gate.

No entries, orders, alerts, threshold changes or reconstructed observations.
Returns are indicative local-currency close-to-close observations, not fills.
"""
from datetime import timedelta
from copy import deepcopy
from missed54 import finite, timestamp


def valid_row(r, at):
    q = r.get("quote") or {}
    qt = timestamp(r.get("quote_time"))
    price = finite(r.get("price"))
    return (r.get("classification_verified") is True
            and r.get("instrument_status") == "attivo"
            and bool(r.get("symbol_key") and r.get("currency") and r.get("exchange_code"))
            and q.get("closed") is True and q.get("interval") == "1d"
            and q.get("currency") == r["currency"]
            and q.get("market") == r["exchange_code"]
            and timestamp(q.get("time")) == qt
            and qt is not None and timedelta(0) <= at - qt <= timedelta(days=4)
            and price is not None and price > 0)


def eligible(r):
    score, rvol, turnover = (finite(r.get(k)) for k in ("score", "rvol", "turnover_eur"))
    return (r.get("qualified") is False and r.get("signal") is True
            and r.get("qualification_reasons") == ["Score inferiore a 60"]
            and score is not None and 50 <= score < 60
            and rvol is not None and rvol >= 3
            and turnover is not None and turnover >= 100000)


def observe(data, rows, now):
    at = timestamp(now)
    if at is None:
        raise ValueError("orario scansione assente")
    state = deepcopy(data.get("monitor", {}).get("near561", {"records": {}}))
    records = state["records"]
    added = []
    for r in rows:
        if not valid_row(r, at):
            continue
        key = "|".join((r["symbol_key"],r["exchange_code"],r["currency"]))
        quote = timestamp(r["quote_time"])
        price = float(r["price"])
        old = records.get(key)
        if old is not None:
            first = old["first"]
            if at - timestamp(first["observed"]) > timedelta(days=45):
                continue  # never restart a cohort silently
            if (quote > timestamp(first["observed"])
                    and quote > timestamp(old.get("latest", first)["quote_at"])):
                prev = old.get("latest", first)
                if old.get("quarantine") or not .55 <= price/prev["price"] <= 1.8:
                    old["quarantine"] = True
                else:
                    old["latest"] = dict(quote_at=quote.isoformat(), price=price,
                                         observed=at.isoformat(),
                                         return_pct=100*(price/first["price"]-1))
            continue
        if eligible(r):
            new = dict(symbol=r["symbol"], name=r.get("name") or r["symbol"],
                       currency=r["currency"], first=dict(observed=at.isoformat(),
                       quote_at=quote.isoformat(), price=price, score=float(r["score"]),
                       rvol=float(r["rvol"]), turnover_eur=float(r["turnover_eur"])))
            records[key] = new
            added.append(new)
    # Records remain accessible in the export; only recent cohorts rendered.
    state.update(updated=at.isoformat(), status="aggiornato", schema=1)
    data.setdefault("monitor", {})["near561"] = state
    return added
