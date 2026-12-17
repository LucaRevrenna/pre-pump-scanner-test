from storage import save
import json, os, datetime, time
from pathlib import Path
import yfinance as yf
from engine import features, DEFAULT
from quality421 import checked, surge
from identity import identify

def main():
    p=Path('docs/candidates.json'); u=Path('docs/universe.json'); symbols=json.loads(u.read_text())['symbols'] if u.exists() else DEFAULT.split(', ')
    from hygiene433 import eligible, record_errors
    symbols=eligible(symbols)
    rows=[]; errors=[]; count=0; covered=[]; surges=[]
    # Rotating daily shards to avoid a single huge download.
    shard=int(os.getenv('SHARD','0')); total=int(os.getenv('SHARDS','4')); symbols=sorted(set(symbols))[shard::total]
    for i in range(0,len(symbols),60):
        batch=symbols[i:i+60]
        try:
            d=yf.download(batch,period='3mo',auto_adjust=False,actions=True,group_by='ticker',threads=2,progress=False,timeout=15)
            for s in batch:
                try:
                    bars,bad=checked((d[s] if d.columns.nlevels>1 else d).dropna(subset=['Close','Volume'])); f=features(bars); a=f.iloc[-1]; count+=1; covered.append(s)
                    candidate=surge(bars)
                    if candidate:
                        try: candidate.update(identify(s)); surges.append({'symbol':s,**candidate})
                        except ValueError as e: errors.append(f'{s}: {e}')
                    if not bad.iloc[-21:].any() and a.rvol>=1.5 and -10<=a.change<=15 and -30<=a.week<=30 and a.turnover>=100000: rows.append({'symbol':s,'rvol':float(a.rvol)})
                except Exception as e: errors.append(f'{s}: {type(e).__name__}: {e}')
        except Exception as e: errors.append(str(e))
        time.sleep(2)
    old=json.loads(p.read_text()) if p.exists() else {}; parts=old.get('parts',{}); parts[str(shard)]={'rows':rows,'surges':surges,'count':count,'covered_symbols':covered,'attempted':len(symbols),'updated':datetime.datetime.now(datetime.timezone.utc).isoformat(),'errors':errors}; save(p,{'parts':parts})

    record_errors(errors,covered)

if __name__=='__main__':main()
