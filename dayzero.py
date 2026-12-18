"""One-off migration and fail-closed boundaries for the 5.0 experiment."""

import hashlib, json, os, re, subprocess, sys
from pathlib import Path
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from storage import atomic, validate

LEGACY = "755ae7037269e52bf6efa1f22b4922b7fd6e6e88"
LABEL = "LEGACY — PRE 5.0 — DATI SPERIMENTALI NON VALIDATI"
ID = "pre-pump-5.0-zero-01"
DOC = Path("docs")
DATA = DOC / "data.json"
ROOT = Path("archive/v5")
ORIGIN = ROOT / "origin.json"
SEAL = ROOT / "state.json"
LOCK = Path("dayzero.json")
ROME = ZoneInfo("Europe/Rome")


def read(path):
    return json.loads(path.read_bytes())


def write(path, obj):
    validate(path, obj)
    atomic(path, json.dumps(obj, allow_nan=False, separators=(",", ":")).encode())


def require(ok, why):
    if not ok:
        raise ValueError(why)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fingerprints():
    return {
        str(p): digest(p)
        for p in sorted(DOC.glob("*.json"))
        if p.name != "manifest.json"
    }


def blank(config):
    require(
        config["capital"] == 20000 and config["stake"] == 1000,
        "Configurazione iniziale non conforme",
    )
    books = {
        k: dict(
            initial=20000,
            cash=20000,
            value=20000,
            open={},
            closed=[],
            curve=[],
            daily={},
            pending={},
            seen=[],
        )
        for k in "ABCDEFGHIJK"
    }
    return dict(
        schema5=5,
        release="5.0",
        experiment=dict(id=ID, started=None, sessions=0, calendar="XNYS", days=0),
        algorithm_config=config,
        history=[],
        rows=[],
        errors=[],
        excluded=[],
        pending=[],
        secondary=[],
        rejected={},
        cohorts={},
        paper=dict(books=books, config=config, errors=[]),
        monitor=dict(missed={}, missed_archive={}, coverage_history={}, scores={}),
        catalysts=[],
        postmarket=dict(rows=[], signals=[]),
        intraday={},
        intraday_alerts={},
        deep_status={},
        intraday_status={},
        broad_status={},
        optimization_history=[],
        notification_guard={},
        outbox={},
        windows={},
        job_errors=[],
        price_registry={},
        coverage=0,
        next_shard=0,
    )


def prepare(backup):
    """Only the pinned pre-migration checkout can be converted, with a verified clone."""
    from config42 import load

    require(
        not LOCK.exists() and not Path("archive").exists(),
        "Inizializzazione già eseguita o archivi non previsti",
    )
    require(backup.resolve() != Path.cwd().resolve(), "Serve un backup separato")
    for folder in (Path.cwd(), backup):
        require(
            subprocess.check_output(
                ["git", "rev-parse", "HEAD"], cwd=folder, text=True
            ).strip()
            == LEGACY,
            "Revisione diversa dalla base LEGACY",
        )
    require(
        subprocess.check_output(["git", "branch", "--show-current"], text=True).strip()
        == "development-5.0",
        "Branch errato",
    )
    files = {
        str(p): digest(p) for p in [*sorted(DOC.glob("*.json")), Path("config42.json")]
    }
    for name, value in files.items():
        raw = subprocess.check_output(["git", "show", LEGACY + ":" + name])
        require(
            digest(backup / name) == value == hashlib.sha256(raw).hexdigest(),
            "Backup non conforme " + name,
        )
    symbols = read(DOC / "universe.json")["symbols"]
    require(
        len(symbols) == len(set(symbols)) == 14513
        and all(re.fullmatch(r"[A-Z0-9][A-Z0-9.-]{0,20}", s) for s in symbols),
        "Universo inatteso",
    )
    seed = blank(load())
    # No call to storage.save: its automatic legacy backup would republish private state.
    with LOCK.open("x") as f:
        json.dump(
            dict(id=ID, label=LABEL, commit=LEGACY, sha256=files),
            f,
            indent=2,
            ensure_ascii=False,
        )
    write(DATA, seed)
    for name, item in {
        "candidates": {"parts": {}},
        "quarantine433": {},
        "optimizations": [],
        "events42": [],
        "validation42": {"experimental": True, "events": 0, "walk_forward": []},
    }.items():
        write(DOC / (name + ".json"), item)
    seal()


def context():
    lock = read(LOCK)
    require(lock["id"] == ID and lock["commit"] == LEGACY, "Esperimento sconosciuto")
    data = read(DATA)
    exp = data.get("experiment", {})
    require(exp.get("id") == ID, "Stato operativo estraneo")
    started = exp["started"]
    if ORIGIN.exists():
        require(
            read(ORIGIN) == dict(id=ID, started=started)
            and started
            and data["paper"]["started"] == started
            and data["paper"].get("experiment_id") == ID,
            "Origine incoerente",
        )
    else:
        require(
            started is None and data == blank(data["algorithm_config"]),
            "Stato precedente o origine mancante",
        )
    require(
        all(
            after(data, h.get("proposed"))
            for h in data["history"] + data["postmarket"]["signals"]
        ),
        "Segnalazione precedente all’avvio",
    )
    return data


def seal():
    data = context()
    write(
        SEAL, dict(id=ID, started=data["experiment"]["started"], files=fingerprints())
    )


def verify():
    data = context()
    require(
        read(SEAL)
        == dict(id=ID, started=data["experiment"]["started"], files=fingerprints()),
        "File operativi non coerenti con il checkpoint",
    )
    return data


def tick(data, now):
    from market import calendar

    exp = data["experiment"]
    start = datetime.fromisoformat(exp["started"])
    require(start <= now, "Orario precedente al Giorno Zero")
    exp["days"] = (now.astimezone(ROME).date() - start.astimezone(ROME).date()).days
    cal = calendar("NMS")
    sessions = cal.sessions_in_range(
        start.astimezone(cal.tz).date(), now.astimezone(cal.tz).date()
    )
    exp["sessions"] = sum(start < cal.session_close(day) <= now for day in sessions)
    exp["partial_sessions"] = sum(
        cal.session_open(day) < start < cal.session_close(day) <= now
        for day in sessions
    )
    exp["full_sessions"] = exp["sessions"] - exp["partial_sessions"]
    exp["as_of"] = now.isoformat()


def activate(now):
    data = verify()
    require(
        not ORIGIN.exists() and not data["experiment"]["started"],
        "Giorno Zero già fissato",
    )
    require(set(Path("archive").rglob("*")) == {ROOT, SEAL}, "Checkpoint preesistente")
    require(
        read(DOC / "optimizations.json") == []
        and read(DOC / "candidates.json") == {"parts": {}}
        and read(DOC / "quarantine433.json") == {}
        and not (DOC / "weekly-report.json").exists(),
        "Residui operativi",
    )
    require(
        all(x.get("origin") == "financial-v5" for x in read(DOC / "events42.json")),
        "Addestramento estraneo",
    )
    stamp = now.astimezone(timezone.utc).isoformat()
    data["experiment"]["started"] = stamp
    data["paper"].update(experiment_id=ID, started=stamp, updated=stamp)
    for b in data["paper"]["books"].values():
        b["curve"].append(dict(time=stamp, value=b["initial"]))
        b["daily"][stamp[:10]] = b["initial"]
    tick(data, now)
    with ORIGIN.open("x") as f:
        json.dump(dict(id=ID, started=stamp), f)
    write(DATA, data)
    seal()


def after(data, value):
    start = data.get("experiment", {}).get("started")
    if "experiment" not in data:
        return True
    if not start or not value:
        return False
    try:
        return datetime.fromisoformat(str(value)) >= datetime.fromisoformat(start)
    except (ValueError, TypeError):
        return False


if __name__ == "__main__":
    if sys.argv[1:] == ["verify"]:
        verify()
    elif sys.argv[1:] == ["start"]:
        require(
            os.getenv("GITHUB_REF") == "refs/heads/main"
            and os.getenv("GITHUB_EVENT_NAME") == "workflow_dispatch"
            and os.getenv("GITHUB_ACTIONS") == "true",
            "Avvio solo manuale su main",
        )
        activate(datetime.now(timezone.utc))
    else:
        raise SystemExit("Comando non ammesso")
