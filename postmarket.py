from storage import save

"""Experimental radar, regular-session observations only; no fabricated probabilities."""
import json, sys, datetime as dt, math, os, requests
from pathlib import Path
from zoneinfo import ZoneInfo
import market as yf
from quality421 import checked
from antispam421 import enqueue

P = Path("docs/data.json")


def main():
    d = json.loads(P.read_text())
    now = dt.datetime.now(dt.timezone.utc)
    ny = now.astimezone(ZoneInfo("America/New_York"))
    radar = d.setdefault("postmarket", {})
    rows = []
    errors = []
    verify = "verify" in sys.argv
    source = (
        radar.get("rows", [])
        if verify
        else [
            r
            for r in d.get("rows", [])
            if r.get("currency") == "USD"
            and r.get("classification_verified")
            and "." not in r["symbol"]
        ][:30]
    )
    for r in source:
        s = r["symbol"]
        try:
            bars = yf.Ticker(s).history(
                period="5d", interval="5m", prepost=verify, auto_adjust=False
            )
            bars = bars[bars.index + dt.timedelta(minutes=5) <= now]
            bars, bad = checked(bars)
            if bad.iloc[-12:].any():
                continue
            local = bars.tz_convert("America/New_York")
            day = ny.date() if not verify else dt.date.fromisoformat(r["session"])
            today = local[local.index.date == day]
            regular = today.between_time("09:30", "15:59")
            if verify:
                close = (
                    yf.calendar("NMS").session_close(day).tz_convert("America/New_York")
                )
                regular = regular[regular.index < close]
                after = today[(today.index >= close) & (today.index.hour < 20)]
                r["post_return"] = (
                    float((after.Close.iloc[-1] / regular.Close.iloc[-1] - 1) * 100)
                    if len(after) and len(regular)
                    else None
                )
                rows.append(r)
                continue
            if (
                len(regular) < 36
                or not yf.calendar("NMS").is_session(day)
                or ny.hour
                != yf.calendar("NMS")
                .session_close(day)
                .tz_convert("America/New_York")
                .hour
                - 1
            ):
                continue
            from dayzero import after as eligible_bar

            if not eligible_bar(d, regular.index[-1]):
                continue
            last = regular.iloc[-1]
            prev = local[
                (local.index.date < day)
                & (local.index.hour == regular.index[-1].hour)
                & (local.index.minute == regular.index[-1].minute)
            ]
            base = prev.Volume.mean()
            rv = float(last.Volume / base)
            vwap = float((regular.Close * regular.Volume).sum() / regular.Volume.sum())
            change = float((last.Close / regular.Open.iloc[0] - 1) * 100)
            if (
                all(math.isfinite(x) for x in (rv, vwap, change))
                and rv >= 2
                and last.Close > vwap
                and change > 0
                and last.Close >= regular.High.max() * 0.98
            ):
                rows.append(
                    {
                        "symbol": s,
                        "session": str(day),
                        "price": float(last.Close),
                        "rvol": rv,
                        "change": change,
                        "probability": None,
                    }
                )
        except Exception as e:
            errors.append(s + ": " + type(e).__name__)
    if not verify and d.get("deep_status", {}).get("status") in (
        "fallita",
        "degradata",
    ):
        return
    if not verify:
        selected = sorted(rows, key=lambda r: r["rvol"], reverse=True)[:3]
        signals = radar.setdefault("signals", [])
        for r in selected:
            if any(
                x["symbol"] == r["symbol"] and x["session"] == r["session"]
                for x in signals
            ):
                continue
            radar["generated"] = radar.get("generated", len(signals)) + 1
            signals.append({**r, "proposed": now.isoformat(), "postmarket": True})
        try:
            enqueue(
                d,
                [
                    dict(
                        symbol=r["symbol"],
                        rank=r["rvol"],
                        message=f"{r['symbol']}: RVOL {r['rvol']:.1f}x, variazione {r['change']:.1f}%",
                    )
                    for r in selected
                ],
                channel="postmarket",
            )
        except Exception as e:
            errors.append("Notifica: " + type(e).__name__)
        radar["signals"] = signals[-300:]
    radar.update(
        rows=(
            rows if verify else sorted(rows, key=lambda r: r["rvol"], reverse=True)[:3]
        ),
        updated=now.isoformat(),
        errors=errors,
        mode="verify" if verify else "scan",
    )
    save(P, d)


if __name__ == "__main__":
    main()
