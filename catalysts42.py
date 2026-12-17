from storage import save
import datetime as dt, json, math
from pathlib import Path
import market as yf


def main():
    p = Path("docs/data.json")
    d = json.loads(p.read_text())
    today = dt.date.today()
    result = []
    for r in [x for x in d.get("rows", []) if x.get("qualified")][:10]:
        try:
            c = yf.Ticker(r["symbol"]).calendar or {}
            dates = c.get("Earnings Date", [])
            dates = dates if isinstance(dates, list) else [dates]
            for v in dates:
                day = dt.date.fromisoformat(str(v)[:10])
                if day >= today:
                    result.append(
                        {
                            "symbol": r["symbol"],
                            "date": str(day),
                            "type": "Risultati attesi",
                            "source": "Yahoo Finance",
                            "status": "Data indicativa, non confermata",
                        }
                    )
        except Exception:
            continue
    d["catalysts"] = sorted(result, key=lambda x: x["date"])
    d["catalysts_updated"] = str(today)
    save(p, d)


if __name__ == "__main__":
    main()
