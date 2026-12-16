"""Forward-only paper portfolios. No broker connection."""
import json, datetime as dt, math, os
from pathlib import Path
STRATEGIES={'A':(10,10),'B':(20,10),'C':(30,10),'D':(50,10),'E':(100,20),'F':(None,10),'J':(None,15),'K':(None,20)}
def update(state, quotes, signals, now, capital=20000, stake=1000, max_positions=20, max_sessions=90, entry_expiry_days=14, strategies=None):
    if not state.get('books'): state={'started':now,'books':{k:{'cash':capital,'initial':capital,'open':{},'closed':[],'seen':[],'curve':[]} for k in STRATEGIES}}
    for k in (*STRATEGIES,'G','H','I'):
        state['books'].setdefault(k,{'cash':capital,'initial':capital,'open':{},'closed':[],'seen':[],'curve':[],'pending':{}})
    for k,b in state['books'].items():
        tp,sl=STRATEGIES.get(k,(30,10)); rule={'tp':tp,'sl':sl,'trail':sl if k in ('F','J','K') else None}; 
        if k=='I': rule={'tp':None,'sl':None,'trail':None}
        rule.update((strategies or {}).get(k,{}))
        for s,p in list(b['open'].items()):
            q=quotes.get(s)
            if not q or q.get('unsafe') or q['time']<=p['time'] or q['time']<=p.get('last_time',''): continue
            from upgrades44 import reconcile_split
            if p.get('status','').startswith('Quarantena'): continue
            if not reconcile_split(p,q):
                p['status']='Quarantena split: base prezzo non verificabile'; continue
            from execution43 import exit_bar
            r=p.get('rule',rule); reason,price=exit_bar(p,q,r)
            if k=='I' and q.get('regular') and q.get('session','')>p.get('session','9999'): reason,price='Uscita seduta successiva',q.get('open_eur',q['eur'])
            if not reason and sum(x>p['time'][:10] for x in q.get('dates',[]))>=max_sessions: reason='Scadenza'
            p.update(last=price,last_raw=q.get('raw'),last_time=q['time'],peak=max(p['peak'],q.get('high_eur',price)),trough=min(p.get('trough',p['entry']),q.get('low_eur',price)))
            if reason:
                gross=p['qty']*price*.998; fee=max(2.95,min(19,gross*.0019)); net=gross-fee; b['cash']+=net; b['closed'].append({**p,'symbol':s,'exit':price,'exit_time':q['time'],'reason':reason,'net':net,'profit':net-p['cost'],'exit_fee':fee,'exit_raw':price/q['fx'] if q.get('fx') else None,'exit_fx':q.get('fx')}); del b['open'][s]
        for h in signals:
            if (k=='I') != bool(h.get('postmarket')): continue
            s=h['symbol']; key=h['proposed']+'|'+s; q=quotes.get(s)
            if key in b['seen']: continue
            if (dt.datetime.fromisoformat(now)-dt.datetime.fromisoformat(h['proposed'])).total_seconds()>entry_expiry_days*86400:
                b['seen'].append(key); b.get('pending',{}).pop(key,None); continue
            if not q or q.get('unsafe') or q['time']<=h['proposed'] or q.get('start',q['time'])<h['proposed']: continue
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
            cost=qty*price+fee; b['cash']-=cost; b['open'][s]={'entry':price,'qty':qty,'cost':cost,'peak':price,'last':q['eur'],'time':q['time'],'last_time':q['time'],'signal':key,'score':h.get('score'),'rule':dict(rule),'session':q.get('session'),'entry_raw':q.get('raw'),'last_raw':q.get('raw'),'currency':q.get('currency'),'entry_fx':q.get('fx'),'entry_fee':fee,'trough':price}
        b['value']=b['cash']+sum(p['qty']*p['last'] for p in b['open'].values()); b['curve'].append({'time':now,'value':b['value']}); b['curve']=b['curve'][-3000:]
    return state

def main():
    import yfinance as yf
    from quality421 import checked
    path=Path('docs/data.json'); d=json.loads(path.read_text()); now=dt.datetime.now(dt.timezone.utc).isoformat(); state=d.get('paper') or {}; from config42 import load; cfg=load(); start=state.get('started',now); signals=[h for h in d.get('history',[]) if h.get('proposed','')>=start and h.get('classification_verified') and h.get('qualified')]; signals+=d.get('postmarket',{}).get('signals',[]); symbols={h['symbol'] for h in signals if (dt.datetime.fromisoformat(now)-dt.datetime.fromisoformat(h['proposed'])).days<=cfg['entry_expiry_days']}; signals=[h for h in signals if h['symbol'] in symbols]; symbols.update(s for b in state.get('books',{}).values() for s in b['open']); quotes={}; streams={}; fx={}; errors=[]
    for s in sorted(symbols):
        try:
            t=yf.Ticker(s); bars=t.history(period='1mo',interval='5m',auto_adjust=False); bars=bars[bars.index+dt.timedelta(minutes=5)<=dt.datetime.now(dt.timezone.utc)]; bars,bad=checked(bars);
            if bad.iloc[-2:].any(): raise ValueError("Quotazione sospetta")
            a=bars.iloc[-1]; stamp=(bars.index[-1]+dt.timedelta(minutes=5)).tz_convert('UTC').isoformat(); currency=t.fast_info.currency; scale=.01 if currency in ('GBp','GBX') else 1; currency='GBP' if scale==.01 else currency
            if currency not in fx:
                fx[currency]=None if currency=='EUR' else yf.Ticker(currency+'EUR=X').history(period='3mo',auto_adjust=False).Close.dropna()
            def rate(day):
                if currency=='EUR': return scale
                from upgrades44 import historical_rate
                return historical_rate(fx[currency],dt.datetime.combine(day,dt.time()),scale)
            price=float(a.Close)*rate(bars.index[-1].date())
            if not math.isfinite(price) or price<=0: raise ValueError('prezzo')
            daily=t.history(period='1y',auto_adjust=False,actions=True); quotes[s]={'eur':price,'raw':float(a.Close),'rvol':float(a.Volume/bars.Volume.iloc[-21:-1].mean()) if len(bars)>=21 and bars.Volume.iloc[-21:-1].mean()>0 else None,'time':stamp,'session':str(bars.index[-1].date()),'regular':True,'dates':[str(i.date()) for i in daily.index],'splits':{str(i.date()):float(v) for i,v in daily.get('Stock Splits',{}).items() if v>0}}
            streams[s]=[]
            for i,(idx,bar) in enumerate(bars.iterrows()):
                end=(idx+dt.timedelta(minutes=5)).tz_convert('UTC').isoformat()
                start_bar=idx.tz_convert('UTC').isoformat()
                base=bars.Volume.iloc[max(0,i-20):i].mean()
                streams[s].append({**quotes[s],'time':end,'start':start_bar,'session':str(idx.date()),'raw':float(bar.Close),'eur':float(bar.Close)*rate(idx.date()),'open_raw':float(bar.Open),'open_eur':float(bar.Open)*rate(idx.date()),'high_eur':float(bar.High)*rate(idx.date()),'low_eur':float(bar.Low)*rate(idx.date()),'currency':currency,'fx':rate(idx.date()),'unsafe':bool(bad.iloc[i]),'interval_minutes':5,'rvol':float(bar.Volume/base) if base>0 else None,'dates':[x for x in quotes[s]['dates'] if x<=str(idx.date())]})
        except Exception as e: errors.append(s+': '+type(e).__name__)
    from config42 import load
    cfg=load(); d['paper']=replay(state,streams,signals,now,cfg);  d['paper']['config']=cfg; d['paper']['started']=start; d['paper']['errors']=errors; d['paper']['updated']=now;
    from sync43 import sync_portfolio_history
    sync_portfolio_history(d,streams); path.write_text(json.dumps(d,allow_nan=False))
def replay(state,streams,signals,now,cfg):
    options={k:cfg[k] for k in ('capital','stake','max_positions','max_sessions','entry_expiry_days')}
    options['strategies']=cfg.get('strategies')
    cutoff=state.get('started') or min([h['proposed'] for h in signals]+[now])
    cursors=state.setdefault('bar_cursors',{})
    if not cursors and state.get('updated'): cutoff=max(cutoff,state['updated'])
    timeline={}
    for symbol,bars in streams.items():
        for q in bars:
            if max(cutoff,cursors.get(symbol,''))<q['time']<=now: timeline.setdefault(q['time'],{})[symbol]=q
    for stamp,quotes in sorted(timeline.items()):
        state=update(state,quotes,[h for h in signals if h['proposed']<stamp],stamp,**options)
        cursors.update({symbol:stamp for symbol,q in quotes.items() if not q.get('unsafe')})
        state['bar_cursors']=cursors
    if not state.get("books"): state=update({}, {}, [],now,**options)
    return state
if __name__=='__main__': main()
