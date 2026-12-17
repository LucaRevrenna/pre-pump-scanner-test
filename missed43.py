"""Forward-only evidence of coverage and observed momentum episodes."""

from datetime import datetime


def update_missed(data, parts, now):
    m = data.setdefault("monitor", {})
    evidence = m.setdefault("coverage_history", {})
    archive = m.setdefault("missed_archive", {})
    for r in data.get("rows", []):
        if not r.get("classification_verified"):
            continue
        stamp = data.get("updated", now)
        key = r["symbol"]
        records = evidence.setdefault(key, {})
        records.setdefault(
            stamp,
            {
                "date": r.get("date"),
                "score": r.get("score"),
                "qualified": r.get("qualified"),
                "rvol": r.get("rvol"),
                "news": r.get("news"),
                "reasons": r.get("qualification_reasons"),
                "analysis": r,
            },
        )
    for part in parts.values():
        for r in part.get("surges", []):
            if r.get("quality_status") != "screened":
                continue
            s = r["symbol"]
            key = s + "|" + r["date"]
            start = r["start"]
            end = r["date"]
            if key in archive:
                continue
            prior = [
                (t, x)
                for t, x in evidence.get(s, {}).items()
                if t[:10] <= start
                and x.get("date", "")
                and x["date"] <= start
                and (
                    datetime.fromisoformat(start) - datetime.fromisoformat(t[:10])
                ).days
                <= 3
            ]
            prior = sorted(prior)[-1:]
            signal = any(
                h["symbol"] == s and start <= h.get("proposed", "")[:10] < end
                for h in data.get("history", [])
            )
            hits = sorted(
                [
                    h
                    for h in data.get("history", [])
                    if h["symbol"] == s and start <= h.get("proposed", "")[:10] < end
                ],
                key=lambda h: h["proposed"],
            )
            price = hits[0].get("signal_price") if hits else None
            before = (
                100 * (price / r["start_price"] - 1)
                if price and r.get("start_price")
                else None
            )
            after = (
                100 * (r["end_price"] / price - 1)
                if price and r.get("end_price")
                else None
            )
            label = (
                (
                    "non valutabile"
                    if before is None
                    else (
                        "anticipata"
                        if before <= 0
                        else "tempestiva" if before < r["return"] / 2 else "tardiva"
                    )
                )
                if signal
                else "analizzata e scartata" if prior else "non monitorata"
            )
            category = (
                "intercettata" if signal else "mancata" if prior else "non_monitorata"
            )
            # no new episode for overlapping rolling windows
            if any(x["symbol"] == s and x["date"] >= start for x in archive.values()):
                continue
            archive[key] = {
                **r,
                "detail": label,
                "signal_price": price,
                "before": before,
                "after": after,
                "lead_days": (
                    (
                        datetime.fromisoformat(end)
                        - datetime.fromisoformat(hits[0]["proposed"][:10])
                    ).days
                    if hits
                    else None
                ),
                "category": category,
                "classification_note": (
                    "Segnale prima della fine della finestra; non prova anticipo del rialzo"
                    if signal
                    else (
                        "Analisi documentata prima o alla data iniziale"
                        if prior
                        else "Copertura precedente non dimostrata"
                    )
                ),
                "first_seen": now,
                "evidence": prior,
                "reference": r.get("end_price"),
                "latest": r.get("end_price"),
                "performance": 0 if r.get("end_price") else None,
                "peak": 0,
                "trough": 0,
                "horizons": {},
            }
    m["missed"] = archive
    return archive


def follow(episode, observations):
    ref = episode.get("reference")
    if not ref:
        return
    for day, price in sorted(observations.items()):
        if (
            day <= episode["first_seen"][:10]
            or day <= episode.get("last_follow_date", "")
            or price <= 0
        ):
            continue
        ret = 100 * (price / ref - 1)
        n = episode.get("sessions", 0) + 1
        episode.update(
            latest=price,
            performance=ret,
            peak=max(episode["peak"], ret),
            trough=min(episode["trough"], ret),
            sessions=n,
            last_follow_date=day,
        )
        if n in (1, 5, 10, 20, 30, 60, 90):
            episode["horizons"][str(n)] = ret
