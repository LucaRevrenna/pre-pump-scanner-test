"""Only the production workflow may dispatch persisted events."""

import json, os, subprocess
from antispam421 import drain, enabled
from storage import save
from pathlib import Path

P = Path("docs/data.json")


def checkpoint(data):
    from dayzero import seal

    save(P, data)
    seal()
    for args in (
        ["add", "docs/data.json", "archive/v5/state.json"],
        ["commit", "-m", "Aggiorna registro consegne"],
        ["push", "origin", "HEAD:main"],
    ):
        subprocess.run(["git", *args], check=True)


if (
    __name__ == "__main__"
    and os.getenv("GITHUB_REF") == "refs/heads/main"
    and os.getenv("GITHUB_ACTIONS") == "true"
    and os.getenv("ENABLE_PUSH") == "1"
):
    if not enabled():
        raise SystemExit("Configurazione ntfy non valida")
    from dayzero import verify, require

    data = verify()
    require(data["experiment"]["started"], "Avvio mancante")
    drain(data, checkpoint=checkpoint)
    if data != json.loads(P.read_text()):
        checkpoint(data)
