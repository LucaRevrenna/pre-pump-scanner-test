"""Forward-only paper portfolios. No broker connection."""
import json, datetime as dt, math, os
from pathlib import Path
STRATEGIES={'A':(10,10),'B':(20,10),'C':(30,10),'D':(50,10),'E':(100,20),'F':(None,10),'J':(None,15),'K':(None,20)}
def update(state, quotes, signals, now, capital=20000, stake=1000, max_positions=20, max_sessions=90, entry_expiry_days=14, strategies=None):
    if not state: state={'started':now,'books':{k:{'cash':capital,'initial':capital,'open':{},'closed':[],'seen':[],'curve':[]} for k in STRATEGIES}}
    for k in (*STRATEGIES,'G','H','I'):
        state['books'].setdefault(k,{'cash':capital,'initial':capital,'open':{},'closed':[],'seen':[],'curve':[],'pending':{}})
    for k,b in state['books'].items():
        tp,sl=STRATEGIES.get(k,(30,10)); rule={'tp':tp,'sl':sl,'trail':sl if k in ('F','J','K') else None}; 
        if k=='I': rule={'tp':None,'sl':None,'trail':None}
        rule.update((strategies or {}).get(k,{}))
        for s,p in list(b['open'].items()):
            q=quotes.get(s)
            if not q or q['time']<=p['time'] or q['time']<=p.get('last_time',''): continue
            price=q['eur']; factor=math.prod(v for day,v in q.get('splits',{}).items() if p.get('last_time',p['time'])[:10]<day<=q['time'][:10]); p['qty']*=factor; p['entry']/=factor; p['peak']/=factor; p.update(last=price,last_time=q['time'],peak=max(p['peak'],price)); ret=price/p['entry']-1
            r=p.get('rule',rule); tp=r['tp']; sl=r['trail'] if r['trail'] is not None else r['sl']; reason='Uscita seduta successiva' if k=='I' and q.get('regular') and q.get('session','')>p.get('session','9999') else 'Target' if tp and ret>=tp/100 else 'Stop' if sl and price<=(p['peak'] if r['trail'] is not None else p['entry'])*(1-sl/100) else 'Scadenza' if sum(x>p['time'][:10] for x in q.get('dates',[]))>=max_sessions else None
            if reason:
                gross=p['qty']*price*.998; fee=max(2.95,min(19,gross*.0019)); net=gross-fee; b['cash']+=net; b['closed'].append({**p,'symbol':s,'exit':price,'exit_time':q['time'],'reason':reason,'net':net,'profit':net-p['cost']}); del b['open'][s]
        for h in signals:
            if (k=='I') != bool(h.get('postmarket')): continue
            s=h['symbol']; key=h['proposed']+'|'+s; q=quotes.get(s)
            if key in b['seen']: continue
            if (dt.datetime.fromisoformat(now)-dt.datetime.fromisoformat(h['proposed'])).total_seconds()>entry_expiry_days*86400:
                b['seen'].append(key); b.get('pending',{}).pop(key,None); continue
            if not q or q['time']<=h['proposed']: continue
            if k=='I' and (not q.get('regular') or q['session']!=h.get('session')): continue
            if k in ('G','H'):
                level=h.get('entry'); raw=q.get('raw'); rv=q.get('rvol'); pending=b.setdefault('pending',{}).setdefault(key,{'breakout':False})
                if not level or raw is None: continue
                if k=='G' and not (raw>level and rv is not None and rv>=3): continue
                if k=='H':
                    if not pending['breakout']:
                        if raw>level and rv is not None and rv>=3: pending.update(breakout=True,time=q['time'])
                        continue
                    if q['time']<=pending['time'] or not level<=raw<=level*1.03: continue
            b['seen'].append(key); b.get('pending',{}).pop(key,None)
            if s in b['open'] or b['cash']<stake or len(b['open'])>=max_positions: continue
            fee=max(2.95,min(19,stake*.0019)); price=q['eur']*1.002; qty=math.floor((stake-fee)/price)
            if qty<1: continue
            cost=qty*price+fee; b['cash']-=cost; b['open'][s]={'entry':price,'qty':qty,'cost':cost,'peak':price,'last':q['eur'],'time':q['time'],'last_time':q['time'],'signal':key,'score':h.get('score'),'rule':dict(rule),'session':q.get('session')}
        b['value']=b['cash']+sum(p['qty']*p['last'] for p in b['open'].values()); b['curve'].append({'time':now,'value':b['value']}); b['curve']=b['curve'][-3000:]
    return state

def main():
    import yfinance as yf
    from quality421 import checked
    path=Path('docs/data.json'); d=json.loads(path.read_text()); now=dt.datetime.now(dt.timezone.utc).isoformat(); state=d.get('paper') or {}; from config42 import load; cfg=load(); start=state.get('started',now); signals=[h for h in d.get('history',[]) if h.get('proposed','')>=start and h.get('classification_verified') and h.get('qualified')]; signals+=d.get('postmarket',{}).get('signals',[]); symbols={h['symbol'] for h in signals if (dt.datetime.fromisoformat(now)-dt.datetime.fromisoformat(h['proposed'])).days<=cfg['entry_expiry_days']}; signals=[h for h in signals if h['symbol'] in symbols]; symbols.update(s for b in state.get('books',{}).values() for s in b['open']); quotes={}; fx={}; errors=[]
    for s in sorted(symbols):
        try:
            t=yf.Ticker(s); bars=t.history(period='5d',interval='30m',auto_adjust=False); bars=bars[bars.index+dt.timedelta(minutes=30)<=dt.datetime.now(dt.timezone.utc)]; bars,bad=checked(bars);
            if bad.iloc[-2:].any(): raise ValueError("Quotazione sospetta")
            a=bars.iloc[-1]; stamp=(bars.index[-1]+dt.timedelta(minutes=30)).tz_convert('UTC').isoformat(); currency=t.fast_info.currency; scale=.01 if currency in ('GBp','GBX') else 1; currency='GBP' if scale==.01 else currency
            if currency not in fx:
                fx[currency]=1 if currency=='EUR' else float(yf.Ticker(currency+'EUR=X').history(period='5d').Close.iloc[-1])
            price=float(a.Close)*scale*fx[currency]
            if not math.isfinite(price) or price<=0: raise ValueError('prezzo')
            daily=t.history(period='1y',auto_adjust=False,actions=True); quotes[s]={'eur':price,'raw':float(a.Close),'rvol':float(a.Volume/bars.Volume.iloc[-21:-1].mean()) if len(bars)>=21 and bars.Volume.iloc[-21:-1].mean()>0 else None,'time':stamp,'session':str(bars.index[-1].date()),'regular':True,'dates':[str(i.date()) for i in daily.index],'splits':{str(i.date()):float(v) for i,v in daily.get('Stock Splits',{}).items() if v>0}}
        except Exception as e: errors.append(s+': '+type(e).__name__)
    from config42 import load
    cfg=load(); d['paper']=update(state,quotes,signals,now,**{k:cfg[k] for k in ('capital','stake','max_positions','max_sessions','entry_expiry_days')},strategies=cfg.get('strategies'));  d['paper']['config']=cfg; d['paper']['started']=start; d['paper']['errors']=errors; d['paper']['updated']=now; path.write_text(json.dumps(d,allow_nan=False))
if __name__=='__main__': main()
