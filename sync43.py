from datetime import datetime, timedelta, timezone
import math


def instant(value):
    t = datetime.fromisoformat(value)
    if not t.tzinfo:
        raise ValueError("Timestamp senza fuso")
    return t.astimezone(timezone.utc)


def mark(h, price, end, session, source, interval):
    price = float(price)
    if not math.isfinite(price) or price <= 0 or not h.get("price"):
        return False
    old = h.get("latest_intraday_time") or h.get("quote_time")
    if end <= instant(h["proposed"]) or session < h.get("latest_date", ""):
        return False
    if old and end <= instant(old):
        return False
    if not old and h.get("price_source") == "daily" and session == h.get("latest_date"):
        return False
    ret = 100 * (price / h["price"] - 1)
    h.update(
        latest=price,
        performance=ret,
        technical_return=ret,
        latest_date=session,
        latest_intraday_time=end.isoformat(),
        price_source=source,
        peak=max(h.get("peak") or 0, ret),
        trough=min(h.get("trough") or 0, ret),
        stale=False,
        quote=dict(
            time=end.isoformat(),
            source=source,
            market=h.get("exchange"),
            currency=h.get("currency"),
            interval=interval,
            closed=True,
        ),
    )
    for k in ("signal", "executable"):
        if h.get(k + "_price"):
            h[k + "_return"] = 100 * (price / h[k + "_price"] - 1)
    return True


def sync_history(data):
    for h in data.get("history", []):
        q = data.get("intraday", {}).get(h["symbol"])
        if not q or q.get("stale") or h.get("split_blocked"):
            continue
        try:
            if q.get("split_checked") is False or any(
                day > h.get("date", h["proposed"][:10])
                for day in q.get("split_dates", [])
            ):
                continue
            end = (
                instant(q["end"])
                if q.get("end")
                else instant(q["timestamp"]) + timedelta(hours=1)
            )
            mark(
                h,
                q["price"],
                end,
                q["timestamp"][:10],
                "intraday",
                q.get("interval", "1h"),
            )
        except (ValueError, TypeError, KeyError):
            continue
    return data


def sync_portfolio_history(data, streams):
    for h in data.get("history", []):
        if h.get("split_blocked"):
            continue
        for q in sorted(streams.get(h["symbol"], []), key=lambda q: q["time"]):
            if q.get("unsafe") or any(day > h["date"] for day in q.get("splits", {})):
                continue
            if (
                q.get("start")
                and instant(q["start"]) >= instant(h["proposed"])
                and q.get("open_raw")
                and not h.get("executable_price")
            ):
                h.update(executable_price=q["open_raw"], executable_at=q["start"])
            mark(h, q["raw"], instant(q["time"]), q["session"], "portfolio_5m", "5m")
    return data
