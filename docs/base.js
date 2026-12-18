let data = { rows: [], history: [], errors: [] },
  page = "scan",
  asc = true;
const $ = (id) => document.getElementById(id),
  esc = (x) =>
    String(x ?? "—").replace(
      /[&<>"']/g,
      (c) =>
        ({
          "&": "&amp;",
          "<": "&lt;",
          ">": "&gt;",
          '"': "&quot;",
          "'": "&#39;",
        })[c],
    ),
  num = (x, n = 2) => (x == null ? "—" : Number(x).toFixed(n)),
  get = (k, d) => {
    try {
      return JSON.parse(localStorage.getItem(k)) ?? d;
    } catch {
      return d;
    }
  },
  save = (k, v) => localStorage.setItem(k, JSON.stringify(v));
let fav = get("fav", []),
  verified = get("verified", []),
  filters = get("filters", { rv: 3, score: 60, only: false });
function toggle(s) {
  fav = fav.includes(s) ? fav.filter((x) => x !== s) : [...fav, s];
  save("fav", fav);
  show(page);
}
function dot(v, ok) {
  return v == null ? "⚪" : ok ? "🟢" : "🔴";
}
function gauge(v) {
  return `<svg viewBox="0 0 300 48" width="100%"><rect x="0" y="12" width="90" height="10" fill="#60a5fa"/><rect x="90" y="12" width="120" height="10" fill="#64748b"/><rect x="210" y="12" width="90" height="10" fill="#f87171"/>${v == null ? "" : `<path d="M${3 * v} 2 l-5 9 h10 Z" fill="currentColor"/>`}${[0, 30, 50, 70, 100].map((x) => `<text x="${Math.max(5, Math.min(290, x * 3))}" y="39" fill="white" font-size="11" text-anchor="middle">${x}</text>`).join("")}</svg>`;
}
function safeLink(value) {
  if (typeof value !== "string" || !value.startsWith("https://")) return false;
  try {
    const u = new URL(value);
    return u.protocol === "https:" && !u.username && !u.password;
  } catch {
    return false;
  }
}
function originalDetail(r) {
  return `<article><h2>${esc(r.symbol)} · ${num(r.score, 0)}/100</h2><small>${esc(r.name || r.symbol)} · ${esc(r.exchange || "Borsa da verificare")} ${r.classification_verified === false ? " · Tipo strumento da verificare" : ""}</small><p>Ultimo prezzo: ${num(r.price, 4)} ${esc(r.currency || "")}<br>Volume scambi (RVOL): ${dot(r.rvol, r.rvol >= 3)} ${num(r.rvol)}x<br>Variazione prezzo: ${dot(r.change, r.change >= -5 && r.change <= 12)} ${num(r.change)}%</p><small>Seduta ${esc(r.date)} · ${verified.includes(r.symbol) ? "Fineco verificato da te" : "Fineco da verificare"}</small>${data.intraday?.[r.symbol] ? `<p>Ultima barra oraria: ${num(data.intraday[r.symbol].price, 4)} · RVOL orario ${num(data.intraday[r.symbol].rvol_hour)}x · ${esc(data.intraday[r.symbol].timestamp)}</p>` : ""}<details ${location.hash.slice(1) === r.symbol ? "open" : ""}><summary>Analisi titolo</summary><p>Ingresso teorico: attendere chiusura sopra ${num(r.entry, 4)} con RVOL ≥ 3. Invalidazione sotto ${num(r.low, 4)}. Nessuna garanzia di esecuzione.</p><p>RSI ${dot(r.rsi, r.rsi >= 40 && r.rsi <= 70)} ${num(r.rsi)} ${gauge(r.rsi)}<br>OBV crescente: ${dot(r.obv, r.obv)} ${r.obv ? "sì" : "no"}<br>Compressione: ${dot(r.compression, r.compression < 0.8)} ${num(r.compression)}</p><h3>Intelligence</h3><p>Score tecnico: ${num(r.technical_score, 0)}/100 · Score composito sperimentale: ${num(r.score, 0)}/100</p><p>Analoghi tecnici di altre società: ${esc(r.comparison?.n)} eventi · ${esc(r.comparison?.companies)} aziende. Frequenze esplorative, non validate fuori campione.</p>${Object.entries(
    r.comparison?.prob || {},
  )
    .map(
      ([k, v]) =>
        `<p>+${esc(k)}% entro 90 sedute: ${v == null ? "Dati insufficienti" : num(v) + "%"} · ${r.comparison?.timing?.[k] == null ? "tempo non stimabile" : num(r.comparison.timing[k], 0) + " sedute (solo successi)"}</p>`,
    )
    .join(
      "",
    )}<h3>Notizie ultimi 7 giorni</h3><p>${esc(r.news?.status === "available" ? "Titoli associati da Yahoo, da verificare" : r.news?.status === "empty" ? "Nessuna notizia recente trovata" : "Fonte non disponibile o non consultata")}</p>${(r.news?.items || []).map((i) => `<p><b>${esc(i.label)}</b> · ${esc(i.title)}<br><small>${esc(i.source)} · ${esc(i.date)}</small> ${safeLink(i.url) ? `<a href="${esc(i.url)}" target="_blank" rel="noopener">Fonte</a>` : ""}</p>`).join("")}<small>Classificazione euristica in inglese e italiano, non conferma di eventi o rumors.</small><p>Eventi storici: ${esc(r.n)}. Frequenze entro ${esc(r.horizon || 20)} sedute dall'apertura successiva:</p>${Object.entries(
    r.prob || {},
  )
    .map(
      ([k, v]) =>
        `<p>+${esc(k)}%: ${v == null ? "Dati insufficienti" : num(v) + "% · " + (r.timing?.[k] == null ? "tempo non stimabile" : num(r.timing[k], 0) + " sedute")}</p>`,
    )
    .join(
      "",
    )}<p>Inizio movimento (+10%): ${r.onset_range ? r.onset_range.map((x) => num(x, 0)).join("–") + " sedute (intervallo storico)" : "Tempistica non stimabile"}</p><p>Tempo mediano al +50% (solo successi): ${r.days == null ? "Dati insufficienti" : num(r.days, 0) + " sedute"}</p><small>Backtest esplorativo, senza costi, slippage o validazione fuori campione. Non è una probabilità predittiva.</small><p><a href="${r.tradingview_symbol ? "https://www.tradingview.com/chart/?symbol=" + encodeURIComponent(r.tradingview_symbol) : "https://www.tradingview.com/symbols/?query=" + encodeURIComponent(r.symbol)}" target="_blank" rel="noopener">${r.tradingview_symbol ? "Apri grafico su TradingView" : "Cerca titolo su TradingView"}</a> · <a href="https://finance.yahoo.com/quote/${encodeURIComponent(r.symbol)}/" target="_blank">Notizie azienda</a> · <a href="https://finecobank.com/" target="_blank">Fineco</a></p><button type="button" class="close-analysis" data-click="closeAnalysis">▲ CHIUDI ANALISI</button></details><button data-fav="${esc(r.symbol)}">${fav.includes(r.symbol) ? "Rimuovi preferito" : "Salva preferito"}</button></article>`;
}
function renderBase(p) {
  page = p;
  let m = $("main");
  if (p === "history") {
    let h = [...data.history].sort((a, b) =>
      asc
        ? (a.performance ?? 0) - (b.performance ?? 0)
        : (b.performance ?? 0) - (a.performance ?? 0),
    );
    m.innerHTML =
      `<h2>Storico proposte</h2><p>${h.length} proposte · ${h.filter((x) => x.performance > 0).length} in rialzo</p><button id="sort">Ordine ${asc ? "crescente" : "decrescente"} %</button> <button id="csv">CSV</button>` +
      h
        .map(
          (r) =>
            `<article><strong>${esc(r.symbol)}</strong><br><small>${esc(r.name || "")}</small><p>Dalla prima esecuzione: ${num(r.executable_return)}% · Dal segnale: ${num(r.signal_return)}%<br>Variazione dal prezzo tecnico: <strong class="${r.performance > 0 ? "pos" : r.performance < 0 ? "neg" : ""}">${r.performance > 0 ? "+" : ""}${num(r.performance)}%</strong><br>Massimo rialzo rilevato: ${r.peak == null ? "—" : "+" + num(Math.max(0, r.peak)) + "%"}</p><p>Segnalazione: ${esc(r.proposed ? new Date(r.proposed).toLocaleString("it-IT") : r.date)}<br>Prezzo iniziale: ${num(r.price, 4)} ${esc(r.currency || "")}<br>Ultimo prezzo equivalente: ${num(r.latest, 4)} ${esc(r.currency || "")}</p><small>Ultima seduta disponibile: ${esc(r.latest_date)} · ${r.stale ? "dato non aggiornato" : esc(r.stage)} · massimo basato sui prezzi rilevati, non sul massimo intraday</small></article>`,
        )
        .join("");
    $("sort").onclick = () => {
      asc = !asc;
      show(p);
    };
    $("csv").onclick = () => {
      let a = document.createElement("a");
      a.href = URL.createObjectURL(
        new Blob(
          [
            "Ticker,Data,Prezzo iniziale,Rendimento %\n" +
              h
                .map((r) =>
                  [r.symbol, r.date, r.price, r.performance].join(","),
                )
                .join("\n"),
          ],
          { type: "text/csv" },
        ),
      );
      a.download = "storico.csv";
      a.click();
      URL.revokeObjectURL(a.href);
    };
    return;
  }
  if (p === "settings") {
    m.innerHTML = `<article><h2>Filtri visualizzazione</h2><p>RVOL minimo <input id="rv" type="number" min="3" value="${esc(filters.rv)}"></p><p>Score minimo <input id="sc" type="number" min="60" max="100" value="${esc(filters.score)}"></p><p>Ticker Fineco indicati da te, non verificati dal server (separati da virgola)</p><input id="vf" value="${esc(verified.join(","))}"><p><label><input id="only" type="checkbox" ${filters.only ? "checked" : ""}> Solo verificati</label></p><button id="save">Salva</button><p>I filtri locali non modificano le notifiche del server.</p><h2>Notifiche</h2><p>Installa ntfy su Android e iscriviti al topic privato casuale configurato su GitHub.</p><a href="https://ntfy.sh/">Apri ntfy</a></article>`;
    $("save").onclick = () => {
      filters = {
        rv: Math.max(3, +$("rv").value),
        score: Math.max(data.thresholds?.min_score ?? 60, +$("sc").value),
        only: $("only").checked,
      };
      verified = $("vf")
        .value.split(",")
        .map((x) => x.trim().toUpperCase());
      save("filters", filters);
      save("verified", verified);
      show("scan");
    };
    return;
  }
  let rows = data.rows.filter((r) =>
    p === "fav"
      ? fav.includes(r.symbol)
      : r.identity_version === 2 &&
        r.classification_verified === true &&
        r.qualified === true &&
        r.score >= filters.score &&
        r.rvol >= filters.rv &&
        (!filters.only || verified.includes(r.symbol)),
  );
  rows.sort((a, b) => b.score - a.score);
  let target = location.hash.slice(1);
  let linked = "";
  if (target) {
    let r =
      data.rows.find((x) => x.symbol === target) ||
      data.history
        .slice()
        .reverse()
        .find((x) => x.symbol === target);
    if (
      r &&
      r.identity_version === 2 &&
      r.classification_verified === true &&
      !rows.some((x) => x.symbol === target)
    )
      linked = "<h2>Titolo richiesto fuori classifica</h2>" + detail(r);
  }
  m.innerHTML =
    linked +
    `<h2>${p === "fav" ? "Preferiti" : "TOP 3 – Opportunità"}</h2>` +
    (rows.length
      ? p === "scan"
        ? rows.slice(0, 3).map(detail).join("") +
          (rows.length > 3
            ? "<details><summary>Altre opportunità</summary>" +
              rows.slice(3).map(detail).join("") +
              "</details>"
            : "")
        : rows.map(detail).join("")
      : "<p>Nessuna opportunità qualificata. I dati mancanti non vengono trasformati in previsioni.</p>") +
    `<details><summary>Errori dati (${data.errors.length})</summary>${data.errors.map(esc).join("<br>")}</details><details><summary>Strumenti esclusi (${(data.excluded || []).length})</summary>${(data.excluded || []).map(esc).join("<br>")}</details>`;
  if (p === "scan") {
    let watch = data.rows
      .filter(
        (r) => r.signal && !r.qualified && r.news?.status !== "not_scanned",
      )
      .slice(0, 10);
    m.insertAdjacentHTML(
      "beforeend",
      "<details><summary>Osservazione non qualificata (" +
        watch.length +
        ")</summary>" +
        watch.map(detail).join("") +
        "</details>",
    );
    let pumps = Object.entries(data.intraday || {})
      .filter(
        ([k, v]) =>
          v.identity_version === 2 &&
          v.classification_verified === true &&
          v.pump &&
          Date.now() - Date.parse(v.hourly_start || v.timestamp) < 10800000,
      )
      .sort((a, b) => b[1].rvol_hour - a[1].rvol_hour)
      .slice(0, 3);
    m.insertAdjacentHTML(
      "afterbegin",
      "<h2>⚡ PUMP IN CORSO · sperimentale</h2>" +
        (pumps.length
          ? pumps
              .map(
                ([k, v]) =>
                  `<article><b>${esc(k)}</b><p>Ultima barra oraria: +${num(v.change_hour)}% · RVOL ${num(v.rvol_hour)}x</p><small>${shortDate5(v.hourly_start || v.timestamp)} · non è una previsione</small></article>`,
              )
              .join("")
          : "<p>Nessun segnale recente.</p>"),
    );
  }
  m.querySelectorAll("[data-fav]").forEach(
    (b) => (b.onclick = () => toggle(b.dataset.fav)),
  );
}
async function load() {
  try {
    let r = await fetch("data.json", { cache: "no-store" });
    if (!r.ok) throw Error();
    const fresh = await r.json();
    if (
      fresh.experiment?.id !== "pre-pump-5.0-zero-01" ||
      !Array.isArray(fresh.rows) ||
      !Array.isArray(fresh.history)
    )
      throw Error();
    data = fresh;
    offline5 = r.headers.get("X-Offline") === "1";
    $("status").textContent = data.updated
      ? "Ultima scansione: " +
        shortDate5(data.updated) +
        " · " +
        (data.coverage ?? "in verifica") +
        " titoli con dati nelle ultime partizioni disponibili · " +
        data.rows.length +
        " analisi approfondite"
      : "In attesa della prima scansione";
    $("status").innerHTML =
      esc($("status").textContent) +
      "<br>Ultimo controllo intraday: " +
      esc(
        data.intraday_status?.updated
          ? shortDate5(data.intraday_status.updated)
          : "non registrato",
      ) +
      " · " +
      esc(data.intraday_status?.success ?? "—") +
      " titoli";
    show(page);
  } catch (e) {
    $("status").textContent = "Dati non disponibili; riprova.";
  }
}
window.onhashchange = () => show("scan");
if ("serviceWorker" in navigator) {
  const controlled = !!navigator.serviceWorker.controller;
  navigator.serviceWorker.addEventListener(
    "controllerchange",
    () => {
      if (controlled) location.reload();
    },
    { once: true },
  );
  navigator.serviceWorker.register("sw.js", { updateViaCache: "none" });
}
