"""Chronological research only. No operational thresholds are learned here."""

from math import sqrt
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline


def interval(hits, n):
    if not n:
        return None
    p = hits / n
    z = 1.96
    center = (p + z * z / (2 * n)) / (1 + z * z / n)
    delta = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return [round(100 * (center - delta), 2), round(100 * (center + delta), 2)]


def label(e, target, horizon, before=False):
    hit = e["hits"].get(str(target)) or 999
    loss = e.get("down", {}).get("10") or 999
    if before and (not e.get("down") or hit == loss <= horizon):
        return None
    return int(hit <= horizon and (not before or hit < loss))


def metrics(y, p, base):
    y = np.asarray(y)
    p = np.asarray(p)
    if not len(y):
        return {"n": 0}
    brier = float(np.mean((y - p) ** 2))
    ref = float(np.mean((y - base) ** 2))
    selected = p > base
    tp = int(sum(y[selected]))
    fp = int(sum(selected)) - tp
    fn = int(sum(y)) - tp
    bins = []
    for i in range(10):
        ids = np.minimum((10 * p).astype(int), 9) == i
        if ids.any():
            bins.append(
                dict(
                    n=int(ids.sum()),
                    expected=float(p[ids].mean()),
                    observed=float(y[ids].mean()),
                )
            )
    return dict(
        n=len(y),
        brier=brier,
        baseline=ref,
        skill=1 - brier / ref if ref else None,
        precision=tp / (tp + fp) if tp + fp else None,
        recall=tp / (tp + fn) if tp + fn else None,
        fp=fp,
        fn=fn,
        bins=bins,
    )


def walk(pool):
    dates = sorted({e["date"] for e in pool})
    folds = []
    if len(dates) < 20:
        return folds
    for start, end in ((50, 65), (65, 80), (80, 100)):
        cut = dates[len(dates) * start // 100]
        limit = dates[len(dates) * end // 100] if end < 100 else "9999"
        train = [e for e in pool if e["end"] < cut]
        test = [e for e in pool if cut <= e["date"] < limit]
        if len(train) < 200 or len(test) < 50:
            continue
        from intelligence import compare

        rows = [
            (
                e,
                compare(
                    {"symbol": e["symbol"], "date": e["date"], "_vector": e["v"]}, train
                ),
            )
            for e in test
        ]
        out = {}
        for target, horizon, before in [
            (10, 10, False),
            (20, 90, False),
            (20, 90, True),
            (50, 90, False),
            (100, 90, False),
            (500, 90, False),
            (1000, 90, False),
        ]:
            y = [
                v for e in train if (v := label(e, target, horizon, before)) is not None
            ]
            if not y or min(sum(y), len(y) - sum(y)) < 20:
                continue
            base = float(np.mean(y))
            pairs = []
            for e, c in rows:
                pred = (
                    c["before20"]
                    if before
                    else c["short"]["up"] if horizon == 10 else c["prob"][str(target)]
                )
                v = label(e, target, horizon, before)
                if v is not None and pred is not None:
                    pairs.append((v, pred / 100))
            result = {
                "analogues": metrics([x for x, p in pairs], [p for x, p in pairs], base)
            }
            if not before:
                model = make_pipeline(
                    StandardScaler(), LogisticRegression(max_iter=500)
                ).fit([e["v"] for e in train], y)
                pred = model.predict_proba([e["v"] for e in test])[:, 1]
                result["logistic"] = metrics(
                    [label(e, target, horizon) for e in test], pred, base
                )
            out[f"{target}/{horizon}" + ("/beforeSL10" if before else "")] = result
        folds.append(dict(cutoff=cut, train=len(train), test=len(test), targets=out))
    return folds


def summary(d):
    stats = {}
    for k, b in d.get("paper", {}).get("books", {}).items():
        curve = [b["initial"], *[v for _, v in sorted(b.get("daily", {}).items())]]
        changes = (
            np.diff(curve) / np.asarray(curve[:-1])
            if len(curve) > 1 and min(curve) > 0
            else []
        )
        stats[k] = dict(
            daily_observations=len(changes),
            daily_volatility=(
                float(np.std(changes, ddof=1)) if len(changes) > 1 else None
            ),
            cost_sensitivity={
                scenario: sum(
                    x["scenarios"][scenario] for x in b["closed"] if x.get("scenarios")
                )
                for scenario in ("ottimistico", "ordinario", "prudenziale")
            },
            net=sum(x["profit"] for x in b["closed"]),
            closed=len(b["closed"]),
            daily_drawdown=float(
                min(np.array(curve) / np.maximum.accumulate(curve) - 1)
            ),
            return_pct=100 * (b["value"] / b["initial"] - 1),
        )
    mature = [h for h in d["history"] if h.get("result90") is not None]
    return dict(
        opportunities={
            k: sum(
                x.get("category") == k
                for x in d.get("monitor", {}).get("missed_archive", {}).values()
            )
            for k in ("intercettata", "mancata", "non_monitorata")
        },
        strategies=stats,
        top3_n=len(mature),
        top3_failures=[
            (h["symbol"], h["proposed"]) for h in mature if not h["result90"]
        ],
        missed_monitored=[
            k
            for k, e in d.get("monitor", {}).get("missed_archive", {}).items()
            if e.get("category") == "mancata"
        ],
        top3_precision=(
            sum(h["result90"] for h in mature) / len(mature) if mature else None
        ),
    )
