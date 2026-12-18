"""Yahoo transport, calendar boundaries and prior-session FX."""

import hashlib, time, json, io
from pathlib import Path
from functools import lru_cache
import pandas as pd
import exchange_calendars as xc
import yfinance as yf
from storage import atomic
from upgrades44 import historical_rate


class ProviderError(ValueError):
    pass


failures = {}


def request(group, fn):
    count, until = failures.get(group, (0, 0))
    if max(until, failures.get("global", (0, 0))[1]) > time.time():
        raise ProviderError(f"Fornitore sospeso temporaneamente ({group})")
    for attempt in range(3):
        try:
            result = fn()
            if (
                result is None
                or getattr(result, "empty", False)
                or isinstance(result, dict)
                and not result
            ):
                raise ProviderError("Risposta vuota")
            failures.pop(group, None)
            return result
        except Exception as exc:
            code = getattr(getattr(exc, "response", None), "status_code", None)
            msg = str(exc).lower()
            reason = str(
                code
                or next(
                    (
                        x
                        for x in ("401", "403", "429", "500", "502", "503", "504")
                        if x in msg
                    ),
                    "",
                )
            )
            if "rate" in type(exc).__name__.lower():
                reason = "429"
            if isinstance(exc, TimeoutError) or "timeout" in msg or "timed out" in msg:
                reason = "timeout"
            if reason in ("401", "403", "429") or attempt == 2:
                if reason == "429":
                    failures["global"] = (1, time.time() + 120)
                count += 1
                failures[group] = (
                    count,
                    time.time() + 120 if count >= 4 or reason == "429" else 0,
                )
                raise ProviderError(
                    f"Yahoo {group}: {reason or type(exc).__name__}"
                ) from exc
            time.sleep(2**attempt)


class Ticker:
    def __init__(self, s):
        self.symbol = s
        self.client = yf.Ticker(s)

    def get_isin(self):
        return request("isin", self.client.get_isin)

    def get_info(self):
        return request("metadata", self.client.get_info)

    def get_news(self, **kw):
        return request("news", lambda: self.client.get_news(**kw))

    def history(self, **kw):
        kw.setdefault("timeout", 12)
        key = hashlib.sha256(
            repr((self.symbol, sorted(kw.items()))).encode()
        ).hexdigest()
        path = Path(".cache5") / (key + ".json")
        ttl = 3600 if self.symbol.endswith("=X") else 90
        if path.exists() and time.time() - path.stat().st_mtime < ttl:
            try:
                zone, raw = json.loads(path.read_text())
                d = pd.read_json(io.StringIO(raw), orient="split", precise_float=True)
                d.index = pd.to_datetime(d.index, utc=True).tz_convert(zone)
                return d
            except (ValueError, TypeError, KeyError):
                pass
        yf.config.debug.hide_exceptions = False
        d = request("history", lambda: self.client.history(**kw))
        if d.index.tz:
            atomic(
                path,
                json.dumps(
                    [
                        str(d.index.tz),
                        d.to_json(
                            orient="split", date_format="iso", double_precision=15
                        ),
                    ]
                ).encode(),
            )
        return d

    @property
    def calendar(self):
        return request("calendar", lambda: self.client.calendar)

    @property
    def fast_info(self):
        return self.client.fast_info


CODES = {
    "NMS": "XNYS",
    "NGM": "XNYS",
    "NCM": "XNYS",
    "NYQ": "XNYS",
    "ASE": "XNYS",
    "PCX": "XNYS",
    "MIL": "XMIL",
    "LSE": "XLON",
    "JPX": "XTKS",
    "ASX": "XASX",
    "OSL": "XOSL",
    "HKG": "XHKG",
    "GER": "XETR",
    "PAR": "XPAR",
    "AMS": "XAMS",
    "TOR": "XTSE",
    "VAN": "XTSE",
    "SWX": "XSWX",
    "EBS": "XSWX",
    "STO": "XSTO",
    "MCE": "XMAD",
}


@lru_cache(None)
def calendar(exchange):
    if exchange not in CODES:
        raise ValueError("Calendario non verificato")
    return xc.get_calendar(
        CODES[exchange],
        start="1990-01-01" if CODES[exchange] in ("XNYS", "XLON") else "2007-01-01",
    )


def close_for(stamp, exchange):
    return calendar(exchange).session_close(str(stamp.date()))


def complete(d, exchange, now=None):
    if d.empty:
        raise ValueError("Dati assenti")
    now = now if now is not None else pd.Timestamp.now(tz="UTC")
    while len(d) and close_for(d.index[-1], exchange) > now:
        d = d.iloc[:-1]
    if d.empty:
        raise ValueError("Nessuna seduta conclusa")
    cal = calendar(exchange)
    dates = pd.DatetimeIndex(d.index.date)
    expected = cal.sessions_in_range(dates[0], dates[-1])
    missing = expected.difference(dates)
    if len(missing):
        d = d[dates > missing[-1]]
    last = cal.date_to_session(now.tz_convert(cal.tz).date(), direction="previous")
    if cal.session_close(last) > now:
        last = cal.previous_session(last)
    if not len(d) or d.index[-1].date() < last.date():
        raise ValueError("Seduta mancante")
    return d


def fx_series(currency):
    unit = 0.01 if currency in ("GBp", "GBX", "ZAc") else 1
    code = {"GBp": "GBP", "GBX": "GBP", "ZAc": "ZAR"}.get(currency, currency)
    if code == "EUR":
        return None, unit
    return (
        Ticker(code + "EUR=X").history(period="max", auto_adjust=False).Close.dropna(),
        unit,
    )


def turnover(d, currency):
    rates, unit = fx_series(currency)
    if rates is None:
        return d.Close * d.Volume
    series = pd.Series(
        rates.values, index=pd.DatetimeIndex(rates.index.date)
    ).sort_index()
    index = pd.DatetimeIndex(d.index.date)
    fx = series[~series.index.duplicated(keep="last")].reindex(
        index - pd.Timedelta(days=1), method="ffill", tolerance=pd.Timedelta(days=4)
    )
    if pd.isna(fx.iloc[-1]) or fx.iloc[-1] <= 0:
        raise ValueError("Cambio storico assente")
    return d.Close * d.Volume * fx.to_numpy() * unit


def minute_path(minutes, idx, multiplier, bar):
    part = minutes.loc[
        (minutes.index >= idx) & (minutes.index < idx + pd.Timedelta(minutes=5))
    ]
    if not part.index.equals(pd.date_range(idx, periods=5, freq="min")):
        return []
    from quality421 import checked

    try:
        part, bad = checked(part)
    except ValueError:
        return []
    if bad.any():
        return []
    import math

    if not all(
        math.isclose(x, y, rel_tol=1e-5)
        for x, y in zip(
            (bar.Open, bar.High, bar.Low, bar.Close),
            (part.Open.iloc[0], part.High.max(), part.Low.min(), part.Close.iloc[-1]),
        )
    ):
        return []
    return [
        dict(
            eur=r.Close * multiplier,
            open_eur=r.Open * multiplier,
            high_eur=r.High * multiplier,
            low_eur=r.Low * multiplier,
        )
        for r in part.itertuples()
    ]


def observation(symbol, before):
    from quality421 import checked

    frame = Ticker(symbol).history(period="5d", interval="5m", auto_adjust=False)
    frame = frame[frame.index + pd.Timedelta(minutes=5) <= pd.Timestamp(before)]
    frame, bad = checked(frame)
    if (
        frame.Volume.iloc[-1] <= 0
        or bad.iloc[-1]
        or pd.Timestamp(before) - frame.index[-1] > pd.Timedelta(days=4)
    ):
        raise ValueError("Prezzo del segnale sospetto")
    end = (frame.index[-1] + pd.Timedelta(minutes=5)).tz_convert("UTC")
    return {
        "signal_price": float(frame.Close.iloc[-1]),
        "signal_observed": end.isoformat(),
    }


def screen(query, **options):
    return request("screen", lambda: yf.screen(query, **options))


def batch_history(symbols):
    return request(
        "batch",
        lambda: yf.download(
            symbols,
            period="3mo",
            auto_adjust=False,
            actions=True,
            group_by="ticker",
            threads=False,
            progress=False,
            timeout=15,
        ),
    )
