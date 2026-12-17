from storage import save

"""Mature technical events, chronological holdout; no future outcomes in training."""
import json, math
from pathlib import Path

P = Path("docs/events42.json")


def archive(events):
    old = json.loads(P.read_text()) if P.exists() else []
    if Path("dayzero.json").exists() and any(
        e.get("origin") != "financial-v5" for e in old + events
    ):
        raise ValueError("Eventi non validati")
    merged = {
        (e["symbol"], e["date"]): e
        for e in old + events
        if e.get("quality_version") == 421
        and e.get("date")
        and all(math.isfinite(x) for x in e["v"])
    }
    rows = sorted(merged.values(), key=lambda e: (e["date"], e["symbol"]))
    save(P, rows)
    return rows


def validate(pool):
    from intelligence import compare

    dates = sorted({e["date"] for e in pool})
    out = []
    if len(dates) > 1:
        cutoff = dates[int(len(dates) * 0.8)]
        train = [e for e in pool if e["end"] < cutoff]
        test = [e for e in pool if e["date"] >= cutoff]
        for e in test[-500:]:
            c = compare(
                {"symbol": e["symbol"], "date": e["date"], "_vector": e["v"]}, train
            )
            if c["short"]["up"] is not None:
                out.append(
                    {
                        "date": e["date"],
                        "symbol": e["symbol"],
                        "p": c["short"]["up"] / 100,
                        "actual": int((e["hits"]["10"] or 999) <= 10),
                    }
                )
    else:
        cutoff = None
    bins = [
        {
            "min": i / 10,
            "max": (i + 1) / 10,
            "n": len(a),
            "predicted": sum(x["p"] for x in a) / len(a) if a else None,
            "observed": sum(x["actual"] for x in a) / len(a) if a else None,
        }
        for i in range(10)
        for a in [[x for x in out if min(9, int(x["p"] * 10)) == i]]
    ]
    from validation5 import walk

    save(
        Path("docs/validation42.json"),
        {
            "experimental": True,
            "walk_forward": walk(pool),
            "cutoff": cutoff,
            "n": len(out),
            "events": len(pool),
            "brier": (
                sum((x["p"] - x["actual"]) ** 2 for x in out) / len(out)
                if out
                else None
            ),
            "bins": bins,
            "scope": "Technical analogues +10% within 10 sessions; chronological holdout, not full news model; max 500 test events",
        },
    )
