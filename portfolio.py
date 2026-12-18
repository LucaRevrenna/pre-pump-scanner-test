from config42 import DEFAULT
from storage import save

"""Forward-only paper portfolios. No broker connection."""
import json, datetime as dt, math, os
from pathlib import Path

STRATEGIES = {
    "A": (10, 10),
    "B": (20, 10),
    "C": (30, 10),
    "D": (50, 10),
    "E": (100, 20),
    "F": (None, 10),
    "J": (None, 15),
    "K": (None, 20),
}


def update(
    state,
    quotes,
    signals,
    now,
    capital=20000,
    stake=1000,
    max_positions=20,
    max_sessions=90,
    entry_expiry_days=14,
    strategies=None,
):
    if not state.get("books"):
        state = {
            **state,
            "started": state.get("started", now),
            "books": {
                k: {
                    "cash": capital,
                    "initial": capital,
                    "open": {},
                    "closed": [],
                    "seen": [],
                    "curve": [],
                }
                for k in STRATEGIES
            },
        }
    for k in (*STRATEGIES, "G", "H", "I"):
        state["books"].setdefault(
            k,
            {
                "cash": capital,
                "initial": capital,
                "open": {},
                "closed": [],
                "seen": [],
                "curve": [],
                "pending": {},
            },
        )
    for k, b in state["books"].items():
        tp, sl = STRATEGIES.get(k, (30, 10))
        rule = {"tp": tp, "sl": sl, "trail": sl if k in ("F", "J", "K") else None}
        if k == "I":
            rule = {"tp": None, "sl": None, "trail": None}
        rule.update((strategies or {}).get(k, {}))
        for s, p in list(b["open"].items()):
            q = quotes.get(s)
            if (
                q
                and q.get("currency")
                and p.get("currency")
                and q["currency"] != p["currency"]
            ):
                p["status"] = "Quarantena cambio valuta"
                continue
            if q and (q.get("unsafe") or q.get("gap")):
                p["reliability"] = "Intervallo incompleto"
            if (
                not q
                or q.get("unsafe")
                or q["time"] <= p["time"]
                or q["time"] <= p.get("last_time", "")
            ):
                continue
            from upgrades44 import reconcile_split

            if p.get("status", "").startswith("Quarantena") and not q.get("splits"):
                continue
            if p.get("status", "").startswith("Quarantena cambio"):
                continue
            if not reconcile_split(p, q):
                p["status"] = "Quarantena split: base prezzo non verificabile"
                continue
            p.pop("status", None)
            from execution43 import resolve

            r = p.get("rule", rule)
            reason, price = resolve(p, q, r)
            if (
                k == "I"
                and q.get("regular")
                and q.get("session", "") > p.get("session", "9999")
            ):
                reason, price = "Uscita seduta successiva", q.get("open_eur", q["eur"])
            if not reason and sum(
                x > p["time"][:10] for x in q.get("dates", [])
            ) >= p.get("max_sessions", max_sessions):
                reason = "Scadenza"
            if reason and "incerto" in reason:
                p["reliability"] = "Ordine intrabar incerto"
            p.update(
                last_session=q.get("session"),
                last_fx=q.get("fx"),
                last=price,
                last_raw=q.get("raw"),
                last_time=q["time"],
                peak=max(p["peak"], price if reason else q.get("high_eur", price)),
                trough=min(
                    p.get("trough", p["entry"]),
                    price if reason else q.get("low_eur", price),
                ),
            )
            if reason:
                gross = p["qty"] * price * 0.998
                fee = max(2.95, min(19, gross * 0.0019))
                net = gross - fee
                b["cash"] += net
                b["closed"].append(
                    {
                        **p,
                        "symbol": s,
                        "exit": price,
                        "exit_time": (
                            q.get("start", q["time"])
                            if reason.startswith("Uscita")
                            else q["time"]
                        ),
                        "gross_profit": p["qty"] * (price - p["entry"] / 1.002),
                        "spread_cost": p["qty"]
                        * (price * 0.002 + p["entry"] * 0.002 / 1.002),
                        "reason": reason,
                        "net": net,
                        "profit": net - p["cost"],
                        "exit_fee": fee,
                        "exit_raw": price / q["fx"] if q.get("fx") else None,
                        "exit_fx": q.get("fx"),
                    }
                )
                del b["open"][s]
        for sold in b["closed"]:
            q = quotes.get(sold["symbol"])
            if (
                q
                and not q.get("unsafe")
                and q["time"] > sold.get("last_time", sold["exit_time"])
            ):
                sold["post_sale_max"] = max(
                    sold.get("post_sale_max", 0), q.get("high_eur", q["eur"])
                )
        for h in signals:
            if (k == "I") != bool(h.get("postmarket")):
                continue
            s = h["symbol"]
            key = h["proposed"] + "|" + s
            q = quotes.get(s)
            if key in b["seen"]:
                continue
            if (
                dt.datetime.fromisoformat(now)
                - dt.datetime.fromisoformat(h["proposed"])
            ).total_seconds() > entry_expiry_days * 86400:
                b["seen"].append(key)
                b.get("pending", {}).pop(key, None)
                continue
            if (
                not q
                or q.get("unsafe")
                or q.get("gap")
                or dt.datetime.fromisoformat(q["time"])
                <= dt.datetime.fromisoformat(h["proposed"])
                or dt.datetime.fromisoformat(q.get("start", q["time"]))
                < dt.datetime.fromisoformat(h["proposed"])
            ):
                continue
            if k == "I" and (not q.get("regular") or q["session"] != h.get("session")):
                continue
            if k in ("G", "H"):
                level = h.get("entry")
                raw = q.get("raw")
                rv = q.get("rvol")
                pending = b.setdefault("pending", {}).setdefault(
                    key, {"breakout": False}
                )
                if not level or raw is None:
                    continue
                if not pending.get("confirmed"):
                    if k == "H" and not pending["breakout"]:
                        if raw > level and rv is not None and rv >= 3:
                            pending.update(breakout=True, time=q["time"])
                        continue
                    if k == "G" and not (raw > level and rv is not None and rv >= 3):
                        continue
                    if k == "H" and (
                        q["time"] <= pending["time"] or not level <= raw <= level * 1.03
                    ):
                        continue
                    pending["confirmed"] = q["time"]
                    continue
                if q.get("start", q["time"]) < pending["confirmed"]:
                    continue
            b["seen"].append(key)
            b.get("pending", {}).pop(key, None)
            if s in b["open"] or b["cash"] < stake or len(b["open"]) >= max_positions:
                continue
            fee = max(2.95, min(19, stake * 0.0019))
            price = q["eur"] * 1.002
            qty = math.floor((stake - fee) / price)
            if qty < 1:
                continue
            cost = qty * price + fee
            b["cash"] -= cost
            b["open"][s] = {
                "isin": h.get("isin"),
                "name": h.get("name"),
                "max_sessions": max_sessions,
                "signal_time": h["proposed"],
                "entry": price,
                "qty": qty,
                "cost": cost,
                "peak": price,
                "last": q["eur"],
                "time": q["time"],
                "last_time": q["time"],
                "signal": key,
                "score": h.get("score"),
                "rule": dict(rule),
                "session": q.get("session"),
                "last_session": q.get("session"),
                "entry_raw": q.get("raw"),
                "last_raw": q.get("raw"),
                "currency": q.get("currency"),
                "entry_fx": q.get("fx"),
                "entry_fee": fee,
                "trough": price,
            }
        b["value"] = b["cash"] + sum(p["qty"] * p["last"] for p in b["open"].values())
        b["curve"].append({"time": now, "value": b["value"]})
        b.setdefault("daily", {})[now[:10]] = b["value"]
        b["curve"] = b["curve"][-3000:]
        for trade in b["closed"]:
            if "scenarios" not in trade:
                trade["scenarios"] = {
                    name: trade["profit"]
                    - (spread - 0.002)
                    * trade["qty"]
                    * (trade["entry"] / 1.002 + trade["exit"])
                    for name, spread in [
                        ("ottimistico", 0.001),
                        ("ordinario", 0.002),
                        ("prudenziale", 0.005),
                    ]
                }
    return state


def main():
    import market as yf
    from quality421 import checked

    path = Path("docs/data.json")
    d = json.loads(path.read_text())
    now = dt.datetime.now(dt.timezone.utc).isoformat()
    state = d.get("paper") or {}
    from config42 import load

    cfg = load()
    start = state.get("started", now)
    signals = [
        h
        for h in d.get("history", [])
        if h.get("proposed", "") >= start
        and h.get("classification_verified")
        and h.get("qualified")
    ]
    from dayzero import after

    signals += [
        h
        for h in d.get("postmarket", {}).get("signals", [])
        if after(d, h.get("proposed"))
    ]
    symbols = {
        h["symbol"]
        for h in signals
        if (
            dt.datetime.fromisoformat(now) - dt.datetime.fromisoformat(h["proposed"])
        ).days
        <= cfg["entry_expiry_days"]
    }
    signals = [h for h in signals if h["symbol"] in symbols]
    symbols.update(s for b in state.get("books", {}).values() for s in b["open"])
    quotes = {}
    streams = {}
    fx = {}
    errors = []
    load_ledger(
        state,
        recent_from=(dt.datetime.fromisoformat(now) - dt.timedelta(days=35))
        .date()
        .isoformat(),
    )
    from identity import identify

    symbols.update(
        x["symbol"]
        for b in state.get("books", {}).values()
        for x in b.get("closed", [])
    )
    for s in sorted(symbols):
        try:
            t = yf.Ticker(s)
            bars = t.history(period="1mo", interval="5m", auto_adjust=False)
            bars = bars[
                bars.index + dt.timedelta(minutes=5) <= dt.datetime.now(dt.timezone.utc)
            ]
            bars, bad = checked(bars)
            if bad.iloc[-2:].any():
                raise ValueError("Quotazione sospetta")
            a = bars.iloc[-1]
            stamp = (
                (bars.index[-1] + dt.timedelta(minutes=5)).tz_convert("UTC").isoformat()
            )
            meta = identify(s)
            currency = meta["currency"]
            if any(
                p.get("isin") and meta.get("isin") and p["isin"] != meta["isin"]
                for b in state.get("books", {}).values()
                if (p := b["open"].get(s))
            ):
                raise ValueError("ISIN differente")
            scale = 0.01 if currency in ("GBp", "GBX") else 1
            currency = "GBP" if scale == 0.01 else currency
            if currency not in fx:
                fx[currency] = (
                    None
                    if currency == "EUR"
                    else yf.Ticker(currency + "EUR=X")
                    .history(period="3mo", auto_adjust=False)
                    .Close.dropna()
                )

            def rate(day):
                if currency == "EUR":
                    return scale
                from upgrades44 import historical_rate

                return historical_rate(
                    fx[currency], dt.datetime.combine(day, dt.time()), scale
                )

            price = float(a.Close) * rate(bars.index[-1].date())
            if not math.isfinite(price) or price <= 0:
                raise ValueError("prezzo")
            daily = t.history(period="1y", auto_adjust=False, actions=True)
            from upgrades44 import split_evidence

            evidence = split_evidence(daily)
            quotes[s] = {
                "eur": price,
                "raw": float(a.Close),
                "rvol": (
                    float(a.Volume / bars.Volume.iloc[-21:-1].mean())
                    if len(bars) >= 21 and bars.Volume.iloc[-21:-1].mean() > 0
                    else None
                ),
                "time": stamp,
                "session": str(bars.index[-1].date()),
                "regular": True,
                "dates": [str(i.date()) for i in daily.index],
                "splits": {
                    str(i.date()): float(v)
                    for i, v in daily.get("Stock Splits", {}).items()
                    if v != 0
                },
            }
            minutes = None
            if any(s in b["open"] for b in state.get("books", {}).values()):
                try:
                    minutes = t.history(period="5d", interval="1m", auto_adjust=False)
                except yf.ProviderError:
                    pass
            streams[s] = []
            rates = {}
            previous = None
            for i, (idx, bar) in enumerate(bars.iterrows()):
                end = (idx + dt.timedelta(minutes=5)).tz_convert("UTC").isoformat()
                if end <= state.get("ledger", {}).get("floor", "") or end > now:
                    continue
                prior = (
                    state.get("ledger", {})
                    .get("bars", {})
                    .get(
                        dt.datetime.fromisoformat(end).isoformat(
                            timespec="microseconds"
                        ),
                        {},
                    )
                    .get(s)
                )
                if prior and not prior.get("unsafe"):
                    previous = idx
                    continue
                start_bar = idx.tz_convert("UTC").isoformat()
                base = bars.Volume.iloc[max(0, i - 20) : i].mean()
                if idx.date() not in rates:
                    rates[idx.date()] = rate(idx.date())
                multiplier = rates[idx.date()]
                gap = (
                    previous is not None
                    and previous.date() == idx.date()
                    and (idx - previous).total_seconds() > 300
                )
                previous = idx
                detail = (
                    yf.minute_path(minutes, idx, multiplier, bar)
                    if minutes is not None
                    and idx >= minutes.index[0]
                    and bar.High > bar.Low
                    else []
                )
                streams[s].append(
                    {
                        **quotes[s],
                        "split_basis": {
                            day: v
                            for day, v in evidence.items()
                            if day <= str(idx.date())
                        },
                        "splits": {
                            day: v
                            for day, v in quotes[s]["splits"].items()
                            if day <= str(idx.date())
                        },
                        "minutes": detail,
                        "gap": gap,
                        "time": end,
                        "start": start_bar,
                        "session": str(idx.date()),
                        "raw": float(bar.Close),
                        "eur": float(bar.Close) * multiplier,
                        "open_raw": float(bar.Open),
                        "open_eur": float(bar.Open) * multiplier,
                        "high_eur": float(bar.High) * multiplier,
                        "low_eur": float(bar.Low) * multiplier,
                        "currency": currency,
                        "fx": multiplier,
                        "unsafe": bool(bad.iloc[i] or bar.Volume <= 0),
                        "interval_minutes": 5,
                        "rvol": float(bar.Volume / base) if base > 0 else None,
                        "dates": [
                            x for x in quotes[s]["dates"] if x <= str(idx.date())
                        ],
                    }
                )
        except Exception as e:
            streams.pop(s, None)
            errors.append(
                s
                + ": "
                + type(e).__name__
                + (" " + str(e) if type(e) is ValueError else "")
            )
    from config42 import load

    cfg = load()
    d["paper"] = replay(state, streams, signals, now, cfg)
    d["paper"]["config"] = cfg
    d["paper"]["started"] = start
    d["paper"]["errors"] = errors
    for book in d["paper"]["books"].values():
        for symbol, pos in book["open"].items():
            if symbol not in quotes or symbol not in streams:
                pos["reliability"] = "Quotazione mancante, ultimo valore conservato"
    d["paper"]["updated"] = now
    from sync43 import sync_portfolio_history
    from storage import archive

    paper = d["paper"]
    persist_ledger(paper)
    paper["reliability"] = (
        "Da verificare" if errors or paper.get("legacy_review") else "Simulazione"
    )
    archive(
        "trades",
        {
            k: {"open": b["open"], "closed": b["closed"], "daily": b.get("daily")}
            for k, b in paper["books"].items()
        },
    )
    sync_portfolio_history(d, streams)
    save(path, d)
    # Superseded manifests remain restorable from the corresponding Git commit.
    # Do not discard any checkpoint still referenced by an archived book.


def legacy_audit(state):
    result = {}
    for k, b in state.get("books", {}).items():
        curve = b.get("curve", [])
        inversions = [
            [x["time"], y["time"]]
            for x, y in zip(curve, curve[1:])
            if x["time"] > y["time"]
        ]
        if inversions:
            result[k] = {
                "inversions": inversions,
                "affected": [
                    p.get("signal") for p in list(b["open"].values()) + b["closed"]
                ],
                "status": "Storico potenzialmente compromesso, originale conservato",
            }
    return result


def replay(state, streams, signals, now, cfg):
    """Rebuild from a frozen checkpoint, never from a later cash balance."""
    from copy import deepcopy
    from sync43 import instant
    import hashlib

    def utc(t):
        return instant(t).isoformat(timespec="microseconds")

    def key(h):
        return h["proposed"] + "|" + h["symbol"]

    ledger = state.get("ledger")
    if ledger is None:
        base = deepcopy(state)
        base["legacy_review"] = legacy_audit(base)
        times = [x["time"] for b in base.get("books", {}).values() for x in b["curve"]]
        times.extend(base.get("bar_cursors", {}).values())
        if base.get("updated"):
            times.append(base["updated"])
        floor = max(
            map(utc, times), default=utc(base["started"]) if base.get("started") else ""
        )
        ledger = {
            "base": base,
            "floor": floor,
            "bars": {},
            "signals": {},
            "rules": {},
            "revisions": [],
        }
    else:
        # Bars are immutable. Copy only slots receiving a new observation.
        ledger = {
            **ledger,
            "bars": ledger["bars"].copy(),
            "rules": ledger["rules"].copy(),
            "sessions": deepcopy(ledger.get("sessions", {})),
            "signals": ledger["signals"].copy(),
            "revisions": list(ledger["revisions"]),
            "config_history": deepcopy(ledger.get("config_history", {"": cfg})),
        }
    cache = ledger.pop("resume", None)
    cutoff = utc(now)
    if cache and (cache["through"] > cutoff or cache.get("format") != 1):
        cache = None
    versions = ledger.setdefault("config_history", {"": deepcopy(cfg)})
    if versions[max(versions)] != cfg:
        versions[utc(now)] = deepcopy(cfg)
    for h in signals:
        if (
            cache
            and key(h) not in ledger["signals"]
            and utc(h["proposed"]) < cache["through"]
        ):
            cache = None
        ledger["signals"].setdefault(
            key(h),
            {
                k: v
                for k, v in h.items()
                if k
                in (
                    "proposed",
                    "symbol",
                    "entry",
                    "score",
                    "session",
                    "postmarket",
                    "isin",
                    "name",
                )
            },
        )
    for s, bars in streams.items():
        for q in bars:
            t = utc(q["time"])
            if not ledger["floor"] < t <= utc(now):
                continue
            if ledger.get("cold") and t[:10] <= max(ledger["cold"])[:10]:
                restore_chunks(ledger, ledger.pop("cold"))
            slot = ledger["bars"].setdefault(t, {})
            old = slot.get(s)
            if old and (not old.get("unsafe") or q.get("unsafe")):
                continue
            if cache and t <= cache["through"]:
                cache = None
            slot = ledger["bars"][t] = slot.copy()
            if old and old != q:
                ledger["revisions"].append([s, old])
            slot[s] = deepcopy(q)
            if "dates" in slot[s]:
                sessions = ledger.setdefault("sessions", {}).setdefault(s, {})
                for day in slot[s].pop("dates"):
                    if cache and day not in sessions and day <= cache["through"][:10]:
                        cache = None
                    sessions[day] = True
            for field in ("time", "start"):
                if field in q:
                    slot[s][field] = instant(q[field]).isoformat()
            prior = [x for x in ledger["config_history"] if x <= t]
            ledger["rules"].setdefault(
                t, ledger["config_history"][max(prior)] if prior else deepcopy(cfg)
            )
    if ledger.get("cold") and not cache:
        # Late corrections require the complete input, never a partial replay.
        restore_chunks(ledger, ledger.pop("cold"))
    through = cache["through"] if cache else ""
    state = deepcopy(cache["snapshot"] if cache else ledger["base"])
    ordered = sorted(
        ledger["signals"].values(),
        key=lambda h: (utc(h["proposed"]), -(h.get("score") or 0), h["symbol"]),
    )
    for t in sorted(t for t in ledger["bars"] if through < t <= cutoff):
        quotes = ledger["bars"][t]
        through = t
        settings = ledger["rules"][t]
        opts = {k: settings[k] for k in DEFAULT}
        stamp = instant(t).isoformat()
        current = {
            sym: {
                **bar,
                "dates": [
                    day
                    for day in ledger.get("sessions", {}).get(sym, {})
                    if day <= bar.get("session", t[:10])
                ],
            }
            for sym, bar in quotes.items()
        }
        state = update(
            state,
            current,
            [h for h in ordered if utc(h["proposed"]) < t],
            stamp,
            strategies=settings.get("strategies"),
            **opts,
        )
        state.setdefault("bar_cursors", {}).update(
            {s: stamp for s, q in quotes.items() if not q.get("unsafe")}
        )
    if through:
        ledger["resume"] = dict(format=1, through=through, snapshot=deepcopy(state))
    if not state.get("books"):
        state = update({}, {}, [], now, **{k: cfg[k] for k in DEFAULT})
    describe_waiting(state, ordered, now, cfg)
    state["ledger"] = ledger
    return state


def describe_waiting(state, ordered, now, cfg):
    """Derived status only. The ledger remains the sole replay input."""
    from sync43 import instant

    def key(h):
        return h["proposed"] + "|" + h["symbol"]

    state["waiting"] = {}
    for k, b in state["books"].items():
        state["waiting"][k] = {
            key(h): dict(
                symbol=h["symbol"],
                proposed=h["proposed"],
                stage=(
                    "confermato"
                    if b.get("pending", {}).get(key(h), {}).get("confirmed")
                    else {
                        "G": "breakout",
                        "H": "breakout e pullback",
                        "I": "seduta radar",
                    }.get(k, "prima barra utile")
                ),
            )
            for h in ordered
            if (k == "I") == bool(h.get("postmarket"))
            and key(h) not in b["seen"]
            and 0
            <= (instant(now) - instant(h["proposed"])).total_seconds()
            <= cfg["entry_expiry_days"] * 86400
        }


def persist_ledger(state):
    from storage import atomic
    import gzip, hashlib

    ledger = state["ledger"].copy()
    chunks = {}
    for t, bars in ledger.pop("bars").items():
        chunks.setdefault(t[:13], {})[t] = [bars, ledger["rules"][t]]
    ledger.pop("rules")
    ledger["chunks"] = ledger.pop("cold", {}).copy()
    if "base" in ledger:
        frozen = json.dumps(
            ledger.pop("base"), sort_keys=True, allow_nan=False, separators=(",", ":")
        ).encode()
        key = hashlib.sha256(frozen).hexdigest()
        path = Path("archive/v5/bases") / (key + ".json.gz")
        if not path.exists():
            atomic(path, gzip.compress(frozen, mtime=0))
        ledger["base_hash"] = key
    if "resume" in ledger:
        resume = ledger["resume"].copy()
        snapshot = resume["snapshot"].copy()
        resume["books_hash"] = books_hash(snapshot.pop("books"))
        resume["snapshot"] = snapshot
        ledger["resume"] = resume
    for day, rows in chunks.items():
        encoded = json.dumps(
            rows, sort_keys=True, allow_nan=False, separators=(",", ":")
        ).encode()
        key = hashlib.sha256(encoded).hexdigest()
        path = Path("archive/v5/sessions") / (key + ".json.gz")
        if not path.exists():
            atomic(path, gzip.compress(encoded, mtime=0))
        ledger["chunks"][day] = key
    raw = json.dumps(
        ledger, sort_keys=True, allow_nan=False, separators=(",", ":")
    ).encode()
    digest = hashlib.sha256(raw).hexdigest()
    atomic(
        Path("archive/v5") / ("replay-" + digest + ".json.gz"),
        gzip.compress(raw, mtime=0),
    )
    del state["ledger"]
    state["ledger_hash"] = digest


def books_hash(books):
    import hashlib

    return hashlib.sha256(
        json.dumps(
            books, sort_keys=True, allow_nan=False, separators=(",", ":")
        ).encode()
    ).hexdigest()


def load_ledger(state, recent_from=None):
    import gzip, hashlib

    if state.get("ledger_hash"):
        raw = gzip.decompress(
            (
                Path("archive/v5") / ("replay-" + state["ledger_hash"] + ".json.gz")
            ).read_bytes()
        )
        if hashlib.sha256(raw).hexdigest() != state["ledger_hash"]:
            raise ValueError("Checkpoint incoerente")
        ledger = json.loads(raw)
        if "base_hash" in ledger:
            key = ledger.pop("base_hash")
            frozen = gzip.decompress(
                (Path("archive/v5/bases") / (key + ".json.gz")).read_bytes()
            )
            if hashlib.sha256(frozen).hexdigest() != key:
                raise ValueError("Base replay corrotta")
            ledger["base"] = json.loads(frozen)
        if state.get("experiment_id") and any(
            state[k] != ledger["base"].get(k) for k in ("experiment_id", "started")
        ):
            raise ValueError("Replay di un altro esperimento")
        resume = ledger.get("resume")
        if resume and resume.get("books_hash"):
            if resume.pop("books_hash") == books_hash(state.get("books")):
                resume["snapshot"]["books"] = state["books"]
            else:
                ledger.pop("resume")
        if "chunks" in ledger:
            ledger.update(bars={}, rules={})
            chunks = ledger.pop("chunks")
            if (
                recent_from
                and ledger.get("resume")
                and ledger["resume"]["through"][:10] >= recent_from
            ):
                ledger["cold"] = {
                    k: chunks.pop(k) for k in list(chunks) if k[:10] < recent_from
                }
            restore_chunks(ledger, chunks)
        state["ledger"] = ledger


def restore_chunks(ledger, chunks):
    import gzip, hashlib

    for day, key in chunks.items():
        raw = gzip.decompress(
            (Path("archive/v5/sessions") / (key + ".json.gz")).read_bytes()
        )
        if hashlib.sha256(raw).hexdigest() != key:
            raise ValueError("Sessione corrotta")
        for t, (bars, rule) in json.loads(raw).items():
            if len(day) not in (10, 13) or t[: len(day)] != day:
                raise ValueError("Sessione incoerente")
            ledger["bars"][t] = bars
            ledger["rules"][t] = rule


if __name__ == "__main__":
    main()
