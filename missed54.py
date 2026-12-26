"""Research-only audit of observed daily advances; never creates trading signals.

The broad job reuses its downloaded OHLCV bars. The independent bounded job
verifies the instrument/calendar and links recorded, timestamped evidence.
Recomputed technical features are deliberately not the original scanner score.
"""
from datetime import datetime, timedelta, timezone
import json
import gzip
import math
from pathlib import Path
import time

THRESHOLD = 15.0
LOOKBACK_SESSIONS = 5
MAX_IDENTIFICATIONS = 8
BUDGET_SECONDS = 105
PATH = Path("docs/data.json")
CANDIDATES = Path("docs/candidates.json")


def finite(x):
    try:
        n = float(x)
        return n if math.isfinite(n) else None
    except (ValueError, TypeError, OverflowError):
        return None


def timestamp(x):
    try:
        t = datetime.fromisoformat(x.replace("Z", "+00:00"))
        return t if t.tzinfo else None
    except (ValueError, TypeError, AttributeError):
        return None


def tech(row):
    """Same technical formula as engine.analyze, not intelligence.enrich."""
    vals = {k: finite(row.get(k)) for k in
            ("price", "rvol", "change", "week", "rsi", "obv", "compression")}
    if any(vals[k] is None for k in ("rvol", "change", "week", "rsi", "obv", "compression")):
        vals["technical_raw"] = None
    else:
        vals["technical_raw"] = round(
            min(25, max(0, vals["rvol"]) * 4)
            + (20 if -2 <= vals["change"] <= 8 else 0)
            + (20 if vals["obv"] > 0 else 0)
            + (20 if vals["compression"] < .8 else 0)
            + (15 if 40 <= vals["rsi"] <= 70 else 0)
        )
    return vals


def reasons(row, stage):
    """Technical subset only. No invented full score, news or EUR turnover."""
    tests = (
        (("rvol", lambda x: x >= 1.5, "Volumi relativi sotto 1,5"),
         ("change", lambda x: -10 <= x <= 15, "Variazione giornaliera fuori -10/+15%"),
         ("week", lambda x: -30 <= x <= 30, "Variazione 5 sedute fuori -30/+30%"))
        if stage == "broad" else
        (("rvol", lambda x: x >= 3, "Volumi relativi sotto 3"),
         ("change", lambda x: -5 <= x <= 12, "Variazione giornaliera fuori -5/+12%"),
         ("week", lambda x: -20 <= x <= 25, "Variazione 5 sedute fuori -20/+25%"))
    )
    return [label for k, check, label in tests
            if row.get(k) is not None and not check(row[k])]


def collect(symbol, bars, bad, features, observed, started, previous=None):
    """Pure collection, no provider or trading side effects; can include
    provisional bars which the later calendar check MUST reject."""
    if not started or not timestamp(started) or len(bars) < 2:
        return []
    out = []
    for i in range(max(1, len(bars) - LOOKBACK_SESSIONS), len(bars)):
        day = bars.index[i].date().isoformat()
        if day < started[:10]:
            continue
        r = finite(features.iloc[i].get("change"))
        if r is None or r + 1e-9 < THRESHOLD:
            continue
        start = bars.index[i].date() - timedelta(days=30)
        idx = [j for j in range(max(0, i - 45), i)
               if bars.index[j].date() >= start]
        # Prior rows and indicators exclude the rally bar entirely.
        preceding = [
            {"date": bars.index[j].date().isoformat(),
             "close": finite(bars.Close.iloc[j]),
             "volume": finite(bars.Volume.iloc[j])}
            for j in idx
        ]
        prior = [{"date": bars.index[j].date().isoformat(), **tech(features.iloc[j])}
                 for j in idx[-5:]]
        # Up to 41 earlier session labels prove contiguous inputs for the
        # longest preceding feature window and the event/previous close.
        dates = [t.date().isoformat() for t in bars.index[max(0, i-41):i+1]]
        flags = bad.iloc[max(0, i-41):i+1]
        event_bad = bool(bad.iloc[max(0, i-20):i+1].any())
        prior_bad = bool(flags.iloc[:-1].any())
        out.append({
            "symbol": symbol, "date": day, "observed_at": observed,
            "return_pct": r, "previous_close": finite(bars.Close.iloc[i-1]),
            "close": finite(bars.Close.iloc[i]), "volume": finite(bars.Volume.iloc[i]),
            "previous_date": bars.index[i-1].date().isoformat(),
            "event_rvol": finite(features.iloc[i].get("rvol")),
            "preceding": preceding, "prior_features": prior,
            "quality_dates": dates, "event_bad": event_bad, "prior_bad": prior_bad,
            "prior_broad": previous,
        })
    return out


def brief_meta(meta):
    return {k: meta.get(k) for k in
            ("name", "exchange_code", "currency", "sector",
             "industry", "classification_verified", "identity_version")}


def event_key(p):
    return p["symbol"] + "|" + p["date"]


def evaluate(p, meta, cal, data, archived=()):
    """Result status, case. Session-close checks are historical as-of observed."""
    if not meta.get("classification_verified") or meta.get("identity_version") != 2:
        return "identità non verificata", None
    observed = timestamp(p["observed_at"])
    started = timestamp(data.get("experiment", {}).get("started"))
    if observed is None or started is None or not cal.is_session(p["date"]):
        return "dati insufficienti", None
    opening, closing = cal.session_open(p["date"]), cal.session_close(p["date"])
    if closing <= started:
        return "prima del Giorno Zero", None
    if observed < closing:
        return "barra non conclusa", None
    if p["previous_date"] != str(cal.previous_session(p["date"]).date()):
        return "seduta precedente mancante", None
    if p["event_bad"]:
        return "split o variazione sospetta", None
    if not (p["previous_close"] and p["close"] and
            p["return_pct"] >= THRESHOLD - 1e-9):
        return "dati insufficienti", None
    actual_days = p["quality_dates"]
    contiguous = (len(actual_days) >= 26 and
                  actual_days == [str(x.date()) for x in
                                  cal.sessions_in_range(actual_days[0], actual_days[-1])])
    cutoff = max(started, opening - timedelta(days=30))
    s = p["symbol"]
    signals, during = [], []
    for h in data.get("history", []):
        when = timestamp(h.get("proposed"))
        if h.get("symbol") != s or not when or not cutoff <= when < closing:
            continue
        (signals if when < opening else during).append((when, h))
    prior = []
    for stamp, record in data.get("monitor", {}).get("coverage_history", {}).get(s, {}).items():
        when = timestamp(stamp)
        if when and cutoff <= when < opening and isinstance(record.get("date"), str) and record["date"] < p["date"]:
            prior.append((when, record))
    last_prior = max(prior, default=None, key=lambda x:x[0])
    broad_options = []
    for b in [p.get("prior_broad"), *archived]:
        t = timestamp(b.get("at")) if b else None
        if t and cutoff <= t < opening and b.get("covered"):
            broad_options.append((t, b))
    broad = max(broad_options, default=(None, None), key=lambda x:x[0])[1]
    sig = max(signals, default=None, key=lambda x:x[0])
    intra = min(during, default=None, key=lambda x:x[0])
    if sig:
        category = "intercettata_prima"
    elif intra:
        category = "segnalata_in_seduta"
    elif last_prior:
        category = "analizzata_senza_segnale"
    elif broad:
        category = "solo_generale"
    else:
        category = "copertura_non_dimostrata"
    original = None
    if last_prior:
        t, row = last_prior
        original = {"at": t.isoformat(), **{k: row.get(k) for k in
                   ("date", "score", "qualified", "rvol", "reasons", "analysis", "news")}}
    original_signal = None
    if sig or intra:
        t, h = sig or intra
        original_signal = {"at": t.isoformat(), "score": h.get("score"),
                           "price": h.get("signal_price"), "date": h.get("date")}
    past = p["prior_features"] if contiguous and not p["prior_bad"] else []
    previous = past[-1] if past else None
    # Nothing here is an actual historical signal, unless separately documented.
    return "verificata", {
        "symbol": s, "date": p["date"], "observed_at": p["observed_at"],
        "name": meta.get("name") or s, "currency": meta.get("currency"),
        "exchange": meta.get("exchange_code"), "sector": meta.get("sector"),
        "industry": meta.get("industry"), "return_pct": p["return_pct"],
        "previous_close": p["previous_close"], "close": p["close"],
        "volume": p["volume"], "event_rvol": p["event_rvol"] if contiguous and not p["prior_bad"] else None,
        "category": category, "original": original, "signal": original_signal,
        "prior_broad": broad, "preceding": p["preceding"] if contiguous and not p["prior_bad"] else [],
        "prior_features": past,
        "reconstructed_broad_reasons": reasons(previous, "broad") if previous else [],
        "reconstructed_deep_reasons": reasons(previous, "deep") if previous else [],
        "technical_status": "ricostruzione parziale" if previous else "dati precedenti insufficienti",
        "news_status": "non ricostruite; solo eventuali dati originari registrati",
        "before_session": opening.isoformat(), "session_close": closing.isoformat(),
    }


def merge_pending(state, parts):
    """Preserve unverified records across shard replacement; only a newer
    observation may replace pending evidence. Confirmed cases are immutable."""
    pending = state.setdefault("pending", {})
    cases = state.setdefault("cases", {})
    checked = state.setdefault("checked", {})
    for part in parts.values():
        for p in part.get("daily_jumps54", []):
            key = event_key(p)
            if key in cases or p["observed_at"] <= checked.get(key, {}).get("at", ""):
                continue
            if key not in pending or p["observed_at"] > pending[key]["probe"]["observed_at"]:
                pending[key] = {"probe": p, "tries": 0}
    return pending


def archived_broad_index(pending, root=Path("archive/v5/broad")):
    """Optional read-only proof from recorded, immutable broad snapshots.
    Only relevant months and symbols; no external data, no synthetic coverage.
    The original shard update must precede the event session in evaluate().
    """
    if not pending or not root.exists():
        return {}
    dates = [datetime.fromisoformat(x["probe"]["date"]).date() for x in pending.values()]
    first, last = min(dates) - timedelta(days=31), max(dates)
    months = {(first + timedelta(days=i)).strftime("%Y-%m")
              for i in range((last-first).days+1)}
    symbols = {x["probe"]["symbol"] for x in pending.values()}
    result = {}
    files = sorted((path for month in months for path in (root/month).glob("*.json.gz")))
    # Normal rotation is ~3 snapshots/day. Bound historical reads even if
    # a large backlog or abnormal archive growth exists.
    for path in files[-250:]:
        try:
            with gzip.open(path, "rt", encoding="utf-8") as f:
                part = json.load(f)
            at = timestamp(part.get("updated"))
            if not at or not first <= at.date() <= last:
                continue
            present = symbols.intersection(part.get("covered_symbols", []))
            if not present:
                continue
            ranked = {r["symbol"]: r for r in part.get("rows", []) if r.get("symbol") in present}
            for symbol in present:
                result.setdefault(symbol, []).append({
                    "at": at.isoformat(), "covered": True, "candidate": ranked.get(symbol),
                    "archive": path.stem.split(".")[0],
                })
        except (OSError, ValueError, TypeError, KeyError):
            continue
    return result


def summarize(state):
    from collections import Counter
    cases = state.get("cases", {})
    why = Counter(r["category"] for r in cases.values())
    filters = Counter(reason for r in cases.values() if
                      r["category"] != "intercettata_prima"
                      for reason in r.get("reconstructed_broad_reasons", []))
    return {"verified": len(cases), "categories": dict(why),
            "reconstructed_broad_filters": dict(filters),
            "pending": len(state.get("pending", {})),
            "not_verified": dict(Counter(x["status"] for x in state.get("checked", {}).values()
                                         if x["status"] != "verificata"))}


def main():
    from storage import save
    from identity import identify
    from market import calendar
    data = json.loads(PATH.read_text())
    if not data.get("experiment", {}).get("started"):
        return
    parts = json.loads(CANDIDATES.read_text()).get("parts", {}) if CANDIDATES.exists() else {}
    state = data.setdefault("monitor", {}).setdefault("missed54", {})
    state["threshold"] = THRESHOLD
    state["lookback_sessions"] = LOOKBACK_SESSIONS
    state["version"] = "5.4"
    pending = merge_pending(state, parts)
    deadline = time.monotonic() + BUDGET_SECONDS
    remaining = MAX_IDENTIFICATIONS

    def persist():
        state["summary"] = summarize(state)
        state["updated"] = datetime.now(timezone.utc).isoformat()
        state["coverage"] = {k: {"at": part.get("updated"), "processed": part.get("count"),
                                  "audit_enabled": "daily_jumps54" in part, "audit_errors": part.get("audit_errors54", 0)}
                             for k, part in parts.items()}
        save(PATH, data)

    persist()  # queue survives even if the bounded independent job is stopped
    archived = archived_broad_index(pending)
    # Already validated metadata first, then oldest unresolved observations.
    for key, entry in sorted(list(pending.items()), key=lambda pair:
                             (not bool(pair[1]["probe"].get("meta")),
                              pair[1]["probe"]["observed_at"])):
        if time.monotonic() >= deadline:
            break
        p = entry["probe"]
        meta = p.get("meta")
        if not meta:
            if remaining <= 0:
                continue
            remaining -= 1
            try:
                meta = brief_meta(identify(p["symbol"]))
            except Exception as exc:
                entry["tries"] += 1
                entry["status"] = "identificazione non disponibile"
                if str(exc).startswith("ESCLUSO:") or entry["tries"] >= 3:
                    state["checked"][key] = {"at": p["observed_at"], "status": entry["status"]}
                    pending.pop(key)
                persist()
                continue
        try:
            status, case = evaluate(p, meta, calendar(meta["exchange_code"]), data, archived.get(p["symbol"], ()))
        except Exception:
            status, case = "calendario o dati non verificabili", None
        state["checked"][key] = {"at": p["observed_at"], "status": status}
        if case is not None:
            state["cases"][key] = case
        pending.pop(key)
        persist()
    persist()


if __name__ == "__main__":
    main()
