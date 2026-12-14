"""Shared persistent notification limit; state stored in docs/data.json."""
import datetime as dt, os, requests, math

def notify(data, candidates, channel='scanner', now=None, send=None):
    now=now or dt.datetime.now(dt.timezone.utc)
    state=data.setdefault('notification_guard', {})
    selected=[]; seen=set()
    for a in sorted(candidates,key=lambda x:x.get('rank',0),reverse=True):
        s=a['symbol']; key=channel+':'+s
        if s in seen: continue
        seen.add(s)
        prev=state.get(key)
        if prev:
            elapsed=(now-dt.datetime.fromisoformat(prev['at'])).total_seconds()
            if elapsed<86400 and not (a.get('urgent') and not prev.get('urgent')): continue
        selected.append(a)
        if len(selected)==3: break
    if not selected or not os.getenv('NTFY_TOPIC'): return []
    headers={'Title':'POST-MARKET RADAR' if channel=='postmarket' else 'PRE-PUMP: migliori opportunita'}
    url=os.getenv('APP_URL','')
    if url.startswith('https://'): headers['Click']=url
    (send or requests.post)('https://ntfy.sh/'+os.environ['NTFY_TOPIC'],data='\n'.join(a['message'] for a in selected).encode(),headers=headers,timeout=15).raise_for_status()
    for a in selected: state[channel+':'+a['symbol']]={'at':now.isoformat(),'urgent':bool(a.get('urgent'))}
    return selected
