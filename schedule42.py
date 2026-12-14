import os, subprocess, sys
from datetime import datetime
from zoneinfo import ZoneInfo

def plan(event, cron, now):
    ny=now.astimezone(ZoneInfo('America/New_York')); rome=now.astimezone(ZoneInfo('Europe/Rome'))
    if event=='workflow_dispatch': return ['universe','broad','run','intraday','portfolio','monitor']
    if cron=='11 3 * * 0': return ['universe']
    if cron=='5 16,17 * * 0': return ['monitor'] if rome.hour==18 else []
    if cron=='30 14,15 * * 1-5' and rome.hour==16: return ['broad','run','portfolio','catalysts42','monitor']
    if cron=='7 6,7,21,22 * * 1-5':
        if rome.hour in (8,23): return ['broad','run','portfolio','catalysts42','monitor']
    if cron=='0 19,20 * * 1-5' and ny.hour==15: return ['postmarket','portfolio']
    if cron=='15 0,1 * * 2-6' and ny.hour==20: return ['postmarket_verify','portfolio']
    if cron=='37 7-20 * * 1-5' and 8<=rome.hour<=22: return ['intraday','portfolio']
    return []
if __name__=='__main__':
    from datetime import timezone
    now=datetime.now(timezone.utc); cron=os.getenv('SCAN_CRON',''); jobs=plan(os.getenv('SCAN_EVENT',''),cron,now)
    env={**os.environ,'SHARD':str(now.date().toordinal()%4),'WEEKLY_REPORT':str(int(cron=='5 16,17 * * 0'))}
    for job in jobs:
        if job=='universe' and os.path.exists('docs/universe.json') and cron!='11 3 * * 0': continue
        subprocess.run([sys.executable,('postmarket' if job=='postmarket_verify' else job)+'.py']+(['verify'] if job=='postmarket_verify' else []),env=env,check=True)
