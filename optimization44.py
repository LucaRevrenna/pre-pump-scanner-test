import json, hashlib
from pathlib import Path
from datetime import datetime, timezone
from config42 import load

def record(root=Path('.')):
    path=root/'docs/optimizations.json'
    entries=json.loads(path.read_text()) if path.exists() else []
    config=load()
    files={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(root.glob('*.py')) if not p.name.startswith('test_')}
    payload={'config':config,'code':files}
    if not entries or entries[-1]['snapshot']!=payload:
        entries.append({'time':datetime.now(timezone.utc).isoformat(),'snapshot':payload})
        path.write_text(json.dumps(entries,indent=2,allow_nan=False))
    return entries
if __name__=='__main__': record()
