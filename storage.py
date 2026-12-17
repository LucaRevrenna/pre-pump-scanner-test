"""Atomic JSON, with immutable compressed revisions outside the Pages tree."""

import gzip, hashlib, json, os, tempfile, re
from pathlib import Path
from datetime import datetime, timezone


def validate(path, obj):
    expected = {"events42.json": list, "optimizations.json": list}
    if not isinstance(obj, expected.get(path.name, dict)):
        raise ValueError(f"Schema {path.name}")
    if path.name == "data.json":
        for k in ("history", "rows"):
            if not isinstance(obj.get(k), list) or any(
                not r.get("symbol") for r in obj[k]
            ):
                raise ValueError(k)
        for book in obj.get("paper", {}).get("books", {}).values():
            if book["cash"] < -1e-6 or not isinstance(book["open"], dict):
                raise ValueError("Portafoglio non valido")
    if path.name == "universe.json" and not obj.get("symbols"):
        raise ValueError("Universo vuoto")


def atomic(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        try:
            f.write(raw)
            f.flush()
            os.fsync(f.fileno())
            os.replace(f.name, path)
        finally:
            Path(f.name).unlink(missing_ok=True)


def archive(kind, obj):
    raw = json.dumps(
        obj, allow_nan=False, sort_keys=True, separators=(",", ":")
    ).encode()
    digest = hashlib.sha256(raw).hexdigest()
    dest = (
        Path("archive/v5")
        / kind
        / datetime.now(timezone.utc).strftime("%Y-%m")
        / (digest + ".json.gz")
    )
    if not dest.exists():
        atomic(dest, gzip.compress(raw, mtime=0))
    return digest


def save(path, obj):
    path = Path(path)
    validate(path, obj)
    raw = json.dumps(obj, allow_nan=False, separators=(",", ":")).encode()
    if path.exists():
        prev = path.read_bytes()
        if raw == prev:
            return
        old = json.loads(prev)
        if path.name == "data.json":
            if [
                (r["symbol"], r.get("proposed"), r.get("price"))
                for r in obj["history"][: len(old["history"])]
            ] != [
                (r["symbol"], r.get("proposed"), r.get("price")) for r in old["history"]
            ]:
                raise ValueError("Perdita storico")
            if (
                not old.get("paper", {}).get("books", {}).keys()
                <= obj.get("paper", {}).get("books", {}).keys()
            ):
                raise ValueError("Perdita portafogli")
            if not old.get("schema5"):
                archive("legacy", old)
            obj["schema5"] = 5
            raw = json.dumps(obj, allow_nan=False, separators=(",", ":")).encode()
        elif path.name not in ("quarantine433.json", "candidates.json"):
            archive(path.stem, old)
    atomic(path, raw)


def public(obj):
    topic = os.getenv("NTFY_TOPIC")
    if isinstance(obj, dict):
        return {
            k: public(v)
            for k, v in obj.items()
            if not re.search(
                "token|secret|password|credential|topic|cookie|authorization|notification_guard|outbox",
                k,
                re.I,
            )
        }
    if isinstance(obj, list):
        return list(map(public, obj))
    if isinstance(obj, str):
        if topic:
            obj = obj.replace(topic, "[redacted]")
        return re.sub(r"https?://ntfy.sh/\S+", "[redacted]", obj)
    return obj


def publish_tree():
    import shutil

    root = Path(".site")
    if root.exists():
        raise FileExistsError(root)
    root.mkdir()
    for path in Path("docs").iterdir():
        if path.suffix in (".js", ".html", ".png") or path.name == "manifest.json":
            shutil.copy(path, root)
        elif path.name in (
            "data.json",
            "events42.json",
            "optimizations.json",
            "validation42.json",
            "weekly-report.json",
        ):
            save(root / path.name, public(json.loads(path.read_text())))


if __name__ == "__main__":
    publish_tree()
