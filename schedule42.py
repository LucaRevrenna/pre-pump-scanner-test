import os, subprocess, sys
from datetime import datetime
from zoneinfo import ZoneInfo

def plan(event, cron, now):
    # Determine the scheduled slot, not the delayed runner start.
    if event=='schedule' and cron:
        from datetime import timedelta
        fields=cron.split()
        if fields[1]!='*' and '-' not in fields[1]:
            slots=[(now-timedelta(days=d)).replace(hour=int(h),minute=int(fields[0]),second=0,microsecond=0) for d in (0,1) for h in fields[1].split(',')]
            now=max(x for x in slots if x<=now+timedelta(minutes=7))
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
    now=datetime.now(timezone.utc); cron=os.getenv('SCAN_CRON',''); jobs=plan(os.getenv('SCAN_EVENT',''),cron,datetime.fromisoformat(os.environ['RUN_CREATED_AT'].replace('Z','+00:00')) if os.getenv('RUN_CREATED_AT') else now)
    # Hourly runs recover a missing daily scan, using persisted completion time.
    import json
    from pathlib import Path
    local=now.astimezone(ZoneInfo('Europe/Rome'))
    if local.weekday()<5 and 'run' not in jobs and cron=='37 7-20 * * 1-5':
        try:
            last=datetime.fromisoformat(json.loads(Path('docs/data.json').read_text())['deep_status']['updated']).astimezone(local.tzinfo)
        except (OSError,ValueError,KeyError): last=None
        due=local.replace(hour=16 if (local.hour,local.minute)>=(16,30) else 8,minute=30 if (local.hour,local.minute)>=(16,30) else 0,second=0,microsecond=0)
        if local>=due and (last is None or last<due): jobs=['broad','run','intraday','portfolio','catalysts42','monitor']
    from optimization44 import record
    entries=record()
    print('Pianificazione:',cron,jobs,flush=True)
    env={**os.environ,'SHARD':str((now.date().toordinal()*3+now.hour//8)%4),'WEEKLY_REPORT':str(int(cron=='5 16,17 * * 0'))}
    for job in jobs:
        if job=='universe' and os.path.exists('docs/universe.json') and cron!='11 3 * * 0': continue
        subprocess.run([sys.executable,('postmarket' if job=='postmarket_verify' else job)+'.py']+(['verify'] if job=='postmarket_verify' else []),env=env,check=True)

    p=Path('docs/data.json')
    if p.exists():
        data=json.loads(p.read_text()); data['release']='4.3.3'; data['optimization_history']=entries
        data['algorithm_config']=entries[-1]['snapshot']['config'] if entries else None
        q=Path('docs/quarantine433.json'); data['quarantine']=json.loads(q.read_text()) if q.exists() else {}
        p.write_text(json.dumps(data,allow_nan=False))
