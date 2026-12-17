"""One writer. Only persist the progress file on the operational scheduled runner."""

import os, subprocess
from pathlib import Path
from datetime import datetime, timedelta, timezone
import json


def checkpoint(path):
    if not (
        os.getenv("SCANNER_CHECKPOINT") == "1"
        and os.getenv("GITHUB_REF") == "refs/heads/main"
        and os.getenv("GITHUB_ACTIONS") == "true"
    ):
        return
    if str(path) != "archive/v5/broad_progress.json":
        raise ValueError("Percorso non autorizzato")

    def git(*args):
        subprocess.run(["git", *args], check=True)

    git("add", "--", str(path))
    git(
        "-c",
        "user.name=scanner-bot",
        "-c",
        "user.email=scanner@users.noreply.github.com",
        "commit",
        "-m",
        "Checkpoint scansione",
        "--",
        str(path),
    )
    git("push", "origin", "HEAD:main")


def healthy(data, now):
    s = data.get("deep_status", {})
    if s.get("incomplete_broad") or s.get("status") not in ("normale", "parziale"):
        return False
    try:
        age = now - datetime.fromisoformat(s["last_success"])
        return timedelta(0) <= age < timedelta(hours=12)
    except (ValueError, TypeError, KeyError):
        return False


if __name__ == "__main__":
    if not healthy(
        json.loads(Path("docs/data.json").read_text()), datetime.now(timezone.utc)
    ):
        raise SystemExit("Scansione incompleta, fallita o obsoleta")
