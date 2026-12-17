"""Optional SEC source. Do not query without a contact configured by the operator."""

import os, time, json
from pathlib import Path
import requests
from market import request
from storage import atomic


def filings(symbol):
    agent = os.getenv("SEC_USER_AGENT", "")
    if "@" not in agent:
        return {"status": "non configurato", "items": []}

    def fetch(url):
        time.sleep(0.25)
        response = requests.get(url, timeout=10, headers={"User-Agent": agent})
        response.raise_for_status()
        return response.json()

    try:
        index = Path(".cache5/sec.json")
        if not index.exists() or time.time() - index.stat().st_mtime > 86400:
            atomic(
                index,
                json.dumps(
                    request(
                        "sec",
                        lambda: fetch("https://www.sec.gov/files/company_tickers.json"),
                    )
                ).encode(),
            )
        match = [
            int(v["cik_str"])
            for v in json.loads(index.read_text()).values()
            if v["ticker"] == symbol
        ]
        if len(match) != 1:
            return {"status": "CIK non univoco", "items": []}
        cik = match[0]
        record = request(
            "sec", lambda: fetch(f"https://data.sec.gov/submissions/CIK{cik:010d}.json")
        )
        if symbol not in record["tickers"]:
            raise ValueError("Ticker non confermato")
        recent = record["filings"]["recent"]
        return dict(
            status="available",
            items=[
                dict(
                    form=f,
                    date=d,
                    url=f"https://www.sec.gov/Archives/edgar/data/{cik}/{a.replace('-','')}/{file}",
                )
                for f, d, a, file in list(
                    zip(
                        recent["form"],
                        recent["filingDate"],
                        recent["accessionNumber"],
                        recent["primaryDocument"],
                    )
                )[:5]
            ],
        )
    except (ValueError, TypeError, KeyError):
        return dict(status="unavailable", items=[])
