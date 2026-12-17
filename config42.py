import json
from pathlib import Path

DEFAULT = {
    "capital": 20000,
    "stake": 1000,
    "max_positions": 20,
    "max_sessions": 90,
    "entry_expiry_days": 14,
}


def load():
    p = Path("config42.json")
    d = {**DEFAULT, **(json.loads(p.read_text()) if p.exists() else {})}
    if set(d) - set(DEFAULT) - {"strategies"} or not isinstance(
        d.get("strategies", {}), dict
    ):
        raise ValueError("Campi configurazione non ammessi")
    for k in DEFAULT:
        if type(d[k]) not in (int, float) or not 0 < d[k] <= 10000000:
            raise ValueError(k)
    if d["stake"] > d["capital"] or any(
        int(d[k]) != d[k]
        for k in ("max_positions", "max_sessions", "entry_expiry_days")
    ):
        raise ValueError("Configurazione non valida")
    for k, r in d.get("strategies", {}).items():
        if (
            len(k) != 1
            or k not in "ABCDEFGHIJK"
            or not isinstance(r, dict)
            or any(
                x not in ("tp", "sl", "trail")
                or (
                    v is not None
                    and (
                        type(v) not in (int, float)
                        or not 0 < v <= 1000
                        or (x != "tp" and v >= 100)
                    )
                )
                for x, v in r.items()
            )
        ):
            raise ValueError("Strategia non valida")
    return d
