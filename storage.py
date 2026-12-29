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
        for key, book in obj.get("paper", {}).get("books", {}).items():
            if key not in set("ABCDEFGHIJK"):
                raise ValueError("Portafoglio sconosciuto")
            if any(x["qty"] <= 0 or x["last"] <= 0 for x in book["open"].values()):
                raise ValueError("Posizione non valida")
            value = book["cash"] + sum(
                x["qty"] * x["last"] for x in book["open"].values()
            )
            if abs(value - book.get("value", value)) > 0.01:
                raise ValueError("Valore non riconciliato")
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
            exp = old.get("experiment")
            if exp and (
                not exp["started"]
                or any(
                    obj.get("experiment", {}).get(k) != exp[k]
                    for k in ("id", "started")
                )
            ):
                raise ValueError("Origine operativa protetta")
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
                "token|secret|password|credential|topic|cookie|authorization|notification_guard|outbox|api[_-]?key|private[_-]?key|sec_user_agent|webhook|manual42|optimization43log|manual5-zero01|optimization5-zero01",
                k,
                re.I,
            )
        }
    if isinstance(obj, list):
        return list(map(public, obj))
    if isinstance(obj, str):
        if topic:
            obj = obj.replace(topic, "[redacted]")
        return re.sub(
            r"https?://ntfy[.]sh/\S+|Bearer\s+\S+|github_pat_\w+|gh[pousr]_\w+|https?://[^/\s]+@\S+|[\w.+-]+@[\w.-]+[.]\w+",
            "[redacted]",
            obj,
            flags=re.I,
        )
    return obj


def publish_tree():
    import shutil

    root = Path(".site")
    if root.exists():
        raise FileExistsError(root)
    root.mkdir()
    for path in Path("docs").iterdir():
        if path.is_symlink():
            raise ValueError("Link simbolico in docs")
        if path.name in {
            "base.js",
            "actions.js",
            "extra.js",
            "mobile43.js",
            "app5.js",
            "sw.js",
            "index.html",
            "icon192.png",
            "icon512.png",
            "manifest.json",
        }:
            shutil.copy(path, root)
        elif path.name in (
            "data.json",
            "events42.json",
            "optimizations.json",
            "validation42.json",
            "weekly-report.json",
        ):
            obj = json.loads(path.read_text())
            if path.name == "data.json" and obj.get("experiment", {}).get("started"):
                from audit501 import diagnostics, coverage

                def read(name):
                    return json.loads((path.parent / name).read_text())

                date = min(
                    (
                        r["ml"]["validation"]["as_of"]
                        for r in obj["rows"]
                        if r.get("ml", {}).get("validation", {}).get("as_of")
                    ),
                    default=obj["experiment"]["as_of"][:10],
                )
                pool = read("events42.json")
                obj["ml_audit"] = diagnostics(pool, date)
                obj["ml_audit"]["sample_fields"] = [
                    "symbol",
                    "date",
                    "end",
                    "features",
                    "first_up_10",
                    "first_down_10",
                ]
                obj["ml_audit"]["samples"] = [
                    [
                        e["symbol"],
                        e["date"],
                        e["end"],
                        e["v"],
                        e["hits"]["10"],
                        e["down"]["10"],
                    ]
                    for e in pool
                ]
                parts = read("candidates.json")["parts"]
                obj["coverage_detail"] = coverage(
                    obj, parts, read("universe.json")["symbols"],
                )
                from recovery55 import overview
                obj["recovery55"] = overview(parts, obj["experiment"]["as_of"])
                from portfolio import describe_waiting

                paper = obj["paper"]
                if "waiting" not in paper:
                    eligible = [
                        h
                        for h in obj["history"]
                        if h.get("qualified") and h.get("classification_verified")
                    ]
                    describe_waiting(
                        paper,
                        eligible + obj.get("postmarket", {}).get("signals", []),
                        obj["experiment"]["as_of"],
                        paper["config"],
                    )
                from dayzero import tick

                tick(obj, datetime.fromisoformat(obj["experiment"]["as_of"]))
            save(root / path.name, public(obj))


if __name__ == "__main__":
    publish_tree()
