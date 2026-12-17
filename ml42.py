"""Chronological holdout, technical features only; no trading decisions."""

import numpy as np
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss


def fit(pool, date):
    events = [e for e in pool if e["end"] < date and "down" in e]
    dates = sorted({e["date"] for e in events})
    if len(events) < 300 or len(dates) < 20:
        return {}, {"status": "insufficient"}
    cutoff = dates[int(0.8 * len(dates))]
    train = [e for e in events if e["end"] < cutoff]
    test = [e for e in events if e["date"] >= cutoff]
    if len(train) < 200 or len(test) < 50 or len({e["symbol"] for e in train}) < 20:
        return {}, {"status": "insufficient"}
    models = {}
    metrics = {}
    for direction, field in [("up", "hits"), ("down", "down")]:

        def labels(rows):
            return [int((e[field].get("10") or 999) <= 10) for e in rows]

        y = labels(train)
        z = labels(test)
        if min(sum(y), len(y) - sum(y)) < 20 or len(set(z)) < 2:
            continue
        m = make_pipeline(StandardScaler(), LogisticRegression(max_iter=500))
        m.fit([e["v"] for e in train], y)
        p = m.predict_proba([e["v"] for e in test])[:, 1]
        b = float(brier_score_loss(z, p))
        baseline = float(brier_score_loss(z, [np.mean(y)] * len(z)))
        metrics[direction] = {
            "brier": b,
            "baseline": baseline,
            "accepted": b < baseline,
        }
        if b < baseline:
            models[direction] = m
    return models, {
        "status": "experimental",
        "train": len(train),
        "test": len(test),
        "cutoff": cutoff,
        "metrics": metrics,
    }
