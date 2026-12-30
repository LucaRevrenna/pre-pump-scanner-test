"""Research-only, independent US close leaderboard. No orders/signals.
Yahoo coverage is not an authoritative exchange-wide ranking. Never infer
missing observations, change historic signals or use a subsequent session.
"""
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
import math
import json
import re
import csv
import io
from missed54 import timestamp, finite, archived_broad_index, reasons

LIMIT = 30
EXCHANGES = {"NMS", "NGM", "NCM", "NYQ", "ASE", "PCX"}
EXCLUDED = re.compile(r"\b(?:etf|etn|exchange.traded|acquisition|blank[ -]check|spac|warrants?|preferred|preference|rights?|units?|closed.end|investment fund|depositary shares)\b", re.I)
PATH = Path("docs/data.json")


def latest_session(cal, now):
    day = cal.date_to_session(now.astimezone(cal.tz).date(), direction="previous")
    if cal.session_close(day) + timedelta(minutes=30) > now:
        day = cal.previous_session(day)
    # Retry only in the interval before the next regular session opens.
    if now >= cal.session_open(cal.next_session(day)):
        return None
    return day


def quote_time(raw):
    if isinstance(raw, datetime):
        return raw if raw.tzinfo else None
    if isinstance(raw, (int, float)):
        try:
            return datetime.fromtimestamp(raw, timezone.utc)
        except (ValueError, OverflowError, OSError):
            return None
    return timestamp(raw)


def parse_directory(content):
    """Use exchange listing metadata, not Yahoo's often broad EQUITY label."""
    reader = csv.DictReader(io.StringIO(content), delimiter="|")
    fields = set(reader.fieldnames or [])
    if not {"ETF", "Test Issue", "Security Name"} <= fields or not fields & {"Symbol", "ACT Symbol"}:
        raise ValueError("directory non valida")
    result = {}
    for row in reader:
        name = row.get("Security Name") or ""
        if not name or not row.get("ETF") or not row.get("Test Issue"):
            continue
        eligible = (row["ETF"] == "N" and row["Test Issue"] == "N"
                    and not EXCLUDED.search(name)
                    and not re.search(r"\b(?:wts?|rts?|subscription|fund|notes?|bonds?|debentures?)\b", name, re.I))
        for field in ("Symbol", "ACT Symbol", "NASDAQ Symbol", "CQS Symbol"):
            symbol = (row.get(field) or "").strip().upper().replace(".", "-")
            if symbol and re.fullmatch(r"[A-Z0-9][A-Z0-9-]{0,20}", symbol):
                result[symbol] = result.get(symbol, True) and eligible
    if not result:
        raise ValueError("directory vuota")
    return result


def load_directory():
    import requests
    result = {}
    for name in ("nasdaqlisted", "otherlisted"):
        response = requests.get(
            f"https://www.nasdaqtrader.com/dynamic/SymDir/{name}.txt", timeout=20)
        response.raise_for_status()
        for symbol, eligible in parse_directory(response.text).items():
            result[symbol] = result.get(symbol, True) and eligible
    return result


def ranking(quotes, opening, closing, directory):
    """Rank current-session eligible exchange listings; uncertainty excluded."""
    rows, seen = [], set()
    rejected = Counter()
    for q in quotes:
        s = str(q.get("symbol") or "").upper()
        name = str(q.get("longName") or q.get("shortName") or s)
        if q.get("exchange") not in EXCHANGES or q.get("quoteType") != "EQUITY":
            rejected["mercato o tipo non pertinente"] += 1
            continue
        if not re.fullmatch(r"[A-Z0-9][A-Z0-9.-]{0,20}", s) or EXCLUDED.search(name):
            rejected["strumento escluso"] += 1
            continue
        if directory.get(s.replace(".", "-")) is not True:
            rejected["strumento escluso o non presente nella directory"] += 1
            continue
        when = quote_time(q.get("regularMarketTime"))
        if when is None or not opening <= when <= closing + timedelta(minutes=20):
            rejected["quotazione fuori seduta"] += 1
            continue
        pct = finite(q.get("regularMarketChangePercent"))
        close = finite(q.get("regularMarketPrice"))
        if pct is None or close is None or close <= 0 or q.get("currency") != "USD":
            rejected["prezzo, valuta o variazione non verificabili"] += 1
            continue
        if pct <= 0:
            continue
        normalized = s.replace(".", "-")
        if normalized in seen:
            rejected["duplicato"] += 1
            continue
        seen.add(normalized)
        rows.append(dict(symbol=s, name=name, exchange=q["exchange"],
                         currency=q.get("currency"), return_pct=pct,
                         quote_at=when.isoformat(), session_quote=True, close=close,
                         identity_status="directory NasdaqTrader e classificazione Yahoo"))
    rows.sort(key=lambda r: (-r["return_pct"], r["symbol"]))
    return [dict(r, rank=i) for i, r in enumerate(rows[:LIMIT], 1)], dict(rejected)


def evidence(symbol, data, opening, closing, start, broad=(), exchange=None):
    """Observed five-session window + signal on rally day; no replay."""
    signals, intra = [], []
    records = data.get("history", []) + data.get("postmarket", {}).get("signals", [])
    for h in records:
        when = timestamp(h.get("proposed"))
        if h.get("symbol") != symbol or not when or not start <= when < closing:
            continue
        if exchange and h.get("exchange_code") and h["exchange_code"] != exchange:
            continue
        (signals if when < opening else intra).append((when, h))
    prior = []
    for stamp, record in data.get("monitor", {}).get("coverage_history", {}).get(symbol, {}).items():
        at = timestamp(stamp)
        if at and start <= at < opening:
            prior.append((at, record))
    last = max(prior, default=None, key=lambda x:x[0])
    observations = []
    for b in broad:
        at = timestamp(b.get("at"))
        if at and start <= at < opening and b.get("covered"):
            observations.append((at, b))
    candidate = max((x for x in observations if x[1].get("candidate")), default=None, key=lambda x:x[0])
    general = max(observations, default=None, key=lambda x:x[0])
    signal = min(signals or intra, default=None, key=lambda x:x[0])
    category = ("intercettata_prima" if signals else "segnalata_in_seduta" if intra
                else "analizzata_senza_segnale" if last else "candidato_generale" if candidate
                else "solo_generale" if general else "copertura_non_dimostrata")
    out = dict(category=category)
    if signal:
        at, h = signal
        original = h.get("original_analysis") or h
        out["signal"] = dict(at=at.isoformat(), score=finite(original.get("score")),
                             mode="postmarket" if h.get("postmarket") else "storico")
    if last:
        at, record = last
        out["original"] = dict(at=at.isoformat(), score=finite(record.get("score")),
                               reasons=record.get("reasons") or [], qualified=record.get("qualified"))
    if candidate or general:
        at, b = candidate or general
        out["broad"] = dict(at=at.isoformat(), candidate=bool(b.get("candidate")),
                            archive=b.get("archive"))
    return out


def preceding(frame, sessions, quote):
    """Require consecutive sessions and reconcile close with ranking.
    Exactly five returns, with each RVOL using only its preceding 20 bars.
    Large jumps remain in ranking but are marked unverified by quality gate.
    """
    from quality421 import checked
    from engine import features
    dates = [str(x.date()) for x in frame.index]
    wanted = [str(x.date()) for x in sessions]
    result = dict(quality="non verificato", prior_status="sedute precedenti mancanti")
    if len(set(dates)) != len(dates):
        return dict(result, quality_reason="date duplicate")
    def select(names):
        if not set(names) <= set(dates):
            raise ValueError("sedute mancanti")
        return frame.iloc[[dates.index(x) for x in names]].copy()
    try:
        event, bad = checked(select(wanted[-2:]))
        if bad.any() or "Stock Splits" not in event:
            raise ValueError("rialzo estremo o rettifica da verificare")
        pct = float((event.Close.iloc[-1] / event.Close.iloc[-2]-1)*100)
        if abs(pct-quote["return_pct"]) > max(.15, abs(pct)*.01):
            raise ValueError("rialzo non riconciliato con classifica")
        if quote.get("close") is None or not math.isclose(event.Close.iloc[-1], quote["close"], rel_tol=.005):
            raise ValueError("chiusura non riconciliata")
        if not quote.get("session_quote"):
            raise ValueError("orario classifica non verificato")
        result.update(quality="verificato", verified_return_pct=pct)
    except (ValueError, KeyError) as exc:
        result["quality_reason"] = str(exc)[:160]
    # The preceding interval is independent of the event's quality.
    try:
        prior, bad = checked(select(wanted[:-1]))
        if len(prior) < 26 or bad.any() or "Stock Splits" not in prior:
            raise ValueError("rettifica o storico precedente incompleto")
    except (ValueError, KeyError) as exc:
        return dict(result, prior_status=str(exc)[:160])
    f = features(prior)
    days = []
    for i in range(len(prior)-5, len(prior)):
        r = f.iloc[i]
        days.append(dict(date=str(prior.index[i].date()), close=float(prior.Close.iloc[i]),
                         change=finite(r["change"]), rvol=finite(r["rvol"]),
                         turnover_usd=finite(r["turnover"]), rsi=finite(r["rsi"]), week=finite(r["week"])))
    last = days[-1]
    result.update(prior_status="ricostruzione tecnica", days=days,
                  prior_return_pct=float((prior.Close.iloc[-1]/prior.Close.iloc[-6]-1)*100),
                  max_rvol=max((x["rvol"] for x in days if x["rvol"] is not None), default=None),
                  broad_reasons=reasons(last, "broad"), deep_reasons=reasons(last, "deep"))
    return result


def summarize(rows):
    counts = Counter(r["category"] for r in rows)
    verified = [r for r in rows if r.get("quality") == "verificato"]
    observed = [r for r in verified if r["category"] != "copertura_non_dimostrata"]
    hit = sum(r["category"] == "intercettata_prima" for r in observed)
    return dict(count=len(rows), verified=len(verified), categories=dict(counts),
                prior_confirmed=hit, coverage_denominator=len(observed),
                capture_pct=round(100*hit/len(observed), 1) if observed else None)


def main():
    from market import calendar, screen, batch_history
    from storage import save, archive
    from yfinance import EquityQuery
    now = datetime.now(timezone.utc)
    cal = calendar("NMS")
    day = latest_session(cal, now)
    data = json.loads(PATH.read_text())
    started = timestamp(data.get("experiment", {}).get("started"))
    if day is None or started is None:
        return
    opening, closing = cal.session_open(day), cal.session_close(day)
    if closing <= started:
        return
    date = str(day.date())
    state = data.setdefault("monitor", {}).setdefault("top30", {"sessions": {}})
    reports = state["sessions"]
    if reports.get(date, {}).get("finished"):
        return
    start_day = day
    for _ in range(5):
        start_day = cal.previous_session(start_day)
    start = max(started, cal.session_open(start_day))
    report = reports.get(date)
    if not report or not report.get("rows"):
        try:
            directory = load_directory()
            quotes = []
            for offset in range(0, 1000, 250):
                response = screen(EquityQuery("eq", ["region", "us"]), size=250,
                                  offset=offset, sortField="percentchange", sortAsc=False)
                page = response.get("quotes", [])
                quotes.extend(page)
                rows, rejected = ranking(quotes, opening, closing, directory)
                if len(rows) >= LIMIT or len(page) < 250:
                    break
        except Exception as exc:
            state["status"] = "classifica non disponibile: " + type(exc).__name__
            state["last_attempt"] = now.isoformat()
            state["attempted_session"] = date
            save(PATH, data)
            return
        if not rows or not any(r["session_quote"] for r in rows):
            state["status"] = "classifica assente o riferita a un'altra seduta"
            state["last_attempt"] = now.isoformat()
            state["attempted_session"] = date
            save(PATH, data)
            return
        pending = {r["symbol"]: {"probe": {"date":date,"symbol":r["symbol"]}} for r in rows}
        broad = archived_broad_index(pending)
        for r in rows:
            r.update(evidence(r["symbol"],data,opening,closing,start,broad.get(r["symbol"],[]),r["exchange"]))
            r["quality"] = "da verificare"
        report = dict(date=date, acquired=now.isoformat(), source="Yahoo Finance · US equity screener",
                      scope="NASDAQ / NYSE / NYSE American / Arca; directory NasdaqTrader, copertura del fornitore non garantita",
                      ranking_version=2,
                      rows=rows, excluded=rejected, requested=LIMIT, finished=False,
                      ranking_status="campione del fornitore; non certificato", summary=summarize(rows))
        reports[date] = report
        # Persist the original ranking before additional provider calls.
        report["ranking_archive"] = archive("top30-ranking", report)
        state["status"] = "raccolta in corso"
        save(PATH, data)
    rows = report["rows"]
    # 26 prior sessions + rally: enough for independent trailing RVOL.
    first = day
    for _ in range(26):
        first = cal.previous_session(first)
    sessions = cal.sessions_in_range(first, day)
    todo = [r for r in rows if r["quality"] == "da verificare"]
    # Bounded batches; a later run can resume unfinished audit.
    for offset in range(0, len(todo), 10):
        batch = todo[offset:offset+10]
        try:
            dl = batch_history([r["symbol"] for r in batch])
        except Exception:
            state["status"] = "storico Yahoo temporaneamente indisponibile"
            break
        for r in batch:
            try:
                frame = dl[r["symbol"]] if dl.columns.nlevels > 1 else dl
                r.update(preceding(frame.dropna(subset=["Open","High","Low","Close","Volume"]), sessions, r))
            except (ValueError, KeyError) as exc:
                r["quality"] = "non verificato"
                r["quality_reason"] = str(exc)[:160]
            except Exception:
                r["quality"] = "non verificato"
                r["quality_reason"] = "storico non utilizzabile"
        report["summary"] = summarize(rows)
        save(PATH, data)
    report["finished"] = not any(r["quality"] == "da verificare" for r in rows)
    report["summary"] = summarize(rows)
    state["last_attempt"] = now.isoformat()
    state["attempted_session"] = date
    state["status"] = "audit terminato" if report["finished"] else "audit parziale"
    if report["finished"]:
        archive("top30-audit", report)
    # Keep 60 recent sessions accessible in the app; immutable archives remain.
    for old in sorted(reports)[:-60]:
        if reports[old].get("finished"):
            reports.pop(old)
    save(PATH, data)


if __name__ == "__main__":
    main()

