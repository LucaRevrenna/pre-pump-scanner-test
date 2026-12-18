from storage import save
import json, os, datetime, math
from pathlib import Path
import market as yf
from identity import identify
from quality421 import checked
from antispam421 import enqueue
from sync43 import sync_history


from dayzero import after
import pandas as pd


def latest(frame, code, now, data):
    cal = yf.calendar(code)
    now = pd.Timestamp(now)
    local = now.tz_convert(cal.tz)
    opened = bool(cal.is_open_on_minute(now.floor("min"), ignore_breaks=False))
    if opened and now >= cal.session_close(local.date()):
        opened = False
    detail = {
        "market": "aperto" if opened else "mercato chiuso",
        "status": "dati non disponibili",
    }
    if frame.empty:
        return detail, None
    frame = frame.sort_index()
    frame.index = frame.index.tz_convert(cal.tz)
    delta = pd.Timedelta(minutes=5)
    frame = frame[frame.index + delta <= now]
    if frame.empty:
        return detail, None
    day = cal.date_to_session(local.date(), direction="previous")
    if now < cal.session_open(day) + delta:
        day = cal.previous_session(day)
    frame = frame[
        (frame.index >= cal.session_open(day))
        & (frame.index + delta <= cal.session_close(day))
    ]
    if frame.empty:
        return detail, None
    if frame.Volume.iloc[-1] == 0:
        detail["ignored"] = "ultima barra senza scambi"
        frame = frame.iloc[:-1]
        if frame.empty:
            return detail, None
    t = frame.index[-1]
    end = t + delta
    detail["end"] = end.isoformat()
    detail["age_minutes"] = round((now - end).total_seconds() / 60, 1)
    if not after(data, t):
        detail["status"] = "analisi non necessaria"
        detail["reason"] = "precedente al Giorno Zero"
        return detail, None
    if (
        not cal.is_open_on_minute(t.floor("min"))
        or (
            not opened
            and cal.session_close(day) - end > pd.Timedelta(minutes=15)
            and now >= cal.session_close(day)
        )
        or (
            opened
            and (now - end > pd.Timedelta(minutes=20) or t.date() != local.date())
        )
    ):
        detail["reason"] = "barra fuori seduta o obsoleta"
        return detail, None
    frame, bad = checked(frame.tail(3))
    if bad.iloc[-2:].any() or frame.Volume.iloc[-1] <= 0:
        return detail, None
    detail["status"] = "analisi riuscita"
    return detail, dict(
        price=float(frame.Close.iloc[-1]),
        interval="5m",
        closed=True,
        source="Yahoo Finance",
        timestamp=t.isoformat(),
        end=end.isoformat(),
        pump=False,
        split_checked=False,
    )


def hour_volume(frame, stamp):
    # Rebuild only complete regular hours with all 12 constituent bars.
    idx = pd.date_range(stamp, periods=12, freq="5min")
    if not frame.index.is_unique or not idx.isin(frame.index).all():
        return None
    d, bad = checked(frame.loc[idx])
    if bad.any():
        return None
    return float(d.Volume.sum())


def reference_volume(d, frame):
    slot = d.index[-1]
    prior = (
        d.Volume[(d.index.hour == slot.hour) & (d.index.minute == slot.minute)]
        .iloc[:-1]
        .tail(10)
    )
    if len(prior) < 5:
        return None, "campione insufficiente"
    if (prior > 0).all():
        return prior.mean(), "1h"
    rebuilt = [hour_volume(frame, t) for t in prior.index]
    values = [x for x in rebuilt if x and x > 0]
    return (sum(values) / len(values) if len(values) >= 5 else None), "5m × 12"


def main():
    p = Path("docs/data.json")
    data = json.loads(p.read_text())
    rows = data.get("rows", [])
    symbols = {r["symbol"] for r in rows[:30]}
    symbols.update(
        w["symbol"]
        for book in data.get("paper", {}).get("waiting", {}).values()
        for w in book.values()
    )
    symbols.update(
        s
        for b in data.get("paper", {}).get("books", {}).values()
        for s in b.get("open", {})
    )
    symbols.update(
        x.strip() for x in os.getenv("FAVORITES", "").split(",") if x.strip()
    )
    symbols.update(
        h["symbol"] for h in data.get("history", [])[-30:] if h.get("symbol")
    )
    alerts = data.get("intraday_alerts", {})
    snapshots = {}
    skipped = {}
    errors = []
    details = {}

    candidates_alert = []
    for s in sorted(symbols):
        try:
            identity = identify(s)
            code = identity["exchange_code"]
            now = datetime.datetime.now(datetime.timezone.utc)
            frame = yf.Ticker(s).history(period="1mo", interval="5m", auto_adjust=False)
            detail, q = latest(frame, code, now, data)
            details[s] = detail
            if q is None:
                skipped[s] = detail["status"]
                continue
            snapshots[s] = {**identity, **q}
            hs = [h for h in data.get("history", []) if h["symbol"] == s]
            if hs:
                daily = yf.Ticker(s).history(
                    start=min(h["date"] for h in hs), auto_adjust=False, actions=True
                )
                if not daily.empty and "Stock Splits" in daily:
                    snapshots[s]["split_checked"] = True
                    snapshots[s]["split_dates"] = [
                        str(i.date()) for i, v in daily["Stock Splits"].items() if v
                    ]
            if detail["market"] != "aperto":
                detail["hourly"] = "mercato chiuso"
                continue
            # Keep the calibrated hourly trigger separate from the five-minute quote.
            d = yf.Ticker(s).history(period="1mo", interval="1h", auto_adjust=False)
            d = d[d.index + pd.Timedelta(hours=1) <= now]
            if (
                len(d) < 2
                or not after(data, d.index[-1])
                or d.index[-1].date() != now.astimezone(yf.calendar(code).tz).date()
                or d.index[-1] + pd.Timedelta(hours=1) > pd.Timestamp(q["end"])
                or now - d.index[-1] > pd.Timedelta(hours=3)
            ):
                detail["hourly"] = "analisi non necessaria"
                continue
            d, bad = checked(d)
            v = d.Volume
            baseline, detail["volume_source"] = reference_volume(d, frame)
            if bad.iloc[-2:].any() or not baseline or v.iloc[-1] <= 0:
                detail["hourly"] = "dati non disponibili"
                continue
            rv = float(v.iloc[-1] / baseline)
            change = float((d.Close.iloc[-1] / d.Close.iloc[-2] - 1) * 100)
            if not (0 <= rv < 1e6 and math.isfinite(change)):
                detail["hourly"] = "dati non disponibili"
                continue
            stamp = str(d.index[-1])
            detail["hourly"] = "analisi riuscita"
            snapshots[s].update(
                rvol_hour=rv,
                change_hour=change,
                pump=rv >= 5 and change >= 5,
                hourly_start=stamp,
            )
            if (
                any(r["symbol"] == s and r.get("qualified") for r in rows)
                and ((rv >= 5 and change >= 5) or (rv >= 3 and -3 <= change <= 8))
                and alerts.get(s) != stamp
                and (
                    datetime.datetime.now(datetime.timezone.utc)
                    - d.index[-1].to_pydatetime()
                ).total_seconds()
                < 10800
            ):
                pump = rv >= 5 and change >= 5
                if pump or (rv >= 3 and 0.5 <= change <= 8):
                    candidates_alert.append(
                        dict(
                            symbol=s,
                            date=stamp,
                            rank=rv * (1 + max(change, 0) / 10),
                            urgent=pump,
                            kind="pump" if pump else "pre-allerta",
                            message=f"{s}: RVOL {rv:.1f}x, variazione {change:.1f}%"
                            + (" | PUMP IN CORSO" if pump else ""),
                        )
                    )

        except Exception as e:
            empty = (
                "vuota" in str(e)
                or isinstance(e.__cause__, yf.ProviderError)
                and "vuota" in str(e.__cause__)
            )
            reason = next(
                (x for x in ("429", "403", "401", "timeout", "sospeso") if x in str(e)),
                type(e).__name__,
            )
            status = (
                "dati non disponibili"
                if empty
                or isinstance(e, ValueError)
                and not isinstance(e, yf.ProviderError)
                else "errore di acquisizione"
            )
            details.setdefault(s, dict(status=status))["error"] = reason
            if s in snapshots:
                details[s]["hourly"] = status
            errors.append(f"{s}: {status} ({reason})")
    if data.get("deep_status", {}).get("status") not in ("fallita", "degradata"):
        enqueue(data, candidates_alert)
    for symbol, q in data.get("intraday", {}).items():
        if symbol not in snapshots or pd.Timestamp(
            q["end"] if "end" in q else q["timestamp"]
        ) > pd.Timestamp(snapshots[symbol]["end"]):
            snapshots[symbol] = {**q, "pump": False, "stale": True}
    count = sum(x["status"] == "analisi riuscita" for x in details.values())
    data.update(
        intraday=snapshots,
        intraday_alerts=alerts,
        intraday_status={
            "updated": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "skipped": skipped,
            "attempted": len(symbols),
            "success": count,
            "hourly_success": sum(
                x.get("hourly") == "analisi riuscita" for x in details.values()
            ),
            "details": details,
            "status": (
                ("parziale" if errors or count < len(symbols) else "riuscita")
                if count
                else (
                    "fallita"
                    if errors
                    or any(
                        x["status"] == "dati non disponibili" for x in details.values()
                    )
                    else "analisi non necessaria"
                )
            ),
            "errors": errors,
        },
    )
    sync_history(data)
    from storage import archive

    archive("intraday", dict(quotes=snapshots, diagnostics=data["intraday_status"]))
    save(p, data)


if __name__ == "__main__":
    main()
