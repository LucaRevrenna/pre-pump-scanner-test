"""Isolated test with no external requests."""

from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from pathlib import Path
import tempfile, json, os
from contextlib import chdir
from playwright.sync_api import sync_playwright


def run():
    from storage import publish_tree
    import shutil

    src = Path.cwd()
    with tempfile.TemporaryDirectory() as root, chdir(root):
        shutil.copytree(src / "docs", "docs")
        publish_tree()
        root_site = Path(".site")
        baseline = json.loads((root_site / "data.json").read_text())
        import datetime as dt
        from dayzero import blank

        published = baseline
        baseline = blank(baseline["algorithm_config"])
        now = dt.datetime.now(dt.timezone.utc)
        baseline["experiment"]["started"] = (now - dt.timedelta(days=7)).isoformat()
        baseline.pop("notification_guard")
        baseline.pop("outbox")
        baseline.update(
            history=[
                dict(
                    symbol="SIMTEST",
                    name="Simulazione",
                    price=10,
                    proposed=now.isoformat(),
                    date=now.date().isoformat(),
                    quote_time=now.isoformat(),
                    currency="EUR",
                    score=65,
                    rvol=4,
                    performance=0,
                )
            ],
            secondary=["SECOND1", "SECOND2"],
            rejected={"t": [{"symbol": "SIM", "reasons": ["soglia"]}]},
            optimization_history=[
                {"snapshot": {"release": "4.3.3"}},
                {"snapshot": {"release": "5.0"}},
            ],
            validation={"walk_forward": [{"test": 42}]},
        )
        # Synthetic benchmark: no real quote or provider request in browser CI.
        h = baseline["history"][0]
        h["latest_intraday_time"] = now.isoformat()
        pair = dict(stock_pct=18.5, swda_pct=4.2, excess_pp=14.3,
                    to_time=now.isoformat(),
                    market_start=dict(price=100,time=now.isoformat()),
                    market_end=dict(price=104.2,time=now.isoformat()))
        baseline["benchmark52"] = dict(
            status="aggiornato", updated=now.isoformat(),
            signals={h["proposed"]+"|"+h["symbol"]:dict(current=pair,horizons={"5":pair})},
            summary=dict(current=dict(n=1,total=1,beat=1,median_excess_pp=14.3,
                      mean_stock_pct=18.5,mean_swda_pct=4.2,positive=1,negative=0),
                      horizons={"5":dict(n=1,median_excess_pp=14.3)}),
            portfolios={}
        )
        baseline["monitor"]["missed54"] = {
            "updated": now.isoformat(),
            "summary": {"verified": 1, "categories": {"solo_generale":1}, "pending":0,
                        "reconstructed_broad_filters":{"Volumi relativi sotto 1,5":1}},
            "coverage": {"0":{"audit_enabled":True}},
            "cases":{"TEST54|2026-12-24":{
                "symbol":"TEST54","name":"Caso prova","date":"2026-12-24",
                "observed_at":now.isoformat(),"currency":"USD","return_pct":26.45,
                "event_rvol":2.85,"category":"solo_generale",
                "prior_broad":{"at":"2026-12-24T08:14:00+00:00","covered":True},
                "preceding":[{"date":"2026-12-22","close":.41},
                             {"date":"2026-12-23","close":.43}],
                "prior_features":[{"date":"2026-12-23","rvol":.65,"change":3.96,
                                   "rsi":40,"technical_raw":42,"price":.43}],
                "reconstructed_broad_reasons":["Volumi relativi sotto 1,5"],
                "reconstructed_deep_reasons":["Volumi relativi sotto 3"]
            }}
        }
        baseline["monitor"]["top30"] = {
            "sessions": {"2026-12-24": {"date":"2026-12-24","finished":True,
                "source":"Fixture", "scope":"USA", "ranking_status":"campione", "ranking_version":2,
                "summary":{"verified":1,"categories":{"intercettata_prima":1},
                           "capture_pct":100,"coverage_denominator":1,"prior_confirmed":1},
                "rows":[{"rank":1,"symbol":"TOP30TEST","name":"Prova classifica",
                         "return_pct":22.5,"category":"intercettata_prima","quality":"verificato",
                         "prior_return_pct":3.5,"max_rvol":2.5,"signal":{"score":72,"at":now.isoformat()},
                         "days":[{"date":"2026-12-23","close":10,"change":1,"rvol":2.5}]}]},
                "2026-12-23":{"date":"2026-12-23","rows":[],"finished":False}}
        }
        baseline["monitor"]["near561"] = {
            "updated": now.isoformat(), "status":"aggiornato", "records":{
                "NEARTEST|NMS|USD":{"symbol":"NEARTEST","name":"Prova radar","currency":"USD",
                    "first":{"observed":now.isoformat(),"quote_at":now.isoformat(),"score":55,"price":10},
                    "latest":{"return_pct":10}}}}
        baseline["recovery55"] = {
            "updated": now.isoformat(), "blocks":1, "total_blocks":4, "active":1, "completed":0,
            "records":{"REC55":{"symbol":"REC55","name":"Recupero simulato","currency":"EUR",
                 "status":"active","stale":False,"sector":"Materiali",
                 "first":{"observed_at":now.isoformat(),"date":now.date().isoformat(),
                          "price":10,"drawdown_pct":-30,"rebound_pct":8,"change_pct":8,"rvol":2.8},
                 "latest":{"date":now.date().isoformat(),"price":11,"sessions":2,"return_pct":10},
                 "horizons":{}}}
        }
        (root_site / "data.json").write_text(json.dumps(baseline))
        (root_site / "weekly-report.json").write_text(
            json.dumps(dict(report="test", experiment=baseline["experiment"]))
        )
        server = ThreadingHTTPServer(
            ("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=".site")
        )
        Thread(target=server.serve_forever, daemon=True).start()
        url = f"http://127.0.0.1:{server.server_port}/"
        try:
            with sync_playwright() as pw:
                for width in [1280, 390]:
                    ctx = pw.chromium.launch_persistent_context(
                        str(Path(root) / str(width)),
                        executable_path=shutil.which("google-chrome")
                        or shutil.which("chromium"),
                        viewport={"width": width, "height": 844},
                        is_mobile=width < 600,
                        has_touch=width < 600,
                    )
                    page = ctx.new_page()
                    page.set_default_timeout(15000)
                    errors = []
                    page.on("pageerror", lambda e: errors.append(str(e)))
                    page.route(
                        "**/*",
                        lambda route: (
                            route.continue_()
                            if route.request.url.startswith(url)
                            else route.abort()
                        ),
                    )
                    page.add_init_script("localStorage.setItem('manual42','legacy')")
                    if width == 390 and published.get("ml_audit"):
                        import subprocess

                        files = [
                            "sw.js",
                            "index.html",
                            "base.js",
                            "extra.js",
                            "actions.js",
                            "mobile43.js",
                            "app5.js",
                        ]
                        for f in files:
                            (root_site / f).write_bytes(
                                subprocess.check_output(
                                    ["git", "show", "0d3146b:docs/" + f], cwd=src
                                )
                            )
                        (root_site / "data.json").write_text(json.dumps(published))
                        page.goto(url)
                        page.wait_for_selector(".health5")
                        page.evaluate("navigator.serviceWorker.ready")
                        page.reload()
                        page.wait_for_selector(".health5")
                        page.evaluate(
                            "localStorage.setItem('optimization5-zero01','[]')"
                        )
                        for f in files:
                            (root_site / f).write_bytes((src / "docs" / f).read_bytes())
                            os.utime(root_site / f, (2000000000, 2000000000))
                        with page.expect_navigation(wait_until="domcontentloaded"):
                            page.evaluate(
                                "navigator.serviceWorker.ready.then(r=>{r.update()})"
                            )
                        page.wait_for_selector(".health5")
                        assert "5.6.1" in page.locator("h1").inner_text()
                        assert "5.0.1" in page.locator(".health5").text_content()
                        assert (
                            page.evaluate(
                                "localStorage.getItem('optimization5-zero01')"
                            )
                            == "[]"
                        )
                        with page.expect_download() as real:
                            page.get_by_text(
                                "Scarica file per ChatGPT", exact=True
                            ).click()
                        snapshot = json.loads(real.value.path().read_text())
                        assert snapshot["mlAudit"] == published["ml_audit"]
                        assert (
                            snapshot["diagnostics"]["coverageDetail"]
                            == published["coverage_detail"]
                        )
                        assert snapshot["data"] == published
                        (root_site / "data.json").write_text(json.dumps(baseline))
                    if width == 1280:
                        pending = blank(baseline["algorithm_config"])
                        (root_site / "data.json").write_text(json.dumps(pending))
                        page.goto(url)
                        page.wait_for_selector(".health5")
                        assert (
                            "In attesa di avvio"
                            in page.locator(".health5").inner_text()
                        )
                        page.evaluate("show('paper')")
                        assert page.evaluate("allBooks43().manual") == dict(
                            cash=20000, open={}, closed=[]
                        )
                        assert page.evaluate("manualQuote5('SIM')==null")
                        assert not errors, errors
                        (root_site / "data.json").write_text(json.dumps(baseline))
                    page.goto(url)
                    page.wait_for_selector(".health5")
                    page.evaluate("navigator.serviceWorker.ready")
                    cdp = ctx.new_cdp_session(page)
                    assert not cdp.send("Page.getInstallabilityErrors")[
                        "installabilityErrors"
                    ]
                    page.reload()
                    page.wait_for_selector(".health5")
                    assert "SECOND1, SECOND2" in page.locator(".health5").text_content()
                    assert not page.locator(".diagnostics51").evaluate("d=>d.open")
                    print("ms", width, page.evaluate("performance.now()"))
                    for tab in ["history", "paper", "fav", "settings", "scan"]:
                        page.evaluate("(tab)=>show(tab)", tab)
                        assert page.evaluate(
                            "document.documentElement.scrollWidth<=innerWidth"
                        ), (width, tab)
                    with page.expect_download() as ev:
                        page.get_by_text("Scarica file per ChatGPT", exact=True).click()
                    payload = json.loads(ev.value.path().read_text())
                    assert (
                        len(payload["books"]["automatic"]["books"]) == 11
                        and "manual" in payload["books"]
                    )
                    assert "Giorno Zero" in page.locator(".health5").text_content()
                    assert payload["interfaceVersion"] == "5.6.1"
                    assert payload["version"] == "5.0.1"
                    assert payload["benchmark52"] == baseline["benchmark52"]
                    assert payload["missedDaily54"] == baseline["monitor"]["missed54"]
                    assert payload["recovery55"] == baseline["recovery55"]
                    assert payload["top30"] == baseline["monitor"]["top30"]
                    assert payload["near561"] == baseline["monitor"]["near561"]
                    near = page.locator("#near561")
                    assert near.is_visible()
                    near.get_by_text("Vedi i titoli osservati").click()
                    assert "55/100" in near.inner_text()
                    assert "Non sono segnali di acquisto" in near.inner_text()
                    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
                    radar = page.locator("#recovery55")
                    assert radar.is_visible()
                    radar.locator(".recoveryCard55 > summary").click()
                    assert "Recupero simulato" in radar.inner_text()
                    assert "2,8×" in radar.inner_text()
                    assert "10%" in radar.inner_text()
                    assert "Non verificati dal radar tecnico" in radar.inner_text()
                    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
                    assert page.evaluate("localStorage.getItem('manual42')") == "legacy"
                    assert payload["experiment"] == baseline["experiment"]
                    assert payload["data"] == baseline
                    assert payload["rejected"] == baseline["rejected"]
                    assert payload["validation"] == baseline["validation"]
                    assert payload["optimizations"] == baseline["optimization_history"]
                    assert payload["books"]["automatic"] == baseline["paper"]
                    assert len(payload["trades"]) == sum(
                        len(b["open"]) + len(b["closed"])
                        for b in baseline["paper"]["books"].values()
                    )
                    for signal, row in zip(
                        payload["signals"], baseline["history"], strict=True
                    ):
                        assert signal["original"] == (
                            row.get("original_analysis")
                            or {k: v for k, v in row.items() if k != "current_analysis"}
                        )
                        assert signal["current"] == row.get("current_analysis")
                    assert payload["thresholds"]["min_score"] == 60
                    assert payload["experimental"]
                    import gzip

                    page.locator("#optimize51 > details > summary").click()
                    with page.expect_download() as zipped:
                        page.get_by_text(
                            "Scarica archivio completo compresso", exact=True
                        ).click()
                    compact = json.loads(
                        gzip.decompress(zipped.value.path().read_bytes())
                    )
                    assert compact.pop("exportedAt") and payload.pop("exportedAt")
                    assert compact == payload
                    assert not page.locator(
                        "[onclick],[onchange],script:not([src])"
                    ).count()
                    page.locator("nav button").nth(1).click()
                    assert page.evaluate("page") == "history"
                    badge = page.locator("article.history51 .originalScore541")
                    assert badge.is_visible()
                    assert badge.locator("strong").inner_text() == "65/100"
                    # Legacy rows store the original score on the row; snapshots
                    # override it. The current score must never be shown.
                    page.evaluate("""() => {
                        data.history[0].original_analysis = {score:72};
                        data.history[0].current_analysis = {...data.history[0], score:99};
                        show('history');
                    }""")
                    assert badge.locator("strong").inner_text() == "72/100"
                    page.evaluate("""() => {
                        data.history[0].original_analysis.score = null;
                        show('history');
                    }""")
                    assert badge.locator("strong").inner_text() == "n/d"
                    page.evaluate("""() => {
                        delete data.history[0].original_analysis;
                        delete data.history[0].current_analysis;
                        show('history');
                    }""")
                    assert badge.locator("strong").inner_text() == "65/100"
                    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
                    assert "100.0%" in page.locator("#benchmarkHistory52").inner_text() or "100,0%" in page.locator("#benchmarkHistory52").inner_text()
                    assert "14.30" in page.locator(".benchSignal52").first.inner_text() or "14,30" in page.locator(".benchSignal52").first.inner_text()
                    top = page.locator("#top30")
                    assert top.is_visible()
                    assert "TOP30TEST" in top.inner_text()
                    top.locator(".auditCase54 > summary").click()
                    assert "72/100" in top.inner_text()
                    top.get_by_label("Seduta Top 30").select_option("2026-12-23")
                    assert "Dati parziali" in top.inner_text()
                    assert "Classifica precedente" in top.inner_text()
                    top.get_by_label("Seduta Top 30").select_option("2026-12-24")
                    assert "TOP30TEST" in top.inner_text()
                    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
                    audit = page.locator("#missedDaily54")
                    audit.locator("xpath=../..").locator(":scope > summary").click()
                    assert audit.is_visible()
                    audit.locator(".auditCase54 > summary").click()
                    assert "26,45%" in audit.inner_text()
                    assert "Solo scansione generale documentata" in audit.inner_text()
                    assert audit.locator(".auditPlot54").is_visible()
                    audit.get_by_text("Analisi tecnica prima del rialzo",exact=True).click()
                    assert "Volumi relativi sotto 1,5" in audit.inner_text()
                    audit.get_by_label("Cerca opportunità").fill("INESISTENTE")
                    assert not audit.locator(".auditCase54").count()
                    audit.get_by_label("Cerca opportunità").fill("TEST54")
                    assert audit.locator(".auditCase54").count() == 1
                    audit.get_by_label("Filtro opportunità").select_option("intercettata_prima")
                    assert not audit.locator(".auditCase54").count()
                    audit.get_by_label("Filtro opportunità").select_option("missed")
                    assert audit.locator(".auditCase54").count() == 1
                    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
                    page.evaluate("show('paper')")
                    assert page.locator("#benchmarkPaper52").count() == 1
                    # A–K charts use only recorded marks and preserve the original books.
                    assert page.locator(".strategy53").count() == 11
                    empty_book = page.locator('.strategy53[data-strategy="B"]')
                    empty_book.locator(":scope > summary").click()
                    assert empty_book.locator(".chartEmpty53").is_visible()
                    assert not empty_book.locator("canvas").is_visible()
                    page.evaluate("""() => {
                        window.savedBook53=structuredClone(data.paper.books.A);
                        Object.assign(data.paper.books.A, {
                            initial:20000,
                            daily:{"2026-12-17":20000,"2026-12-18":20200,"2026-12-19":19600},
                            curve:[
                                {time:"2026-12-18T10:00:00Z",value:20400},
                                {time:"2026-12-19T12:00:00Z",value:19800},
                                {time:"2026-12-18T10:00:00Z",value:20600},
                                {time:"invalid",value:21000},
                                {time:"2026-12-19T13:00:00Z",value:null}
                            ]
                        });
                        window.bookJson53=JSON.stringify(data.paper.books.A);
                        show("paper");
                    }""")
                    strategy = page.locator('.strategy53[data-strategy="A"]')
                    assert not strategy.evaluate("d=>d.open")
                    strategy.locator(":scope > summary").click()
                    chart = strategy.locator(".portfolioChart53")
                    assert chart.is_visible()
                    page.wait_for_function("""() => {
                        const c=document.querySelector('.strategy53[data-strategy="A"] canvas');
                        return c.width>0 && c.getContext("2d").getImageData(0,0,c.width,c.height)
                            .data.some((v,i)=>i%4===3 && v>0);
                    }""")
                    assert chart.locator(".chartReturn53").inner_text() == "-2,00%"
                    assert "19.600,00" in chart.locator(".chartDate53").inner_text()
                    result = page.evaluate("portfolioSeries53(data.paper.books.A)")
                    assert [p["value"] for p in result["daily"]] == [20000,20200,19600]
                    assert [p["value"] for p in result["recent"]] == [20600,19800]
                    chart.locator("select").select_option("recent")
                    assert chart.locator(".chartReturn53").inner_text() == "-1,00%"
                    chart.locator("input").evaluate(
                        "e=>{e.value='0';e.dispatchEvent(new Event('input',{bubbles:true}))}"
                    )
                    assert chart.locator(".chartReturn53").inner_text() == "+3,00%"
                    assert "20.600,00" in chart.locator(".chartDate53").inner_text()
                    assert page.evaluate("JSON.stringify(data.paper.books.A)===window.bookJson53")
                    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
                    page.evaluate("data.paper.books.A=window.savedBook53;delete window.savedBook53;delete window.bookJson53;show('paper')")
                    page.evaluate("show('history')")
                    page.locator("nav button").first.click()
                    page.evaluate(
                        """()=>{Object.defineProperty(navigator,'clipboard',{value:{writeText:async t=>window.copied=t}});window.open=(...args)=>window.opened=args}"""
                    )
                    page.evaluate(
                        """()=>{Object.defineProperty(navigator,'canShare',{value:()=>true,configurable:true});Object.defineProperty(navigator,'share',{value:async x=>window.shared=x.files[0],writable:true})}"""
                    )
                    page.get_by_role(
                        "button", name="Ottimizza algoritmo", exact=True
                    ).click()
                    assert page.evaluate("!window.opened")
                    assert (
                        json.loads(page.evaluate("window.shared.text()"))["experiment"]
                        == baseline["experiment"]
                    )
                    page.evaluate(
                        "Object.defineProperty(navigator,'canShare',{value:()=>false,writable:true})"
                    )
                    with page.expect_download() as backup:
                        page.get_by_role(
                            "button", name="Ottimizza algoritmo", exact=True
                        ).click()
                    assert (
                        json.loads(backup.value.path().read_text())["data"] == baseline
                    )
                    page.locator("#optimize51 > details > summary").click()
                    page.get_by_text("Copia prompt breve", exact=True).click()
                    assert "PRE-PUMP" in page.evaluate("window.copied")
                    page.get_by_text(
                        "Apri ChatGPT in una nuova scheda", exact=True
                    ).click()
                    assert page.evaluate("window.opened") == [
                        "https://chatgpt.com/",
                        "_blank",
                        "noopener,noreferrer",
                    ]
                    with page.expect_download() as ev2:
                        page.get_by_text("Report settimanale", exact=True).click()
                    assert json.loads(ev2.value.path().read_text()) == {
                        "report": "test",
                        "experiment": baseline["experiment"],
                    }
                    for tab, name, expected in [
                        ("history", "storico", dict(payload=baseline["history"])),
                        ("paper", "portafogli", payload["books"]),
                    ]:
                        page.evaluate("tab=>show(tab)", tab)
                        with page.expect_download() as download:
                            page.get_by_text("Scarica " + name, exact=True).last.click()
                        assert json.loads(download.value.path().read_text()) == dict(
                            expected, experiment=baseline["experiment"]
                        )
                    page.evaluate(
                        "window.originalDownload=download5;download5=file=>window.lastFile=file;void 0"
                    )
                    logs = page.get_by_text(
                        "Registri dettagliati dei portafogli", exact=True
                    )
                    assert not logs.evaluate("s=>s.parentNode.open")
                    logs.click()
                    assert (
                        page.get_by_text(
                            "Nessuna operazione registrata", exact=False
                        ).count()
                        >= 11
                    )
                    for name, expected in baseline["paper"]["books"].items():
                        page.get_by_text("Scarica " + name, exact=True).last.evaluate(
                            "b=>b.click()"
                        )
                        assert json.loads(
                            page.evaluate("window.lastFile.text()")
                        ) == dict(expected, experiment=baseline["experiment"]), name
                    page.evaluate("show('history')")
                    row = baseline["history"][0]
                    page.get_by_text(
                        "Scarica " + row["symbol"], exact=True
                    ).first.evaluate("b=>b.click()")
                    assert json.loads(page.evaluate("window.lastFile.text()")) == dict(
                        row, experiment=baseline["experiment"]
                    )
                    page.evaluate("download5=window.originalDownload;void 0")
                    assert "notification_guard" not in ev.value.path().read_text()
                    page.evaluate(
                        """() => {data.rows=data.history.map(x=>({...x,isin:"US0378331005",qualified:true,classification_verified:true,rvol:4,score:62,identity_version:2}));show('scan')}"""
                    )
                    assert page.evaluate(
                        "document.getElementById('main').textContent.includes('SIMTEST')"
                    )
                    assert page.locator(
                        'a[href^="https://www.tradingview.com/"]'
                    ).count()
                    page.evaluate("""() => {
                      const r=data.rows[0];
                      r.comparison={sufficient:true,n:100,companies:70,prob:{10:60,20:40,50:15,100:5,500:null,1000:null},
                        by_time:{20:{5:{percent:4},10:{percent:8}}},short:{up:20,down:30},down:{10:55},timing:{20:25}};
                      r.industry="Information Technology Services";
                      r.company_profile={source:"Yahoo Finance",observed_at:Date.now()/1000,
                        business_summary:"Offers outsourcing services.",
                        analyst_targets:{low:5,mean:15,high:22,count:3,currency:"EUR"}};
                      show("scan");
                    }""")
                    company = page.locator(".company51").first
                    assert not company.locator(".companyOpen51").evaluate("d=>d.open")
                    company.locator(".companyOpen51 > summary").click()
                    assert company.locator(".forecast51").is_visible()
                    assert "servizi esternalizzati" in company.inner_text()
                    assert "40%" in company.locator(".probabilities51").inner_text()
                    company.locator(".horizonSelect51").select_option("5")
                    assert "4%" in company.locator(".probabilities51").inner_text()
                    assert "Non sono probabilità predittive validate" in company.inner_text()
                    assert not company.locator(".technical51").evaluate("d=>d.open")
                    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
                    company.locator(".companyOpen51 > button.close-analysis").click()
                    assert not company.locator(".companyOpen51").evaluate("d=>d.open")
                    page.locator("[data-isin]").first.evaluate("b=>b.click()")
                    assert page.evaluate("window.copied") == "US0378331005"
                    page.evaluate("""() => {
                      const text='<b id="external-markup">emittente</b>';
                      data.rows[0].name=text;
                      data.rows[0].news={status:'available',items:[{title:text,source:text,label:text,url:'javascript:void(0)'}]};
                      show('scan')
                    }""")
                    assert not page.locator(
                        "#external-markup,a[href^='javascript:']"
                    ).count()
                    assert "external-markup" in page.locator("#main").text_content()
                    page.evaluate("show('settings')")
                    assert page.locator("#sc").input_value() == "60"
                    page.evaluate("Object.keys(themes).forEach(theme)")
                    page.evaluate("""() => {
                      data.rows=[{...data.history[0],symbol:'SIM',classification_verified:true,currency:'EUR',price:10,quote_time:new Date(Date.now()-2*86400000).toISOString(),latest:null,quote:null,stale:false}];
                      show('paper');manualBuy42();
                      if(!get('manual5-zero01',{}).open.SIM)throw Error('Acquisto manuale');
                      data.price_registry={SIM:{...data.rows[0],price:12,quote_time:new Date().toISOString()}};data.rows=[];manualSell42('SIM');
                      if(!(get('manual5-zero01',{}).closed[0].profit>0))throw Error('Profitto');
                      data.rows=[{...data.price_registry.SIM,quote_time:new Date(Date.now()-86400000).toISOString()}];data.price_registry={};show('paper');manualBuy42();
                      data.rows[0].price=7;data.rows[0].quote_time=new Date().toISOString();manualSell42('SIM');
                      if(!(get('manual5-zero01',{}).closed[1].profit<0))throw Error('Perdita');
                      if(get('manual5-zero01',{}).closed.length!==2)throw Error('Vendita manuale');
                      navigator.canShare=()=>true;navigator.share=async x=>window.testShared=x.files[0].name;
                      return sendFile5(file5({secret:'redact'},'simulazione'))
                    }""")
                    assert "simulazione" in page.evaluate("window.testShared")
                    assert (
                        page.evaluate(
                            "safeFile5({secret:'xxx',token:'xxx',topic:'xxx'})"
                        )
                        == "{}"
                    )
                    manual = page.evaluate("localStorage.getItem('manual5-zero01')")
                    assert page.evaluate(
                        """()=>{try{restoreManual5('{}')}catch{return true}}"""
                    )
                    assert (
                        page.evaluate("localStorage.getItem('manual5-zero01')")
                        == manual
                    )
                    worker = root_site / "sw.js"
                    oldtime = worker.stat().st_mtime
                    worker.write_text(worker.read_text() + f"\n// revision {width}\n")
                    os.utime(worker, (oldtime + 2, oldtime + 2))
                    with page.expect_navigation(wait_until="domcontentloaded"):
                        page.evaluate(
                            "navigator.serviceWorker.ready.then(r=>{r.update()})"
                        )
                    page.wait_for_selector(".health5")
                    assert (
                        page.evaluate("localStorage.getItem('manual5-zero01')")
                        == manual
                    )
                    page.evaluate(
                        "raw=>{localStorage.removeItem('manual5-zero01');restoreManual5(JSON.stringify({...JSON.parse(raw),experiment:data.experiment}))}",
                        manual,
                    )
                    assert (
                        page.evaluate("localStorage.getItem('manual5-zero01')")
                        == manual
                    )
                    ctx.set_offline(True)
                    page.reload()
                    page.wait_for_selector(".health5")
                    assert "OFFLINE" in page.locator(".health5").inner_text()
                    assert not errors, errors
                    print("OK", width)
                    ctx.close()

        finally:
            server.shutdown()
            server.server_close()


if __name__ == "__main__":
    run()





