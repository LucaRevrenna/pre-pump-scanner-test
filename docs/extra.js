const themes = {
  "Ice Blue": ["#e8f1fa", "#ffffff", "#17334f", "#2563a6"],
  "Silver Finance": ["#e7e9ed", "#ffffff", "#263342", "#475569"],
  "Soft Navy": ["#345777", "#456c90", "#ffffff", "#b9dcff"],
  "Pearl White": ["#faf9f5", "#ffffff", "#203044", "#174c80"],
  "Petrol Green": ["#dcece9", "#f5fbf9", "#173e3c", "#21766e"],
};
function theme(n) {
  save("theme", n);
  document.body.dataset.dark51 = String(n === "Soft Navy");
  themes[n].forEach((v, i) =>
    document.documentElement.style.setProperty(
      ["--bg", "--card", "--fg", "--accent"][i],
      v,
    ),
  );
}
theme(Object.hasOwn(themes, get("theme", "")) ? get("theme") : "Ice Blue");
function exportData(obj, name) {
  const file = file5(obj, name);
  download5(
    name === "config42"
      ? new File([file], "config42.json", { type: file.type })
      : file,
  );
}
function prompt422(obj, kind = "azienda") {
  const tasks = {
    azienda:
      "Analizza questa azienda, verifica quotazioni, catalizzatori, rischi e attendibilità delle probabilità.",
    storico:
      "Valuta l’algoritmo, la qualità dei segnali, i risultati storici e le possibili correzioni.",
    mancate:
      "Verifica i rialzi osservati, gli split e la copertura precedente; individua le cause delle eventuali opportunità realmente mancate.",
    portafogli:
      "Confronta i portafogli virtuali per rendimento, rischio, costi e qualità delle simulazioni.",
    strategia:
      "Analizza questa strategia virtuale, operazioni, rendimento, rischio e costi.",
    diagnostica:
      "Analizza la diagnostica dello scanner e proponi correzioni verificabili.",
  };
  return (
    "PRE-PUMP 5.0.1 — Giorno Zero " +
    (data.experiment?.started || "in attesa") +
    " — " +
    (tasks[kind] || tasks.azienda) +
    " Non inventare dati o probabilità. Distingui dati osservati e ipotesi.\n" +
    safeFile5(obj ?? null)
  );
}
function promptUrl422(t) {
  const u = "https://chatgpt.com/?q=" + encodeURIComponent(t);
  return u.length <= 7000 ? u : "https://chatgpt.com/";
}
async function copyPrompt422(obj, kind, button) {
  const t = prompt422(obj, kind);
  try {
    await navigator.clipboard.writeText(t);
    button.textContent = "Prompt copiato!";
    setTimeout(() => (button.textContent = "Copia prompt"), 2000);
  } catch (e) {
    const a = document.createElement("textarea");
    a.value = t;
    a.readOnly = true;
    a.style.cssText = "width:100%;min-height:180px";
    button.after(a);
    a.focus();
    a.select();
    alert("Copia manualmente il testo selezionato.");
  }
}
function shareData(obj, kind = "azienda") {
  const t = prompt422(obj, kind);
  window.open(promptUrl422(t), "_blank", "noopener,noreferrer");
  if (promptUrl422(t) === "https://chatgpt.com/")
    alert(
      "Prompt lungo: usa Copia prompt nello scanner e incollalo nella nuova scheda.",
    );
}
function shareButtons422(expr, kind, label) {
  return `<button data-click="shareSource" data-source="${esc(expr)}" data-kind="${esc(kind)}">${esc(label)}</button> <button data-click="copySource" data-source="${esc(expr)}" data-kind="${esc(kind)}">Copia prompt</button>`;
}

function companyDetail(r) {
  let c = r.comparison || {};
  return originalDetail(r)
    .replace(
      "<details ",
      () =>
        `<p>ISIN: ${esc(r.isin || "Non disponibile")} · ${esc(r.sector || "Settore non disponibile")}</p><button data-click="shareCompany" data-symbol="${esc(r.symbol)}">Analizza con ChatGPT</button> <button data-click="copyCompany" data-symbol="${esc(r.symbol)}">Copia prompt</button><details `,
    )
    .replace(
      "<h3>Intelligence</h3>",
      () =>
        `<h3>Intelligence</h3><p>Frequenze esplorative entro 10 sedute: +10% ${num(c.short?.up)}% · −10% ${num(c.short?.down)}%</p>${Object.entries(
          c.down || {},
        )
          .map(
            ([k, v]) =>
              `<p>−${esc(k)}% entro 90 sedute: ${v == null ? "Non stimabile" : num(v) + "%"}</p>`,
          )
          .join(
            "",
          )}<details><summary>ⓘ Significato indicatori</summary>RVOL: volume rispetto alla media. RSI: forza relativa del movimento, non probabilità. OBV: volume cumulato con segno. Compressione: rapporto tra dispersione dei prezzi a 10 e 20 sedute.</details>`,
    );
}
function report() {
  return {
    version: "5.0.1",
    history: data.history,
    benchmark52: data.benchmark52 ?? null,
    paper: data.paper,
    diagnostics: {
      deep: data.deep_status,
      intraday: data.intraday_status,
      errors: data.errors,
    },
    rows: data.rows,
  };
}
function stats() {
  let h = [
      ...new Map(data.history.map((x) => [x.isin || x.symbol, x])).values(),
    ],
    valid = h.filter((x) => !x.stale && Number.isFinite(x.performance));
  return `<article><h2>Statistiche storico</h2><p>${h.length} aziende distinte · ${valid.length} con dato disponibile · ${h.length - valid.length} mancanti / non aggiornate</p><table><tr><th>Soglia</th><th>Rialzo attuale</th><th>Ribasso attuale</th><th>Picco rilevato + / −</th></tr>${[10, 20, 30, 50].map((t) => `<tr><td>${t}%</td><td>${valid.filter((x) => x.performance >= t).length}</td><td>${valid.filter((x) => x.performance <= -t).length}</td><td>${h.filter((x) => x.peak >= t).length} / ${h.filter((x) => x.trough <= -t).length}</td></tr>`).join("")}</table><p>Soglie cumulative; picchi osservati, non necessariamente intraday. Ultima proposta per azienda.</p>${shareButtons422("report()", "storico", "Valuta algoritmo con ChatGPT")} <button data-click="downloadReport">Esporta report JSON</button></article>`;
}
function renderPortfoliosAndHistory(p) {
  if (p === "paper") {
    page = p;
    let b = data.paper?.books || {};
    $("main").innerHTML =
      "<h2>Investimenti virtuali</h2><p>Undici strategie automatiche (Post-Market sperimentale) indipendenti · parametri nella configurazione server · nessun denaro reale.</p>" +
      Object.entries(b)
        .map(
          ([k, v]) =>
            `<article><h3>Strategia ${esc(k)} · ${esc(ruleText5(k))}</h3><p>Valore ${num(v.value)} € · rendimento ${num((v.value / v.initial - 1) * 100)}%</p><p>Liquidità ${num(v.cash)} € · aperte ${Object.keys(v.open || {}).length} · concluse ${(v.closed || []).length}</p><details><summary>Operazioni</summary>${Object.entries(
              v.open || {},
            )
              .map(
                ([s, x]) =>
                  `<p>${esc(s)} · ${num(x.qty * x.last)} € · ${num(((x.qty * x.last) / x.cost - 1) * 100)}%</p>`,
              )
              .join(
                "",
              )}${(v.closed || []).map((x) => `<p>${esc(x.symbol)} · ${esc(x.reason)} · ${num(x.profit)} €</p>`).join("")}</details></article>`,
        )
        .join("") +
      (!Object.keys(b).length
        ? "<p>In attesa della prima scansione 5.0.1.</p>"
        : "") +
      '<button data-click="sharePortfolios">Analizza portafogli con ChatGPT</button> <button data-click="copyPortfolios">Copia prompt</button> <button data-click="exportStrategies">Esporta JSON</button><p>Prezzi a barre chiuse, costi e cambio stimati. Dati mancanti possono ritardare le uscite.</p>';
    return;
  }
  renderBase(p);
  if (p === "history") {
    $("main").insertAdjacentHTML("afterbegin", stats());
    let cards = $("main").querySelectorAll("article.history51");
    let h = [...data.history].sort((a, b) =>
      asc
        ? (a.performance ?? 0) - (b.performance ?? 0)
        : (b.performance ?? 0) - (a.performance ?? 0),
    );
    h.forEach((r, i) =>
      cards[i]?.insertAdjacentHTML(
        "beforeend",
        `<details><summary>Scheda e storico del segnale</summary>${detail(r.current_analysis || r)}<details><summary>Analisi originale e attuale</summary><p>Dalla prima esecuzione: ${num(r.executable_return)}% · Dal segnale: ${num(r.signal_return)}% · Dal prezzo tecnico: ${num(r.performance)}%</p><p>Prezzo iniziale: ${num(r.price,4)} ${esc(r.currency || "")} · Ultimo prezzo equivalente: ${num(r.latest,4)} ${esc(r.currency || "")}</p><button data-index="${data.history.indexOf(r)}" data-click="shareSignal">Analizza con ChatGPT</button> <button data-index="${data.history.indexOf(r)}" data-click="copySignal">Copia prompt</button>${originalDetail(r)}${r.current_analysis ? originalDetail(r.current_analysis) : "<p>Analisi attuale non disponibile</p>"}<button data-click="closeDetails">Chiudi</button></details></details>`,
      ),
    );
  }
  if (p === "history")
    $("main").querySelectorAll("[data-fav]").forEach(b => b.onclick = () => toggle(b.dataset.fav));
  if (p === "settings")
    $("main").insertAdjacentHTML(
      "afterbegin",
      `<article><h2>Tema grafico</h2><select data-change="changeTheme">${Object.keys(
        themes,
      )
        .map(
          (n) =>
            `<option ${n === get("theme", "Ice Blue") ? "selected" : ""}>${n}</option>`,
        )
        .join(
          "",
        )}</select><h2>Diagnostica</h2><p>Versione 5.0.1 · ultimo aggiornamento portafogli: ${shortDate5(data.paper?.updated)}</p><p>Errori portafogli: ${esc(data.paper?.errors?.length)}</p>${shareButtons422("report()", "diagnostica", "Condividi report")}</article>`,
    );
}
function csv42(rows, name) {
  let keys = [...new Set(rows.flatMap(Object.keys))];
  let cell = (v) =>
    '"' +
    String(typeof v === "object" ? JSON.stringify(v) : (v ?? ""))
      .replace(/^\s*[=+@-]/, "'$&")
      .replace(/"/g, '""') +
    '"';
  let a = document.createElement("a");
  a.href = URL.createObjectURL(
    new Blob(
      [
        keys.map(cell).join(",") +
          "\n" +
          rows.map((r) => keys.map((k) => cell(r[k])).join(",")).join("\n"),
      ],
      { type: "text/csv" },
    ),
  );
  a.download = name + ".csv";
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
function manual42() {
  let book = get("manual5-zero01", { cash: 20000, open: {}, closed: [] });
  let rows = data.rows.filter(
    (r) => r.classification_verified && r.currency === "EUR" && r.price > 0,
  );
  return `<article><h2>Portafoglio manuale locale</h2><p>Liquidità ${num(book.cash)} € · solo titoli quotati in EUR, ultimo prezzo disponibile, costi stimati. Non sincronizzato.</p><select id="manualSymbol">${rows.map((r) => `<option value="${esc(r.symbol)}">${esc(r.symbol)} · ${num(r.price)} €</option>`).join("")}</select><input id="manualStake" type="number" value="1000" min="1"><button data-click="buyManual">Acquisto virtuale</button>${Object.entries(
    book.open,
  )
    .map(
      ([s, p]) =>
        `<p>${esc(s)} · ${num(p.cost)} € <button data-s="${esc(s)}" data-click="sellManual">Vendi</button></p>`,
    )
    .join(
      "",
    )}<button data-click="exportManual">Esporta manuale</button></article>`;
}
function manualBuy42() {
  let b = get("manual5-zero01", { cash: 20000, open: {}, closed: [] }),
    r = manualQuote5($("manualSymbol").value),
    stake = Number($("manualStake").value);
  if (
    !r ||
    !Number.isFinite(stake) ||
    stake <= 0 ||
    stake > b.cash ||
    b.open[r.symbol]
  )
    return;
  let q = Math.floor((stake - 2.95) / (r.price * 1.002)),
    cost =
      q * r.price * 1.002 +
      Math.max(2.95, Math.min(19, q * r.price * 1.002 * 0.0019));
  if (q < 1 || cost > stake) return;
  b.cash -= cost;
  b.open[r.symbol] = {
    qty: q,
    peak: r.price,
    trough: r.price,
    last: r.price,
    cost,
    date: r.date,
    entry: r.price * 1.002,
    entry_fee: cost - q * r.price * 1.002,
    time: new Date().toISOString(),
    currency: "EUR",
  };
  save("manual5-zero01", b);
  show("paper");
}
function manualSell42(s) {
  let b = get("manual5-zero01", {}),
    p = b.open?.[s],
    r = manualQuote5(s);
  if (!p || !r || !(r.price > 0) || Date.parse(r.date) < Date.parse(p.date))
    return alert("Prezzo EUR recente non disponibile");
  let gross = p.qty * r.price * 0.998,
    net = gross - Math.max(2.95, Math.min(19, gross * 0.0019));
  b.cash += net;
  b.closed.push({
    ...p,
    symbol: s,
    net,
    profit: net - p.cost,
    peak: Math.max(p.peak ?? p.entry / 1.002, r.price),
    trough: Math.min(p.trough ?? p.entry / 1.002, r.price),
    last: r.price,
    dateExit: r.date,
    exit: r.price,
    exit_fee: gross - net,
    exit_time: new Date().toISOString(),
  });
  delete b.open[s];
  save("manual5-zero01", b);
  show("paper");
}
function renderMonitoring(p) {
  let m = data.monitor || {};
  if (p === "scan")
    $("main").insertAdjacentHTML(
      "beforeend",
      `<article><h2>Radar settoriale</h2><p>Mediana a 5 sedute dei titoli analizzati, non indice settoriale.</p>${(m.sectors || []).map((s) => `<p>${esc(s.name)} · ${num(s.median)}% (${esc(s.n)} titoli)</p>`).join("") || "In attesa di dati"}</article>`,
    );
  if (p === "history")
    $("main").insertAdjacentHTML(
      "afterbegin",
      `<article><h2>Opportunità mancate</h2><p>Rialzi ≥50% in 20 sedute osservati nella scansione generale; classificazione da verificare. Copertura: ${esc(m.covered)}</p>${
        Object.values(m.missed || {})
          .filter((x) => !x.prior_signal)
          .sort((a, b) => b.return - a.return)
          .slice(0, 10)
          .map(
            (x) =>
              `<p>${esc(x.name || x.symbol)} (${esc(x.symbol)}) · ${num(x.return)}% · ${esc(x.date)} · ${esc(x.isin || "ISIN n/d")}</p>`,
          )
          .join("") || "Nessun caso registrato"
      }${shareButtons422("data.monitor", "mancate", "Analizza opportunità mancate")}</article>`,
    );
  if (p === "paper")
    $("main").insertAdjacentHTML(
      "beforeend",
      manual42() +
        `<article><h2>Benchmark indicativi (20 sedute, USD)</h2>${Object.entries(
          m.benchmarks || {},
        )
          .map(
            ([s, x]) =>
              `<p>${esc(s)} · ${num(x.return_20)}% · ${esc(x.date)}</p>`,
          )
          .join(
            "",
          )}<p>SPY e URTH sono proxy ETF; non confrontabili direttamente con rendimenti EUR di durata diversa.</p><button data-click="exportCsv">Esporta operazioni CSV</button></article>`,
    );
  if (p === "settings")
    $("main").insertAdjacentHTML(
      "beforeend",
      `<article><h2>Report e backup</h2><a href="weekly-report.json" download>Ultimo report domenicale (dopo prima generazione)</a><p><button data-click="backup">Scarica backup dati</button> ${shareButtons422("data.monitor", "diagnostica", "Condividi diagnostica")}</p><p>Font <select data-change="changeFont"><option>15</option><option>18</option><option>21</option></select></p></article>`,
    );
}
function scoreDetail(r) {
  let a = data.monitor?.scores?.[r.symbol] || {};
  return companyDetail(r).replace(
    "<h3>Intelligence</h3>",
    () =>
      `<h3>Evoluzione punteggio</h3>${
        Object.entries(a)
          .slice(-15)
          .map(([d, x]) => `<p>${esc(d)} · ${num(x.score, 0)}/100</p>`)
          .join("") || "In attesa di osservazioni"
      }<h3>Intelligence</h3>`,
  );
}
document.body.style.fontSize = get("font42", "15") + "px";
function renderValidation(p) {
  if (p === "paper") {
    $("main").insertAdjacentHTML(
      "beforeend",
      `<article><h2>Confronto ingressi</h2><p>C: anticipato; G: breakout con RVOL intraday ≥3; H: breakout seguito da ritorno entro 3% sopra la resistenza. Predefiniti +30% / −10%. Le strategie G e H iniziano dalla prima esecuzione aggiornata.</p></article>`,
    );
    let cards = $("main").querySelectorAll("article h3");
    cards.forEach((x) => {
      if (x.textContent.includes("Strategia G")) x.textContent += " · Breakout";
      if (x.textContent.includes("Strategia H")) x.textContent += " · Pullback";
    });
  }
  if (p === "scan")
    $("main").insertAdjacentHTML(
      "beforeend",
      `<article><h2>Calendario catalizzatori</h2>${(data.catalysts || []).map((x) => `<p>${esc(x.date)} · ${esc(x.symbol)} · ${esc(x.type)} · ${esc(x.status)}</p>`).join("") || "Nessuna data disponibile; non significa assenza di eventi."}</article>`,
    );
  if (p === "settings") {
    $("main").insertAdjacentHTML(
      "beforeend",
      `<article><h2>Configurazione server</h2><p>Modifica i parametri, scarica config42.json e sostituiscilo nella radice GitHub. Nessun token nel browser pubblico. Il capitale iniziale vale per nuovi portafogli.</p>${Object.entries(
        data.paper?.config || {
          capital: 20000,
          stake: 1000,
          max_positions: 20,
          max_sessions: 90,
          entry_expiry_days: 14,
        },
      )
        .filter(([k, v]) => typeof v === "number")
        .map(
          ([k, v]) =>
            `<label>${esc(k)} <input type="number" min="1" id="cfg_${esc(k)}" value="${esc(v)}"></label><br>`,
        )
        .join(
          "",
        )}<button data-click="downloadConfig">Scarica configurazione</button><h2>Validazione cronologica</h2><div id="validation42">Caricamento…</div><a href="events42.json" download>Archivio eventi tecnici</a></article>`,
    );
    fetch("validation42.json", { cache: "no-store" })
      .then((r) => {
        if (!r.ok) throw Error();
        return r.json();
      })
      .then((v) => {
        let e = $("validation42");
        if (e)
          e.innerHTML = `Eventi ${esc(v.events)} · test ${esc(v.n)} · Brier ${num(v.brier)}<p>${esc(v.scope)}</p>`;
      })
      .catch(() => {
        let e = $("validation42");
        if (e) e.textContent = "In attesa della prima scansione";
      });
  }
}
function downloadConfig42() {
  let o = { ...data.paper?.config };
  for (let k of [
    "capital",
    "stake",
    "max_positions",
    "max_sessions",
    "entry_expiry_days",
  ]) {
    let v = Number($("cfg_" + k).value);
    if (!Number.isFinite(v) || v <= 0) return alert("Valore non valido");
    o[k] = v;
  }
  if (o.stake > o.capital) return alert("Importo superiore al capitale");
  exportData(o, "config42");
}
function intelligenceDetail(r) {
  let c = r.comparison || {};
  let html = scoreDetail(r);
  return html
    .replace(
      "<h3>Intelligence</h3>",
      () =>
        `<h3>Intelligence</h3><p>+10% prima di −10% entro 10 sedute (solo casi decisivi, esclusi pareggi): ${c.up_before_down == null ? "Non stimabile" : num(c.up_before_down) + "%"} · ${esc(c.decisive_n)} casi</p><p>Qualità dati: ${[r.price, r.rvol, r.rsi, r.compression, r.isin, r.sector].filter((x) => x != null).length}/6 campi disponibili. Non è affidabilità predittiva.</p>`,
    )
    .replace(
      "ISIN: " + esc(r.isin || "Non disponibile"),
      () =>
        "ISIN: " +
        esc(r.isin || "Non disponibile") +
        (r.isin
          ? ` <button data-isin="${esc(r.isin)}" data-click="copyIsin">Copia</button>`
          : ""),
    );
}
function renderSearch(p) {
  if (p === "scan" || p === "history" || p === "fav") {
    let m = $("main");
    m.insertAdjacentHTML(
      "afterbegin",
      '<article><label>Cerca nome, ticker o ISIN <input id="search42" type="search"></label><div id="results42"></div></article>',
    );
    $("search42").oninput = () => {
      let q = $("search42").value.trim().toLowerCase();
      for (const card of $("results42").querySelectorAll("[data-company-key]")) companyRows51.delete(card.dataset.companyKey);
      $("results42").innerHTML = q
        ? [
            ...new Map(
              [...data.history, ...data.rows].map((r) => [r.symbol, r]),
            ).values(),
          ]
            .filter((r) =>
              [r.symbol, r.name, r.isin].some((x) =>
                String(x || "")
                  .toLowerCase()
                  .includes(q),
              ),
            )
            .slice(0, 30)
            .map(detail)
            .join("")
        : "";
      $("results42")
        .querySelectorAll("[data-fav]")
        .forEach((b) => (b.onclick = () => toggle(b.dataset.fav)));
    };
  }
  if (p === "paper") {
    let b = data.paper?.books || {};
    $("main").insertAdjacentHTML(
      "afterbegin",
      `<article><h2>Confronto strategie</h2>${Object.entries(b)
        .sort((a, b) => b[1].value / b[1].initial - a[1].value / a[1].initial)
        .map(([k, v]) => {
          let peak = v.initial,
            dd = 0;
          for (let x of v.curve || []) {
            peak = Math.max(peak, x.value);
            dd = Math.min(dd, x.value / peak - 1);
          }
          return `<p>${esc(k)} · rendimento ${num((v.value / v.initial - 1) * 100)}% · drawdown ${num(dd * 100)}% · positive ${v.closed.filter((x) => x.profit > 0).length}/${v.closed.length}</p>`;
        })
        .join("")}</article>`,
    );
  }
}

function renderStrategies(p) {
  if (p === "scan") {
    let r = data.postmarket || {};
    $("main").insertAdjacentHTML(
      "beforeend",
      `<article><h2>Post-Market Radar sperimentale</h2><p>${shortDate5(r.updated)} · probabilità non stimabile</p>${(r.rows || []).map((x) => `<p>${esc(x.symbol)} · RVOL ${num(x.rvol)} · post-market ${x.post_return == null ? "n/d" : num(x.post_return) + "%"}</p>`).join("") || "Nessun segnale disponibile"}</article>`,
    );
  }
  if (p === "paper") {
    let b = data.paper?.books || {};
    $("main").insertAdjacentHTML(
      "beforeend",
      `<article><h2>Condivisione singola strategia</h2>${Object.keys(b)
        .map(
          (k) =>
            `<button data-click="shareStrategy" data-book="${esc(k)}">Condividi ${esc(k)}</button> <button data-click="copyStrategy" data-book="${esc(k)}">Copia prompt</button>`,
        )
        .join("")}</article>`,
    );
  }
  if (p === "settings") {
    $("main").insertAdjacentHTML(
      "beforeend",
      `<article><h2>Trailing stop per strategia</h2><p>Scarica il file e sostituiscilo nella radice GitHub. Vale per nuove operazioni.</p>${Object.keys(
        data.paper?.books || {
          A: 1,
          B: 1,
          C: 1,
          D: 1,
          E: 1,
          F: 1,
          G: 1,
          H: 1,
          I: 1,
          J: 1,
          K: 1,
        },
      )
        .map(
          (k) =>
            `<label>${esc(k)} · trailing % (0 = disattivato) <input id="trail_${esc(k)}" type="number" min="0" max="99" value="${Number(data.paper?.config?.strategies?.[k]?.trail ?? ({ F: 10, J: 15, K: 20 }[k] || 0))}"></label><br>`,
        )
        .join(
          "",
        )}<button data-click="downloadTrailing">Scarica configurazione trailing</button></article>`,
    );
  }
}
function freeConfig() {
  let o = {
    capital: 20000,
    stake: 1000,
    max_positions: 20,
    max_sessions: 90,
    entry_expiry_days: 14,
    ...data.paper?.config,
  };
  o.strategies = { ...o.strategies };
  for (let k of "ABCDEFGHIJK") {
    let e = $("trail_" + k);
    if (!e) continue;
    let v = Number(e.value);
    if (!Number.isFinite(v) || v < 0 || v >= 100)
      return alert("Trailing non valido");
    o.strategies[k] = { ...o.strategies[k], trail: v || null };
  }
  exportData(o, "config42");
}

function renderModels(p) {
  if (p === "scan")
    $("main").insertAdjacentHTML(
      "beforeend",
      `<article><h2>Machine learning sperimentale</h2><p>Stime di ricerca escluse dalle decisioni operative. Probabilità tecniche +10% / −10% entro 10 sedute, solo se il modello supera il riferimento nel test cronologico.</p>${data.rows
        .slice(0, 30)
        .map(
          (r) =>
            `<p>${esc(r.symbol)} · rialzo ${num(r.ml?.prob?.up)}% · ribasso ${num(r.ml?.prob?.down)}%</p>`,
        )
        .join("")}</article>`,
    );
}

function renderRules(p) {
  if (p === "settings") {
    let cfg = data.paper?.config || {};
    $("main").insertAdjacentHTML(
      "beforeend",
      `<article><h2>Parametri completi strategie</h2><p>0 disattiva il parametro. Il trailing sostituisce lo stop fisso. Esporta e carica config42.json su GitHub.</p>${[
        ..."ABCDEFGHIJK",
      ]
        .map((k, i) => {
          let r = {
            tp: [10, 20, 30, 50, 100, 0, 30, 30, 0, 0, 0][i],
            sl: [10, 10, 10, 10, 20, 0, 10, 10, 0, 0, 0][i],
            trail: { F: 10, J: 15, K: 20 }[k] || 0,
            ...cfg.strategies?.[k],
          };
          return `<p>${esc(k)} ${["tp", "sl", "trail"].map((x) => `<label>${x} <input type="number" id="rule_${esc(k)}_${x}" min="0" max="${x === "tp" ? 1000 : 99}" value="${Number(r[x] || 0)}"></label>`).join(" ")}</p>`;
        })
        .join(
          "",
        )}<button data-click="saveRules">Esporta configurazione completa</button></article>`,
    );
  }
}
function saveRules42() {
  let o = {
    capital: 20000,
    stake: 1000,
    max_positions: 20,
    max_sessions: 90,
    entry_expiry_days: 14,
    ...data.paper?.config,
    strategies: {},
  };
  for (let key of [
    "capital",
    "stake",
    "max_positions",
    "max_sessions",
    "entry_expiry_days",
  ])
    if ($("cfg_" + key)) o[key] = Number($("cfg_" + key).value);
  for (let k of "ABCDEFGHIJK") {
    o.strategies[k] = {};
    for (let x of ["tp", "sl", "trail"]) {
      let v = Number($("rule_" + k + "_" + x).value);
      if (!Number.isFinite(v) || v < 0 || v > (x === "tp" ? 1000 : 99))
        return alert("Parametro non valido");
      o.strategies[k][x] = v || null;
    }
  }
  exportData(o, "config42");
}

function detail(r) {
  return registeredDetail51(r, intelligenceDetail(r).replace(
    "<article>",
    () =>
      `<article><p>Ultimo prezzo giornaliero disponibile: ${num(r.latest_price)} (${esc(r.latest_price_date || "n/d")}); indicatori su chiusure precedenti.</p><p>${esc(r.signal_type || "")} ${esc((r.qualification_reasons || []).join(" · "))}</p>`,
  ));
}


