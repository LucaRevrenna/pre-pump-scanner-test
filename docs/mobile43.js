const style43 = document.createElement("style");
style43.textContent =
  ".share43{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:8px 0 16px}.share43 button{width:100%;margin:0;white-space:normal}.share43 h4{grid-column:1/-1;margin:0}";
document.head.append(style43);
let install43;
const installButton43 = document.createElement("button");
installButton43.textContent = "Installa app";
installButton43.hidden = true;
document.querySelector("nav").append(installButton43);
window.addEventListener("beforeinstallprompt", (e) => {
  e.preventDefault();
  install43 = e;
  installButton43.hidden = false;
});
installButton43.onclick = async () => {
  if (install43) {
    await install43.prompt();
    install43 = null;
    installButton43.hidden = true;
  }
};
function optimization43() {
  return {
    version: "5.0",
    data,
    manual: allBooks43().manual,
    localOptimizationNotes: get("optimization43log", []),
    request:
      "Verifica qualità, copertura, falsi segnali, rendimenti e portafogli. Distingui dati mancanti e risultati osservati. Proponi modifiche con validazione cronologica fuori campione.",
  };
}
const prev43 = show;
show = function (p) {
  prev43(p);
  const main = $("main");
  if (p === "paper") {
    const b = data.paper?.books || {};
    for (const a of main.querySelectorAll("article")) {
      if (
        a.querySelector("h2")?.textContent === "Condivisione singola strategia"
      ) {
        a.innerHTML =
          "<h2>Condivisione singola strategia</h2>" +
          Object.keys(b)
            .sort()
            .map(
              (k) =>
                `<div class="share43"><h4>Portafoglio ${esc(k)}</h4>${shareButtons422(`data.paper.books['${k}']`, "strategia", "Condividi " + k)}</div>`,
            )
            .join("");
      }
    }
    main.insertAdjacentHTML(
      "afterbegin",
      `<article><h2>Confronto tutti i portafogli</h2><div class="share43">${shareButtons422("data.paper", "portafogli", "Analizza tutti")}</div><button onclick="exportData(data.paper,'portafogli')">Esporta JSON</button></article>`,
    );
  }
  if (p === "scan" || p === "settings") {
    main.insertAdjacentHTML(
      "beforeend",
      `<article><h2>Ottimizza algoritmo</h2><div class="share43">${shareButtons422("optimization43()", "diagnostica", "Ottimizza algoritmo")}</div><button onclick="exportData(optimization43(), 'ottimizzazione43')">Esporta dati completi</button><p>Le modifiche richiedono validazione e approvazione.</p></article>`,
    );
  }
  if (p === "scan") {
    for (const a of main.querySelectorAll("article")) {
      if (
        a.querySelector("h2")?.textContent === "Machine learning sperimentale"
      ) {
        const d = document.createElement("details");
        d.innerHTML = "<summary>Mostra stime sperimentali</summary>";
        while (a.children.length > 1) d.append(a.children[1]);
        a.append(d);
      }
    }
  }
};
const priorComplete43 = show;
show = function (p) {
  priorComplete43(p);
  let main = $("main");
  if (p === "history") {
    let a = [...main.querySelectorAll("article")].find(
      (x) => x.querySelector("h2")?.textContent === "Opportunità mancate",
    );
    if (a) {
      let items = Object.entries(data.monitor?.missed_archive || {}).sort(
        (a, b) => b[1].return - a[1].return,
      );
      a.innerHTML =
        "<h2>Analisi opportunità</h2><p>Rialzi osservati ≥50% in 20 sedute. Classificazione prudenziale basata su evidenza archiviata alla data iniziale; non monitorata significa anche evidenza insufficiente.</p>" +
        ["intercettata", "mancata", "non_monitorata"]
          .map(
            (c) =>
              `<details><summary>${esc(c)} (${items.filter(([k, x]) => x.category === c).length})</summary>${items
                .filter(([k, x]) => x.category === c)
                .map(
                  ([k, x]) =>
                    `<details><summary>${esc(x.name || x.symbol)} · ${num(x.return)}%</summary><p>${esc(x.start)} → ${esc(x.date)} · prezzi ${num(x.start_price)} → ${num(x.end_price)}</p><p>Rilevata ${esc(x.first_seen)} · rendimento successivo ${x.performance == null ? "n/d" : num(x.performance) + "%"} · massimo/minimo ${num(x.peak)} / ${num(x.trough)}%</p><p>${esc(x.follow_status || "In attesa")}</p><p>${Object.entries(
                      x.horizons || {},
                    )
                      .map(([n, v]) => `${n} sedute: ${num(v)}%`)
                      .join(
                        " · ",
                      )}</p><a target="_blank" rel="noopener" href="https://www.tradingview.com/symbols/?symbol=${encodeURIComponent(x.symbol)}">TradingView</a><pre style="white-space:pre-wrap">${esc(JSON.stringify(x.evidence || []))}</pre></details>`,
                )
                .join("")}</details>`,
          )
          .join("") +
        shareButtons422("data.monitor", "mancate", "Analizza opportunità") +
        "<button onclick=\"exportData(data.monitor,'opportunita43')\">Esporta JSON</button>";
    }
  }
  if (p === "paper") {
    for (let [k, b] of Object.entries(data.paper?.books || {})) {
      let a = [...main.querySelectorAll("article")].find((x) =>
        x
          .querySelector("h3")
          ?.textContent.match(new RegExp("^(Strategia )?" + k + " ·")),
      );
      let d = a?.querySelector("details");
      if (!d) continue;
      d.innerHTML =
        "<summary>Operazioni</summary>" +
        [
          ...Object.entries(b.open).map(([symbol, x]) => ({ ...x, symbol })),
          ...b.closed,
        ]
          .map(
            (x) =>
              `<details><summary>${esc(x.symbol)} · ${x.exit_time ? "Conclusa" : "Aperta"} · ${num(x.exit_time ? x.profit : x.qty * x.last - x.cost)} €</summary><p>Ingresso ${esc(x.time)} · costo ${num(x.cost)} € · quantità ${num(x.qty)}</p><p>Prezzo ingresso EUR ${num(x.entry)} · ultimo EUR ${num(x.last)} · aggiornato ${esc(x.last_time)}</p><p>Regola ${esc(JSON.stringify(x.rule))} · massimo/minimo EUR ${num(x.peak)} / ${num(x.trough)}</p><p>${x.exit_time ? "Uscita " + esc(x.exit_time) + " · " + esc(x.reason) + " · prezzo EUR " + num(x.exit) : "Rendimento non realizzato " + num(((x.qty * x.last) / x.cost - 1) * 100) + "%"}</p></details>`,
          )
          .join("");
    }
  }
};
function allBooks43() {
  return {
    automatic: data.paper,
    manual: get("manual42", { cash: 20000, open: {}, closed: [] }),
  };
}
function saveOptimization43() {
  const el = document.getElementById("optNote43");
  if (!el.value.trim()) return;
  const entries = get("optimization43log", []);
  entries.push({
    time: new Date().toISOString(),
    version: "5.0",
    note: el.value,
    config: data.paper?.config,
    validation: data.validation,
  });
  localStorage.setItem("optimization43log", JSON.stringify(entries));
  show(page);
}
const finalShow43 = show;
show = function (p) {
  finalShow43(p);
  const main = $("main");
  if (p === "paper") {
    const a = [...main.querySelectorAll("article")].find(
      (x) =>
        x.querySelector("h2")?.textContent === "Confronto tutti i portafogli",
    );
    if (a)
      a.innerHTML =
        '<h2>Confronto tutti i portafogli</h2><div class="share43">' +
        shareButtons422("allBooks43()", "portafogli", "Analizza tutti") +
        "</div><button onclick=\"exportData(allBooks43(),'portafogli')\">Esporta JSON</button>";
  }
  if (p === "settings") {
    const entries = get("optimization43log", []);
    main.insertAdjacentHTML(
      "beforeend",
      '<article><h2>Storico ottimizzazioni (locale)</h2><textarea id="optNote43" placeholder="Modifica approvata e motivazione"></textarea><button onclick="saveOptimization43()">Registra</button><button onclick="exportData(JSON.parse(localStorage.getItem(\'optimization43log\')||\'[]\'),\'ottimizzazioni\')">Esporta storico</button><pre style="white-space:pre-wrap">' +
        esc(JSON.stringify(entries, null, 2)) +
        "</pre></article>",
    );
  }
};
const journalShow44 = show;
show = function (p) {
  journalShow44(p);
  if (p === "settings") {
    const a = document.createElement("article");
    a.innerHTML =
      '<h2>Storico configurazioni su GitHub</h2><p>Registro automatico delle modifiche effettivamente pubblicate. Le annotazioni personali restano locali.</p><pre style="white-space:pre-wrap">Caricamento…</pre>';
    $("main").append(a);
    fetch("optimizations.json", { cache: "no-store" })
      .then((r) => {
        if (!r.ok) throw Error();
        return r.json();
      })
      .then((x) => {
        a.querySelector("pre").textContent = JSON.stringify(x, null, 2);
      })
      .catch(() => {
        a.querySelector("pre").textContent = "Registro non ancora disponibile";
      });
  }
};
