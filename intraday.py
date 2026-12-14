import json,os,datetime,requests,math
from pathlib import Path
import yfinance as yf
from identity import identify
from quality421 import checked
from antispam421 import notify
p=Path('docs/data.json'); data=json.loads(p.read_text()); mode=os.getenv('MODE','hourly'); rows=data.get('rows',[]); candidates=Path('docs/candidates.json'); parts=json.loads(candidates.read_text()).get('parts',{}) if candidates.exists() else {}; symbols={r['symbol'] for r in rows[:30] if r.get('signal')}; symbols.update(s for b in data.get('paper',{}).get('books',{}).values() for s in b.get('open',{}))
alerts=data.get('intraday_alerts',{}); snapshots={}
errors=[]; count=0; pumps=[]; candidates_alert=[]
for s in sorted(symbols):
 try:
  identity=identify(s)
  d=yf.Ticker(s).history(period='1mo',interval='1h',auto_adjust=False); d=d.iloc[:-1]; d,bad=checked(d);
  if bad.iloc[-2:].any() or (datetime.datetime.now(datetime.timezone.utc)-d.index[-1].to_pydatetime()).total_seconds()>10800: continue
  v=d.Volume; c=d.Close; a=d.iloc[-1]; baseline=v.groupby([d.index.hour,d.index.minute]).transform(lambda x:x.shift().rolling(10,min_periods=5).mean()); rv=float(v.iloc[-1]/baseline.iloc[-1]); change=float((c.iloc[-1]/c.iloc[-2]-1)*100); stamp=str(d.index[-1]);
  if not (0<=rv<1e6) or not math.isfinite(change) or not math.isfinite(float(a.Close)): continue
  count+=1
  snapshots[s]={**identity,'price':float(a.Close),'rvol_hour':rv,'change_hour':change,'timestamp':stamp,'pump':bool(rv>=5 and change>=5 and (datetime.datetime.now(datetime.timezone.utc)-d.index[-1].to_pydatetime()).total_seconds()<10800)}
  if any(r['symbol']==s and r.get('qualified') for r in rows) and ((rv>=5 and change>=5) or (rv>=3 and -3<=change<=8)) and alerts.get(s)!=stamp and (datetime.datetime.now(datetime.timezone.utc)-d.index[-1].to_pydatetime()).total_seconds()<10800:
   pump=rv>=5 and change>=5
   if pump or (rv>=3 and 0.5<=change<=8):
    candidates_alert.append(dict(symbol=s,rank=rv*(1+max(change,0)/10),urgent=pump,message=f'{s}: RVOL {rv:.1f}x, variazione {change:.1f}%'+(' | PUMP IN CORSO' if pump else '')))

 except Exception as e: errors.append(s+": "+type(e).__name__)
try:
 for a in notify(data,candidates_alert): alerts[a['symbol']]=snapshots[a['symbol']]['timestamp']
except Exception as e: errors.append('Notifica: '+type(e).__name__)
data.update(intraday=snapshots,intraday_alerts=alerts,intraday_status={"updated":datetime.datetime.now(datetime.timezone.utc).isoformat(),"attempted":len(symbols),"success":count,"errors":errors}); p.write_text(json.dumps(data,allow_nan=False))
