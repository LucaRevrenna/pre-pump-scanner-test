"""Small opt-in Yahoo smoke test. Never runs the scheduler or delivery."""

import json, tempfile, shutil, os
from pathlib import Path
from unittest.mock import patch
from contextlib import chdir


def main():
    import sys

    src = Path(__file__).parent.resolve()
    with tempfile.TemporaryDirectory() as root, chdir(root), patch.dict(
        os.environ,
        dict(
            SHARDS="1",
            SHARD="0",
            SYMBOLS="AAPL,MSFT,ENI.MI,VOD.L,SSL.MI,HAVI.OL,HMD.AX,RNTZ,0700.HK,NVDA,7203.T,BHP.AX",
            XDG_CACHE_HOME=root,
            NTFY_TOPIC="",
            ENABLE_PUSH="0",
            FAVORITES="",
        ),
    ):
        if "--wide" in sys.argv:
            os.environ[
                "SYMBOLS"
            ] += ",SAP.DE,OR.PA,RY.TO,ASML.AS,NESN.SW,9984.T,PLS.AX,1211.HK,AZN.L,GME,AMC,LUNR"
        shutil.copytree(src / "docs", "docs")
        if (src / "archive").exists():
            shutil.copytree(src / "archive", "archive")
        shutil.copy(src / "config42.json", ".")
        import dayzero, datetime as dt

        if not dayzero.ORIGIN.exists():
            shutil.copy(src / "dayzero.json", ".")
            dayzero.activate(dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=7))
        from storage import save

        save("docs/universe.json", dict(symbols=os.environ["SYMBOLS"].split(",")))
        save("docs/candidates.json", {"parts": {}})
        save("docs/quarantine433.json", {})
        import broad, run, intraday, portfolio, monitor, postmarket, catalysts42

        for module in (
            broad,
            run,
            intraday,
            portfolio,
            portfolio,
            monitor,
            postmarket,
            catalysts42,
        ):
            module.main()
            if module is broad:
                part = json.loads(Path("docs/candidates.json").read_text())["parts"][
                    "0"
                ]
                print("broad errors", part["errors"])

            d = json.loads(Path("docs/data.json").read_text())
            print(
                module.__name__,
                json.loads(Path("docs/candidates.json").read_text()).get(
                    "last_attempt"
                ),
                len(d["rows"]),
                d["intraday_status"].get("success"),
                len(d["paper"]["errors"]),
                flush=True,
            )
        print(d["deep_status"], d["intraday_status"])
        assert (
            d["deep_status"]["success"]
            and d["intraday_status"]["success"]
            and len(d["paper"]["books"]) == 11
        )
        for fold in d["validation"]["walk_forward"]:
            print(
                fold["cutoff"],
                fold["targets"].get("20/90", {}).get("analogues", {}).get("skill"),
            )


if __name__ == "__main__":
    main()
