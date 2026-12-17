from storage import save
import json, os, datetime, time
from pathlib import Path
import yfinance as yf
import hashlib, market
from engine import features, DEFAULT
from quality421 import checked, surge
from identity import identify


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
    rows = []
    errors = []
    count = 0
    covered = []
    surges = []
    # Rotating daily shards to avoid a single huge download.
    shard = int(os.getenv("SHARD", "0"))
    total = int(os.getenv("SHARDS", "4"))
    symbols = sorted(s for s in set(symbols) if partition(s, total) == shard)
    from storage import archive

    checkpoint = Path("archive/v5/broad_progress.json")
    fingerprint = hashlib.sha256(json.dumps(symbols).encode()).hexdigest()
    start = 0
    if checkpoint.exists():
        progress = json.loads(checkpoint.read_text())
        if (
            progress["fingerprint"] == fingerprint
            and time.time() - progress["time"] < 7200
        ):
            start = progress["offset"]
            rows, errors, covered, surges = [
                progress[k] for k in ("rows", "errors", "covered", "surges")
            ]
            count = len(covered)
    for i in range(start, len(symbols), 60):
        batch = symbols[i : i + 60]
        try:
            d = market.request(
                "batch",
                lambda: yf.download(
                    batch,
                    period="3mo",
                    auto_adjust=False,
                    actions=True,
                    group_by="ticker",
                    threads=False,
                    progress=False,
                    timeout=15,
                ),
            )
            for s in batch:
                try:
                    bars, bad = checked(
                        (d[s] if d.columns.nlevels > 1 else d).dropna(
                            subset=["Close", "Volume"]
                        )
                    )
                    f = features(bars)
                    a = f.iloc[-1]
                    count += 1
                    covered.append(s)
                    if len(bars) < 22:
                        continue
                    if not (
                        f.rvol.iloc[-2:].max() >= 1.5
                        or (bars.Close / bars.Close.shift(20)).iloc[-2:].max() >= 1.5
                    ):
                        continue
                    meta = identify(s)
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
        except Exception as e:
            errors.append(str(e))
        save(
            checkpoint,
            dict(
                fingerprint=fingerprint,
                time=time.time(),
                offset=i + len(batch),
                rows=rows,
                errors=errors,
                covered=covered,
                surges=surges,
            ),
        )
        time.sleep(2)
    old = json.loads(p.read_text()) if p.exists() else {}
    parts = old.get("parts", {})
    part = {
        "rows": rows,
        "surges": surges,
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

    record_errors(errors, covered)
    checkpoint.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
