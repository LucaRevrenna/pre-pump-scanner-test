"""Observational SWDA benchmark; never used in selection or paper replay.

As-of marks from completed regular bars only. Historical downloads are
reconstructions, not proof of quotes available in real time. EUR price returns
exclude stock dividends; ETF is accumulating. No fictitious price or FX.
"""
from bisect import bisect_right
from datetime import datetime, timedelta, timezone
from statistics import median, mean
from functools import lru_cache
import math
from copy import deepcopy

SYMBOL = "SWDA.MI"
ISIN = "IE00B4L5Y983"
HORIZONS = (5, 10, 20, 60, 90)
METHOD = ("Rendimento prezzo in EUR, cambio precedente disponibile. SWDA Milano "
          "ad accumulazione; dividendi delle azioni non inclusi. Quotazioni a "
          "mercati non simultanei: ultima barra conclusa disponibile, timestamp "
          "espliciti; prezzi storici ricostruiti, non esecuzioni. "
          "Orizzonti: chiusura della N-esima seduta completa del titolo dopo il segnale.")
SCHEMA = 1


def stamp(value):
    t = datetime.fromisoformat(str(value))
    if t.tzinfo is None:
        raise ValueError("Timestamp senza fuso")
    return t.astimezone(timezone.utc)


def iso(value):
    return stamp(value).isoformat()


def positive(value):
    return (isinstance(value, (int, float)) and not isinstance(value, bool)
            and math.isfinite(value) and value > 0)


def key(h):
    return h["proposed"] + "|" + h["symbol"]


def section(data):
    return data.setdefault("benchmark52", {"schema": SCHEMA, "symbol": SYMBOL,
        "isin": ISIN, "currency": "EUR", "method": METHOD, "stock": {},
        "signals": {}, "portfolios": {}, "summary": {}})


def capture_stock(data, h, frame, exchange, now):
    """Reuse the daily history already requested by run.py. Derived data only."""
    from market import calendar
    from quality421 import checked

    if not h.get("signal_price") or not h.get("signal_observed") or h.get("split_blocked"):
        return
    try:
        proposed = stamp(h["proposed"])
        if stamp(h["signal_observed"]) > proposed or not positive(h["signal_price"]):
            return
        cal = calendar(exchange)
        first = cal.date_to_session(proposed.astimezone(cal.tz).date(), direction="next")
        if cal.session_open(first) < proposed:
            first = cal.next_session(first)
        frame, bad = checked(frame)
        by = {i.date(): n for n, i in enumerate(frame.index)}
        observations = {}
        complete = []
        # Stop on the first missing or anomalous required session; no compressed horizon.
        for n in range(90):
            day = cal.session_offset(first, n)
            end = cal.session_close(day)
            if end > stamp(now):
                break
            idx = by.get(day.date())
            if idx is None or bad.iloc[idx] or frame.Volume.iloc[idx] <= 0:
                break
            px = float(frame.Close.iloc[idx])
            mark = {"time": iso(end), "price": px}
            complete.append(mark)
            if n + 1 in HORIZONS:
                observations[str(n + 1)] = mark
        # The partial day containing the signal is deliberately omitted.
        if complete:
            section(data)["stock"][key(h)] = {
                "horizons": observations, "completed_sessions": len(complete),
                "max_close": max(complete, key=lambda x: x["price"]),
                "min_close": min(complete, key=lambda x: x["price"]),
                "first_close_targets": {
                    str(target): next((i+1 for i, x in enumerate(complete)
                    if x["price"] >= h["signal_price"] * (1 + target/100)), None)
                    for target in (20, 50, 100, 500, 1000)
                },
            }
    except Exception:
        # Research enrichment never marks an otherwise valid scan as failed.
        return


class Marks:
    """Time index of observations; never use a future timestamp."""
    def __init__(self, rows, expected):
        self.rows = {iso(t): v for t, v in rows.items() if positive(v)}
        self.times = sorted(self.rows)
        self.expected = expected
        self.used = {}

    @lru_cache(maxsize=16384)
    def at(self, t):
        t = stamp(t)
        i = bisect_right(self.times, t.isoformat()) - 1
        if i < 0:
            return None
        found = stamp(self.times[i])
        if found < self.expected(t) or found > t:
            return None
        self.used[self.times[i]] = self.rows[self.times[i]]
        return {"time": found.isoformat(), "price": self.rows[self.times[i]]}


def pct(end, start):
    return 100 * (end / start - 1)


def paired(h, base, end, marks, fx, cutoff):
    """Use symbol's observed quote at the signal and current/end point, not technical price."""
    proposed = stamp(h["proposed"])
    observed = stamp(h["signal_observed"])
    finish = stamp(end["time"])
    if observed > proposed or finish <= proposed or finish > cutoff:
        return None
    if not all(positive(x) for x in (h["signal_price"], end["price"])):
        return None
    final = marks.at(finish)
    if base is None or final is None or stamp(base["time"]) > proposed:
        return None
    if stamp(final["time"]) < stamp(base["time"]):
        return None
    initial_fx, final_fx = fx(h["currency"], proposed), fx(h["currency"], finish)
    if not positive(initial_fx) or not positive(final_fx):
        return None
    stock = pct(end["price"] * final_fx, h["signal_price"] * initial_fx)
    market = pct(final["price"], base["price"])
    if not math.isfinite(stock) or not math.isfinite(market) or not math.isfinite(stock-market):
        return None
    return dict(stock_pct=stock, swda_pct=market, excess_pp=stock-market,
                stock_start={"time": observed.isoformat(), "price": h["signal_price"],
                             "fx": initial_fx, "fx_asof": proposed.isoformat()},
                stock_end={**end, "fx": final_fx}, market_start=base, market_end=final,
                from_time=proposed.isoformat(), to_time=finish.isoformat())


def signal_metrics(h, prior, stock, marks, fx, cutoff):
    result = {"symbol": h["symbol"], "proposed": h["proposed"],
              "current": None, "horizons": {}, "status": "dati insufficienti"}
    if not h.get("classification_verified") or not h.get("qualified") or h.get("split_blocked"):
        return result
    try:
        proposed = stamp(h["proposed"])
        observed = stamp(h["signal_observed"])
        if observed > proposed or proposed > cutoff:
            return result
        base = prior.get("base") or marks.at(proposed)
        if base:
            result["base"] = base
        for n in HORIZONS:
            s = stock.get("horizons", {}).get(str(n))
            if s:
                pair = paired(h, base, s, marks, fx, cutoff)
                if pair:
                    result["horizons"][str(n)] = pair
                elif all(prior.get("horizons", {}).get(str(n), {}).get("stock_end", {}).get(field) == s[field] for field in ("time", "price")):
                    # Same frozen measured endpoint, unavailable in current provider window.
                    result["horizons"][str(n)] = prior["horizons"][str(n)]
        qt = h.get("latest_intraday_time") or (h.get("quote") or {}).get("time")
        if not h.get("stale") and qt and positive(h.get("latest")):
            result["current"] = paired(h, base, {"time": iso(qt), "price": h["latest"]},
                                       marks, fx, cutoff)
        if result["current"]:
            result["status"] = "confrontabile"
        result["completed_sessions"] = stock.get("completed_sessions", 0)
        result["first_close_targets"] = stock.get("first_close_targets", {})
        for label in ("max_close", "min_close"):
            x = stock.get(label)
            if x:
                result[label + "_local_pct"] = pct(x["price"], h["signal_price"])
                try:
                    result[label + "_eur_pct"] = pct(
                        x["price"] * fx(h["currency"], stamp(x["time"])),
                        h["signal_price"] * fx(h["currency"], proposed))
                except (ValueError, TypeError, KeyError):
                    pass
    except (ValueError, KeyError, TypeError, IndexError, OverflowError, ZeroDivisionError):
        pass
    return result


def summarize(rows):
    valid = [x for x in rows if x is not None]
    excess = [x["excess_pp"] for x in valid]
    return {"n": len(valid), "total": len(rows),
            "positive": sum(x["stock_pct"] > 0 for x in valid),
            "negative": sum(x["stock_pct"] < 0 for x in valid),
            "beat": sum(x > 0 for x in excess),
            "mean_stock_pct": mean(x["stock_pct"] for x in valid) if valid else None,
            "mean_swda_pct": mean(x["swda_pct"] for x in valid) if valid else None,
            "mean_excess_pp": mean(excess) if valid else None,
            "median_excess_pp": median(excess) if valid else None}


def fee(v):
    return max(2.95, min(19, v * .0019))


def buy_hold(cap, base, end, liquidate=True):
    # Identical estimated fees/spread to ordinary paper book; whole ETF shares.
    unit = base * 1.002
    q = math.floor((cap - fee(cap)) / unit)
    if q <= 0:
        return None
    cash = cap - q * unit - fee(cap)
    if not liquidate:
        return cash + q * end
    proceeds = q * end * .998
    return cash + proceeds - fee(proceeds)


def dd(values):
    if not values:
        return None
    peak = values[0]
    loss = 0
    for v in values:
        peak = max(peak, v)
        loss = min(loss, pct(v, peak))
    return loss


def portfolio_metrics(paper, base, marks, cutoff):
    result = {}
    if not base:
        return result
    for k, b in paper.get("books", {}).items():
        try:
            cap = b["initial"]
            curve = b.get("curve", [])
            if not curve or not positive(cap):
                continue
            t = stamp(curve[-1]["time"])
            if t > cutoff or t <= stamp(base["time"]):
                continue
            last = marks.at(t)
            if not last:
                continue
            positions = list(b["open"].values())
            if any(not positive(x.get("last")) or not positive(x.get("qty")) for x in positions):
                continue
            net = b["cash"] + sum(x["qty"] * x["last"] * .998 -
                                  fee(x["qty"] * x["last"] * .998) for x in positions)
            ref = buy_hold(cap, base["price"], last["price"])
            if ref is None:
                continue
            # For risk: compare exactly the same sampled curve instants, only if available.
            p_values, m_values = [cap], [cap]
            for row in curve:
                rr = marks.at(row["time"])
                if rr and positive(row.get("value")):
                    v = buy_hold(cap, base["price"], rr["price"], liquidate=False)
                    if v is not None:
                        p_values.append(row["value"])
                        m_values.append(v)
            full = len(p_values) == len(curve) + 1
            result[k] = {"stock_pct": pct(net, cap), "swda_pct": pct(ref, cap),
                         "excess_pp": pct(net, cap)-pct(ref, cap),
                         "portfolio_net_eur": net, "swda_net_eur": ref, "initial": cap,
                         "cash_pct": 100*b["cash"]/net if net > 0 else None,
                         "book_time": t.isoformat(), "market_start": base, "market_end": last,
                         "portfolio_drawdown_pct": dd(p_values) if full else None,
                         "swda_drawdown_pct": dd(m_values) if full else None,
                         "risk_samples": len(p_values)-1, "risk_total": len(curve),
                         "marks_uncertain": bool(paper.get("errors")) or any(
                             x.get("status", "").startswith("Quarantena") or
                             bool(x.get("reliability")) for x in positions)}
        except (ValueError, KeyError, TypeError, IndexError, ZeroDivisionError):
            continue
    return result


def calculate(data, marks, fx, now):
    state = section(data)
    cutoff = stamp(now)
    prior = state.get("signals", {})
    rows = [h for h in data.get("history", [])
            if h.get("classification_verified") and h.get("qualified") and
            h.get("proposed") and h.get("symbol")]
    results = {key(h): signal_metrics(h, prior.get(key(h), {}),
                state["stock"].get(key(h), {}), marks, fx, cutoff) for h in rows}
    state["signals"] = results
    state["summary"] = {"current": summarize([x["current"] for x in results.values()]),
        "horizons": {str(n): summarize([x["horizons"].get(str(n))
                    for x in results.values()]) for n in HORIZONS}}
    months = {}
    for x in results.values():
        months.setdefault(x["proposed"][:7], []).append(x["horizons"].get("20"))
    state["summary"]["monthly20"] = {m: summarize(v) for m,v in sorted(months.items())}
    started = data.get("experiment", {}).get("started") or data.get("paper", {}).get("started")
    base = state.get("portfolio_base")
    if started and not base:
        base = marks.at(started)
    if base:
        state["portfolio_base"] = base
    state["portfolios"] = portfolio_metrics(data.get("paper", {}), base, marks, cutoff)
    state.update(status="aggiornato", updated=iso(now))


def completed_daily(frame, cal, now):
    """Exclude the in-progress daily candle before strict quality checks."""
    from quality421 import checked
    cutoff = stamp(now)
    if frame.empty:
        raise ValueError("storico benchmark assente")
    dates = [i.date() for i in frame.index]
    valid = [cal.is_session(d) and cal.session_close(d) + timedelta(minutes=10) <= cutoff
             for d in dates]
    daily, bad = checked(frame.loc[valid])
    if bad.any() or ("Dividends" in daily and daily.Dividends.fillna(0).ne(0).any()):
        raise ValueError("evento benchmark da verificare")
    session = cal.date_to_session(cutoff.astimezone(cal.tz).date(), direction="previous")
    if cal.session_close(session) + timedelta(minutes=10) > cutoff:
        session = cal.previous_session(session)
    if daily.index[-1].date() != session.date() or daily.Volume.iloc[-1] <= 0:
        raise ValueError("ultima seduta completata mancante")
    return daily


def refresh(data, now):
    """Non-critical enrichment. Provider errors never abort the scanner."""
    if not data.get("experiment", {}).get("started"):
        return
    state = section(data)
    state["attempted"] = iso(now)
    stage = "inizializzazione"
    try:
        from market import Ticker, calendar, fx_series
        from quality421 import checked
        from upgrades44 import historical_rate
        cal = calendar("MIL")
        ticker = Ticker(SYMBOL)
        stage = "identità ETF"
        info = ticker.get_info()
        if info.get("currency") != "EUR" or info.get("quoteType") != "ETF" or info.get("exchange") != "MIL":
            raise ValueError("Identità benchmark non verificata")
        # No ETF is added to the equity scanner universe.
        start = (stamp(data["experiment"]["started"]) - timedelta(days=7)).date().isoformat()
        stage = "download storico giornaliero"
        daily = ticker.history(start=start, auto_adjust=False, actions=True)
        stage = "validazione sedute SWDA concluse"
        daily = completed_daily(daily, cal, now)
        market = dict(state.get("marks", {}))
        cutoff = stamp(now)
        def record(t, price):
            if stamp(t) <= cutoff and positive(price):
                market.setdefault(iso(t), float(price))
        for idx, row in daily.iterrows():
            if row.Volume > 0 and cal.is_session(idx.date()):
                # Allow time for the Milan closing auction.
                record(cal.session_close(idx.date()) + timedelta(minutes=10), float(row.Close))
        try:
            bars, bad = checked(ticker.history(period="1mo", interval="5m", auto_adjust=False))
            for idx, row in bars.iterrows():
                end = idx + timedelta(minutes=5)
                if (not bad.loc[idx] and row.Volume > 0 and cal.is_session(idx.date())
                    and cal.session_open(idx.date()) <= idx
                    and end <= cal.session_close(idx.date()) + timedelta(minutes=10)):
                    record(end, float(row.Close))
        except Exception:
            pass  # Daily marks remain usable only at/after session close.
        @lru_cache(maxsize=16384)
        def expected(t):
            day = t.astimezone(cal.tz).date()
            session = cal.date_to_session(day, direction="previous")
            opening, closing = cal.session_open(session), cal.session_close(session)
            if opening <= t < closing + timedelta(minutes=10):
                return max(opening, t - timedelta(minutes=15))
            if t < opening:
                session = cal.previous_session(session)
            return cal.session_close(session) - timedelta(minutes=5)
        rates = {}
        @lru_cache(maxsize=16384)
        def fx(currency, time):
            if not currency:
                raise ValueError("Valuta mancante")
            if currency not in rates:
                try:
                    rates[currency] = fx_series(currency)
                except Exception:
                    rates[currency] = None
            if rates[currency] is None:
                raise ValueError("Cambio mancante")
            series, scale = rates[currency]
            return scale if series is None else historical_rate(series, time, scale)
        stage = "calcolo confronto e cambi"
        marks = Marks(market, expected)
        if not marks.times:
            raise ValueError("Prezzi SWDA assenti")
        # Do not destroy the last coherent comparison on an interrupted refresh.
        candidate = deepcopy(state)
        working = dict(data, benchmark52=candidate)
        calculate(working, marks, fx, now)
        # Retain values actually used (anchors and paired observations), not the
        # entire intraday download. Git preserves previous snapshots.
        candidate["marks"] = marks.used
    except Exception as exc:
        state["status"] = "non aggiornato"
        state["error"] = type(exc).__name__
        state["error_stage"] = stage
    else:
        candidate.pop("error", None)
        candidate.pop("error_stage", None)
        data["benchmark52"] = candidate

def main():
    import json
    from pathlib import Path
    from storage import save
    path = Path("docs/data.json")
    data = json.loads(path.read_text())
    if not data.get("experiment", {}).get("started"):
        return
    now = datetime.now(timezone.utc).isoformat()
    section(data).update(status="in aggiornamento", attempted=now)
    save(path, data)
    refresh(data, now)
    save(path, data)


if __name__ == "__main__":
    main()

