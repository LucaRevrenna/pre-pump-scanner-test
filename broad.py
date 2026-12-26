from storage import save
import json, os, datetime, time
from pathlib import Path
from storage import atomic
import hashlib, market
from engine import features, DEFAULT
from quality421 import checked, surge
from identity import identify
from missed54 import collect, brief_meta


def partition(symbol, total):
    return int(hashlib.sha256(symbol.encode()).hexdigest(), 16) % total


def main():
    p = Path("docs/candidates.json")
    u = Path("docs/universe.json")
    symbols = (
        json.loads(u.read_text())["symbols"] if u.exists() else DEFAULT.split(", ")
    )
    from hygiene433 import eligible, record_errors

    symbols = eligible(symbols)
    from cohorts import observe

    data_path = Path("docs/data.json")
    data = json.loads(data_path.read_text()) if data_path.exists() else {}
    cohorts = data.get("cohorts", {})
    fx_cache = {}
    tracking = {
        s
        for b in cohorts.values()
        for s, x in b.items()
        if "hit" not in x or x.get("execution") == "cambio mancante"
    }
    rows = []
    errors = []
    count = 0
    covered = []
    surges = []
    daily_jumps54 = []
    audit_errors54 = 0
    # Rotating daily shards to avoid a single huge download.
    shard = int(os.getenv("SHARD", "0"))
    total = int(os.getenv("SHARDS", "4"))
    symbols = sorted(s for s in set(symbols) if partition(s, total) == shard)
    from storage import archive

    # Last completed scan of this shard: contemporaneous broad evidence only.
    old_parts = json.loads(p.read_text()).get("parts", {}) if p.exists() else {}
    previous = old_parts.get(str(shard), {})
    previous_covered = set(previous.get("covered_symbols", []))
    previous_ranked = {r["symbol"]: r for r in previous.get("rows", [])}

    checkpoint = Path("archive/v5/broad_progress.json")
    fingerprint = hashlib.sha256(
        json.dumps(
            [
                symbols,
                data.get("experiment", {}).get("id"),
                data.get("experiment", {}).get("started"),
                "daily-audit-54",
            ]
        ).encode()
    ).hexdigest()
    start = 0
    if checkpoint.exists():
        progress = json.loads(checkpoint.read_text())
        if (
            progress["fingerprint"] == fingerprint
            and 0 <= time.time() - progress["time"] < 7200
        ):
            start = progress["offset"]
            for t, group in progress.get("cohorts", {}).items():
                if t in cohorts:
                    cohorts[t].update(group)
            rows, errors, covered, surges = [
                progress[k] for k in ("rows", "errors", "covered", "surges")
            ]
            count = len(covered)
            daily_jumps54 = progress.get("daily_jumps54", [])
            audit_errors54 = progress.get("audit_errors54", 0)
    for i in range(start, len(symbols), 60):
        batch = symbols[i : i + 60]
        try:
            before = count
            observed = datetime.datetime.now(datetime.timezone.utc).isoformat()
            d = market.batch_history(batch)
            for s in batch:
                try:
                    bars, bad = checked(
                        (d[s] if d.columns.nlevels > 1 else d).dropna(
                            subset=["Close", "Volume"]
                        )
                    )
                    if s in tracking:
                        try:
                            observe(
                                cohorts,
                                s,
                                bars,
                                bad,
                                datetime.datetime.now(datetime.timezone.utc),
                                fx_cache,
                            )
                        except (ValueError, KeyError, IndexError) as exc:
                            errors.append(f"Coorti {s}: {type(exc).__name__}")
                    f = features(bars)
                    a = f.iloc[-1]
                    count += 1
                    covered.append(s)
                    # No new network calls, no changes to the operational gate.
                    probes54 = []
                    try:
                        prev = ({"at": previous.get("updated"), "covered": True,
                                 "candidate": previous_ranked.get(s)}
                                if s in previous_covered else None)
                        probes54 = collect(
                            s, bars, bad, f, observed,
                            data.get("experiment", {}).get("started"), prev
                        )
                        daily_jumps54.extend(probes54)
                    except Exception:
                        audit_errors54 += 1
                    if len(bars) < 22:
                        continue
                    if not (
                        f.rvol.iloc[-2:].max() >= 1.5
                        or (bars.Close / bars.Close.shift(20)).iloc[-2:].max() >= 1.5
                    ):
                        continue
                    meta = identify(s)
                    for probe in probes54:
                        probe["meta"] = brief_meta(meta)
                    bars = market.complete(bars, meta["exchange_code"])
                    liquid = market.turnover(bars, meta["currency"])
                    candidate = surge(bars, liquid)
                    if candidate:
                        surges.append({"symbol": s, **candidate, **meta})
                    a = features(bars).iloc[-1]
                    if (
                        not bad.loc[bars.index].iloc[-21:].any()
                        and a.rvol >= 1.5
                        and -10 <= a.change <= 15
                        and -30 <= a.week <= 30
                        and liquid.iloc[-1] >= 100000
                    ):
                        rows.append(
                            {
                                "symbol": s,
                                "rvol": float(a.rvol),
                                "date": str(bars.index[-1].date()),
                            }
                        )
                except Exception as e:
                    errors.append(f"{s}: {type(e).__name__}: {e}")
            if count == before and len(batch) >= 10:
                raise ValueError("Lotto privo di dati utilizzabili")
        except Exception as e:
            raise RuntimeError(f"Shard interrotto a {i}") from e
        atomic(
            checkpoint,
            json.dumps(
                dict(
                    cohorts={
                        t: b
                        for t, b in cohorts.items()
                        if any(s in tracking for s in b)
                    },
                    fingerprint=fingerprint,
                    time=time.time(),
                    offset=i + len(batch),
                    rows=rows,
                    errors=errors,
                    covered=covered,
                    surges=surges,
                    daily_jumps54=daily_jumps54,
                    audit_errors54=audit_errors54,
                ),
                allow_nan=False,
            ).encode(),
        )
        if (i // 60 + 1) % 10 == 0:
            from recovery import checkpoint as persist

            persist(checkpoint)
        time.sleep(2)
    old = json.loads(p.read_text()) if p.exists() else {}
    parts = old.get("parts", {})
    part = {
        "rows": rows,
        "surges": surges,
        "daily_jumps54": daily_jumps54,
        "audit_errors54": audit_errors54,
        "count": count,
        "covered_symbols": covered,
        "attempted": len(symbols),
        "updated": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "errors": errors,
    }
    from storage import archive

    archive("broad", part)
    if count:
        if str(shard) in parts:
            archive("previous_broad", parts[str(shard)])
        parts[str(shard)] = part
    save(
        p,
        {
            "parts": parts,
            "last_attempt": dict(count=count, shard=shard, attempted=len(symbols)),
        },
    )

    if cohorts:
        save(data_path, data)
    record_errors(errors, covered)
    checkpoint.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
