from storage import save
import json, os, datetime, requests, math
from pathlib import Path
import market as yf
from identity import identify
from quality421 import checked
from antispam421 import enqueue
from sync43 import sync_history


def main():
    p = Path("docs/data.json")
    data = json.loads(p.read_text())
    rows = data.get("rows", [])
    symbols = {r["symbol"] for r in rows[:30]}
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
    count = 0

    candidates_alert = []
    for s in sorted(symbols):
        try:
            identity = identify(s)
            d = yf.Ticker(s).history(period="1mo", interval="1h", auto_adjust=False)
            ends = [
                min(
                    i + datetime.timedelta(hours=1),
                    yf.close_for(i, identity["exchange_code"]),
                )
                for i in d.index
            ]
            d = d[[x <= datetime.datetime.now(datetime.timezone.utc) for x in ends]]
            d, bad = checked(d)
            from dayzero import after

            if d.empty or not after(data, d.index[-1]):
                continue
            if (
                bad.iloc[-2:].any()
                or (
                    datetime.datetime.now(datetime.timezone.utc)
                    - d.index[-1].to_pydatetime()
                ).total_seconds()
                > 10800
            ):
                skipped[s] = "Barra sospetta o mercato chiuso"
                continue
            v = d.Volume
            c = d.Close
            a = d.iloc[-1]
            baseline = v.groupby([d.index.hour, d.index.minute]).transform(
                lambda x: x.shift().rolling(10, min_periods=5).mean()
            )
            rv = float(v.iloc[-1] / baseline.iloc[-1])
            change = float((c.iloc[-1] / c.iloc[-2] - 1) * 100)
            stamp = str(d.index[-1])
            if (
                not (0 <= rv < 1e6)
                or not math.isfinite(change)
                or not math.isfinite(float(a.Close))
            ):
                skipped[s] = "Volume o prezzo non valido"
                continue
            count += 1
            snapshots[s] = {
                **identity,
                "split_checked": False,
                "price": float(a.Close),
                "interval": "1h",
                "closed": True,
                "source": "Yahoo Finance",
                "rvol_hour": rv,
                "change_hour": change,
                "timestamp": stamp,
                "end": min(
                    d.index[-1] + datetime.timedelta(hours=1),
                    yf.close_for(d.index[-1], identity["exchange_code"]),
                ).isoformat(),
                "pump": bool(
                    rv >= 5
                    and change >= 5
                    and (
                        datetime.datetime.now(datetime.timezone.utc)
                        - d.index[-1].to_pydatetime()
                    ).total_seconds()
                    < 10800
                ),
            }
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
            errors.append(f"{s}: {e}")
    if data.get("deep_status", {}).get("status") not in ("fallita", "degradata"):
        enqueue(data, candidates_alert)
    for symbol, q in data.get("intraday", {}).items():
        if symbol not in snapshots or q["timestamp"] > snapshots[symbol]["timestamp"]:
            snapshots[symbol] = q
    data.update(
        intraday=snapshots,
        intraday_alerts=alerts,
        intraday_status={
            "updated": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "skipped": skipped,
            "attempted": len(symbols),
            "success": count,
            "errors": errors,
        },
    )
    sync_history(data)
    from storage import archive

    archive("intraday", dict(quotes=snapshots, diagnostics=data["intraday_status"]))
    save(p, data)


if __name__ == "__main__":
    main()
