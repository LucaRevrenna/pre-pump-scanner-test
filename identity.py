import re
from hygiene433 import excluded, valid_isin
from functools import lru_cache
import market as yf
import json, time, hashlib
from pathlib import Path
from storage import atomic
from hygiene433 import normalize
from company_profile import company_profile

EXCLUDED = re.compile(
    r"\b(?:etn|etf|exchange.traded|acquisition|blank[ -]check|spac|warrants?|preferred|preference|rights?|units?|depositary shares)\b",
    re.I,
)
EXCHANGES = {
    "NMS": "NASDAQ",
    "NGM": "NASDAQ",
    "NCM": "NASDAQ",
    "NYQ": "NYSE",
    "ASE": "AMEX",
    "PCX": "AMEX",
    "LSE": "LSE",
    "MIL": "MIL",
    "PAR": "EURONEXT",
    "AMS": "EURONEXT",
    "GER": "XETR",
    "HKG": "HKEX",
    "ASX": "ASX",
    "TOR": "TSX",
    "VAN": "TSXV",
    "JPX": "TSE",
    "STO": "OMXSTO",
    "OSL": "OSL",
    "SWX": "SIX",
    "EBS": "SIX",
}


SUFFIX = {
    "MIL": "MI",
    "GER": "DE",
    "PAR": "PA",
    "HKG": "HK",
    "ASX": "AX",
    "TOR": "TO",
    "VAN": "V",
    "JPX": "T",
    "STO": "ST",
    "OSL": "OL",
    "EBS": "SW",
    "SWX": "SW",
    "LSE": "L",
    "AMS": "AS",
    "MCE": "MC",
}


@lru_cache(maxsize=2)
def lifecycle(path, revision):
    return json.loads(path.read_text()).get("lifecycle", {})


def venue(symbol, exchange):
    suffix = SUFFIX.get(exchange)
    if (
        suffix
        and not symbol.endswith("." + suffix)
        or "." in symbol
        and not suffix
        and exchange in EXCHANGES
    ):
        raise ValueError("NON VERIFICATO: mercato incoerente")


def identify(symbol):
    symbol = normalize(symbol)
    if not re.fullmatch(r"[A-Z0-9][A-Z0-9.-]{0,20}", symbol) or excluded(symbol):
        raise ValueError("ESCLUSO: suffisso strumento")
    u = Path("docs/universe.json")
    if u.exists():
        event = lifecycle(u.resolve(), u.stat().st_mtime_ns).get(symbol, {})
        if event.get("status", "attivo") != "attivo":
            raise ValueError("ESCLUSO: " + event["status"])
    path = Path(".cache5") / (hashlib.sha256(symbol.encode()).hexdigest() + ".meta")
    if path.exists() and time.time() - path.stat().st_mtime < 86400:
        try:
            cached = json.loads(path.read_text())
            if (
                cached.get("classification_verified")
                and cached.get("symbol_key") == symbol
                and cached.get("identity_version") == 2
            ):
                venue(symbol, cached["exchange_code"])
                return cached
        except (ValueError, TypeError):
            pass
    info = yf.Ticker(symbol).get_info()
    if str(info.get("symbol") or "").upper() != symbol:
        raise ValueError("NON VERIFICATO: simbolo non corrispondente")
    name = info.get("longName") or info.get("shortName") or ""
    names = " ".join(str(info.get(k) or "") for k in ("longName", "shortName"))
    kind = str(info.get("quoteType") or "").upper()
    industry = str(info.get("industry") or "")
    if (
        (kind and kind != "EQUITY")
        or EXCLUDED.search(names)
        or "shell compan" in industry.lower()
        or re.search(
            r"closed.end|investment fund|investment trust|asset management fund",
            names + " " + industry,
            re.I,
        )
        or symbol in {"SOR", "SDHIU", "AACP"}
    ):
        raise ValueError("ESCLUSO: strumento non pertinente")
    if info.get("marketState") in ("SUSPENDED", "HALTED", "DELISTED"):
        raise ValueError("ESCLUSO: negoziazione sospesa o cessata")
    exchange = info.get("exchange")
    currency = info.get("currency")
    # Missing metadata is not evidence of an ordinary operating share.
    if (
        kind != "EQUITY"
        or not name
        or name.upper() == symbol.upper()
        or not exchange
        or not currency
        or not industry
    ):
        raise ValueError("NON VERIFICATO: identificazione incompleta")
    # US five-letter issue suffixes can indicate units, warrants, rights or preferred shares.
    if (
        exchange in {"NMS", "NGM", "NCM", "NYQ", "ASE", "PCX"}
        and re.fullmatch(r"[A-Z]{5}", symbol)
        and symbol[-1] in "UWRP"
    ):
        raise ValueError("NON VERIFICATO: suffisso strumento ambiguo")
    venue(symbol, exchange)
    tv = EXCHANGES.get(exchange)
    # Only use a direct chart for simple US symbols; elsewhere use symbol search.
    tv_symbol = (
        f"{tv}:{symbol}"
        if tv in {"NASDAQ", "NYSE", "AMEX"} and re.fullmatch(r"[A-Z]+", symbol)
        else None
    )
    isin = info.get("isin")
    result = dict(
        symbol_key=symbol,
        verified_at=time.time(),
        exchange_code=exchange,
        instrument_status=(
            "attivo"
            if info.get("marketState") in ("REGULAR", "CLOSED", "PRE", "POST")
            else "non confermato"
        ),
        isin=isin if valid_isin(isin) else None,
        sector=info.get("sector"),
        industry=industry,
        name=name,
        exchange=info.get("fullExchangeName") or exchange,
        currency=currency,
        classification_verified=True,
        tradingview_symbol=tv_symbol,
        identity_version=2,
        company_profile=company_profile(info, time.time()),
    )

    atomic(path, json.dumps(result).encode())
    return result


def enrich_isin(row):
    if row.get("isin"):
        return
    try:
        code = yf.Ticker(row["symbol"]).get_isin()
        if valid_isin(code):
            row["isin"] = code
    except Exception:
        pass

