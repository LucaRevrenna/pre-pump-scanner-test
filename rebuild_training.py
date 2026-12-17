"""Opt-in historical sample, independent of scanner outcomes. Writes only to a new directory."""

from pathlib import Path
from contextlib import chdir
import os, json, time, sys, datetime as dt

SAMPLE = """GME AMC KOSS SNDL BBAI LUNR OPEN PLUG BNGO GNS ATER NIO EOSE QS RGTI QBTS IONQ SLS ATOS ABCL HUT BITF HIVE TLRY SOFI RIVN TSLA RKLB COIN MARA RIOT CLNE MVIS FCEL BLNK CHPT BE RUN FSLR SPWR ENPH ALT SAVA NVAX MRNA BNTX CRSP NTLA EDIT BEAM VERU OCGN INO VXRT SGEN SMMT EXAS RXRX DNA SOUN AI PATH UPST AFRM HOOD DKNG CVNA LCID JOBY ACHR SPCE ASTS RDW RCAT KTOS PLTR AMD NVDA SMCI ARM INTC MU ON QCOM TSM ASML AMAT WOLF AAOI LITE COHR DELL HPE HPQ NET SNOW DDOG CRWD PANW ZS OKTA SHOP RBLX U UBER LYFT DASH ABNB PINS SNAP ROKU PTON ZM TWLO SQ XYZ PYPL NU GRAB SE MELI BABA JD PDD BIDU LI XPEV DQ JKS NCLH CCL RCL AAL DAL UAL SAVE LUV HIMS CLOV WBD PARA WBA F GM TGT WMT AAPL MSFT AMZN META NFLX GOOG ORCL CRM IBM CSCO DIS BA CAT JPM BAC WFC C PLD PFE GILD AMGN REGN BMY LLY XOM CVX OXY DVN SLB AA X CLF FCX ALB NEM GOLD VALE BTG AG NIO RIG VET UEC DNN CCJ SMR OKLO LEU GEVO EVGO CLFD CPRX ARWR SRPT IOVA TGTX ALNY RARE CYTK EXEL HALO INSM AXSM VKTX MDGL RLAY ARDX KURA DVAX KPTI SAGE ALLO TERN PTCT INDV MSTR CLSK CIFR WULF BTBT HUT CAN IREN CORZ FUBO SIRI RKT UWMC W WAY ETSY RDDT CHWY CAVA BYND SHAK WING AEO URBN VSCO ANF GAP TOST DOCU WIX APP FSLY APPS PUBM CRSR ZI ZETA TTD PAGS BILL LMND ROOT OPEN RDFN RDFN RKT GRPN TUP UAA BROS ROST RIVN GOEV NKLA NVTS MP LAC WWR ABAT ACHV KOPN VUZI HIMX GSAT SATS IRDM BKSY PL GSIT AMBA ACLS SWKS QRVO SYNA MCHP MRVL FORM ASAN IOT CFLT AUR BLDE TMC ENVX AMPX FREY STEM BFLY BMRN SANA FATE CRBU PACB TXG TWST ILMN TMDX TEM GH NTRA VCEL INMD WGS ADMA RCKT SLNO FOLD NUVL KRYS KROS MIRM MDXG MNKD XERS OMER HRTX VSTM PGEN CGC ACB CRON OGI GRWG VFF TLRY""".split()


def rebuild(destination):
    universe = set(json.loads(Path("docs/universe.json").read_text())["symbols"])
    destination.mkdir()
    with chdir(destination):
        os.environ["XDG_CACHE_HOME"] = str(destination)
        from engine import analyze
        from archive42 import archive, validate
        from ml42 import fit
        from storage import atomic

        events = []
        results = {}
        for symbol in dict.fromkeys(SAMPLE):
            if symbol not in universe:
                continue
            try:
                row = analyze(symbol)
                fresh = row["_events"]
                for e in fresh:
                    e["origin"] = "financial-v5"
                events.extend(fresh)
                results[symbol] = len(fresh)
            except Exception as exc:
                message = str(exc)
                results[symbol] = type(exc).__name__
                if any(
                    c in message
                    for c in ("429", "403", "401", "sospeso temporaneamente")
                ):
                    break
            atomic(
                Path("progress.json"),
                json.dumps([events, results], allow_nan=False).encode(),
            )
            if len(results) % 10 == 0:
                print(len(results), len(events), flush=True)
            if len(events) >= 460:
                break
            time.sleep(1.5)
        pool = archive(events)
        validate(pool)
        today = dt.datetime.now(dt.timezone.utc)
        models, stats = fit(pool, today.date().isoformat())
        report = dict(
            as_of=today.isoformat(),
            source="Yahoo Finance",
            sample=results,
            events=len(pool),
            models=list(models),
            validation=stats,
            experimental=True,
        )
        Path("training.json").write_text(json.dumps(report, indent=2))
        print(len(results), len(pool), stats)


if __name__ == "__main__":
    rebuild(Path(sys.argv[1]).resolve())
