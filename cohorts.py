"""Frozen forward comparisons. No simulated recommendation is fed back to ranking."""

from datetime import datetime
import math
from market import calendar
from validation5 import interval


def freeze(data, rows, stamp):
    top = [x["symbol"] for x in rows if x.get("qualified")][:3]
    alternate = [
        x["symbol"] for x in sorted(rows, key=lambda x: -(x.get("rvol") or 0))[:3]
    ]
    data.setdefault("cohorts", {}).setdefault(
        stamp,
        {
            r["symbol"]: dict(
                exchange=r.get("exchange_code"),
                currency=r.get("currency"),
                stake=(
                    data.get("algorithm_config")
                    or data.get("paper", {}).get("config")
                    or {}
                ).get("stake", 1000),
                top=r["symbol"] in top,
                volume=r["symbol"] in alternate,
                score=r.get("score"),
                status="in attesa",
            )
            for r in rows
        },
    )


def settlement(row, dates, fx):
    from upgrades44 import historical_rate
    from market import fx_series

    unit = row.get("currency")
    if not unit:
        return
    if unit not in fx:
        fx[unit] = fx_series(unit)
    rates, scale = fx[unit]

    def rate(d):
        return scale if rates is None else historical_rate(rates, d, scale)

    stake = row["stake"]
    commission = lambda v: max(2.95, min(19, v * 0.0019))
    buy = row["entry"] * rate(dates[0]) * 1.002
    sell = row["close"] * rate(dates[-1]) * 0.998
    qty = math.floor((stake - commission(stake)) / buy)
    if qty <= 0:
        row["execution"] = "capitale insufficiente"
        return
    net = qty * (sell - buy) - commission(stake) - commission(qty * sell)
    row.update(
        execution="simulata", quantity=qty, net_eur=net, net_on_stake=net / stake
    )


def observe(cohorts, symbol, bars, bad, now, fx=None):
    for stamp, batch in cohorts.items():
        row = batch.get(symbol)
        if not row or "hit" in row and row.get("execution") != "cambio mancante":
            continue
        if "hit" in row:
            import pandas as pd

            try:
                settlement(
                    row,
                    [pd.Timestamp(row["start"]), pd.Timestamp(row["end"])],
                    fx if fx is not None else {},
                )
            except (ValueError, KeyError, IndexError):
                pass
            continue
        row["status"] = "dati insufficienti"
        if not row["exchange"]:
            continue
        cal = calendar(row["exchange"])
        first = cal.date_to_session(
            datetime.fromisoformat(stamp).astimezone(cal.tz).date(), direction="next"
        )
        if cal.session_open(first) <= datetime.fromisoformat(stamp):
            first = cal.next_session(first)
        dates = cal.sessions_in_range(first, cal.session_offset(first, 19))
        if cal.session_close(dates[-1]) > now:
            row["status"] = "in attesa"
            continue
        by = {x.date(): i for i, x in enumerate(bars.index)}
        if not all(d.date() in by for d in dates):
            continue
        idx = [by[d.date()] for d in dates]
        path = bars.iloc[idx]
        if bad.iloc[idx].any() or (path.Volume <= 0).any():
            row["status"] = "anomalia o sospensione"
            continue
        entry = float(path.Open.iloc[0])
        end = float(path.Close.iloc[-1])
        row.update(
            status="osservata",
            start=str(first.date()),
            end=str(dates[-1].date()),
            entry=entry,
            high=float(path.High.max()),
            low=float(path.Low.min()),
            close=end,
            hit=bool(path.Close.max() >= 1.5 * entry),
            gross=end / entry - 1,
            after_spread=end * 0.998 / (entry * 1.002) - 1,
        )

        try:
            settlement(row, dates, fx if fx is not None else {})
        except (ValueError, KeyError, IndexError):
            row["execution"] = "cambio mancante"


def compare(cohorts):
    result = {
        "definition": "+50% in chiusura entro 20 sedute dalla prima apertura successiva. Rendimenti in valuta locale, spread e slippage aggregati 0,2% per lato, escluse commissioni e FX per mean_return. mean_net_on_stake_eur include FX storico e commissioni sulle sole coorti interamente eseguibili. Solo gruppi completi.",
        "batches": len(cohorts),
    }
    batches = [b for b in cohorts.values() if b and all("hit" in x for x in b.values())]
    result["complete"] = len(batches)
    result["unresolved"] = sum(
        "hit" not in x for b in cohorts.values() for x in b.values()
    )
    # Same executable cohorts for every ranking, never impute missing FX.
    funded = [b for b in batches if all("net_on_stake" in x for x in b.values())]
    result["funded_batches"] = len(funded)
    result["unresolved_top"] = sum(
        x["top"] and "hit" not in x for b in cohorts.values() for x in b.values()
    )
    for key in ("top", "volume", "all"):
        returns_eur = []
        for batch in funded:
            values = [
                x["net_on_stake"] for x in batch.values() if key == "all" or x[key]
            ]
            returns_eur.append(sum(values) / len(values) if values else 0)
        tp = fp = fn = 0
        returns = []
        for b in batches:
            selected = []
            for x in b.values():
                if key == "all" or x[key]:
                    tp += int(x["hit"])
                    fp += int(not x["hit"])
                    selected.append(x["after_spread"])
                else:
                    fn += int(x["hit"])
            returns.append(sum(selected) / len(selected) if selected else 0)
        result[key] = dict(
            mean_net_on_stake_eur=(
                sum(returns_eur) / len(returns_eur) if returns_eur else None
            ),
            tp=tp,
            fp=fp,
            fn=fn,
            precision=tp / (tp + fp) if tp + fp else None,
            recall=tp / (tp + fn) if tp + fn else None,
            wilson_pct=interval(tp, tp + fp) if tp + fp else None,
            mean_return=sum(returns) / len(returns) if returns else None,
        )
    return result
