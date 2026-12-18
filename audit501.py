"""Read-only reproduction of financial training and scan provenance."""

import json, hashlib, subprocess
from collections import Counter
import numpy as np
from ml42 import fit


def independent(pool):
    last = {}
    for e in sorted(pool, key=lambda x: (x["date"], x["symbol"])):
        s = e["symbol"]
        if e["date"] < last.get(s, ""):
            continue
        last[s] = e["end"]
        yield e


def diagnostics(pool, date):
    keys = set()
    for e in pool:
        key = e["symbol"], e["date"]
        if (
            key in keys
            or e.get("origin") != "financial-v5"
            or e.get("quality_version") != 421
            or e["date"] >= e["end"]
            or len(e["v"]) != 5
            or not np.isfinite(e["v"]).all()
        ):
            raise ValueError("Campione ML non conforme")
        for field in ("hits", "down"):
            for day in e[field].values():
                if day is not None and not 1 <= day <= 90:
                    raise ValueError("Etichetta non conforme")
        keys.add(key)
    mature = [e for e in pool if e["end"] < date]
    unique = list(independent(mature))
    dates = sorted({e["date"] for e in unique})
    folds = []
    for f in (0.6, 0.7, 0.8):
        if not dates:
            break
        _, stats = fit(unique, date, fraction=f, report=True)
        folds.append(stats)
    return dict(
        model="5.0.1 StandardScaler + LogisticRegression",
        experimental=True,
        operational=False,
        rule="Brier inferiore alla frequenza train solo per confronto. Nessuna promozione operativa. Almeno 300 eventi, 200 train, 50 test, 20 società train e 20 per classe train.",
        source="Yahoo Finance OHLCV, financial-v5, qualità 421",
        as_of_exclusive=date,
        labels="±10% entro 10 sedute dalla prima apertura successiva, high/low. Maturazione 90 sedute.",
        features=["log1p RVOL", "change/5", "week/10", "compression", "RSI/25"],
        sha256=hashlib.sha256(
            json.dumps(pool, sort_keys=True, separators=(",", ":")).encode()
        ).hexdigest(),
        total=len(pool),
        mature=len(mature),
        overlap_excluded=len(mature) - len(unique),
        symbols=dict(Counter(e["symbol"] for e in unique)),
        folds=folds,
    )


def coverage(data, parts, universe):
    from hygiene433 import normalize

    valid = set(map(normalize, universe))
    covered = set()
    updated = {}
    from broad import partition

    # A successful shard 0 starts a new rotation. Keep the older shards
    # available to the scanner, but exclude them from current-cycle metrics.
    start = parts.get("0", {}).get("updated", "")
    parts = {k: x for k, x in parts.items() if x["updated"] >= start}
    for k, x in parts.items():
        covered.update(set(map(normalize, x["covered_symbols"])) & valid)
        updated[k] = x["updated"]
    markets = {}
    for r in data["rows"]:
        markets.setdefault(r.get("exchange_code", "?"), []).append(
            r.get("quote_time", "")
        )
    untouched = sum(str(partition(s, 4)) not in parts for s in valid)
    return dict(
        unvisited_partitions_symbols=untouched,
        uncovered_visited=len(valid - covered) - untouched,
        total=len(valid),
        covered=len(covered),
        remaining=len(valid - covered),
        partitions=updated,
        attempted=sum(x["attempted"] for x in parts.values()),
        deep_visible=len(data["rows"]),
        markets={
            k: dict(oldest=min(v), latest=max(v), count=len(v))
            for k, v in markets.items()
        },
    )


def read(rev, name):
    return json.loads(
        subprocess.check_output(["git", "show", rev + ":docs/" + name + ".json"])
    )


if __name__ == "__main__":
    seen = {}
    result = {}
    for rev in ("095d70c", "0edfd01", "0d3146b"):
        pool = read(rev, "events42")
        d = read(rev, "data")
        current = {(e["symbol"], e["date"]): e for e in pool}
        stats = diagnostics(pool, "2026-12-17")
        stats.update(
            original=fit(pool, "2026-12-17")[1],
            new=len(current.keys() - seen.keys()),
            revised=sum(current[k] != seen[k] for k in current.keys() & seen.keys()),
            lost=len(seen.keys() - current.keys()),
        )
        for metric in stats["original"]["metrics"].values():
            metric["accepted_in_5_0"] = metric["beats_baseline"]
        result[rev] = stats
        seen = current
    print(json.dumps(result, indent=2, ensure_ascii=False))
