from storage import save

"""Forward monitoring; observed data only, no retrospective invented signals."""
import json, datetime as dt, os, statistics, math
from pathlib import Path
import requests
import market as yf

P = Path("docs/data.json")


def main():
    d = json.loads(P.read_text())
    m = d.setdefault("monitor", {})
    now = dt.datetime.now(dt.timezone.utc)
    day = now.date().isoformat()
    scores = m.setdefault("scores", {})
    sectors = {}
    for r in d.get("rows", []):
        s = r["symbol"]
        a = scores.setdefault(s, {})
        a[r["date"]] = {
            "score": r.get("score"),
            "price": r.get("price"),
            "qualified": r.get("qualified"),
        }
        if r.get("sector") and isinstance(r.get("week"), (float, int)):
            sectors.setdefault(r["sector"], []).append(r["week"])
    m["sectors"] = [
        {"name": s, "median": statistics.median(v), "n": len(v)}
        for s, v in sectors.items()
    ]
    m["sectors"].sort(key=lambda x: x["median"], reverse=True)
    cp = Path("docs/candidates.json")
    parts = json.loads(cp.read_text()).get("parts", {}) if cp.exists() else {}
    m["quarantine"] = []
    covered = set()
    for part in parts.values():
        covered.update(part.get("covered_symbols", []))
        for r in part.get("surges", []):
            if r.get("quality_version") != 421:
                continue
            if r.get("quality_status") != "screened":
                m["quarantine"].append(r)
                continue
    from missed43 import update_missed, follow

    archive = update_missed(d, parts, now.isoformat())
    for episode in archive.values():
        if episode.get("sessions", 0) >= 90:
            continue
        try:
            from quality421 import checked

            bars, bad = checked(
                yf.Ticker(episode["symbol"]).history(
                    start=episode["first_seen"][:10], auto_adjust=False, actions=True
                )
            )
            if bad.any():
                episode["follow_status"] = "Quarantena: split o dato sospetto"
                continue
            follow(
                episode,
                {
                    str(i.date()): float(v)
                    for i, v in bars.Close.items()
                    if i.date() < now.date()
                },
            )
            episode["follow_status"] = "Prezzi giornalieri osservati"
        except Exception:
            episode["follow_status"] = "Dati non disponibili"
    from validation5 import summary
    from collections import Counter
    from storage import archive as snapshot

    from cohorts import compare

    m["research"] = summary(d)
    m["research"]["forward"] = compare(d.get("cohorts", {}))
    m["exclusion_counts"] = dict(
        Counter(
            reason
            for batch in d.get("rejected", {}).values()
            for row in batch
            for reason in row["reasons"]
        )
    )
    snapshot("missed", archive)
    m["covered"] = len(covered)
    m["updated"] = now.isoformat()
    m["version"] = "5.0"
    m["benchmarks"] = {}
    for s in ["SPY", "URTH"]:
        try:
            x = yf.Ticker(s).history(period="3mo", auto_adjust=True).Close.dropna()
            if "experiment" in d:
                from market import close_for
                from dayzero import after

                x = x[
                    [
                        after(d, close_for(i, "NMS")) and close_for(i, "NMS") <= now
                        for i in x.index
                    ]
                ]
                if len(x) < 21:
                    continue
            m["benchmarks"][s] = {
                "date": str(x.index[-1].date()),
                "return_20": float((x.iloc[-1] / x.iloc[-21] - 1) * 100),
            }
        except Exception:
            pass
    m["diagnostics"] = {
        "deep": d.get("deep_status"),
        "intraday": d.get("intraday_status"),
        "paper": d.get("paper", {}).get("updated"),
        "coverage": len(covered),
    }
    save(P, d)
    if os.getenv("WEEKLY_REPORT") == "1":
        from zoneinfo import ZoneInfo

        local = now.astimezone(ZoneInfo("Europe/Rome"))
        key = local.date().isoformat()
        if local.weekday() == 6 and local.hour >= 18 and m.get("report_queued") != key:
            report = {
                "experiment": d.get("experiment"),
                "date": key,
                "history": d.get("history", []),
                "paper": d.get("paper", {}),
                "monitor": m,
                "benchmark52": d.get("benchmark52"),
            }
            save(Path("docs/weekly-report.json"), report)
            from antispam421 import enqueue
            from storage import archive

            archive("weekly", report)
            enqueue(
                d,
                [
                    dict(
                        symbol="REPORT",
                        date=key,
                        kind="report",
                        message="Report settimanale PRE-PUMP disponibile",
                    )
                ],
                channel="weekly",
            )
            m["report_queued"] = key
            save(P, d)


if __name__ == "__main__":
    main()

