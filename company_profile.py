"""Display-only Yahoo metadata. Never used for scoring or simulated execution."""
import math
import re


def positive_number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    try:
        return float(value) if math.isfinite(value) and value > 0 else None
    except (OverflowError, ValueError):
        return None


def company_profile(info, observed_at):
    raw = info.get("longBusinessSummary")
    summary = " ".join(raw.split()) if isinstance(raw, str) else ""
    if len(summary) > 900:
        summary = summary[:897].rsplit(" ", 1)[0] + "…"
    profile = {
        "source": "Yahoo Finance",
        "observed_at": observed_at,
        "business_summary": summary or None,
    }
    low, mean, high = (
        positive_number(info.get(key))
        for key in ("targetLowPrice", "targetMeanPrice", "targetHighPrice")
    )
    count = positive_number(info.get("numberOfAnalystOpinions"))
    currency = info.get("currency")
    # Reject ambiguous price units, incomplete or incoherent consensus.
    if (
        low is not None
        and mean is not None
        and high is not None
        and low <= mean <= high
        and count is not None
        and count.is_integer()
        and isinstance(currency, str)
        and re.fullmatch(r"[A-Z]{3}", currency)
        and currency not in {"GBX", "ZAC", "ILA"}
    ):
        profile["analyst_targets"] = {
            "low": low,
            "mean": mean,
            "high": high,
            "count": int(count),
            "currency": currency,
        }
    return profile
