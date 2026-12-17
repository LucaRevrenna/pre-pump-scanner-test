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
        server = ThreadingHTTPServer(
            ("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=".site")
        )
        Thread(target=server.serve_forever, daemon=True).start()
        url = f"http://127.0.0.1:{server.server_port}/"
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch(
                    executable_path=(
                        shutil.which("google-chrome") or shutil.which("chromium")
                    )
                )
                for width in [1280, 390]:
                    ctx = browser.new_context(
                        viewport={"width": width, "height": 844},
                        is_mobile=width < 600,
                        has_touch=width < 600,
                    )
                    page = ctx.new_page()
                    page.set_default_timeout(7000)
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
                    page.goto(url)
                    page.wait_for_selector(".health5")
                    page.evaluate("navigator.serviceWorker.ready")
                    page.reload()
                    page.wait_for_selector(".health5")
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
                    assert "notification_guard" not in ev.value.path().read_text()
                    page.evaluate(
                        """() => {data.rows=data.history.map(x=>({...x,qualified:true,classification_verified:true,rvol:4,score:62,identity_version:2}));show('scan')}"""
                    )
                    assert page.evaluate(
                        "document.getElementById('main').textContent.includes('RNTZ')"
                    )
                    page.evaluate("show('settings')")
                    assert page.locator("#sc").input_value() == "60"
                    page.evaluate("Object.keys(themes).forEach(theme)")
                    page.evaluate("""() => {
                      data.rows=[{...data.history[0],symbol:'SIM',classification_verified:true,currency:'EUR',price:10,quote_time:new Date().toISOString(),latest:null,quote:null,stale:false}];
                      show('paper');manualBuy42();
                      if(!get('manual42',{}).open.SIM)throw Error('Acquisto manuale');
                      data.price_registry={SIM:data.rows[0]};data.rows=[];manualSell42('SIM');
                      if(get('manual42',{}).closed.length!==1)throw Error('Vendita manuale');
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
                    ctx.set_offline(True)
                    page.reload()
                    page.wait_for_selector(".health5")
                    assert "OFFLINE" in page.locator(".health5").inner_text()
                    assert not errors, errors
                    print("OK", width)
                    ctx.close()
                browser.close()
        finally:
            server.shutdown()
            server.server_close()


if __name__ == "__main__":
    run()
