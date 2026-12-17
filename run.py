from storage import save
import os,json,math,datetime,requests
from pathlib import Path
from engine import scan,DEFAULT
from identity import identify
from antispam421 import notify
import yfinance as yf

def main():
    p=Path('docs/data.json'); old=json.loads(p.read_text()) if p.exists() else {}; history=old.get('history',[]); seen={(x['symbol'],x['date']) for x in history}; now=datetime.datetime.now(datetime.timezone.utc).isoformat(); symbols=list(dict.fromkeys(x.strip() for x in (os.getenv('SYMBOLS') or DEFAULT).split(',') if x.strip())); 
    mode=os.getenv('MODE','daily'); cp=Path('docs/candidates.json'); candidates=json.loads(cp.read_text()).get('parts',{}) if cp.exists() else {}; ranked=sorted([r for part in candidates.values() for r in part['rows']],key=lambda r:r['rvol'],reverse=True)
    if mode=='hourly': symbols=list(dict.fromkeys([r['symbol'] for r in old.get('rows',[]) if r.get('signal')]+[h['symbol'] for h in history[-30:]]))
    else: symbols=list(dict.fromkeys([r['symbol'] for r in ranked[:100]]+symbols))
    from hygiene433 import eligible, record_errors
    symbols=eligible(symbols)
    rows,errors=scan(symbols); deep_errors=list(errors); record_errors(deep_errors,[r["symbol"] for r in rows]); alerts=[]

    for r in rows:
     if r.get('qualified') and r in [x for x in rows if x.get('qualified')][:3] and (r['symbol'],r['date']) not in seen and (datetime.date.today()-datetime.date.fromisoformat(r['date'])).days<=3:
      h={**r,'proposed':now,'latest':r['price'],'performance':0,'latest_date':r['date'],'stage':'pre-allerta'}; history.append(h); alerts.append((h,'Pre-allerta'))
    for h in history:
 
     try:
      d=yf.Ticker(h['symbol']).history(start=h['date'],auto_adjust=False); ref=d[d.index.strftime('%Y-%m-%d')==h['date']]; latest=float(d.Close.iloc[-1]);
      if not math.isfinite(latest) or latest<=0: raise ValueError('Prezzo non valido')
      splits=d.get('Stock Splits'); factor=1
      if splits is not None:
       for s in splits[d.index.strftime('%Y-%m-%d')>h['date']]:
        if s: factor*=float(s)
      # Yahoo usually restates historical prices for splits; original recorded price is adjusted by split factor.
  
      if factor!=1: raise ValueError('Split: rendimento sospeso in attesa di verifica')
      h.pop('latest_intraday_time',None); h['price_source']='daily'; h['latest']=latest; h['performance']=100*(h['latest']/h['price']-1); h['latest_date']=str(d.index[-1].date()); h['peak']=max((h.get('peak') or 0),h['performance']); h['trough']=min((h.get('trough') or 0),h['performance']); h['stale']=(datetime.date.today()-datetime.date.fromisoformat(h['latest_date'])).days>4
      stage='rischio' if h['latest']<h.get('low',0) else 'accelerazione' if h['performance']>=20 else 'conferma' if h['latest']>h.get('entry',float('inf')) and any(r['symbol']==h['symbol'] and r['rvol']>=3 for r in rows) else 'pre-allerta'
      if stage!=h.get('stage','pre-allerta') and stage!='pre-allerta':
       try: identify(h['symbol']); alerts.append((h,stage))
       except ValueError: pass
      h['stage']=stage
      h['current_analysis']=next((r for r in rows if r['symbol']==h['symbol']),h.get('current_analysis'))
     except Exception as e: h['stale']=True; errors.append(f"Storico {h['symbol']}: {e}")
    def clean(x):
     if isinstance(x,float) and not math.isfinite(x): return None
     if isinstance(x,dict): return {k:clean(v) for k,v in x.items()}
     if isinstance(x,list): return [clean(v) for v in x]
     return x
    pending=[a for a in old.get('pending',[]) if any(r['symbol']==a['symbol'] and r.get('qualified') for r in rows)]+[{'symbol':h['symbol'],'date':h['date'],'message':f"{stage}: {h['symbol']} | score {h['score']} | RVOL {h['rvol']:.1f}x"} for h,stage in alerts]; remaining=[]
    def eligible(a):
     try: identify(a['symbol']); return True
     except ValueError: return False
    pending=[a for a in pending if eligible(a)]
    pending=sorted(pending,key=lambda a:next((r['score'] for r in rows if r['symbol']==a['symbol']),0),reverse=True)
    for a in pending:
     a['rank']=next((r['score'] for r in rows if r['symbol']==a['symbol']),0)
    try:
     notify(old,pending)
    except Exception as e:
     remaining=pending[:3]; errors.append('Notifica: '+type(e).__name__)
    save(p,clean({**old,'updated':now,'deep_status':{'updated':now,'attempted':len(symbols),'success':len(rows),'errors':len(deep_errors),'excluded':sum(': ESCLUSO:' in e or ': NON VERIFICATO:' in e for e in deep_errors),'other_errors':len(errors)-len(deep_errors),'details':deep_errors},'rows':list({r['symbol']:r for r in [r for r in old.get('rows',[]) if r.get('identity_version')==2 and r['symbol'] not in {e.split(': ')[0] for e in errors}]+rows}.values() if mode=='hourly' else rows,'coverage':len({s for x in candidates.values() for s in x.get('covered_symbols',[])}) if all('covered_symbols' in x for x in candidates.values()) else None,'history':history,'excluded':[e for e in errors if ': ESCLUSO:' in e or ': NON VERIFICATO:' in e],'errors':[e for e in errors if ': ESCLUSO:' not in e and ': NON VERIFICATO:' not in e],'pending':remaining}),allow_nan=False))

if __name__=='__main__':main()
