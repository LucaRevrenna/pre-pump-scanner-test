"""Conservative OHLC execution; ambiguous bars resolve against the position."""


def exit_bar(p, q, rule):
    entry = p["entry"]
    peak = p["peak"]
    trail = rule.get("trail")
    sl = trail if trail is not None else rule.get("sl")
    tp = rule.get("tp")
    o = q.get("open_eur", q["eur"])
    hi = q.get("high_eur", q["eur"])
    lo = q.get("low_eur", q["eur"])
    stop = (peak if trail is not None else entry) * (1 - sl / 100) if sl else None
    target = entry * (1 + tp / 100) if tp else None
    if stop is not None and o <= stop:
        return "Stop", o
    if target is not None and o >= target:
        return "Target", target
    if stop is not None and lo <= stop:
        return "Stop", stop
    if trail is not None:
        raised = max(peak, hi) * (1 - trail / 100)
        if lo <= raised and hi > peak:
            return "Stop trailing (ordine intrabar incerto)", raised
    if target is not None and hi >= target:
        return "Target", target
    return None, q["eur"]


def resolve(p, q, rule):
    """Use a complete, validated minute sequence when the 5m path is ambiguous."""
    reason, price = exit_bar(p, q, rule)
    detail = q.get("minutes", [])
    if not reason or not detail:
        return reason, price
    shadow = dict(p)
    for minute in detail:
        reason, price = exit_bar(shadow, minute, rule)
        if reason:
            return reason, price
        shadow["peak"] = max(shadow["peak"], minute["high_eur"])
    return None, q["eur"]
