import re
from hygiene433 import excluded, valid_isin
from functools import lru_cache
import yfinance as yf
EXCLUDED = re.compile(r"\b(?:acquisition|blank[ -]check|spac|warrants?|preferred|preference|rights?|units?|depositary shares)\b", re.I)
EXCHANGES = {'NMS':'NASDAQ','NGM':'NASDAQ','NCM':'NASDAQ','NYQ':'NYSE','ASE':'AMEX','PCX':'AMEX','LSE':'LSE','MIL':'MIL','PAR':'EURONEXT','AMS':'EURONEXT','GER':'XETR','HKG':'HKEX','ASX':'ASX','TOR':'TSX','VAN':'TSXV','JPX':'TSE','STO':'OMXSTO','OSL':'OSL','SWX':'SIX'}
@lru_cache(maxsize=4096)
def identify(symbol):
    if excluded(symbol): raise ValueError('ESCLUSO: suffisso strumento')
    try: info=yf.Ticker(symbol).get_info() or {}
    except Exception: info={}
    name=info.get('longName') or info.get('shortName') or ''
    names=' '.join(str(info.get(k) or '') for k in ('longName','shortName'))
    kind=str(info.get('quoteType') or '').upper()
    industry=str(info.get('industry') or '')
    if (kind and kind!='EQUITY') or EXCLUDED.search(names) or 'shell compan' in industry.lower() or re.search(r"closed.end|investment fund|investment trust|asset management fund", names+" "+industry,re.I) or symbol in {"SOR",'SDHIU','AACP'}:
        raise ValueError('ESCLUSO: strumento non pertinente')
    exchange=info.get('exchange'); currency=info.get('currency')
    # Missing metadata is not evidence of an ordinary operating share.
    if kind!='EQUITY' or not name or name.upper()==symbol.upper() or not exchange or not currency or not industry:
        raise ValueError('NON VERIFICATO: identificazione incompleta')
    # US five-letter issue suffixes can indicate units, warrants, rights or preferred shares.
    if exchange in {'NMS','NGM','NCM','NYQ','ASE','PCX'} and re.fullmatch(r'[A-Z]{5}',symbol) and symbol[-1] in 'UWRP':
        raise ValueError('NON VERIFICATO: suffisso strumento ambiguo')
    tv=EXCHANGES.get(exchange)
    # Only use a direct chart for simple US symbols; elsewhere use symbol search.
    tv_symbol=f'{tv}:{symbol}' if tv in {'NASDAQ','NYSE','AMEX'} and re.fullmatch(r'[A-Z]+',symbol) else None
    isin=info.get("isin")
    if not valid_isin(isin):
        # Avoid speculative search matches; accept only provider's exact-symbol metadata.
        try: isin=yf.Ticker(symbol).get_isin()
        except Exception: isin=None
    if not valid_isin(isin): isin=None
    return dict(isin=isin,sector=info.get("sector"),industry=industry,name=name,exchange=info.get('fullExchangeName') or exchange,currency=currency,classification_verified=True,tradingview_symbol=tv_symbol,identity_version=2)
