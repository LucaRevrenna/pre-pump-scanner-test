"""Experimental cross-symbol price analogues and headline screening."""
import re, datetime as dt, math
from urllib.parse import urlparse
import numpy as np
import yfinance as yf
TARGETS=(20,50,100,500,1000)
POS=r'\b(approval|approved|awarded|contract|partnership|beats estimates|raises guidance|positive trial results)\b'
NEG=r'\b(offering|dilution|bankruptcy|default|delisting|reverse split|trial failure)\b'
RUM=r'\b(rumou?rs?|reportedly|speculation|unconfirmed|in talks|could|may)\b'
def news(symbol):
    try: raw=yf.Ticker(symbol).get_news(count=15)
    except Exception: return {'status':'unavailable','items':[],'score':0}
    items=[]; seen=set(); now=dt.datetime.now(dt.timezone.utc)
    for item in raw or []:
        c=item.get('content') or item; title=c.get('title',''); stamp=c.get('pubDate') or c.get('providerPublishTime'); provider=c.get('provider') or {}; source=provider.get('displayName','') if isinstance(provider,dict) else str(provider)
        link=(c.get('canonicalUrl') or {}).get('url') or c.get('link','')
        try: date=dt.datetime.fromtimestamp(stamp,dt.timezone.utc) if isinstance(stamp,(int,float)) else dt.datetime.fromisoformat(stamp.replace('Z','+00:00')); age=(now-date).total_seconds()/86400
        except Exception: continue
        if not title or not 0<=age<=7 or title.casefold() in seen: continue
        seen.add(title.casefold()); label='rischio' if re.search(NEG,title,re.I) else 'indiscrezione' if re.search(RUM,title,re.I) else 'catalizzatore possibile' if re.search(POS,title,re.I) else 'neutro'
        items.append(dict(title=title,source=source or c.get('publisher',''),date=date.isoformat(),url=link if isinstance(link,str) and urlparse(link).scheme=='https' else '',label=label))
    return {'status':'available' if items else 'empty','items':items,'score':max(0,min(25,10*sum(i['label']=='catalizzatore possibile' for i in items)-15*sum(i['label']=='rischio' for i in items)))}
def vector(a):
    return [float(np.log1p(max(0,a.rvol))),float(a.change)/5,float(a.week)/10,float(a.compression),float(a.rsi)/25]
def compare(row,pool):
    v=np.array(row.pop('_vector')); candidates=[]
    for e in pool:
        if e['symbol']==row['symbol'] or e['end']>=row['date']: continue
        dist=float(np.linalg.norm(v-np.array(e['v'])))
        if math.isfinite(dist) and dist<=1.5: candidates.append((dist,e))
    candidates.sort(key=lambda x:x[0]); selected=[]; counts={}
    for _,e in candidates:
        s=e['symbol']; counts[s]=counts.get(s,0)+1
        if counts[s]<=3: selected.append(e)
        if len(selected)>=300: break
    n=len(selected); companies=len(set(e['symbol'] for e in selected)); sufficient=n>=50 and companies>=20
    freq={}; timing={}
    for t in (10,*TARGETS):
        hits=[e['hits'][str(t)] for e in selected if e['hits'][str(t)] is not None]; freq[str(t)]=round(100*len(hits)/n,1) if sufficient else None; timing[str(t)]=float(np.median(hits)) if sufficient and len(hits)>=10 else None
    down={str(t):round(100*sum(e.get("down",{}).get(str(t)) is not None for e in selected)/n,1) if sufficient and all("down" in e for e in selected) else None for t in (10,20,30,50)}
    short={direction:round(100*sum((e.get(field,{}).get("10") or 999)<=10 for e in selected)/n,1) if sufficient and all(field in e for e in selected) else None for direction,field in (("up","hits"),("down","down"))}
    first=[e for e in selected if e.get('down') is not None]; decisive=[e for e in first if (e['hits']['10'] or 999)!=(e['down'].get('10') or 999) and min(e['hits']['10'] or 999,e['down'].get('10') or 999)<=10]
    before=round(100*sum((e['hits']['10'] or 999)<(e['down'].get('10') or 999) for e in decisive)/len(decisive),1) if sufficient and len(decisive)>=30 else None
    return dict(n=n,companies=companies,prob=freq,down=down,short=short,timing=timing,sufficient=sufficient,up_before_down=before,decisive_n=len(decisive))
def enrich(rows):
    from archive42 import archive, validate
    pool=archive([e for r in rows for e in r.pop('_events',[])]); validate(pool); ranked=sorted([r for r in rows if r['signal']],key=lambda r:r['score'],reverse=True)[:50]; ids={r['symbol'] for r in ranked}
    from ml42 import fit
    models, validation=fit(pool,min((r['date'] for r in rows),default='0000'))
    for r in rows:
        # Missing indicators are not evidence of a zero probability.
        probs={k:None for k in models}
        try:
            v=np.asarray(r.get('_vector'),dtype=float)
            valid=v.shape==(5,) and bool(np.isfinite(v).all())
        except (TypeError, ValueError, OverflowError):
            valid=False
        status='available' if models else 'insufficient'
        if not valid:
            status='invalid_features'
            r['_vector']=[float('nan')]*5
            print(f"ML skipped: {r['symbol']} (invalid features)")
        else:
            for k,m in models.items():
                try:
                    p=float(m.predict_proba([v])[0,1])
                    if not math.isfinite(p) or not 0<=p<=1:
                        raise ValueError('Invalid probability')
                    probs[k]=round(p*100,1)
                except Exception as exc:
                    status='prediction_error'
                    print(f"ML skipped: {r['symbol']} {k} ({type(exc).__name__})")
        r['ml']={'validation':validation,'prob':probs,'status':status}
        r['technical_score']=r['score']; r['comparison']=compare(r,pool); r['news']=news(r['symbol']) if r['symbol'] in ids else {'status':'not_scanned','items':[],'score':0}
        c=r['comparison']; risk=any(i['label']=='rischio' for i in r['news']['items'])
        r['score']=round(.5*r['technical_score']+.8*r['news']['score']+(30*(c['prob']['20'] or 0)/100 if c['sufficient'] else 0))
        reasons=[]
        if not r['signal']: reasons.append('Segnale tecnico assente')
        if not c['sufficient']: reasons.append('Storico insufficiente')
        if risk: reasons.append('Notizia di rischio')
        if r['score']<60: reasons.append('Score inferiore a 60')
        r['qualification_reasons']=reasons; r['qualified']=not reasons
        r['signal_type']='PRE-PUMP CATALIZZATORE' if r['news']['score']>0 else 'PRE-PUMP TECNICO'
    return sorted(rows,key=lambda r:(r['qualified'],r['score']),reverse=True)
