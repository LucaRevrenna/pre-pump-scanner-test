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
    version: "5.0.1",
    data,
    manual: allBooks43().manual,
    localOptimizationNotes: get("optimization5-zero01", []),
    request:
      "Verifica qualità, copertura, falsi segnali, rendimenti e portafogli. Distingui dati mancanti e risultati osservati. Proponi modifiche con validazione cronologica fuori campione.",
  };
}
function renderMobile(p) {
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
                `<div class="share43"><h4>Portafoglio ${esc(k)}</h4>${shareButtons422(`data.paper.books['${esc(k)}']`, "strategia", "Condividi " + k)}</div>`,
            )
            .join("");
      }
    }
    main.insertAdjacentHTML(
      "afterbegin",
      `<article><h2>Confronto tutti i portafogli</h2><div class="share43">${shareButtons422("data.paper", "portafogli", "Analizza tutti")}</div><button data-click="exportStrategies">Esporta JSON</button></article>`,
    );
  }
  if (p === "scan" || p === "settings") {
    main.insertAdjacentHTML(
      "beforeend",
      `<article><h2>Ottimizza algoritmo</h2><div class="share43"></div><button data-click="exportAnalysis">Esporta dati completi</button><p>Per una chat esistente scarica il file e allegalo con + nella conversazione desiderata. La condivisione dipende dalle app disponibili.</p></article>`,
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
}
function renderOpportunities(p) {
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
        '<button data-click="exportMissed">Esporta JSON</button>';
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
          ...Object.entries(b.open || {}).map(([symbol, x]) => ({
            ...x,
            symbol,
          })),
          ...(b.closed || []),
        ]
          .map(
            (x) =>
              `<details><summary>${esc(x.symbol)} · ${x.exit_time ? "Conclusa" : "Aperta"} · ${num(x.exit_time ? x.profit : x.qty * x.last - x.cost)} €</summary><p>Ingresso ${shortDate5(x.time)} · costo ${num(x.cost)} € · quantità ${num(x.qty)}</p><p>Prezzo ingresso EUR ${num(x.entry)} · ultimo EUR ${num(x.last)} · aggiornato ${shortDate5(x.last_time)}</p><p>Regola ${esc(
                Object.entries(x.rule || {})
                  .map(([k, v]) => k + " " + (v ?? "—"))
                  .join(" · "),
              )} · massimo/minimo EUR ${num(x.peak)} / ${num(x.trough)}</p><p>${x.exit_time ? "Uscita " + shortDate5(x.exit_time) + " · " + esc(x.reason) + " · prezzo EUR " + num(x.exit) : "Rendimento non realizzato " + num(((x.qty * x.last) / x.cost - 1) * 100) + "%"}</p></details>`,
          )
          .join("");
    }
  }
}
function allBooks43() {
  return {
    automatic: data.paper,
    manual: get("manual5-zero01", { cash: 20000, open: {}, closed: [] }),
  };
}
function saveOptimization43() {
  const el = document.getElementById("optNote43");
  if (!el.value.trim()) return;
  const entries = get("optimization5-zero01", []);
  entries.push({
    time: new Date().toISOString(),
    version: "5.0.1",
    note: el.value,
    config: data.paper?.config,
    validation: data.validation,
  });
  localStorage.setItem("optimization5-zero01", JSON.stringify(entries));
  show(page);
}
function renderSharing(p) {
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
        '</div><button data-click="exportPortfolios">Esporta JSON</button>';
  }
  if (p === "settings") {
    const entries = get("optimization5-zero01", []);
    main.insertAdjacentHTML(
      "beforeend",
      '<article><h2>Storico ottimizzazioni (locale)</h2><textarea id="optNote43" placeholder="Modifica approvata e motivazione"></textarea><button data-click="saveNote">Registra</button><button data-click="exportNotes">Esporta storico</button><pre style="white-space:pre-wrap">' +
        esc(
          entries
            .map((x) => shortDate5(x.time) + " · " + (x.note || ""))
            .join("\n") || "Nessuna annotazione",
        ) +
        "</pre></article>",
    );
  }
}
function renderJournal(p) {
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
        a.querySelector("pre").textContent =
          x
            .map(
              (e) =>
                shortDate5(e.time) +
                " · versione " +
                (e.snapshot?.release || "—"),
            )
            .join("\n") || "Nessuna modifica";
      })
      .catch(() => {
        a.querySelector("pre").textContent = "Registro non ancora disponibile";
      });
  }
}
