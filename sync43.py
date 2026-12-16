from datetime import datetime, timedelta, timezone

def instant(s):
    return datetime.fromisoformat(s).astimezone(timezone.utc)

def sync_history(data):
    for h in data.get('history',[]):
        q=data.get('intraday',{}).get(h['symbol'])
        if not q or h.get('stale') or not h.get('price'): continue
        try:
            end=instant(q['timestamp'])+timedelta(hours=1)
            if end<=instant(h['proposed']) or end.date().isoformat()<h.get('latest_date',''): continue
            if h.get('latest_intraday_time') and end<=instant(h['latest_intraday_time']): continue
            if q.get('split_checked') is False or any(day>h.get('date',h['proposed'][:10]) for day in q.get('split_dates',[])): continue
            price=float(q['price']); ret=100*(price/h['price']-1)
            if not 0<price< float('inf'): continue
            h.update(latest=price,performance=ret,latest_date=end.date().isoformat(),latest_intraday_time=end.isoformat(),price_source='intraday',peak=max(h.get('peak') or 0,ret),trough=min(h.get('trough') or 0,ret))
        except (ValueError,TypeError,KeyError): continue
    return data
