MIN_SCORE = 60
"""Experimental cross-symbol price analogues and headline screening."""
from validation5 import interval, label
import re, datetime as dt, math
from urllib.parse import urlparse
import numpy as np
import market as yf

TARGETS = (20, 50, 100, 500, 1000)
POS = r"\b(approval|approved|awarded|contract|partnership|beats estimates|raises guidance|positive trial results)\b"
NEG = (
    r"\b(offering|dilution|bankruptcy|default|delisting|reverse split|trial failure)\b"
)
RUM = r"\b(rumou?rs?|reportedly|speculation|unconfirmed|in talks|could|may)\b"


def classify(title):
    if re.search(
        r"\b(no evidence of|rules out|denies|smentisce|esclude)\s+(?:a |an )?(?:bankruptcy|default|offering|dilution|fallimento)\b",
        title,
        re.I,
    ):
        return "neutro"
    if re.search(
        r"\b(approval denied|approval withdrawn|cuts guidance|recall|lawsuit|fallimento|diluizione|revoca|respint[oa]|non approvat[oa]|perde il contratto|abbassa le stime)\b",
        title,
        re.I,
    ):
        return "rischio"
    if re.search(
        r"\b(rumor|presunto|possibile|potrebbe|indiscrezioni|in trattativa|seeks approval|pending approval|awaits approval)\b",
        title,
        re.I,
    ):
        return "indiscrezione"
    if re.search(NEG, title, re.I) or re.search(
        r"\b(fail(?:s|ed)? to|denied|reject(?:s|ed)?|not approved|no approval|does not|senza approvazione)\b",
        title,
        re.I,
    ):
        return "rischio"
    if re.search(RUM, re.sub(r"May +[0-9]+", "", title), re.I):
        return "indiscrezione"
    return (
        "catalizzatore possibile"
        if re.search(
            POS
            + r"|\b(approvat[oa]|ottiene contratto|accordo firmato|alza le stime)\b",
            title,
            re.I,
        )
        else "neutro"
    )


def news(symbol, name=""):
    try:
        raw = yf.Ticker(symbol).get_news(count=15)
    except Exception:
        return {"status": "unavailable", "items": [], "score": 0}
    items = []
    seen = set()
    now = dt.datetime.now(dt.timezone.utc)
    for item in raw or []:
        if not isinstance(item, dict):
            continue
        c = item.get("content") or item
        if not isinstance(c, dict):
            continue
        title = c.get("title", "")
        stamp = c.get("pubDate") or c.get("providerPublishTime")
        provider = c.get("provider") or {}
        source = (
            provider.get("displayName", "")
            if isinstance(provider, dict)
            else str(provider)
        )
        if not isinstance(title, str):
            continue
        canonical = c.get("canonicalUrl")
        link = (canonical.get("url") if isinstance(canonical, dict) else None) or c.get(
            "link", ""
        )
        try:
            u = urlparse(link)
            if u.scheme != "https" or not u.hostname or u.username:
                link = ""
        except (ValueError, TypeError, AttributeError):
            link = ""
        try:
            date = (
                dt.datetime.fromtimestamp(stamp, dt.timezone.utc)
                if isinstance(stamp, (int, float))
                else dt.datetime.fromisoformat(stamp.replace("Z", "+00:00"))
            )
            age = (now - date).total_seconds() / 86400
        except Exception:
            continue
        fingerprint = " ".join(re.findall(r"\w+", title.casefold()))
        if not fingerprint or not 0 <= age <= 7 or fingerprint in seen:
            continue
        seen.add(fingerprint)
        label = classify(title)
        ticker = symbol.split(".")[0]
        words = [
            w
            for w in re.findall(r"\w+", name.casefold())
            if w
            not in {
                "inc",
                "plc",
                "corp",
                "ltd",
                "the",
                "corporation",
                "limited",
                "sa",
                "spa",
                "group",
                "holdings",
                "co",
            }
        ]
        issuer = " ".join(words[:2])
        related = bool(
            re.search(
                r"(?:\$|(?:NYSE|NASDAQ|MIL):\s*)" + re.escape(ticker) + r"\b", title
            )
            or len(ticker) >= 3
            and ticker not in {"ALL", "FOR", "ARE", "NOW", "CEO", "NEW"}
            and re.search(r"\b" + re.escape(ticker) + r"\b", title)
            or len(issuer) >= 4
            and re.search(r"\b" + re.escape(issuer) + r"\b", fingerprint)
        )
        if not related:
            label = "pertinenza non confermata"
        items.append(
            dict(
                related=related,
                official=(
                    urlparse(link or "").hostname in ("sec.gov", "www.sec.gov")
                    if isinstance(link, str)
                    else False
                ),
                title=title,
                source=source or c.get("publisher", ""),
                date=date.isoformat(),
                url=(
                    link
                    if isinstance(link, str) and urlparse(link).scheme == "https"
                    else ""
                ),
                label=label,
            )
        )
    return {
        "status": "available" if items else "empty",
        "items": items,
        "score": max(
            0,
            min(
                25,
                10 * sum(i["label"] == "catalizzatore possibile" for i in items)
                - 15 * sum(i["label"] == "rischio" for i in items),
            ),
        ),
    }


def vector(a):
    return [
        float(np.log1p(max(0, a.rvol))),
        float(a.change) / 5,
        float(a.week) / 10,
        float(a.compression),
        float(a.rsi) / 25,
    ]


def compare(row, pool):
    v = np.array(row.pop("_vector"))
    candidates = []
    for e in pool:
        if e["symbol"] == row["symbol"] or e["end"] >= row["date"]:
            continue
        dist = float(np.linalg.norm(v - np.array(e["v"])))
        if math.isfinite(dist) and dist <= 1.5:
            candidates.append((dist, e))
    candidates.sort(key=lambda x: x[0])
    selected = []
    counts = {}
    for _, e in candidates:
        s = e["symbol"]
        counts[s] = counts.get(s, 0) + 1
        if counts[s] <= 3:
            selected.append(e)
        if len(selected) >= 300:
            break
    n = len(selected)
    companies = len(set(e["symbol"] for e in selected))
    sufficient = n >= 50 and companies >= 20
    freq = {}
    timing = {}
    for t in (10, *TARGETS):
        hits = [e["hits"][str(t)] for e in selected if e["hits"][str(t)] is not None]
        freq[str(t)] = round(100 * len(hits) / n, 1) if sufficient else None
        timing[str(t)] = (
            float(np.median(hits)) if sufficient and len(hits) >= 10 else None
        )
    down = {
        str(t): (
            round(
                100
                * sum(e.get("down", {}).get(str(t)) is not None for e in selected)
                / n,
                1,
            )
            if sufficient and all("down" in e for e in selected)
            else None
        )
        for t in (10, 20, 30, 50)
    }
    short = {
        direction: (
            round(
                100
                * sum((e.get(field, {}).get("10") or 999) <= 10 for e in selected)
                / n,
                1,
            )
            if sufficient and all(field in e for e in selected)
            else None
        )
        for direction, field in (("up", "hits"), ("down", "down"))
    }
    first = [e for e in selected if e.get("down") is not None]
    decisive = [
        e
        for e in first
        if (e["hits"]["10"] or 999) != (e["down"].get("10") or 999)
        and min(e["hits"]["10"] or 999, e["down"].get("10") or 999) <= 10
    ]
    before = (
        round(
            100
            * sum(
                (e["hits"]["10"] or 999) < (e["down"].get("10") or 999)
                for e in decisive
            )
            / len(decisive),
            1,
        )
        if sufficient and len(decisive) >= 30
        else None
    )
    before20 = [v for e in selected if (v := label(e, 20, 90, True)) is not None]
    by_time = {}
    for t in TARGETS:
        hits = [e["hits"][str(t)] for e in selected if e["hits"][str(t)]]
        if not sufficient or len(hits) < 10:
            if t >= 500:
                freq[str(t)] = None
            continue
        by_time[str(t)] = {
            str(days): dict(percent=round(100 * k / n, 1), ci95=interval(k, n))
            for days in (5, 10, 20, 60, 90)
            if (k := sum(x <= days for x in hits)) >= 10
        }
    return dict(
        experimental=True,
        by_time=by_time,
        before20=(
            round(100 * sum(before20) / len(before20), 1)
            if sufficient and len(before20) >= 50
            else None
        ),
        n=n,
        companies=companies,
        prob=freq,
        down=down,
        short=short,
        timing=timing,
        sufficient=sufficient,
        up_before_down=before,
        decisive_n=len(decisive),
    )


def enrich(rows):
    from archive42 import archive, validate

    pool = archive([e for r in rows for e in r.pop("_events", [])])
    validate(pool)
    from ml42 import fit

    from audit501 import independent

    as_of = min((r["date"] for r in rows), default="0000")
    models, validation = fit(
        list(independent([e for e in pool if e["end"] < as_of])), as_of
    )
    validation.update(as_of=as_of, operational=False, model="5.0.1")
    for r in rows:
        # Missing indicators are not evidence of a zero probability.
        probs = {k: None for k in models}
        try:
            v = np.asarray(r.get("_vector"), dtype=float)
            valid = v.shape == (5,) and bool(np.isfinite(v).all())
        except (TypeError, ValueError, OverflowError):
            valid = False
        status = "available" if models else "insufficient"
        if not valid:
            status = "invalid_features"
            r["_vector"] = [float("nan")] * 5
            print(f"ML skipped: {r['symbol']} (invalid features)")
        else:
            for k, m in models.items():
                try:
                    p = float(m.predict_proba([v])[0, 1])
                    if not math.isfinite(p) or not 0 <= p <= 1:
                        raise ValueError("Invalid probability")
                    probs[k] = round(p * 100, 1)
                except Exception as exc:
                    status = "prediction_error"
                    print(f"ML skipped: {r['symbol']} {k} ({type(exc).__name__})")
        r["ml"] = {
            "experimental": True,
            "validation": validation,
            "prob": probs,
            "status": status,
        }
        peers = [
            x["week"]
            for x in rows
            if x.get("sector")
            and x.get("sector") == r.get("sector")
            and x.get("symbol") != r["symbol"]
            and x.get("date") == r["date"]
            and x.get("week") is not None
        ]
        if peers and "week" in r:
            r.setdefault("experimental_features", {}).update(
                peers=len(peers), relative_week=r["week"] - float(np.median(peers))
            )
        r["technical_score"] = r["score"]
        r["comparison"] = compare(r, pool)
        r["news"] = (
            news(r["symbol"], r.get("name", ""))
            if r["signal"]
            else {"status": "not_scanned", "items": [], "score": 0}
        )
        if r["signal"] and r.get("exchange_code") in (
            "NMS",
            "NCM",
            "NGM",
            "ASE",
            "PCX",
            "NYQ",
        ):
            from filings import filings

            r["filings"] = filings(r["symbol"])
        c = r["comparison"]
        risk = any(i["label"] == "rischio" for i in r["news"]["items"])
        r["score"] = round(
            0.5 * r["technical_score"]
            + 0.8 * r["news"]["score"]
            + (30 * (c["prob"]["20"] or 0) / 100 if c["sufficient"] else 0)
        )
        reasons = []
        if not r["signal"]:
            reasons.append("Segnale tecnico assente")
        if not c["sufficient"]:
            reasons.append("Storico insufficiente")
        if r["news"]["status"] in ("unavailable", "not_scanned"):
            reasons.append("Notizie non verificate")
        if risk:
            reasons.append("Notizia di rischio")
        if r["score"] < MIN_SCORE:
            reasons.append("Score inferiore a 60")
        r["qualification_reasons"] = reasons
        r["qualified"] = not reasons
        r["signal_type"] = (
            "PRE-PUMP CATALIZZATORE" if r["news"]["score"] > 0 else "PRE-PUMP TECNICO"
        )
    return sorted(rows, key=lambda r: (r["qualified"], r["score"]), reverse=True)
