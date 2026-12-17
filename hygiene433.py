from storage import save
import re, json
from pathlib import Path
from datetime import datetime, timezone, timedelta


def normalize(s):
    s = s.strip().upper()
    if re.fullmatch(r"\d{1,4}\.HK", s):
        s = s.split(".")[0].zfill(4) + ".HK"
    return s


def excluded(s):
    return bool(re.fullmatch(r"[A-Z]+-(?:W|WS|WT|U|UN|R|RT)", s))


def eligible(symbols):
    p = Path("docs/quarantine433.json")
    q = json.loads(p.read_text()) if p.exists() else {}
    now = datetime.now(timezone.utc).isoformat()
    universe = Path("docs/universe.json")
    states = (
        json.loads(universe.read_text()).get("lifecycle", {})
        if universe.exists()
        else {}
    )
    return list(
        dict.fromkeys(
            s
            for x in symbols
            if (s := normalize(x))
            and not excluded(s)
            and states.get(s, {}).get("status", "attivo") == "attivo"
            and q.get(s, {}).get("until", "") <= now
        )
    )


def record_errors(errors, successes):
    p = Path("docs/quarantine433.json")
    q = json.loads(p.read_text()) if p.exists() else {}
    now = datetime.now(timezone.utc)
    failed = {e.partition(": ")[0] for e in errors}
    for s in set(successes) - failed:
        q.pop(s, None)
    for e in errors:
        s, _, reason = e.partition(": ")
        if not s or not reason:
            continue
        if (
            "Yahoo " in reason
            or "Fornitore" in reason
            or "429" in reason
            or "timeout" in reason.lower()
        ):
            continue
        if not any(
            x in reason.lower()
            for x in (
                "404",
                "dati assenti",
                "non verificato",
                "no price data",
                "possibly delisted",
            )
        ):
            continue
        n = q.get(s, {}).get("count", 0) + 1
        q[s] = {
            "count": n,
            "reason": reason,
            "until": (now + timedelta(days=2 if n >= 2 else 0)).isoformat(),
        }
    save(p, q)


def valid_isin(s):
    if not isinstance(s, str) or not re.fullmatch(r"[A-Z]{2}[A-Z0-9]{9}[0-9]", s):
        return False
    digits = "".join(str(int(c, 36)) for c in s)
    return (
        sum(
            sum(map(int, str(int(c) * (2 if i % 2 else 1))))
            for i, c in enumerate(reversed(digits))
        )
        % 10
        == 0
    )
