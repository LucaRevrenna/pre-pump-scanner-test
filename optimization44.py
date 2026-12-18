from storage import save
import json, hashlib
from pathlib import Path
from datetime import datetime, timezone
from config42 import load


def record(root=Path(".")):
    path = root / "docs/optimizations.json"
    entries = json.loads(path.read_text()) if path.exists() else []
    config = load()
    files = {
        p.name: hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(root.glob("*.py"))
        if not p.name.startswith("test_")
    }
    for file in (
        "requirements.txt",
        ".github/workflows/scan.yml",
        "docs/index.html",
        "docs/app5.js",
        "docs/base.js",
        "docs/actions.js",
        "docs/extra.js",
        "docs/mobile43.js",
        "docs/sw.js",
    ):
        if (root / file).exists():
            files[file] = hashlib.sha256((root / file).read_bytes()).hexdigest()
    payload = {"release": "5.0.1", "config": config, "code": files}
    data = (
        json.loads((root / "docs/data.json").read_text())
        if (root / "docs/data.json").exists()
        else {}
    )
    research = data.get("monitor", {}).get("research")
    if (
        entries
        and entries[-1].get("snapshot") == payload
        and research
        and not entries[-1].get("after")
    ):
        entries[-1]["after"] = research
        save(path, entries)

    if not entries or entries[-1]["snapshot"] != payload:
        entries.append(
            {
                "time": datetime.now(timezone.utc).isoformat(),
                "snapshot": payload,
                "before": research,
                "reason": "Variazione di codice o configurazione, vedere CHANGELOG.md",
            }
        )
        save(path, entries)
    return entries


if __name__ == "__main__":
    record()
