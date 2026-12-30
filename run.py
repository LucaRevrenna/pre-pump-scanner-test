from storage import save
import os, json, math, datetime, requests
from pathlib import Path
from engine import scan, DEFAULT
from identity import identify, enrich_isin
from storage import archive
from sync43 import mark
from antispam421 import enqueue
import market as yf


def main():
    p = Path("docs/data.json")
    old = json.loads(p.read_text()) if p.exists() else {}
    history = old.get("history", [])
    seen = {(x["symbol"], x["date"]) for x in history}
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    symbols = list(
        dict.fromkeys(
            x.strip() for x in (os.getenv("SYMBOLS") or DEFAULT).split(",") if x.strip()
        )
    )
    mode = os.getenv("MODE", "daily")
    cp = Path("docs/candidates.json")
    candidates = json.loads(cp.read_text()).get("parts", {}) if cp.exists() else {}
    ranked = sorted(
        [r for part in candidates.values() for r in part["rows"]],
        key=lambda r: r["rvol"],
        reverse=True,
    )
    if mode == "hourly":
        symbols = list(
            dict.fromkeys(
                [r["symbol"] for r in old.get("rows", []) if r.get("signal")]
                + [h["symbol"] for h in history[-30:]]
            )
        )
    else:
        symbols = list(dict.fromkeys([r["symbol"] for r in ranked[:100]] + symbols))
    from hygiene433 import eligible, record_errors

    symbols = eligible(symbols)
    try:
        rows, errors = scan(symbols)
    except Exception as exc:
        rows, errors = [], [f"Analisi: {type(exc).__name__}"]
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    last = old.get("deep_status", {})
    success = last.get("last_success") or (
        last.get("updated") if last.get("success") else None
    )
    rate = len(rows) / max(1, len(symbols))
    status = (
        "fallita"
        if not rows
        else "degradata" if rate < 0.5 else "parziale" if errors else "normale"
    )
    valid = status in ("parziale", "normale")
    old["deep_status"] = dict(
        status=status,
        last_attempt=now,
        last_success=now if valid else success,
        last_valid_scan=now if valid else success,
        updated=now if valid else success,
        attempted=len(symbols),
        success=len(rows),
        errors=len(errors),
        details=list(errors),
        success_rate=round(rate * 100, 2),
        excluded=sum("ESCLUSO:" in e for e in errors),
    )
    archive("attempts", old["deep_status"])
    record_errors(errors, [r["symbol"] for r in rows])
    if not valid:
        if rows:
            archive(
                "partial",
                json.loads(
                    json.dumps(rows, default=str), parse_constant=lambda _: None
                ),
            )
        save(p, old)
        return
    from dayzero import after

    rows = [r for r in rows if after(old, r.get("quote_time"))]
    alerts = []

    for r in rows:
        if (
            r.get("qualified")
            and r in [x for x in rows if x.get("qualified")][:3]
            and (r["symbol"], r["date"]) not in seen
            and (datetime.date.today() - datetime.date.fromisoformat(r["date"])).days
            <= 3
        ):
            enrich_isin(r)
            try:
                observed = yf.observation(r["symbol"], now)
            except ValueError as exc:
                errors.append(f"{r['symbol']}: {exc}")
                continue
            if not after(old, observed.get("signal_observed")):
                continue
            h = {
                **r,
                **observed,
                "proposed": now,
                "latest": r["price"],
                "performance": 0,
                "latest_date": r["date"],
                "stage": "pre-allerta",
                "original_analysis": dict(r),
            }
            history.append(h)
            alerts.append((h, "Pre-allerta"))
    for h in history:

        try:
            d = yf.Ticker(h["symbol"]).history(start=h["date"], auto_adjust=False)
            code = identify(h["symbol"])["exchange_code"]
            d = yf.complete(d, code)
            latest = float(d.Close.iloc[-1])
            if not math.isfinite(latest) or latest <= 0:
                raise ValueError("Prezzo non valido")
            splits = d.get("Stock Splits")
            factor = 1
            if splits is not None:
                for s in splits[d.index.strftime("%Y-%m-%d") > h["date"]]:
                    if s:
                        factor *= float(s)
            # Yahoo usually restates historical prices for splits; original recorded price is adjusted by split factor.

            if factor != 1:
                h["split_blocked"] = True
                raise ValueError("Split: rendimento sospeso in attesa di verifica")
            from benchmark52 import capture_stock

            capture_stock(old, h, d, code, now)
            h["current_analysis"] = next(
                (r for r in rows if r["symbol"] == h["symbol"]),
                h.get("current_analysis"),
            )
            if h.get("executable_price") and "result90" not in h:
                future = d[d.index.strftime("%Y-%m-%d") > h["executable_at"][:10]]
                if len(future) >= 90:
                    h["result90"] = bool(
                        future.High.iloc[:90].max() >= h["executable_price"] * 1.2
                    )
            if h.get("split_blocked") or not mark(
                h,
                latest,
                yf.close_for(d.index[-1], code),
                str(d.index[-1].date()),
                "daily",
                "1d",
            ):
                continue
            stage = (
                "rischio"
                if h["latest"] < h.get("low", 0)
                else (
                    "accelerazione"
                    if (h.get("signal_return") or 0) >= 20
                    else (
                        "conferma"
                        if h["latest"] > h.get("entry", float("inf"))
                        and any(
                            r["symbol"] == h["symbol"] and r["rvol"] >= 3 for r in rows
                        )
                        else "pre-allerta"
                    )
                )
            )
            if stage != h.get("stage", "pre-allerta") and stage != "pre-allerta":
                try:
                    identify(h["symbol"])
                    alerts.append((h, stage))
                except ValueError:
                    pass
            h["stage"] = stage
            h["current_analysis"] = next(
                (r for r in rows if r["symbol"] == h["symbol"]),
                h.get("current_analysis"),
            )
        except Exception as e:
            h["stale"] = True
            errors.append(f"Storico {h['symbol']}: {e}")

    def clean(x):
        if isinstance(x, float) and not math.isfinite(x):
            return None
        if isinstance(x, dict):
            return {k: clean(v) for k, v in x.items()}
        if isinstance(x, list):
            return [clean(v) for v in x]
        return x

    for candidate in old.get("pending", []):
        if any(
            r["symbol"] == candidate["symbol"]
            and r["qualified"]
            and r["date"] == candidate.get("date")
            for r in rows
        ):
            enqueue(old, [candidate])
    pending = [
        {
            "symbol": h["symbol"],
            "date": h["date"],
            "kind": stage,
            "urgent": stage == "rischio",
            "rank": h["score"],
            "message": f"{stage}: {h['symbol']} | score {h['score']} | RVOL {h['rvol']:.1f}x",
        }
        for h, stage in alerts
    ]
    for a in pending:
        if a["kind"] == "Pre-allerta":
            a["kind"] = "qualificato"
            a["message"] = a["message"].replace(
                "Pre-allerta:", "Segnale qualificato:", 1
            )
    enqueue(old, pending)
    from intelligence import MIN_SCORE

    old["thresholds"] = dict(
        min_score=MIN_SCORE, rvol=3, technical=0.5, news=0.8, analogues=0.3
    )
    old["selection"] = dict(
        change_pct=[-5, 12],
        week_pct=[-20, 25],
        turnover_min_eur=100000,
        technical_components=dict(
            rvol_multiplier=4,
            rvol_cap=25,
            change_points=20,
            change_range=[-2, 8],
            positive_obv=20,
            compression_lt=0.8,
            compression_points=20,
            rsi_range=[40, 70],
            rsi_points=15,
        ),
        max_proposals=3,
        requires=["signal", "sufficient", "news_checked", "no_risk"],
    )
    registry = old.setdefault("price_registry", {})
    for row in rows:
        symbol = row["symbol"]
        if row.get("quote_time", "") > registry.get(symbol, {}).get("quote_time", ""):
            registry[symbol] = {
                k: row.get(k)
                for k in (
                    "symbol",
                    "price",
                    "currency",
                    "quote_time",
                    "exchange",
                    "isin",
                    "classification_verified",
                )
            }
    old.update(
        updated=now,
        rows=rows,
        history=history,
        coverage=len(
            {s for x in candidates.values() for s in x.get("covered_symbols", [])}
        ),
        excluded=[e for e in errors if "ESCLUSO:" in e],
        errors=[e for e in errors if "ESCLUSO:" not in e],
        secondary=[r["symbol"] for r in rows if r.get("qualified")][3:],
    )
    old.setdefault("rejected", {})[now] = [
        dict(symbol=r["symbol"], score=r["score"], reasons=r["qualification_reasons"])
        for r in rows
        if not r["qualified"]
    ]
    validation = Path("docs/validation42.json")
    if validation.exists():
        old["validation"] = json.loads(validation.read_text())
    from cohorts import freeze

    # Experimental tracking must not change qualification or paper positions.
    try:
        from near561 import observe
        observe(old, rows, now)
    except Exception as exc:
        old.setdefault("monitor", {}).setdefault("near561", {"records": {}}).update(
            status="non aggiornato", error=type(exc).__name__)
    freeze(old, rows, now)
    old = clean(old)
    archive("scans", dict(time=now, rows=old["rows"], diagnostics=old["deep_status"]))
    archive("signals", old["history"])
    save(p, old)


if __name__ == "__main__":
    main()


