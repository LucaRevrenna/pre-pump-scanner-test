from storage import save
import os, subprocess, sys
from datetime import datetime
from zoneinfo import ZoneInfo


def plan(event, cron, now):
    # Determine the scheduled slot, not the delayed runner start.
    if event == "schedule" and cron:
        from datetime import timedelta

        fields = cron.split()
        if fields[1] != "*" and "-" not in fields[1]:
            slots = [
                (now - timedelta(days=d)).replace(
                    hour=int(h), minute=int(fields[0]), second=0, microsecond=0
                )
                for d in (0, 1)
                for h in fields[1].split(",")
            ]
            now = max(x for x in slots if x <= now + timedelta(minutes=7))
    ny = now.astimezone(ZoneInfo("America/New_York"))
    rome = now.astimezone(ZoneInfo("Europe/Rome"))
    if event == "workflow_dispatch":
        return ["universe", "broad", "run", "intraday", "portfolio", "monitor"]
    if cron == "11 3 * * 0":
        return ["universe"]
    if cron == "5 16,17 * * 0":
        return ["monitor"] if rome.hour == 18 else []
    if cron == "30 14,15 * * 1-5" and rome.hour == 16:
        return ["broad", "run", "portfolio", "catalysts42", "monitor"]
    if cron == "7 6,7,21,22 * * 1-5":
        if rome.hour in (8, 23):
            return ["broad", "run", "portfolio", "catalysts42", "monitor"]
    if cron == "0 19,20 * * 1-5" and ny.hour == 15:
        return ["postmarket", "portfolio"]
    if cron == "15 0,1 * * 2-6" and ny.hour == 20:
        return ["postmarket_verify", "portfolio"]
    if cron in ("37 7-20 * * 1-5", "37 0-6,21-23 * * 1-5"):
        return ["intraday", "portfolio"]
    return []


from datetime import timezone, timedelta
import json
from pathlib import Path
from storage import archive

ROME = ZoneInfo("Europe/Rome")
PATH = Path("docs/data.json")
HOURS = ((8, 7), (16, 30), (23, 7))


def windows(now, since=None):
    local = now.astimezone(ROME)
    start = (since.astimezone(ROME).date() - local.date()).days if since else -1
    for offset in range(start, 5):
        day = local + timedelta(days=offset)
        if day.weekday() < 5:
            for h, m in HOURS:
                yield day.replace(hour=h, minute=m, second=0, microsecond=0)


def due(now, data):
    status = data.get("deep_status", {})
    valid = status.get("last_success") or (
        status.get("updated") if status.get("success") else None
    )
    # Never infer historical proposals. Recover with ONE current scan.
    anchor = status.get("last_complete") if status.get("incomplete_broad") else valid
    anchor = (
        anchor
        or status.get("recovery_since")
        or data.get("experiment", {}).get("started")
    )
    since = datetime.fromisoformat(anchor) if anchor else now - timedelta(hours=24)
    return [w for w in windows(now, since) if since < w <= now]


def record_slots(data, slots, now):
    status = data["deep_status"]
    success = status.get("status") in ("normale", "parziale") and not status.get(
        "incomplete_broad"
    )
    if success:
        status["last_complete"] = status.get("last_success", now.isoformat())
        status.pop("recovery_since", None)
    elif slots:
        status["recovery_since"] = (min(slots) - timedelta(seconds=1)).isoformat()
    for slot in slots:
        delayed = (now - slot).total_seconds() > 3600 or len(slots) > 1
        data.setdefault("windows", {})[slot.isoformat()] = dict(
            attempt=now.isoformat(),
            status=status["status"],
            recovered=success and delayed,
            observation=status.get("last_success") if success else None,
            mode="scansione corrente aggregata" if delayed else "ordinaria",
        )


def main():
    from optimization44 import record

    now = datetime.now(timezone.utc)
    cron = os.getenv("SCAN_CRON", "")
    created = (
        datetime.fromisoformat(os.environ["RUN_CREATED_AT"].replace("Z", "+00:00"))
        if os.getenv("RUN_CREATED_AT")
        else now
    )
    jobs = plan(os.getenv("SCAN_EVENT", ""), cron, created)
    from market import calendar

    ny = now.astimezone(ZoneInfo("America/New_York"))
    us = calendar("NMS")
    if cron in ("0 16,17 * * 1-5", "0 19,20 * * 1-5"):
        jobs = (
            ["postmarket", "portfolio"]
            if us.is_session(ny.date())
            and us.session_close(ny.date()) - timedelta(hours=1)
            <= now
            < us.session_close(ny.date())
            else []
        )
    if "postmarket_verify" in jobs and not us.is_session(ny.date()):
        jobs = []
    data = json.loads(PATH.read_text())
    import dayzero

    if dayzero.LOCK.exists() or "experiment" in data:
        dayzero.require(
            dayzero.verify()["experiment"]["started"], "Giorno Zero in attesa"
        )
    slots = due(now, data)
    if cron.startswith("37 ") and not slots:

        opened = False
        for code in ("NMS", "MIL", "LSE", "JPX", "ASX", "HKG", "OSL"):
            cal = calendar(code)
            day = now.astimezone(cal.tz).date()
            if cal.is_session(day) and cal.session_open(
                day
            ) <= now <= cal.session_close(day) + timedelta(minutes=90):
                opened = True
                break
        if not opened:
            jobs = []
    if cron.startswith("37 ") and slots:
        jobs = ["broad", "run", "intraday", "portfolio", "catalysts42", "monitor"]
    if not jobs:
        return
    # Independent, bounded enrichment; never delay or change trade processing.
    if "portfolio" in jobs:
        jobs.insert(jobs.index("portfolio") + 1, "benchmark52")
    # Separate research job after operational jobs; no orders or notifications.
    if "monitor" in jobs:
        jobs.extend(["missed54", "top30"])
    entries = record()
    env = {
        **os.environ,
        "SHARD": str(data.get("next_shard", 0)),
        "WEEKLY_REPORT": str(int(cron == "5 16,17 * * 0")),
    }
    print("Pianificazione", cron, jobs, flush=True)
    broad_failed = False
    for job in jobs:
        if job == "run" and broad_failed:
            data.setdefault("deep_status", {}).update(
                incomplete_broad=True, status="fallita", last_attempt=now.isoformat()
            )
            status = data["deep_status"]
            if status.get("last_success"):
                status.setdefault("last_complete", status["last_success"])
            record_slots(data, slots, now)
            save(PATH, data)
            continue
        if (
            job == "universe"
            and Path("docs/universe.json").exists()
            and cron != "11 3 * * 0"
        ):
            continue
        try:
            result = subprocess.run(
                [
                    sys.executable,
                    ("postmarket" if job == "postmarket_verify" else job) + ".py",
                ]
                + (["verify"] if job == "postmarket_verify" else []),
                env=env,
                timeout=2700 if job == "broad" else 240 if job == "top30" else 180 if job in ("benchmark52", "missed54") else 1200,
            )
        except subprocess.TimeoutExpired:
            result = subprocess.CompletedProcess(job, 124)

        data = json.loads(PATH.read_text())
        if job == "broad" and not result.returncode:
            attempt = json.loads(Path("docs/candidates.json").read_text()).get(
                "last_attempt", {}
            )
            data["broad_status"] = attempt
            if attempt.get("count"):
                data["next_shard"] = (int(env["SHARD"]) + 1) % 4
        if job == "broad":
            broad_failed = bool(
                result.returncode or not data.get("broad_status", {}).get("count")
            )
        if result.returncode:
            data.setdefault("job_errors", []).append(
                dict(job=job, time=now.isoformat(), code=result.returncode)
            )
            if job == "run":
                data.setdefault("deep_status", {}).update(
                    status="fallita", last_attempt=now.isoformat()
                )
        if job == "run":
            record_slots(data, slots, now)
        save(PATH, data)
    archive(
        "jobs",
        {"time": now.isoformat(), "jobs": jobs, "errors": data.get("job_errors", [])},
    )
    data.update(
        release="5.0.1",
        automation={
            k: os.getenv(v) == "1"
            for k, v in dict(
                scans="ENABLE_SCANS",
                watchdog="ENABLE_WATCHDOG",
                pages="ENABLE_PAGES",
                push="PUSH_CONFIGURED",
            ).items()
        },
        optimization_history=entries,
        algorithm_config=entries[-1]["snapshot"]["config"],
        next_scan=next(
            w.isoformat()
            for w in windows(datetime.now(timezone.utc))
            if w > datetime.now(timezone.utc)
        ),
    )
    q = Path("docs/quarantine433.json")
    data["quarantine"] = json.loads(q.read_text()) if q.exists() else {}
    if "experiment" in data:
        dayzero.tick(data, datetime.now(timezone.utc))
    save(PATH, data)
    if "experiment" in data:
        dayzero.seal()


if __name__ == "__main__":
    main()


