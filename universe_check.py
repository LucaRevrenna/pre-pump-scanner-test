"""Read-only, sequential Yahoo quote coverage. No trading state or credentials on disk."""

from pathlib import Path
import collections, json, math, resource, time, tempfile, os, hashlib
from storage import atomic

FIELDS = "symbol quoteType currency exchange marketState regularMarketPrice regularMarketTime regularMarketVolume regularMarketOpen regularMarketDayHigh regularMarketDayLow averageDailyVolume3Month regularMarketPreviousClose".split()


def classify(row):
    if row is None:
        return "missing"
    if row.get("quoteType") != "EQUITY":
        return "other_type"
    if not row.get("currency") or not row.get("exchange"):
        return "metadata"
    if (
        not row.get("regularMarketTime")
        or not 0 < (row.get("regularMarketPrice") or 0) < math.inf
    ):
        return "price"
    low, high, opening, close, volume = [
        row.get("regularMarket" + key)
        for key in ("DayLow", "DayHigh", "Open", "Price", "Volume")
    ]
    if (
        None in (low, high, opening, volume)
        or not 0 < low <= min(opening, close) <= max(opening, close) <= high
        or volume < 0
    ):
        return "ohlcv"
    return "usable_snapshot"


def measure(root, symbols, fetch, pause=time.sleep):
    start = time.monotonic()
    cpu = time.process_time()
    symbols = sorted(set(symbols), key=lambda s: hashlib.sha256(s.encode()).digest())
    digest = hashlib.sha256(json.dumps(symbols).encode()).hexdigest()
    p = root / "summary.json"
    stats = (
        json.loads(p.read_text())
        if p.exists()
        else {
            "universe": len(symbols),
            "fingerprint": digest,
            "attempted": 0,
            "calls": 0,
            "counts": {},
            "seconds": 0,
            "cpu": 0,
            "bytes": 0,
            "stop": None,
            "milestones": [],
        }
    )
    if stats["fingerprint"] != digest or stats["stop"]:
        raise RuntimeError("Controllare checkpoint e limiti")
    total, spent = stats["seconds"], stats["cpu"]
    while stats["attempted"] < len(symbols):
        i = stats["attempted"]
        n = 5 if i == 0 else 20 if i == 5 else 50 if i == 25 else 75
        batch = symbols[i : i + n]
        try:
            rows = fetch(batch)
            if not rows:
                raise ValueError("empty")
            by = {
                x["symbol"]: {k: x.get(k) for k in FIELDS}
                for x in rows
                if x.get("symbol") in batch
            }
            outcomes = {s: classify(by.get(s)) for s in batch}
            raw = json.dumps(
                dict(stamp=time.time(), rows=by, outcomes=outcomes), allow_nan=False
            ).encode()
            atomic(root / f"batch-{i:05}.json", raw)
            stats["bytes"] += len(raw)
            stats["counts"] = dict(
                collections.Counter(stats["counts"])
                + collections.Counter(outcomes.values())
            )
            stats["attempted"] += len(batch)
            stats["calls"] += 1
            if len(by) < len(batch) * 0.50:
                stats["stop"] = "low_coverage"
        except Exception as e:
            stats["stop"] = type(e).__name__ + str(
                getattr(getattr(e, "response", None), "status_code", "")
            )
        stats.update(
            seconds=round(total + time.monotonic() - start, 3),
            cpu=round(spent + time.process_time() - cpu, 3),
            rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        )
        if i < 75 or stats["calls"] % 25 == 0 or stats["attempted"] == len(symbols):
            stats["milestones"].append(
                [
                    stats["attempted"],
                    stats["seconds"],
                    stats["counts"].get("usable_snapshot", 0),
                ]
            )
            print(stats["milestones"][-1], flush=True)
        atomic(p, json.dumps(stats).encode())
        if stats["stop"] or stats["attempted"] == len(symbols):
            break
        pause(4 if stats["calls"] % 25 == 0 else 1.6)
    return stats


if __name__ == "__main__":
    root = Path(tempfile.mkdtemp(prefix="survey-"))
    print(root, flush=True)
    symbols = json.loads((Path(__file__).parent / "docs/universe.json").read_text())[
        "symbols"
    ]
    os.environ["XDG_CACHE_HOME"] = str(root)
    from yfinance.data import YfData

    client = YfData()

    def fetch(batch):
        r = client.get(
            "https://query1.finance.yahoo.com/v7/finance/quote",
            params={"symbols": ",".join(batch)},
            timeout=15,
        )
        r.raise_for_status()
        return r.json()["quoteResponse"]["result"]

    print(measure(root, symbols, fetch))
