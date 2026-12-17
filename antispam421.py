"""Shared persistent notification limit; state stored in docs/data.json."""

import datetime as dt, os, requests, re


def enabled():
    return (
        os.getenv("GITHUB_REF") == "refs/heads/main"
        and os.getenv("GITHUB_ACTIONS") == "true"
        and os.getenv("ENABLE_PUSH") == "1"
        and bool(re.fullmatch(r"[a-zA-Z0-9_-]{20,64}", os.getenv("NTFY_TOPIC", "")))
        and bool(re.fullmatch(r"[0-9]{1,9}", os.getenv("COOLDOWN_SECONDS", "86400")))
    )


def notify(data, candidates, channel="scanner", now=None, send=None):
    now = now or dt.datetime.now(dt.timezone.utc)
    state = data.setdefault("notification_guard", {})
    selected = []
    seen = set()
    for a in sorted(candidates, key=lambda x: x.get("rank", 0), reverse=True):
        s = a["symbol"]
        key = channel + ":" + s
        if s in seen:
            continue
        seen.add(s)
        prev = state.get(key)
        if prev:
            elapsed = (now - dt.datetime.fromisoformat(prev["at"])).total_seconds()
            if elapsed < int(os.getenv("COOLDOWN_SECONDS", "86400")) and not (
                a.get("urgent") and not prev.get("urgent")
            ):
                continue
        selected.append(a)
        if len(selected) == 3:
            break
    if send is None and not enabled():
        return []
    if not selected or not os.getenv("NTFY_TOPIC"):
        return []
    headers = {
        "Title": (
            "POST-MARKET RADAR"
            if channel == "postmarket"
            else "PRE-PUMP: migliori opportunita"
        )
    }
    url = os.getenv("APP_URL", "")
    if url.startswith("https://"):
        headers["Click"] = url
    response = (send or requests.post)(
        "https://ntfy.sh/" + os.environ["NTFY_TOPIC"],
        data="\n".join(
            (f'[{a["kind"]}] ' if a.get("kind") else "") + a["message"]
            for a in selected
        ).encode(),
        headers=headers,
        timeout=15,
        allow_redirects=False,
    )
    response.raise_for_status()
    if send is None and not 200 <= response.status_code < 300:
        raise ValueError("Consegna non confermata")
    for a in selected:
        state[channel + ":" + a["symbol"]] = {
            "at": now.isoformat(),
            "urgent": bool(a.get("urgent")),
        }
    return selected


def enqueue(data, items, channel="scanner", now=None):
    import hashlib

    now = now or dt.datetime.now(dt.timezone.utc)
    queue = data.setdefault("outbox", {})
    for a in items:
        kind = a.get("kind", "pump" if a.get("urgent") else channel)
        key = hashlib.sha256(
            "|".join(
                (channel, kind, a["symbol"], a.get("date", now.date().isoformat()))
            ).encode()
        ).hexdigest()
        queue.setdefault(
            key,
            {
                **a,
                "channel": channel,
                "kind": kind,
                "created": now.isoformat(),
                "expires": (
                    now
                    + dt.timedelta(hours=2 if kind in ("pump", "pre-allerta") else 24)
                ).isoformat(),
                "status": "pending",
                "attempts": 0,
            },
        )
    return queue


def drain(data, send=None, now=None, checkpoint=None):
    now = now or dt.datetime.now(dt.timezone.utc)
    if send is None and not enabled():
        return []
    queue = data.get("outbox", {})
    sent = []

    def day(t):
        return (
            dt.datetime.fromisoformat(t)
            .astimezone(__import__("zoneinfo").ZoneInfo("Europe/Rome"))
            .date()
        )

    def group(a):
        return (
            "urgent"
            if a.get("urgent")
            else (
                "updates"
                if a["kind"] in ("report", "conferma", "accelerazione")
                else "new"
            )
        )

    for k, a in sorted(
        queue.items(),
        key=lambda x: (not x[1].get("urgent"), -x[1].get("rank", 0), x[0]),
    ):
        if a["status"] == "sending":
            a["status"] = "uncertain"
            continue
        if a["status"] != "pending":
            continue
        if a["expires"] <= now.isoformat():
            a["status"] = "expired"
            continue
        if len(sent) >= 3:
            continue
        if (
            sum(
                group(b) == group(a) and day(b["sent"]) == day(now.isoformat())
                for b in queue.values()
                if b.get("sent")
            )
            >= 3
        ):
            continue
        if (
            group(a) == "new"
            and a["channel"] == "scanner"
            and not any(
                r["symbol"] == a["symbol"]
                and r.get("qualified")
                and (a.get("kind") != "qualificato" or r.get("date") == a.get("date"))
                for r in data["rows"]
            )
        ):
            continue
        if group(a) == "new" and data.get("deep_status", {}).get("incomplete_broad"):
            continue
        if group(a) == "new" and data.get("deep_status", {}).get("status") in (
            "fallita",
            "degradata",
        ):
            continue
        prev = data.get("notification_guard", {}).get(a["channel"] + ":" + a["symbol"])
        if prev and not (a.get("urgent") and not prev.get("urgent")):
            wait = int(os.getenv("COOLDOWN_SECONDS", "86400"))
            retry = dt.datetime.fromisoformat(prev["at"]) + dt.timedelta(seconds=wait)
            if retry > now:
                a["retry_after"] = retry.isoformat()
                continue
        if not os.getenv("NTFY_TOPIC"):
            continue
        a["status"] = "sending"
        if checkpoint:
            checkpoint(data)
        try:
            result = notify(data, [a], channel=a["channel"], now=now, send=send)
        except Exception as exc:
            a.update(
                status="pending", attempts=a["attempts"] + 1, error=type(exc).__name__
            )
            if checkpoint:
                checkpoint(data)
            break
        if result:
            a.update(status="sent", sent=now.isoformat())
            sent.append(k)
        else:
            a["status"] = "pending"
        if checkpoint:
            checkpoint(data)
    return sent
