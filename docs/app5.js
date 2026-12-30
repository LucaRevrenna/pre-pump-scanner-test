let offline5 = false;
const prompt5 =
  "Analizza il JSON PRE-PUMP 5.0.1 allegato. Confronta risultati netti e benchmark, copertura, falsi segnali, incertezza e anomalie. Proponi esperimenti fuori campione senza inventare dati.";
const shortDate5 = (t) =>
  t
    ? new Date(t).toLocaleString("it-IT", {
        timeZone: "Europe/Rome",
        day: "2-digit",
        month: "2-digit",
        year: "numeric",
        hour: "2-digit",
        minute: "2-digit",
      })
    : "n/d";
const age5 = (t) =>
  t
    ? Math.max(0, Math.floor((Date.now() - Date.parse(t)) / 60000)) + " min"
    : "n/d";
function manualQuote5(s) {
  const r = [
    ...(data.rows || []),
    ...(data.history || []),
    data.price_registry?.[s],
    data.intraday?.[s]
      ? { ...data.intraday[s], symbol: s, quote_time: data.intraday[s].end }
      : null,
  ]
    .filter(
      (x) =>
        x?.symbol === s &&
        data.experiment?.started &&
        Date.parse(x.quote_time) >= Date.parse(data.experiment.started) &&
        x.currency === "EUR" &&
        x.classification_verified &&
        !x.stale &&
        !x.split_blocked &&
        (x.latest ?? x.price) > 0,
    )
    .map((x) => ({
      symbol: s,
      price: x.latest ?? x.price,
      date: x.quote?.time || x.quote_time || x.latest_intraday_time || x.date,
    }))
    .sort((a, b) => Date.parse(b.date) - Date.parse(a.date))[0];
  if (
    !offline5 &&
    r &&
    Date.parse(r.date) <= Date.now() &&
    Date.now() - Date.parse(r.date) < 4 * 86400000
  )
    return r;
}
function safeFile5(obj, space = 2) {
  return JSON.stringify(
    obj,
    (k, v) =>
      /secret|password|token|topic|cookie|authorization|outbox|notification_guard|credential|api[_-]?key|private[_-]?key|webhook|sec_user_agent/i.test(
        k,
      )
        ? undefined
        : typeof v === "string"
          ? v
              .replace(/Bearer\s+\S+/gi, "[redacted]")
              .replace(
                /([?&](?:access_token|key|token|password)=)[^&\s]+/gi,
                "$1[redacted]",
              )
              .replace(/https?:\/\/ntfy\.sh\/\S+/gi, "[redacted]")
          : v,
    space,
  );
}
function download5(file) {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(file);
  a.download = file.name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 30000);
}
function file5(obj, name) {
  if (name !== "config42")
    obj = {
      ...(obj && typeof obj === "object" && !Array.isArray(obj)
        ? obj
        : { payload: obj }),
      experiment: data.experiment,
    };
  return new File(
    [safeFile5(obj ?? null, 0)],
    "PRE-PUMP-" + UI_VERSION + "-" +
      name +
      "-" +
      new Date().toISOString().replaceAll(":", "-") +
      ".json",
    { type: "application/json" },
  );
}
async function sendFile5(file) {
  if (navigator.canShare?.({ files: [file] })) {
    try {
      await navigator.share({ files: [file], title: file.name });
      return;
    } catch (e) {
      if (e.name === "AbortError") return;
    }
  }
  download5(file);
}
function button5(parent, text, action) {
  const b = document.createElement("button");
  b.textContent = text;
  b.onclick = action;
  parent.append(b);
  return b;
}
function exportButtons5(parent, name, obj) {
  button5(parent, "Scarica " + name, () => download5(file5(obj, name)));
  button5(parent, "Condividi " + name, () => sendFile5(file5(obj, name)));
}
function disclosure5(parent, title, obj) {
  const d = document.createElement("details"),
    s = document.createElement("summary");
  s.textContent = title;
  d.append(s);
  const pre = document.createElement("div");
  d.addEventListener("toggle", () => {
    if (d.open && !pre.childNodes.length) {
      function fields(parent, value) {
        if (!value || typeof value !== "object") {
          parent.textContent =
            typeof value === "string" && /^\d{4}-\d{2}-\d{2}T\d{2}:/.test(value)
              ? shortDate5(value)
              : String(value ?? "Non disponibile");
          return;
        }
        if (!Object.keys(value).length) {
          parent.textContent = "Nessun dato registrato";
          return;
        }
        for (const [key, item] of Object.entries(value)) {
          if (item && typeof item === "object") {
            disclosure5(parent, key, item);
            continue;
          }
          const p = document.createElement("p"),
            v = document.createElement("span");
          fields(v, item);
          p.append(key + " · ", v);
          parent.append(p);
        }
      }
      fields(pre, JSON.parse(safeFile5(obj ?? null)));
    }
  });
  d.append(pre);
  parent.append(d);
  return d;
}
function health5(m) {
  const h = data.deep_status || {},
    state = h.status || (h.success ? "archivio precedente" : "fallita");
  const at = h.last_success || (h.success ? h.updated : null);
  const card = document.createElement("article");
  card.className = "health5";
  const title = document.createElement("h2");
  title.textContent = (offline5 ? "OFFLINE · " : "") + "Scansione " + state;
  if (!at || offline5 || Date.now() - Date.parse(at) > 12 * 3600000)
    title.textContent += " · dati assenti o obsoleti";
  const exp = data.experiment || { days: 0, sessions: 0 };
  const heading = document.createElement("h2");
  heading.textContent = "Motore 5.0.1 · Giorno Zero";
  const info = document.createElement("p");
  info.textContent =
    (exp.started
      ? "Inizio sperimentazione " +
        shortDate5(exp.started) +
        " · Aggiornato " +
        shortDate5(exp.as_of || exp.started) +
        " (Roma)"
      : "In attesa di avvio") +
    " · Giorni trascorsi " +
    exp.days +
    " · Sedute NYSE concluse " +
    (exp.full_sessions ?? exp.sessions) +
    " complete · " +
    (exp.partial_sessions ?? 0) +
    " parziali" +
    " · Segnalazioni " +
    data.history.length +
    " · Post-market " +
    (data.postmarket?.generated ?? data.postmarket?.signals?.length ?? 0) +
    " · Risultati A–K dal Giorno Zero in Portafogli";
  if (!at && !h.status)
    title.textContent =
      (offline5 ? "OFFLINE · " : "") + "In attesa della prima scansione";
  card.append(heading, info, title);
  const c = data.coverage_detail,
    flags = data.automation;
  const status = (k) =>
    flags ? (flags[k] ? "abilitato" : "disabilitato") : "non rilevato";
  const it = data.intraday_status || {};
  for (const line of [
    "Tentativo " +
      shortDate5(h.last_attempt || h.updated) +
      " · Ultimo successo " +
      shortDate5(at) +
      " · Età " +
      age5(at),
    "GitHub · configurazione all’ultimo aggiornamento · scanner " +
      status("scans") +
      " · watchdog " +
      status("watchdog") +
      " · invio notifiche " +
      status("push") +
      " · Pages " +
      status("pages") +
      ". I filtri locali non modificano GitHub.",
    (it.details ? "Intraday 5 min · " : "Intraday · ") +
      (it.status || "storico 5.0 senza esito dettagliato") +
      " · " +
      (it.success ?? 0) +
      " su " +
      (it.attempted ?? 0) +
      (it.details ? " · analisi orarie riuscite " + it.hourly_success : ""),
    c
      ? "Copertura reale del ciclo corrente (non intero universo) · " +
        c.covered +
        " su " +
        c.total +
        " · senza dati " +
        c.remaining +
        " · nelle partizioni ancora da visitare " +
        c.unvisited_partitions_symbols +
        " · senza dati nelle partizioni visitate " +
        c.uncovered_visited +
        " · tentativi " +
        c.attempted +
        " · approfondite visibili " +
        c.deep_visible
      : "Copertura in attesa",
    "Finestra teorica (Roma, esecuzione non garantita) " +
      shortDate5(data.next_scan) +
      (Date.parse(data.next_scan) < Date.now()
        ? " · orario previsto superato"
        : ""),
    "Analizzati " +
      (h.success ?? 0) +
      " / " +
      (h.attempted ?? 0) +
      " · " +
      num(h.success_rate ?? (100 * (h.success || 0)) / (h.attempted || 1)) +
      "% · Errori " +
      (h.errors ?? 0),
    "Stime sperimentali. Le frequenze storiche non misurano il profitto netto.",
    "Qualificati " +
      data.rows.filter((x) => x.qualified).length +
      " · Minimo operativo " +
      (data.thresholds?.min_score ?? 60) +
      " · Filtro locale " +
      filters.score,
  ]) {
    const p = document.createElement("p");
    p.textContent = line;
    card.append(p);
  }
  const breakdown = document.createElement("details");
  const label = document.createElement("summary");
  label.textContent = "Sedute, età delle quotazioni ed esiti intraday";
  breakdown.append(label);
  for (const text of [
    ...Object.entries(it.details || {}).map(
      ([k, v]) =>
        k +
        " · " +
        (v.market || "mercato non rilevato") +
        " · " +
        v.status +
        " · " +
        (v.reason || v.error || shortDate5(v.end)) +
        " · oraria " +
        (v.hourly || "—"),
    ),
    ...Object.entries(c?.markets || {}).map(
      ([k, v]) =>
        k +
        " · " +
        v.count +
        " titoli · età da " +
        age5(v.latest) +
        " a " +
        age5(v.oldest),
    ),
  ]) {
    const p = document.createElement("p");
    p.textContent = text;
    breakdown.append(p);
  }
  if (breakdown.children.length > 1) card.append(breakdown);
  const diag = {
    broad: data.broad_status,
    deep: h,
    intraday: data.intraday_status,
    paper: data.paper?.errors,
    coverage: data.coverage,
    windows: data.windows,
    errors: data.errors,
  };
  exportButtons5(
    disclosure5(card, "Diagnostica e motivazioni", diag),
    "diagnostica",
    diag,
  );
  if (h.incomplete_broad)
    card.append("Scansione generale incompleta, recupero previsto.");
  const ages = data.rows.map((r) => ({
    symbol: r.symbol,
    age: age5(r.quote?.time || r.quote_time),
    market: r.exchange,
    source: r.quote?.source,
    signals: r.experimental_features,
  }));
  if (ages.length)
    disclosure5(card, "Età delle quotazioni e indicatori sperimentali", ages);
  if (data.secondary?.length)
    card.append("Qualificati secondari · " + data.secondary.join(", "));
  const advanced = document.createElement("details");
  advanced.className = "diagnostics51";
  const advancedTitle = document.createElement("summary");
  advancedTitle.textContent = "Diagnostica avanzata";
  advanced.append(advancedTitle, ...Array.from(card.childNodes));
  const statusLine = document.createElement("p");
  statusLine.className = "automation51";
  statusLine.textContent = offline5 ? "OFFLINE · dati salvati" :
    flags?.scans === true ? "Scansioni automatiche abilitate" :
    flags?.scans === false ? "Scansioni automatiche disattivate" : "Stato automazioni non rilevato";
  statusLine.classList.toggle("running51", !offline5 && flags?.scans === true);
  const updated = document.createElement("small");
  const needsCheck = !at || offline5 || Date.now() - Date.parse(at) > 12 * 3600000;
  updated.textContent = !exp.started ? "In attesa di avvio" :
    "Ultima scansione: " + shortDate5(at) + (needsCheck ? " · dati da verificare" : "");
  const totals = document.createElement("div");
  totals.className = "dashboard51";
  const coverage = Number.isFinite(c?.covered) ? c.covered :
    Number.isFinite(data.coverage) ? data.coverage : null;
  for (const [label, value] of [
    ["Titoli con dati", coverage == null ? "—" : coverage.toLocaleString("it-IT")],
    ["Opportunità qualificate", data.rows.filter(r => r.qualified === true).length],
  ]) {
    const box = document.createElement("div");
    const small = document.createElement("small");
    small.textContent = label;
    const strong = document.createElement("strong");
    strong.textContent = value;
    box.append(small, strong);
    totals.append(box);
  }
  card.append(statusLine, updated, totals);
  if (state !== "normale" && at && exp.started) {
    const note = document.createElement("small");
    note.textContent = "Ultima scansione " + state + " · alcuni dati potrebbero mancare.";
    card.append(note);
  }
  card.append(advanced);
  m.prepend(card);
}
function show(p) {
  companyRows51.clear();
  const min = data.thresholds?.min_score ?? 60;
  if (!get("filterVersion5", false)) {
    if (filters.score === 65 && !filters.only && filters.rv === 3)
      filters.score = min;
    save("filters", filters);
    save("filterVersion5", true);
  }
  filters.score = Math.max(min, Number(filters.score) || min);
  filters.rv = Math.max(data.thresholds?.rvol ?? 3, Number(filters.rv) || 3);
  for (const render of [
    renderPortfoliosAndHistory,
    renderMonitoring,
    renderValidation,
    renderSearch,
    renderStrategies,
    renderModels,
    renderRules,
    renderMobile,
    renderOpportunities,
    renderSharing,
    renderJournal,
  ])
    render(p);
  const m = $("main");
  if (p === "scan") health5(m);
  if (p === "settings") {
    $("sc").min = min;
    button5(m, "Ripristina valori predefiniti nel file", () =>
      download5(
        file5(
          {
            capital: 20000,
            stake: 1000,
            max_positions: 20,
            max_sessions: 90,
            entry_expiry_days: 14,
          },
          "config42",
        ),
      ),
    );
    exportButtons5(
      disclosure5(
        m,
        "Configurazione applicata sul server",
        data.algorithm_config || data.paper?.config,
      ),
      "preferiti per variabile FAVORITES",
      fav,
    );
  }
  if (p === "history" || p === "scan") {
    const d = disclosure5(m, "Esportazioni per titolo e segnalazione", {});
    for (const r of p === "history" ? data.history : data.rows) {
      const item = disclosure5(
        d,
        r.symbol +
          " · " +
          (r.proposed || r.date) +
          " · ritorno prima esecuzione " +
          num(r.executable_return) +
          "%",
        r,
      );
      exportButtons5(item, r.symbol, r);
    }
    if (p === "history") {
      exportButtons5(m, "storico", data.history);
      exportButtons5(m, "opportunità", data.monitor?.missed_archive);
      disclosure5(
        m,
        "Statistiche e risultati sperimentali",
        data.monitor?.research,
      );
    }
  }
  if (p === "paper") {
    if (localStorage.getItem("manual5-zero01") === null) {
      const input = document.createElement("input");
      input.type = "file";
      input.accept = ".json";
      input.addEventListener("change", async () => {
        if (!input.files.length) return;
        try {
          restoreManual5(await input.files[0].text());
          show("paper");
        } catch (e) {
          alert("Ripristino annullato: " + e.message);
        }
      });
      button5(m, "Ripristina manuale da JSON", () => input.click());
    }
    const books = data.paper?.books || {};
    const logs = document.createElement("details");
    const summary = document.createElement("summary");
    summary.textContent = "Registri dettagliati dei portafogli";
    logs.append(summary);
    m.append(logs);
    for (const k of "ABCDEFGHIJK") {
      const b = books[k],
        d = document.createElement("details"),
        s = document.createElement("summary");
      s.textContent = "Registro " + k;
      d.append(s);
      logs.append(d);
      if (!b?.open || !Array.isArray(b.closed)) {
        d.append("Dati non disponibili");
        continue;
      }
      const entries = [
        ...Object.entries(b.open).map(([symbol, x]) => ({ ...x, symbol })),
        ...b.closed,
      ];
      const wait = Object.values(data.paper?.waiting?.[k] || {});
      if (!entries.length) d.append("Nessuna operazione registrata");
      for (const w of wait) {
        const p = document.createElement("p");
        p.textContent =
          w.symbol +
          " · in attesa di " +
          w.stage +
          " dal " +
          shortDate5(w.proposed);
        d.append(p);
      }
      if (entries.length) {
        const wrap = document.createElement("div");
        wrap.style.overflowX = "auto";
        const table = document.createElement("table");
        wrap.append(table);
        d.append(wrap);
        function row(values, header = false) {
          const tr = table.insertRow();
          for (const value of values) {
            const td = document.createElement(header ? "th" : "td");
            td.textContent = value;
            tr.append(td);
          }
        }
        row(
          [
            "Titolo",
            "Ingresso",
            "Quantità",
            "Prezzo €",
            "Costo €",
            "Uscita",
            "Esito",
            "Netto €",
            "Commissioni €",
          ],
          true,
        );
        for (const x of entries) {
          const value = x.qty * x.last;
          const net =
            x.net ??
            value * 0.998 -
              Math.min(19, Math.max(2.95, value * 0.998 * 0.0019));
          row([
            x.symbol,
            shortDate5(x.time),
            x.qty,
            num(x.entry),
            num(x.cost),
            shortDate5(x.exit_time),
            x.reason || "Aperta · stima",
            num(x.profit ?? net - x.cost),
            num((x.entry_fee || 0) + (x.exit_fee || 0)),
          ]);
        }
      }
      exportButtons5(d, k, b);
    }
    exportButtons5(m, "portafogli", allBooks43());
  }
  for (const a of m.querySelectorAll("article")) {
    const h = a.querySelector("h2")?.textContent;
    if (h === "Ottimizza algoritmo") {
      if (data.validation)
        disclosure5(a, "Validazioni temporali sperimentali", data.validation);
      const build = () =>
        file5(
          {
            ...optimization43(),
            version: "5.0.1",
            interfaceVersion: UI_VERSION,
            benchmark52: data.benchmark52 ?? null,
            missedDaily54: data.monitor?.missed54 ?? null,
            top30: data.monitor?.top30 ?? null,
            near561: data.monitor?.near561 ?? null,
            recovery55: data.recovery55 ?? null,
            configuration: data.algorithm_config || data.paper?.config,
            thresholds: data.thresholds || {
              min_score: 60,
              rvol: 3,
              technical: 0.5,
              news: 0.8,
              analogues: 0.3,
            },
            selection: data.selection ?? null,
            schema: "pre-pump.analysis/5.0.1",
            exportedAt: new Date().toISOString(),
            experimental: true,
            signals: data.history.map(({ current_analysis, ...original }) => ({
              original: original.original_analysis ?? original,
              current: current_analysis ?? null,
            })),
            rejected: data.rejected ?? {},
            opportunities:
              data.monitor?.missed_archive ?? data.monitor?.missed ?? {},
            research: data.monitor?.research ?? null,
            optimizations: data.optimization_history ?? [],
            mlAudit: data.ml_audit ?? null,
            diagnostics: {
              coverageDetail: data.coverage_detail ?? null,
              automation: data.automation ?? null,
              deep: data.deep_status ?? null,
              intraday: data.intraday_status ?? null,
              broad: data.broad_status ?? null,
              coverage: data.coverage ?? null,
              errors: data.errors ?? [],
              jobs: data.job_errors ?? [],
            },
            costs: {
              aggregateSpreadSlippagePerSide: 0.002,
              commission: 0.0019,
              minEUR: 2.95,
              maxEUR: 19,
            },
            trades: trades5(allBooks43()),
            validation: data.validation || null,
            books: allBooks43(),
          },
          "analisi",
        );
      button5(a.querySelector(".share43"), "Ottimizza algoritmo", () =>
        sendFile5(build()),
      );
      button5(a, "Scarica file per ChatGPT", () => download5(build()));
      if (typeof CompressionStream !== "undefined") {
        button5(a, "Scarica archivio completo compresso", async () => {
          const file = build();
          const stream = file
            .stream()
            .pipeThrough(new CompressionStream("gzip"));
          const compressed = await new Response(stream).blob();
          download5(
            new File([compressed], file.name + ".gz", {
              type: "application/gzip",
            }),
          );
        });
      }
      button5(a, "Condividi file", () => sendFile5(build()));
      button5(a, "Copia prompt breve", async () => {
        try {
          await navigator.clipboard.writeText(prompt5);
        } catch {
          prompt("Copia il prompt", prompt5);
        }
      });
      button5(a, "Apri ChatGPT in una nuova scheda", () =>
        window.open("https://chatgpt.com/", "_blank", "noopener,noreferrer"),
      );
      button5(a, "Report settimanale", async () => {
        try {
          const r = await fetch("weekly-report.json");
          if (!r.ok) throw Error();
          const report = await r.json();
          if (
            !data.experiment.started ||
            report.experiment?.started !== data.experiment.started ||
            report.experiment.id !== data.experiment.id
          )
            throw Error();
          download5(file5(report, "settimanale"));
        } catch {
          alert("Report non disponibile");
        }
      });
    }
    if (
      [
        "Opportunità mancate",
        "Analisi opportunità",
        "Statistiche storico",
      ].includes(h)
    ) {
      const d = document.createElement("details"),
        summary = document.createElement("summary");
      summary.textContent = h;
      d.append(summary);
      a.before(d);
      d.append(a);
    }
  }
  renderMissed54(p, m);
  renderTop30(p, m);
  simplifyPage51(p, m);
  renderBenchmark52(p, m);
  renderRecovery55(p, m);
  renderNear561(p, m);
}
const style5 = document.createElement("style");
style5.textContent =
  "*{box-sizing:border-box}body{overflow-wrap:anywhere}pre{white-space:pre-wrap;overflow-wrap:anywhere}article,details,button,input,select,textarea,svg{max-width:100%}button{margin:3px;min-height:44px}summary{cursor:pointer;padding:12px 0;font-weight:600}details{overflow:auto}article.health5{border-left:5px solid var(--accent)}@media(max-width:600px){body{padding:10px}h1{font-size:1.35rem}nav{display:grid;grid-template-columns:1fr 1fr}nav button{margin:0}.share43{grid-template-columns:1fr}article{padding:10px}table{font-size:12px}}";
document.head.append(style5);
function ruleText5(k) {
  const i = "ABCDEFGHIJK".indexOf(k);
  const r = {
    tp: [10, 20, 30, 50, 100, null, 30, 30, null, null, null][i],
    sl: k === "E" ? 20 : k === "I" ? null : 10,
    trail: { F: 10, J: 15, K: 20 }[k],
    ...data.paper?.config?.strategies?.[k],
  };
  return (
    (k === "I" ? "Post-market · " : "") +
    (r.tp ? "TP " + r.tp + "% · " : "") +
    (r.trail
      ? "Trailing " + r.trail + "%"
      : r.sl
        ? "SL " + r.sl + "%"
        : "Uscita a seduta successiva")
  );
}

function trades5(books) {
  const trades = [];
  for (const [strategy, book] of Object.entries({
    ...books.automatic?.books,
    manual: books.manual,
  })) {
    for (const [symbol, p] of [
      ...Object.entries(book.open || {}),
      ...(book.closed || []).map((x) => [x.symbol, x]),
    ]) {
      const price =
        p.exit ??
        (strategy === "manual" ? manualQuote5(symbol)?.price : p.last);
      const value = price > 0 ? p.qty * price : null;
      const net =
        p.net ??
        (value === null
          ? null
          : value * 0.998 -
            Math.min(19, Math.max(2.95, value * 0.998 * 0.0019)));
      trades.push({
        strategy,
        symbol,
        entry: p.entry,
        exit: p.exit ?? null,
        quantity: p.qty,
        cost: p.cost,
        entryFee: p.entry_fee ?? null,
        exitFee: p.exit_fee ?? null,
        peak: p.peak ?? null,
        trough: p.trough ?? null,
        postSaleMax: p.post_sale_max ?? null,
        value,
        netEUR: net === null ? null : net - p.cost,
        netPct: net === null ? null : 100 * (net / p.cost - 1),
        grossEUR:
          p.gross_profit ??
          (value === null ? null : value - (p.qty * p.entry) / 1.002),
        estimated: p.net == null,
        reliability: p.reliability ?? p.status ?? null,
      });
    }
  }
  return trades;
}

// Restoration is local only, and never replaces an existing portfolio.
function restoreManual5(raw) {
  if (localStorage.getItem("manual5-zero01") !== null)
    throw Error("Portafoglio già presente");
  const b = JSON.parse(raw);
  if (
    !data.experiment.started ||
    b?.experiment?.id !== data.experiment.id ||
    b.experiment.started !== data.experiment.started
  )
    throw Error("Backup estraneo al Giorno Zero");
  delete b.experiment;
  if (
    !b ||
    !Number.isFinite(b.cash) ||
    b.cash < 0 ||
    !b.open ||
    Array.isArray(b.open) ||
    typeof b.open !== "object" ||
    !Array.isArray(b.closed)
  )
    throw Error("Backup non valido");
  for (const [s, x] of [
    ...Object.entries(b.open),
    ...b.closed.map((t) => [t.symbol, t]),
  ]) {
    if (
      !/^[A-Z0-9][A-Z0-9.-]{0,20}$/.test(s) ||
      ![x.cost, x.qty].every((n) => Number.isFinite(n) && n > 0)
    )
      throw Error("Operazione non valida");
  }
  save("manual5-zero01", b);
}


// Interface 5.4, daily opportunity audit, portfolio charts and benchmark research. Signal algorithm and export schema stay 5.0.1.
const UI_VERSION = "5.6.1";
const positive51 = (x) => typeof x === "number" && Number.isFinite(x) && x > 0;
const probabilityValue51 = (x) =>
  typeof x === "number" && Number.isFinite(x) && x >= 0 && x <= 100;
const percent51 = (x) =>
  typeof x === "number" && Number.isFinite(x)
    ? (x > 0 ? "+" : "") + x.toLocaleString("it-IT", { maximumFractionDigits: 2 }) + "%"
    : "—";
const plainPercent51 = (x) =>
  probabilityValue51(x) ? x.toLocaleString("it-IT", { maximumFractionDigits: 1 }) + "%" : "n/d";
const price51 = (x, currency) =>
  positive51(x)
    ? x.toLocaleString("it-IT", { minimumFractionDigits: 2, maximumFractionDigits: x < .01 ? 6 : x < 1 ? 4 : 2 }) + " " + (currency || "")
    : "Non disponibile";

function currentQuote51(r) {
  const intraday = data.intraday?.[r.symbol];
  const q = [];
  const add = (value, at, source) => {
    const ts = Date.parse(at);
    if (positive51(value) && Number.isFinite(ts) && ts <= Date.now() + 60000)
      q.push({ value, at, ts, source });
  };
  if (intraday?.closed === true && !intraday.stale && !intraday.split_blocked &&
      intraday.currency === r.currency && intraday.classification_verified === true)
    add(intraday.price, intraday.end, "Intraday");
  if (r.price_source === "intraday")
    add(r.latest, r.latest_intraday_time || r.quote?.time, "Intraday");
  else if (r.latest_date)
    add(r.latest, r.latest_date, "Ultimo prezzo registrato");
  const dailyAt = (date) => typeof r.quote_time === "string" && typeof date === "string" &&
    r.quote_time.slice(0,10) === date.slice(0,10) ? r.quote_time : date || r.quote_time;
  add(r.latest_price, dailyAt(r.latest_price_date), "Chiusura giornaliera");
  add(r.price, dailyAt(r.date), "Chiusura giornaliera");
  return q.sort((a, b) => b.ts - a.ts)[0] || null;
}

// Controlled Italian sector labels; the actual provider business summary is
// separately available in its original language. No generated corporate facts.
const industries51 = {
  "Information Technology Services": "Servizi informatici e digitali per altre imprese",
  "Infrastructure Operations": "Gestione di infrastrutture",
  "Software - Infrastructure": "Software per infrastrutture informatiche",
  "Software - Application": "Sviluppo di applicazioni software",
  "Biotechnology": "Ricerca e sviluppo nel campo delle biotecnologie",
  "Drug Manufacturers - Specialty & Generic": "Produzione di farmaci specializzati e generici",
  "Medical Devices": "Dispositivi e tecnologie per il settore medico",
  "Medical Instruments & Supplies": "Strumenti e forniture per il settore medico",
  "Semiconductors": "Progettazione o produzione di semiconduttori",
  "Semiconductor Equipment & Materials": "Materiali e strumenti per la produzione di semiconduttori",
  "Insurance Brokers": "Intermediazione assicurativa",
  "Consulting Services": "Servizi di consulenza per le imprese",
  "Aerospace & Defense": "Industria aerospaziale e difesa",
  "Specialty Industrial Machinery": "Macchinari industriali specializzati",
  "Electrical Equipment & Parts": "Apparecchiature e componenti elettrici",
  "Solar": "Tecnologie per l'energia solare",
  "Uranium": "Settore dell'uranio",
  "Other Industrial Metals & Mining": "Estrazione e lavorazione di metalli industriali",
  "Gold": "Industria dell'oro",
  "Silver": "Industria dell'argento",
  "Copper": "Industria del rame",
  "Oil & Gas E&P": "Esplorazione e produzione di petrolio e gas",
  "Auto Manufacturers": "Produzione di autoveicoli",
  "Internet Content & Information": "Contenuti e servizi informativi online",
  "Capital Markets": "Servizi e attività nei mercati finanziari",
  "Banks - Regional": "Servizi bancari regionali",
  "Communication Equipment": "Apparecchiature per le telecomunicazioni",
  "Entertainment": "Intrattenimento e contenuti",
  "Computer Hardware": "Hardware informatico",
  "Telecom Services": "Servizi di telecomunicazione",
  "Electronic Components": "Componenti elettronici",
  "Consumer Electronics": "Elettronica di consumo",
  "Business Equipment & Supplies": "Attrezzature e forniture per aziende",
  "Real Estate Services": "Servizi immobiliari",
  "REIT - Specialty": "Investimenti in immobili specializzati",
  "Specialty Business Services": "Servizi specializzati alle imprese",
  "Health Information Services": "Servizi informativi per il settore sanitario",
  "Packaged Foods": "Produzione o commercializzazione di alimenti confezionati",
  "Restaurants": "Ristorazione",
};
const sectors51 = {
  Technology: "Tecnologia", Healthcare: "Salute e scienze della vita",
  Industrials: "Industria", "Financial Services": "Servizi finanziari",
  Energy: "Energia", "Basic Materials": "Materie prime",
  "Consumer Cyclical": "Beni e servizi di consumo ciclici",
  "Consumer Defensive": "Beni di consumo essenziali",
  "Communication Services": "Comunicazioni", Utilities: "Servizi di pubblica utilità",
  "Real Estate": "Immobiliare",
};
// Direct terms present in the business summary, not inferred financial advice.
const topicTerms51 = [
  [/\boutsourcing\b/i, "servizi esternalizzati"],
  [/\bcustomer (support|service|experience)\b/i, "assistenza e servizi ai clienti"],
  [/\bartificial intelligence\b/i, "intelligenza artificiale"],
  [/\bdata annotation\b/i, "annotazione dei dati"],
  [/\bparking\b/i, "parcheggi"],
  [/\bcryopreservat(?:ion|ive)\b/i, "crioconservazione"],
  [/\bcell therap(?:y|ies)\b/i, "terapie cellulari"],
  [/\bclinical trials?\b/i, "studi clinici"],
  [/\bsemiconductors?\b/i, "semiconduttori"],
  [/\bcloud computing\b/i, "servizi cloud"],
  [/\bcybersecurity\b/i, "sicurezza informatica"],
  [/\b(?:battery|batteries)\b/i, "batterie"],
  [/\bsolar (energy|power|panels?)\b/i, "energia solare"],
  [/\burgent care\b/i, "assistenza ambulatoriale urgente"],
  [/\binsurance\b/i, "assicurazioni"],
  [/\bmining\b/i, "attività mineraria"],
  [/\brobotics\b/i, "robotica"],
];
function profile51(r) {
  const raw = r.company_profile || {};
  const topic = typeof raw.business_summary === "string" ? raw.business_summary : "";
  const areas = topicTerms51.filter(([pattern]) => pattern.test(topic)).map(([, label]) => label);
  const description = Object.hasOwn(industries51, r.industry) ? industries51[r.industry] : null;
  const sector = Object.hasOwn(sectors51, r.sector) ? sectors51[r.sector] : r.sector;
  const link = "https://finance.yahoo.com/quote/" + encodeURIComponent(r.symbol) + "/profile/";
  const stamp = positive51(raw.observed_at) ? shortDate5(raw.observed_at * 1000) : "n/d";
  return `<section class="section51"><h3>Di cosa si occupa</h3>
    <p>${esc(description || (sector ? "Settore: " + sector : "Attività non ancora disponibile"))}.${!description && r.industry ? " Classificazione: " + esc(r.industry) + "." : ""}</p>
    ${areas.length ? "<p><strong>Ambiti citati nel profilo:</strong> " + esc(areas.join(", ")) + ".</p>" : ""}
    ${topic ? `<details><summary>Descrizione originale (estratto)</summary><p>${esc(topic)}</p><small>Fonte Yahoo Finance · acquisito ${esc(stamp)}</small></details>` : '<small>Descrizione dettagliata non ancora acquisita; il settore non descrive necessariamente tutti i prodotti.</small>'}
    <p><a href="${esc(link)}" target="_blank" rel="noopener noreferrer">Profilo e attività su Yahoo Finance</a></p></section>`;
}
function analyst51(r, quote) {
  const profile = r.company_profile || {};
  const t = profile.analyst_targets;
  const at = profile.observed_at;
  const ageDays = positive51(at) ? (Date.now() - at * 1000) / 86400000 : Infinity;
  const valid = t && [t.low, t.mean, t.high, t.count].every(positive51) &&
    Number.isInteger(t.count) && t.low <= t.mean && t.mean <= t.high &&
    t.currency === r.currency && ageDays >= -1/24 && ageDays <= 30;
  if (!valid)
    return '<section class="section51"><h3>Target degli analisti · 12 mesi</h3><p class="muted51">Non disponibili o non aggiornati.</p><small>Non vengono generati target quando manca un consenso verificabile nei dati acquisiti.</small></section>';
  const price = quote?.value;
  const comparable = positive51(price) && !r.stale && !r.split_blocked &&
    !offline5 && Date.now() - quote.ts <= 4 * 86400000 && quote.ts >= at * 1000 - 4 * 86400000 &&
    [t.low,t.mean,t.high].every(v => Number.isFinite(100 * (v / price - 1)));
  const labels = [["Minimo", t.low], ["Medio", t.mean], ["Massimo", t.high]];
  const pct = (v) => comparable ? percent51((v / price - 1) * 100) : "—";
  const values = labels.map(([label, v]) =>
    `<div><small>${label}</small><strong>${esc(price51(v, t.currency))}</strong>${comparable ? `<span class="${v >= price ? "pos51" : "neg51"}">${pct(v)}</span>` : ""}</div>`).join("");
  let chart = "";
  if (comparable) {
    // All coordinates derive from validated finite numeric prices. Exact values are
    // displayed outside the graph, so equal or near-equal targets remain readable.
    const bottom = Math.min(price, t.low), top = Math.max(price, t.high);
    const scale = top - bottom || top * .1;
    const y = (v) => 112 - (v - bottom) / scale * 88;
    const start = y(price);
    const ends = labels.map(([, v]) => y(v));
    const pathColor = t.mean >= price ? "#15803d" : "#c24141";
    chart = `<svg class="forecast51" viewBox="0 0 300 138" role="img" aria-label="Confronto del prezzo rilevato con i tre target degli analisti">
      <path d="M22 ${start} L266 ${ends[0]} L266 ${ends[2]} Z" fill="${pathColor}" opacity=".10"/>
      ${ends.map((end, i) => `<line x1="22" y1="${start}" x2="266" y2="${end}" stroke="${labels[i][1] >= price ? "#15803d" : "#c24141"}" stroke-width="${i===1?2.5:1.5}" stroke-dasharray="${i===1?"5 3":"3 5"}"/><circle cx="266" cy="${end}" r="${i===1?4:3}" fill="currentColor"/>`).join("")}
      <circle cx="22" cy="${start}" r="5" fill="#2563eb"/>
      <text x="12" y="132" font-size="10">Prezzo rilevato</text><text x="288" y="132" text-anchor="end" font-size="10">Target 12 mesi</text></svg>`;
  }
  return `<section class="section51"><h3>Target degli analisti · 12 mesi</h3>
    <div class="targetLead51"><small>Prezzo obiettivo medio</small><strong>${esc(price51(t.mean, t.currency))}</strong>
    ${comparable ? `<span class="${t.mean >= price ? "pos51" : "neg51"}">${pct(t.mean)}</span>` : "<small>Variazione non calcolabile con l'ultima quotazione disponibile.</small>"}</div>
    ${chart}<div class="targets51">${values}</div>
    <small>${t.count} ${t.count === 1 ? "opinione" : "opinioni"} · Yahoo Finance · dati acquisiti ${esc(shortDate5(at * 1000))}. Target, non probabilità né limiti di perdita.</small></section>`;
}
function frequency51(comparison, threshold, days) {
  if (!comparison?.sufficient) return null;
  const value = days === 90 ? comparison.prob?.[threshold] :
    days === 10 && threshold === 10 ? comparison.short?.up :
    comparison.by_time?.[threshold]?.[days]?.percent;
  return probabilityValue51(value) ? value : null;
}
function probabilityRows51(r, days) {
  const c = r.comparison || {};
  const draw = (label, v, negative = false) => `<div class="probRow51"><div><span>${label}</span><strong>${v === null ? "n/d" : plainPercent51(v)}</strong></div>
    <div class="track51"><span class="${negative ? "risk51" : "gain51"}" style="width:${v === null ? 0 : v}%"></span></div></div>`;
  let down = c.sufficient ? (days === 90 ? c.down?.[10] : days === 10 ? c.short?.down : null) : null;
  if (!probabilityValue51(down)) down = null;
  return [10, 20, 50, 100, 500, 1000].map((n) => draw("Rialzo del " + n + "%", frequency51(c, n, days))).join("") +
    '<div class="riskBox51">' + draw("Ribasso del 10%", down, true) + '</div>';
}
function probabilities51(r) {
  const c = r.comparison || {};
  const median = c.sufficient && positive51(c.timing?.[20]) ? c.timing[20] : null;
  return `<section class="section51"><h3>Potenziale di crescita secondo lo scanner</h3>
    <small>Frequenze riscontrate su casi storici simili. Non sono probabilità predittive validate.</small>
    <label class="horizon51">Orizzonte <select class="horizonSelect51" aria-label="Orizzonte temporale">
      ${[5, 10, 20, 60, 90].map((d) => `<option value="${d}" ${d === 90 ? "selected" : ""}>${d} sedute</option>`).join("")}</select></label>
    <div class="probabilities51">${probabilityRows51(r, 90)}</div>
    <small>${c.sufficient ? esc(c.n) + " eventi · " + esc(c.companies) + " aziende. " : "Campione non sufficiente. "}n/d = dato non stimabile. Rialzi e ribassi possono verificarsi nello stesso periodo; le frequenze non si sommano.</small>
    ${median === null ? "" : `<p><strong>Tempistica storica +20%:</strong> ${num(median, 0)} sedute mediane tra i soli casi che hanno raggiunto il rialzo entro 90 sedute. Non è una previsione.</p>`}</section>`;
}
function reason51(r) {
  if (!r.qualified) return "Titolo in osservazione: non soddisfa tutti i criteri dello scanner.";
  const reasons = [];
  if (positive51(r.rvol) && r.rvol >= (data.thresholds?.rvol ?? 3))
    reasons.push("il volume degli scambi è circa " + num(r.rvol, 1).replace(".", ",") + " volte la media");
  if (r.obv === true) reasons.push("l'andamento dei volumi mostra accumulo tecnico");
  if (positive51(r.compression) && r.compression < .8) reasons.push("le oscillazioni dei prezzi si sono ridotte");
  return reasons.length ? "Segnale tecnico: " + reasons.join("; ") + ". Non garantisce un rialzo." : "Segnale qualificato secondo i criteri tecnici dello scanner.";
}
function simpleDetail51(r, advanced) {
  const q = currentQuote51(r);
  const stale = r.stale || r.split_blocked || offline5 ||
    (q && Date.now() - q.ts > 4 * 86400000);
  const change = Number.isFinite(r.change) ? r.change : null;
  const rise20 = frequency51(r.comparison, 20, 90);
  const down10 = r.comparison?.sufficient ? r.comparison.down?.[10] : null;
  const p = q ? price51(q.value, r.currency) : "Non disponibile";
  const trading = r.tradingview_symbol ? "https://www.tradingview.com/chart/?symbol=" + encodeURIComponent(r.tradingview_symbol) : "https://www.tradingview.com/symbols/?query=" + encodeURIComponent(r.symbol);
  return `<article class="company51">
    <div class="companyTop51"><div><small>${esc(r.symbol)} · ${esc(r.exchange || "Mercato n/d")}</small><h3>${esc(r.name || r.symbol)}</h3></div><span class="score51">${Number.isFinite(r.score) ? num(r.score, 0) + "/100" : "—"}</span></div>
    <div class="quote51"><small>Ultimo prezzo rilevato</small><strong>${esc(p)}</strong><small>${q ? esc(q.source + " · " + (typeof q.at === "string" && q.at.length === 10 ? q.at.split("-").reverse().join("/") : shortDate5(q.at))) : "Data non disponibile"}${stale ? " · dato da verificare" : ""}</small> · <small>Giornaliera ${percent51(change)}</small></div>
    <small>Casi storici simili entro 90 sedute (non previsioni)</small><div class="quick51"><div><small>Rialzo +20%</small><strong>${plainPercent51(rise20)}</strong></div><div><small>Ribasso −10%</small><strong>${plainPercent51(down10)}</strong></div></div>
    <details class="companyOpen51" ${location.hash.slice(1) === r.symbol ? "open" : ""}>
      <summary>Apri scheda azienda</summary>
      <button class="favorite51" data-fav="${esc(r.symbol)}">${fav.includes(r.symbol) ? "Rimuovi preferito" : "Salva preferito"}</button>
      ${profile51(r)}
      <section class="section51"><h3>Perché è stata selezionata</h3><p>${esc(reason51(r))}</p></section>
      ${analyst51(r,q)}${probabilities51(r)}
      <section class="section51"><h3>Rischi e ingresso teorico</h3><p>Un rialzo non è garantito. I titoli speculativi possono perdere anche gran parte del valore.</p>
      ${positive51(r.turnover_eur) ? `<p>Controvalore scambiato nell'analisi: ${esc(price51(r.turnover_eur,"EUR"))}.${r.turnover_eur < 500000 ? " Scambi contenuti: ingresso e uscita possono essere difficili." : ""}</p>` : ""}
      ${positive51(r.entry) ? `<p>Livello tecnico d'ingresso: <b>${esc(price51(r.entry,r.currency))}</b>. Ingresso teorico alla conferma della rottura, non un ordine di acquisto.</p>` : "<p>Livello d'ingresso non disponibile.</p>"}
      <p><a href="${esc(trading)}" target="_blank" rel="noopener noreferrer">Grafico TradingView</a> · ${verified.includes(r.symbol) ? "Fineco verificato da te" : "Disponibilità su Fineco da verificare"}</p></section>
      <details class="technical51"><summary>Analisi tecnica avanzata</summary>${advanced.replace(/<details open>/g, "<details>")}</details>
      <button type="button" class="close-analysis" data-click="closeAnalysis">Chiudi scheda azienda</button>
    </details>
  </article>`;
}

// Selects in dynamically created cards (including search results) use delegation.
document.addEventListener("change", (e) => {
  if (!e.target.matches(".horizonSelect51")) return;
  const container = e.target.closest(".company51");
  if (!container) return;
  const r = companyRows51.get(container.dataset.companyKey);
  if (!r) return;
  const days = Number(e.target.value);
  if ([5,10,20,60,90].includes(days))
    container.querySelector(".probabilities51").innerHTML = probabilityRows51(r, days);
});
const companyRows51 = new Map();
let companyKey51 = 0;
function registeredDetail51(r, advanced) {
  const key = String(++companyKey51);
  companyRows51.set(key, r);
  return simpleDetail51(r, advanced).replace('<article class="company51">', '<article class="company51" data-company-key="' + key + '">');
}
function simplifyPage51(p, m) {
  // Retain every existing section; move technical-only content into native disclosures.
  const children = [...m.children];
  const titleOf = (a) => a.querySelector(":scope > h2")?.textContent || "";
  const optimize = children.find((a) => titleOf(a) === "Ottimizza algoritmo");
  if (optimize) {
    optimize.id = "optimize51";
    optimize.classList.add("optimize51");
    const shares = optimize.querySelector(".share43");
    const download = [...optimize.children].find(x => x.textContent === "Scarica file per ChatGPT");
    const more = document.createElement("details");
    const label = document.createElement("summary");
    label.textContent = "Altre opzioni di esportazione";
    more.append(label);
    for (const node of [...optimize.children]) {
      if (node.tagName !== "H2" && node !== shares && node !== download)
        more.append(node);
    }
    optimize.append(more);

  }
  if (p === "scan") {
    const advanced = m.querySelector(".diagnostics51");
    for (const node of children) {
      const title = titleOf(node);
      const summary = node.querySelector(":scope > summary")?.textContent || "";
      if (["Radar settoriale", "Calendario catalizzatori",
        "Post-Market Radar sperimentale", "Machine learning sperimentale"].includes(title) ||
        /^(Errori dati|Strumenti esclusi|Osservazione non qualificata|Esportazioni per titolo)/.test(summary))
        advanced?.append(node);
      if (node.tagName === "H2" && node.textContent.startsWith("⚡ PUMP IN CORSO") &&
          node.nextElementSibling?.textContent === "Nessun segnale recente.") {
        const empty = node.nextElementSibling;
        advanced?.append(node, empty);
      }
    }
  }
  if (p === "paper") {
    const comparison = children.find(a => titleOf(a) === "Confronto strategie");
    if (comparison) {
      const more = document.createElement("details");
      const summary = document.createElement("summary");
      summary.textContent = "Drawdown e statistiche dettagliate";
      more.append(summary, ...[...comparison.children].filter(x => x.tagName !== "H2"));
      const table = document.createElement("table");
      table.className = "portfolioTable51";
      table.innerHTML = "<thead><tr><th>Strategia</th><th>Valore</th><th>Netto stimato</th></tr></thead>";
      const tbody = table.createTBody();
      const all = trades5(allBooks43());
      for (const [k, b] of Object.entries(data.paper?.books || {}).sort(([a],[b]) => a.localeCompare(b))) {
        const positions = all.filter(t => t.strategy === k && t.estimated && t.exit == null);
        const net = positions.length === Object.keys(b.open || {}).length &&
          positions.every(t => Number.isFinite(t.netEUR)) && Number.isFinite(b.cash)
          ? b.cash + positions.reduce((acc,t) => acc + t.cost + t.netEUR,0) : null;
        const row = tbody.insertRow();
        for (const value of [k, Number.isFinite(b.value) ? b.value.toLocaleString("it-IT",{maximumFractionDigits:2})+" €" : "—",
          net !== null && positive51(b.initial) ? percent51((net/b.initial-1)*100) : "n/d"]) {
          row.insertCell().textContent = value;
        }
      }
      comparison.append(table);
      const note = document.createElement("small");
      note.textContent = "Netto stimato dopo i costi di uscita dalle posizioni aperte; esclusa fiscalità. Investimenti virtuali.";
      comparison.append(note, more);
      m.prepend(comparison);
    }
    for (const a of children) {
      const title = titleOf(a);
      const h3 = a.querySelector(":scope > h3")?.textContent;
      if (h3?.startsWith("Strategia ") || ["Confronto ingressi", "Benchmark indicativi (20 sedute, USD)", "Condivisione singola strategia", "Confronto tutti i portafogli"].includes(title)) {
        const d = document.createElement("details"), summary = document.createElement("summary");
        summary.textContent = h3 || title;
        d.append(summary);
        a.before(d);
        d.append(a);
        const strategy = /^Strategia ([A-K])(?:\s|$)/.exec(h3 || "");
        if (strategy && data.paper?.books?.[strategy[1]]) {
          d.classList.add("strategy53");
          d.dataset.strategy = strategy[1];
          const chart = portfolioChart53(data.paper.books[strategy[1]], strategy[1]);
          a.querySelector(":scope > h3").after(chart);
          d.addEventListener("toggle", () => {
            if (d.open) requestAnimationFrame(() => { if (d.open && d.isConnected) chart.redraw53(); });
          });
        }
      }
    }
  }
}
const style51 = document.createElement("style");
style51.textContent = `
body { max-width: 860px; line-height: 1.48; }
h1 { margin: 8px 0 4px; letter-spacing: -.025em; }
#status { font-size: .83em; margin: 4px 0 14px; opacity: .8; }
nav { display: grid; grid-template-columns: repeat(auto-fit,minmax(125px,1fr)); gap: 7px; }
nav button { margin: 0; font-weight: 600; min-height: 48px; }
nav button[data-click="optimize"] { background: var(--accent); color: var(--card); }
article, .diagnostics51, .companyOpen51, .technical51 { border: 1px solid color-mix(in srgb,var(--fg) 14%,transparent); }
article { padding: 16px; border-radius: 16px; box-shadow: 0 2px 8px #0000000a; }
h2 { font-size: 1.2em; margin: 13px 0; }
h3 { font-size: 1.12em; margin: 6px 0 12px; }
small,.muted51 { font-size: .88em; opacity: .9; color: var(--fg); }
.automation51 { font-size: 1.05em; font-weight: 700; margin: 0 0 4px; }
.running51:before { content: ""; display: inline-block; width: .68em; height: .68em; border-radius: 50%; background: #16a34a; margin-right: .55em; }
.dashboard51,.quick51,.targets51 { display: grid; grid-template-columns: repeat(2,minmax(0,1fr)); gap: 10px; margin: 14px 0; }
.dashboard51 > div,.quick51 > div,.targets51 > div { background: color-mix(in srgb,var(--fg) 6%,var(--card)); padding: 11px; border-radius: 10px; min-width: 0; }
.dashboard51 strong,.quick51 strong,.targets51 strong,.targets51 span,.quote51 strong,.targetLead51 strong { display: block; font-size: 1.22em; font-variant-numeric: tabular-nums; }
.dashboard51 strong { font-size: 1.75em; }
.diagnostics51,.companyOpen51,.technical51 { padding: 0 10px; border-radius: 10px; margin-top: 12px; }
.diagnostics51 summary,.technical51 summary { font-size: .92em; }
.companyTop51 { display: flex; justify-content: space-between; align-items: flex-start; gap: 12px; }
.companyTop51 h3 { font-size: 1.25em; }
.score51 { display: block; background: color-mix(in srgb,var(--accent) 15%,var(--card)); border-radius: 8px; padding: 8px; white-space: nowrap; font-size: .86em; font-weight: 700; }
.quote51 { margin: 14px 0; }
.quote51 strong,.targetLead51 strong { font-size: 1.85em; letter-spacing: -.035em; }
.favorite51 { font-size: .9em; margin: 0; }
.companyOpen51 { margin: 12px 0 0; padding: 0 12px; }
.companyOpen51 > summary { color: var(--accent); font-weight: 750; padding: 14px 0; }
.section51 { border-top: 1px solid color-mix(in srgb,var(--fg) 17%,transparent); padding: 14px 0; }
.section51 p { margin: 6px 0 10px; }
.section51 h3 { margin: 0 0 9px; }
.targetLead51 { margin-top: 13px; }
.targetLead51 span { font-size: 1.3em; font-weight: 700; }
.forecast51 { width: 100%; max-height: 220px; margin: 12px 0 0; color: var(--fg); }
.targets51 { grid-template-columns: repeat(3,minmax(0,1fr)); gap: 5px; }
.targets51 > div { padding: 8px 5px; text-align: center; }
.targets51 strong { font-size: 1.02em; }
.targets51 span { font-size: .92em; }
.horizon51 { display: flex; justify-content: space-between; gap: 5px; align-items: center; margin: 16px 0; font-weight: 650; }
.probRow51 { margin: 12px 0; }
.probRow51 > div:first-child { display: flex; align-items: center; justify-content: space-between; gap: 8px; font-size: .94em; }
.track51 { height: 9px; border-radius: 6px; background: color-mix(in srgb,var(--fg) 12%,var(--card)); margin-top: 6px; overflow: hidden; }
.track51 span { display: block; height: 100%; border-radius: inherit; }
.gain51 { background: #16834a; } .risk51 { background: #d34b4b; }
.pos51 { color: #167447; } .neg51 { color: #b02c37; }
body[data-dark51="true"] .pos51 { color: #b3f5c5; } body[data-dark51="true"] .neg51 { color: #ffd0d0; }
body:has(.running51) article.health5 { border-left-color: #16a34a; }
.riskBox51 { margin: 18px 0 12px; border-top: 1px solid color-mix(in srgb,var(--fg) 20%,transparent); padding-top: 5px; }
.optimize51 { box-shadow: none; }
.optimize51 h2 { margin: 0 0 8px; }
.optimize51 .share43 { margin: 5px 0; display: block; }
.optimize51 .share43 button { background: var(--accent); color: var(--card); font-weight: 700; }
.optimize51 > button { width: 100%; margin: 4px 0; }
.history51 h3 { margin: 7px 0; }
.historyTitle541 { display: flex; align-items: center; justify-content: space-between; gap: 8px; margin: 4px 0 8px; }
.historyTitle541 h3 { flex: 1; min-width: 0; overflow-wrap: anywhere; }
.originalScore541 { flex: 0 0 auto; text-align: center; }
.originalScore541 small,.originalScore541 strong { display: block; }
.originalScore541 strong { font-size: 1.15em; font-variant-numeric: tabular-nums; }
.portfolioTable51 { font-size: .94em; table-layout: fixed; }
.portfolioTable51 td,.portfolioTable51 th { padding: 8px 4px; }
.portfolioTable51 td:nth-child(2),.portfolioTable51 td:nth-child(3) { font-variant-numeric: tabular-nums; }
@media (max-width: 600px) {
  body { padding: 12px; }
  nav { grid-template-columns: 1fr 1fr; }
  article { padding: 12px; }
  .companyOpen51 { padding: 0 9px; }
  .targets51 { gap: 4px; }
}
@media (prefers-reduced-motion: no-preference) { .track51 span { transition: width .2s ease; } }
`;
document.head.append(style51);


// Benchmark 5.2 is derived research, never an input to ranking or execution.
function benchmarkFor52(r) {
  return data.benchmark52?.signals?.[r.proposed + "|" + r.symbol];
}
function pp52(v) {
  return Number.isFinite(v) ? (v > 0 ? "+" : "") + num(v, 2) + " pp" : "n/d";
}
function pct52(v) {
  return Number.isFinite(v) ? percent51(v) : "n/d";
}
function comparison52(pair) {
  const valid = pair && [pair.stock_pct, pair.swda_pct, pair.excess_pp].every(Number.isFinite);
  return valid ? `<div class="benchTriple52"><div><small>Azione, EUR</small><strong>${pct52(pair.stock_pct)}</strong></div><div><small>SWDA</small><strong>${pct52(pair.swda_pct)}</strong></div><div><small>Differenza</small><strong class="${pair.excess_pp >= 0 ? "pos51" : "neg51"}">${pp52(pair.excess_pp)}</strong></div></div>` : '<p class="muted51">Confronto SWDA: n/d</p>';
}
function benchmarkSignal52(r) {
  const s = benchmarkFor52(r);
  const stale = data.benchmark52?.status !== "aggiornato" || r.stale ||
    (s?.current && Date.parse(s.current.to_time) !== Date.parse(r.latest_intraday_time || r.quote?.time));
  return `<div class="benchSignal52">${comparison52(stale ? null : s?.current)}
    <small>${stale ? "Confronto non aggiornato." : s?.current ? "Confronto al " + esc(shortDate5(s.current.to_time)) : "In attesa di quotazioni confrontabili."}</small>
    <details><summary>Confronto a 5–90 sedute</summary><table class="benchTable52"><thead><tr><th>Sedute</th><th>Azione €</th><th>SWDA</th><th>Diff.</th></tr></thead><tbody>
    ${[5,10,20,60,90].map(n=>{const x=s?.horizons?.[n];return `<tr><td>${n}</td><td>${pct52(x?.stock_pct)}</td><td>${pct52(x?.swda_pct)}</td><td>${pp52(x?.excess_pp)}</td></tr>`;}).join("")}
    </tbody></table><small>Chiusure delle sedute complete dopo il segnale. Azioni: dividendi esclusi; cambio stimato.</small>
    ${s ? `<p>Massimo / minimo delle chiusure osservate (valuta locale, prime 90 sedute): ${pct52(s.max_close_local_pct)} / ${pct52(s.min_close_local_pct)}</p>
    <p>Prima chiusura a +20% / +50% / +100%: ${[20,50,100].map(n=>s.first_close_targets?.[n] == null ? "n/d" : esc(s.first_close_targets[n])+" sedute").join(" / ")}</p>` : ""}
    ${s?.current ? `<small>Prezzo SWDA iniziale ${num(s.current.market_start.price)} € del ${esc(shortDate5(s.current.market_start.time))}; finale ${num(s.current.market_end.price)} € del ${esc(shortDate5(s.current.market_end.time))}. Orari di borsa non simultanei.</small>` : ""}
    </details></div>`;
}
function benchmarkBars52(rows) {
  const max = Math.max(1, ...rows.map(x => Number.isFinite(x[1]) ? Math.abs(x[1]) : 0));
  return rows.map(([label, value, n]) => `<div class="benchBar52"><div><b>${esc(label)}</b><span>${pp52(value)} · ${esc(n ?? 0)} segnali</span></div><div class="benchTrack52" aria-label="${esc(label)}: ${pp52(value)}"><span style="left:${Number.isFinite(value) && value < 0 ? 50-50*Math.abs(value)/max : 50}%;width:${Number.isFinite(value) ? 50*Math.abs(value)/max : 0}%;background:${value < 0 ? "#b83242" : "#16834a"}"></span></div></div>`).join("");
}
function renderBenchmark52(p, m) {
  const b = data.benchmark52;
  if (p === "history") {
    const s = b?.summary?.current;
    const valid = b?.status === "aggiornato" && s?.n > 0;
    const monthly = Object.entries(b?.summary?.monthly20 || {}).filter(([,v])=>v.n);
    const card = document.createElement("article");
    card.id = "benchmarkHistory52";
    card.innerHTML = `<h2>Lo scanner batte SWDA?</h2>
      <div class="quick51"><div><small>Segnali sopra SWDA</small><strong>${valid ? num(100*s.beat/s.n,1)+"%" : "n/d"}</strong></div><div><small>Vantaggio mediano</small><strong>${valid ? pp52(s.median_excess_pp) : "n/d"}</strong></div></div>
      <small>${valid ? esc(s.n)+" confrontabili su "+esc(s.total)+" · "+esc(shortDate5(b.updated)) : "In attesa di confronti aggiornati. Nessun dato mancante è contato come zero."}</small>
      ${!valid && b?.updated ? "<p><small>Ultimo confronto disponibile: "+esc(shortDate5(b.updated))+"; non aggiornato"+(b.error_stage ? " · "+esc(b.error_stage) : "")+".</small></p>" : ""}
      <h3>Vantaggio mediano a parità di orizzonte</h3>${benchmarkBars52([5,10,20,60,90].map(n=>[n+" sedute",b?.summary?.horizons?.[n]?.median_excess_pp,b?.summary?.horizons?.[n]?.n]))}
      <details><summary>Statistiche e andamento nel tempo</summary>
      <p>Rendimento medio in EUR: azioni ${valid ? pct52(s.mean_stock_pct) : "n/d"} · SWDA ${valid ? pct52(s.mean_swda_pct) : "n/d"}.</p>
      <p>Segnali positivi / negativi: ${valid ? esc(s.positive)+" / "+esc(s.negative) : "n/d"}</p>
      <h3>Coorti mensili · 20 sedute</h3>${monthly.length ? benchmarkBars52(monthly.map(([k,v])=>[k,v.median_excess_pp,v.n])) : "<p>Necessarie almeno 20 sedute complete.</p>"}
      <small>Un'osservazione per segnale, anche se la stessa azione ricompare. Campioni sovrapposti, non indipendenti; statistiche descrittive. Il confronto attuale combina durate differenti, quello a orizzonte fisso no. Non è prova di redditività.</small></details>`;
    exportButtons5(card,"benchmark SWDA",b ?? null);
    m.prepend(card);
  }
  if (p === "paper") {
    const card = document.createElement("article");
    card.id = "benchmarkPaper52";
    const rows = Object.entries(data.paper?.books || {}).sort(([a],[b])=>a.localeCompare(b));
    card.innerHTML = `<h2>Portafogli contro SWDA</h2><p>Stesso capitale iniziale dal Giorno Zero, investimento teorico buy &amp; hold in SWDA, costi simulati uguali.</p><table class="benchTable52"><thead><tr><th>Strategia</th><th>Netto*</th><th>SWDA*</th><th>Diff.</th></tr></thead><tbody>
    ${rows.map(([k,book])=>{const x=b?.status==="aggiornato" ? b.portfolios?.[k] : null;
      const v=x && Date.parse(x.book_time)===Date.parse(book.curve?.at(-1)?.time) ? x : null;
      return `<tr><td>${esc(k)}${v?.marks_uncertain ? " †" : ""}</td><td>${pct52(v?.stock_pct)}</td><td>${pct52(v?.swda_pct)}</td><td>${pp52(v?.excess_pp)}</td></tr>`;}).join("")}
    </tbody></table><small>* Liquidazione stimata, commissioni e spread inclusi; dividendi delle azioni e fiscalità esclusi. † Quotazioni incomplete o da verificare. Manuale escluso perché locale.</small>
    <details><summary>Rischio e metodo di confronto</summary>
    <p>Data di riferimento: ${esc(shortDate5(b?.updated))}. Prezzi teorici, non esecuzioni. Il benchmark investe tutto il capitale iniziale salvo costi e resto non investibile.</p>
    <p>La quota di liquidità è importante: un portafoglio quasi tutto in contanti non ha la stessa esposizione al mercato di SWDA.</p>
    <table class="benchTable52"><thead><tr><th>Strategia</th><th>Liquidità</th><th>Drawdown</th><th>SWDA</th><th>Campione</th></tr></thead><tbody>
      ${rows.map(([k])=>{const x=b?.status==="aggiornato" ? b.portfolios?.[k] : null;return `<tr><td>${esc(k)}</td><td>${pct52(x?.cash_pct)}</td><td>${pct52(x?.portfolio_drawdown_pct)}</td><td>${pct52(x?.swda_drawdown_pct)}</td><td>${x ? esc(x.risk_samples)+"/"+esc(x.risk_total) : "n/d"}</td></tr>`;}).join("")}</tbody></table>
      <small>Drawdown solo su tutti gli istanti della curva recente abbinabili; se manca un dato resta n/d. Non è il drawdown intraday completo.</small></details>`;
    exportButtons5(card,"confronto portafogli SWDA",b?.portfolios ?? {});
    m.prepend(card);
  }
}
const style52 = document.createElement("style");
style52.textContent = `.benchTriple52{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:5px;margin:12px 0}.benchTriple52 div{background:color-mix(in srgb,var(--fg) 6%,var(--card));border-radius:8px;padding:8px 5px;text-align:center}.benchTriple52 strong{display:block;font-size:1.04em;font-variant-numeric:tabular-nums}.benchTriple52 small{font-size:.77em}.benchSignal52{border-top:1px solid color-mix(in srgb,var(--fg) 15%,transparent);margin-top:12px;padding-top:5px}.benchTable52{width:100%;table-layout:fixed;font-size:.81em}.benchTable52 td,.benchTable52 th{padding:7px 3px;text-align:right}.benchTable52 td:first-child,.benchTable52 th:first-child{text-align:left}.benchBar52{margin:11px 0}.benchBar52>div:first-child{display:flex;justify-content:space-between;font-size:.83em;gap:6px}.benchTrack52{position:relative;background:color-mix(in srgb,var(--fg) 8%,var(--card));height:11px;border-radius:4px;margin-top:3px}.benchTrack52:before{content:"";position:absolute;left:50%;height:100%;border-left:1px solid var(--fg)}.benchTrack52 span{position:absolute;height:100%;border-radius:3px}`;
document.head.append(style52);


// 5.3: read-only chart from the recorded portfolio curves. No generated marks.
function portfolioSeries53(book) {
  const valid = v => typeof v === "number" && Number.isFinite(v) && v >= 0;
  if (!book || !valid(book.initial) || book.initial === 0)
    return {daily: [], recent: []};
  const item = (time, value) => ({time, value, pct: (value / book.initial - 1) * 100});
  const byTime = new Map();
  for (const row of Array.isArray(book.curve) ? book.curve : []) {
    if (!row || typeof row.time !== "string" ||
        !/(?:Z|[+-]\d\d:\d\d)$/.test(row.time) || !valid(row.value)) continue;
    const time = Date.parse(row.time);
    if (Number.isFinite(time)) byTime.set(time, item(time, row.value));
  }
  const recent = [...byTime.values()].filter(p => Number.isFinite(p.pct)).sort((a,b) => a.time-b.time);
  const byDay = new Map();
  for (const p of recent) {
    const day = new Date(p.time).toISOString().slice(0,10);
    byDay.set(day, item(Date.parse(day), p.value));
  }
  // The permanent daily series is authoritative when available. The intraday
  // curve supplies only missing dates (and powers the separate detail view).
  for (const [day, value] of Object.entries(book.daily || {})) {
    if (!/^\d{4}-\d{2}-\d{2}$/.test(day) || !valid(value)) continue;
    const time = Date.parse(day);
    if (!Number.isFinite(time) || new Date(time).toISOString().slice(0,10) !== day) continue;
    byDay.set(day, item(time, value));
  }
  const daily = [...byDay.values()].filter(p => Number.isFinite(p.pct)).sort((a,b) => a.time-b.time);
  return {daily, recent};
}

function portfolioChart53(book, strategy) {
  const series = portfolioSeries53(book);
  const section = document.createElement("section");
  section.className = "portfolioChart53";
  section.setAttribute("aria-label", "Rendimento storico strategia " + strategy);
  section.innerHTML = `<h4>Rendimento nel tempo</h4>
    <div class="chartHead53"><div><small>Rendimento rilevato</small><strong class="chartReturn53">n/d</strong><small class="chartDate53"></small></div>
    <label class="chartPeriod53">Vista <select aria-label="Periodo del grafico"><option value="daily">Dall'inizio</option><option value="recent">Dettaglio recente</option></select></label></div>
    <canvas class="chartCanvas53" role="img" aria-label="Grafico del rendimento percentuale del portafoglio"></canvas>
    <label class="chartExplore53">Esplora le rilevazioni <input type="range" min="0" max="0" value="0" step="1" aria-label="Seleziona rilevazione"></label>
    <p class="chartEmpty53" hidden>Nessuna rilevazione disponibile.</p>
    <small class="chartNote53"></small>
    <small>Valore patrimoniale registrato (liquidità + posizioni), inclusi i costi già sostenuti; esclusi costi ipotetici di vendita e fiscalità. La linea unisce solo rilevazioni disponibili.</small>`;
  const select = section.querySelector("select"), range = section.querySelector("input");
  const canvas = section.querySelector("canvas"), chartReturn = section.querySelector(".chartReturn53");
  const date = section.querySelector(".chartDate53"), empty = section.querySelector(".chartEmpty53");
  const note = section.querySelector(".chartNote53"), explore = section.querySelector(".chartExplore53");
  const dailyDate = new Intl.DateTimeFormat("it-IT", {day:"2-digit", month:"short", year:"numeric", timeZone:"UTC"});
  const shortDay = new Intl.DateTimeFormat("it-IT", {day:"2-digit", month:"2-digit", timeZone:"UTC"});
  const timeDate = new Intl.DateTimeFormat("it-IT", {day:"2-digit", month:"short", year:"numeric", hour:"2-digit", minute:"2-digit", timeZone:"Europe/Rome"});
  const recentDay = new Intl.DateTimeFormat("it-IT", {day:"2-digit", month:"2-digit", timeZone:"Europe/Rome"});
  const shortTime = new Intl.DateTimeFormat("it-IT", {hour:"2-digit", minute:"2-digit", timeZone:"Europe/Rome"});
  const euro = new Intl.NumberFormat("it-IT", {style:"currency",currency:"EUR"});
  const percent = v => (v > 0 ? "+" : "") + v.toLocaleString("it-IT",{minimumFractionDigits:2,maximumFractionDigits:2})+"%";
  const points = () => series[select.value];
  let geometry = null;
  let index = 0;
  function refreshSelection() {
    const p = points()[index];
    chartReturn.textContent = p ? percent(p.pct) : "n/d";
    chartReturn.classList.toggle("pos51", Boolean(p && p.pct > 0));
    chartReturn.classList.toggle("neg51", Boolean(p && p.pct < 0));
    date.textContent = p ? (select.value === "daily" ? dailyDate : timeDate).format(p.time) + " · " + euro.format(p.value) : "";
    range.setAttribute("aria-valuetext", p ? date.textContent + " · " + percent(p.pct) : "Nessun dato");
    canvas.setAttribute("aria-label", p ? "Rendimento strategia "+strategy+": "+date.textContent+"; "+percent(p.pct) : "Grafico senza rilevazioni");
  }
  function draw() {
    const ps = points();
    const w = Math.floor(canvas.getBoundingClientRect().width);
    if (!ps.length || w < 60) return;
    const height = 220, ratio = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = Math.round(w * ratio);
    canvas.height = Math.round(height * ratio);
    const c = canvas.getContext("2d");
    if (!c) return;
    c.scale(ratio, ratio);
    const css = getComputedStyle(section);
    const fg = css.color || "#17253d";
    const dark = document.body.dataset.dark51 === "true";
    const green = dark ? "#86efac" : "#16834a";
    const red = dark ? "#fda4af" : "#c73646";
    const accent = css.getPropertyValue("--accent").trim() || "#3475ae";
    const left = 60, right = w-10, top = 14, bottom = height-29;
    const a = ps[0].time, b = ps[ps.length-1].time;
    let low = Math.min(0,...ps.map(p => p.pct)), high = Math.max(0,...ps.map(p => p.pct));
    const padding = Math.max((high-low)*.08,.015);
    low -= padding; high += padding;
    if (high-low < .1) { low = Math.min(low,-.05); high = Math.max(high,.05); }
    const x = t => b === a ? (left+right)/2 : left + (t-a)/(b-a)*(right-left);
    const y = v => bottom - (v-low)/(high-low)*(bottom-top);
    geometry = {left,right,a,b};
    c.font = "11px system-ui, sans-serif";
    c.textAlign = "right";
    c.textBaseline = "middle";
    c.fillStyle = fg;
    function grid(v, zero=false) {
      c.beginPath(); c.moveTo(left,y(v)); c.lineTo(right,y(v));
      c.strokeStyle = fg; c.globalAlpha = zero ? .6 : .12;
      c.setLineDash(zero ? [5,4] : []); c.lineWidth = 1; c.stroke();
      c.setLineDash([]); c.globalAlpha = 1;
      c.fillText(zero ? "0%" : percent(v),left-6,y(v));
    }
    // Reserve room for the zero label and avoid overlapping axis labels.
    const ticks = [low+(high-low)*.13, (low+high)/2, high-(high-low)*.13];
    for (const v of ticks) if (Math.abs(y(v)-y(0))>18) grid(v);
    grid(0,true);
    c.textBaseline = "top";
    const format = select.value === "daily" ? shortDay
      : recentDay.format(a) === recentDay.format(b) ? shortTime : recentDay;
    if (a === b) {
      c.textAlign = "center"; c.fillText(format.format(a), x(a), bottom+8);
    } else {
      c.textAlign="left"; c.fillText(format.format(a),left,bottom+8);
      c.textAlign="right"; c.fillText(format.format(b),right,bottom+8);
      if (right-left > 230) {
        const mid=(a+b)/2;
        const label=format.format(mid);
        if(label!==format.format(a) && label!==format.format(b)) {
          c.textAlign="center"; c.fillText(label,x(mid),bottom+8);
        }
      }
    }
    c.lineWidth = 2.2;
    c.lineJoin="round"; c.lineCap="round";
    function line(p,q,color) {
      c.strokeStyle=color; c.beginPath();
      c.moveTo(x(p.time),y(p.pct)); c.lineTo(x(q.time),y(q.pct)); c.stroke();
    }
    for (let i=1;i<ps.length;i++) {
      const p=ps[i-1],q=ps[i];
      if ((p.pct<0 && q.pct>0)||(p.pct>0 && q.pct<0)) {
        const mid={time:p.time+(q.time-p.time)*(-p.pct)/(q.pct-p.pct),pct:0};
        line(p,mid,p.pct<0?red:green); line(mid,q,q.pct<0?red:green);
      } else line(p,q,(p.pct<0 || q.pct<0)?red:green);
    }
    const p = ps[index];
    if (p) {
      c.globalAlpha=.5; c.strokeStyle=accent; c.lineWidth=1; c.setLineDash([3,3]);
      c.beginPath(); c.moveTo(x(p.time),top); c.lineTo(x(p.time),bottom); c.stroke();
      c.globalAlpha=1; c.setLineDash([]);
      c.beginPath(); c.arc(x(p.time),y(p.pct),4.5,0,Math.PI*2);
      c.fillStyle=p.pct<0?red:green; c.fill();
    }
  }
  function reset() {
    const ps=points();
    index=Math.max(0,ps.length-1);
    range.max=String(index); range.value=String(index); range.disabled=ps.length<=1;
    canvas.hidden=!ps.length; empty.hidden=Boolean(ps.length); explore.hidden=ps.length<=1;
    note.textContent = ps.length ? ps.length + (select.value==="daily" ? " giornate registrate · ultimo valore registrato per giorno." : " rilevazioni recenti archiviate · orari italiani.") : "";
    refreshSelection(); draw();
  }
  select.querySelector('[value="recent"]').disabled=!series.recent.length;
  select.querySelector('[value="daily"]').disabled=!series.daily.length;
  select.disabled=!series.daily.length&&!series.recent.length;
  select.addEventListener("change",reset);
  range.addEventListener("input",()=>{index=Number(range.value);refreshSelection();draw();});
  canvas.addEventListener("click", e=>{
    if(!geometry || !points().length) return;
    const g=geometry, rect=canvas.getBoundingClientRect();
    const target=g.a+(g.b-g.a)*Math.max(0,Math.min(1,(e.clientX-rect.left-g.left)/(g.right-g.left)));
    const ps=points();
    index=ps.reduce((best,p,i)=>Math.abs(p.time-target)<Math.abs(ps[best].time-target)?i:best,0);
    range.value=String(index);refreshSelection();draw();
  });
  section.redraw53=draw;
  reset();
  return section;
}
window.addEventListener("resize", () => {
  for (const chart of document.querySelectorAll(".strategy53[open] .portfolioChart53"))
    chart.redraw53();
});
const style53=document.createElement("style");
style53.textContent=`
.portfolioChart53{border:1px solid color-mix(in srgb,var(--fg) 14%,transparent);border-radius:14px;padding:12px;margin:12px 0}
.portfolioChart53 h4{margin:0 0 12px;font-size:1.04em}
.chartHead53{display:flex;align-items:flex-start;justify-content:space-between;gap:8px;flex-wrap:wrap}
.chartHead53 strong{display:block;font-size:1.65em;font-variant-numeric:tabular-nums}
.chartDate53{display:block;font-size:.81em}
.chartPeriod53{font-size:.77em;display:flex;flex-direction:column;gap:4px}
.chartPeriod53 select{max-width:100%;padding:6px;min-height:44px}
.chartCanvas53{width:100%;height:220px;display:block;margin:10px 0 0;cursor:crosshair}
.chartCanvas53[hidden],.chartExplore53[hidden],.chartEmpty53[hidden]{display:none}
.chartExplore53{display:flex;flex-direction:column;font-size:.78em;gap:2px;margin:2px 0 8px}
.chartExplore53 input{width:100%;margin:0;min-height:36px;accent-color:var(--accent)}
.chartNote53{display:block;margin:8px 0 3px}
`;
document.head.append(style53);


const categories54 = {
  intercettata_prima: "Segnalata nei 30 giorni precedenti",
  segnalata_in_seduta: "Segnalata durante la seduta",
  analizzata_senza_segnale: "Analizzata prima, senza segnalazione",
  solo_generale: "Solo scansione generale documentata",
  copertura_non_dimostrata: "Copertura precedente non dimostrata"
};
const n54 = (v, suffix = "") => typeof v === "number" && Number.isFinite(v)
  ? v.toLocaleString("it-IT", {maximumFractionDigits:2})+suffix : "n/d";
function plot54(rows, currency) {
  const values = rows.filter(r=>Number.isFinite(r.close)&&r.close>0);
  if(values.length < 2) return "<small>Grafico precedente non disponibile.</small>";
  const min = Math.min(...values.map(r=>r.close)), max = Math.max(...values.map(r=>r.close));
  const x = i=>12+i*296/(values.length-1);
  const y = v=>max===min?42:70-56*(v-min)/(max-min);
  const points = values.map((r,i)=>x(i).toFixed(2)+","+y(r.close).toFixed(2)).join(" ");
  const pct=(values.at(-1).close/values[0].close-1)*100;
  return `<small>Prezzo nei 30 giorni prima del rialzo · ${esc(currency||"valuta locale")} · <strong>${pct>0?"+":""}${esc(n54(pct,"%"))}</strong></small>
    <svg class="auditPlot54" viewBox="0 0 320 88" role="img" aria-label="Andamento del prezzo precedente al rialzo">
    <path d="M12 70H308" stroke="currentColor" opacity=".22" fill="none"/>
    <polyline points="${points}" fill="none" stroke="var(--accent)" stroke-width="2.8" stroke-linejoin="round" stroke-linecap="round"/>
    <text x="12" y="85" font-size="10">${esc(values[0].date)}</text>
    <text x="308" text-anchor="end" y="85" font-size="10">${esc(values.at(-1).date)}</text></svg>`;
}
function renderMissed54(page, main) {
  if (page !== "history") return;
  const article=[...main.querySelectorAll("article")].find(a=>["Opportunità mancate","Analisi opportunità"].includes(a.querySelector("h2")?.textContent));
  if(!article) return;
  const outer=article.parentElement;
  if(outer?.tagName==="DETAILS") outer.querySelector(":scope > summary").textContent="Opportunità mancate";
  const state=data.monitor?.missed54;
  const section=document.createElement("section");
  section.id="missedDaily54";
  section.innerHTML="<h3>Rialzi giornalieri dal +15%</h3>";
  article.querySelector("h2").after(section);
  if(!state) {
    section.insertAdjacentHTML("beforeend","<p>In attesa delle prime verifiche automatiche. I casi precedenti di +50% in 20 sedute restano nello storico.</p>");
    return;
  }
  const rows=Object.values(state.cases||{}).sort((a,b)=>b.date.localeCompare(a.date)||b.return_pct-a.return_pct);
  const totals=state.summary||{};
  const cats=totals.categories||{};
  const coverage=Object.values(state.coverage||{});
  const summary=document.createElement("div");
  summary.innerHTML=`<div class="auditCounts54"><div><strong>${rows.length}</strong><small>Rialzi verificati</small></div>
    <div><strong>${cats.intercettata_prima||0}</strong><small>Segnalati prima</small></div>
    <div><strong>${totals.pending||0}</strong><small>Da verificare</small></div></div>
    <small>Copertura audit: ${coverage.filter(c=>c.audit_enabled).length} blocchi su 4 · ultimo controllo ${esc(shortDate5(state.updated))}. Non è un elenco completo di tutto il mercato.</small>`;
  section.append(summary);
  const controls=document.createElement("div");
  controls.className="auditControls54";
  controls.innerHTML='<label>Mostra <select aria-label="Filtro opportunità"><option value="all">Tutti</option><option value="missed">Non segnalati prima</option><option value="intercettata_prima">Segnalati prima</option></select></label><label>Cerca <input type="search" placeholder="Nome o ticker" aria-label="Cerca opportunità"></label>';
  section.append(controls);
  const list=document.createElement("div"), more=document.createElement("button");
  more.type="button"; more.textContent="Mostra altri casi"; section.append(list,more);
  const select=controls.querySelector("select"), search=controls.querySelector("input");
  let limit=20;
  const render=()=>{
    const query=search.value.trim().toLowerCase();
    const filtered=rows.filter(r=>(select.value==="all"||
      (select.value==="missed"?r.category!=="intercettata_prima":r.category===select.value))&&
      (!query||String(r.symbol+" "+r.name).toLowerCase().includes(query)));
    list.replaceChildren();
    for(const r of filtered.slice(0,limit)){
      const d=document.createElement("details"); d.className="auditCase54";
      const before=(r.prior_features||[]).at(-1);
      const original=r.original, broad=r.prior_broad;
      const title=categories54[r.category]||"Non valutabile";
      const broadText=broad?("Scansione generale documentata: "+shortDate5(broad.at)+(broad.candidate?" · presente tra i candidati":" · non presente tra i candidati")):"Nessuna prova conservata di scansione generale prima della seduta.";
      const knownReasons=Array.isArray(original?.reasons)?original.reasons:[];
      // HTML comes only from escaped provider values and fixed labels.
      d.innerHTML=`<summary><span>${esc(r.symbol)} · ${esc(r.name||r.symbol)} <small>${esc(r.date)}</small></span><strong class="pos51">+${esc(n54(r.return_pct,"%"))}</strong></summary>
        <div class="auditBody54"><p><strong>${esc(title)}</strong></p><p>${esc(broadText)}</p>
        <p>Volume del rialzo: ${esc(n54(r.event_rvol,"×"))} rispetto alla media delle 20 sedute precedenti.</p>
        ${plot54(r.preceding||[],r.currency)}
        ${r.signal?`<p>Segnalazione effettiva: ${esc(shortDate5(r.signal.at))} · score ${esc(n54(r.signal.score))}.</p>`:""}
        ${original?`<p>Ultima analisi effettiva prima della seduta: ${esc(shortDate5(original.at))} · score ${esc(n54(original.score))}. ${knownReasons.length?esc(knownReasons.join(" · ")):"Motivo specifico non registrato."}</p>`:"<p>Nessuna analisi approfondita precedente documentata nel registro disponibile.</p>"}
        <details><summary>Analisi tecnica prima del rialzo</summary>
          ${before?`<p>Ultima seduta precedente: ${esc(before.date)} · RVOL ${esc(n54(before.rvol,"×"))} · variazione ${esc(n54(before.change,"%"))} · RSI ${esc(n54(before.rsi))} · punteggio tecnico grezzo ${esc(n54(before.technical_raw))}/100.</p>
          <p>Filtri generali non superati (ricostruiti): ${esc((r.reconstructed_broad_reasons||[]).join("; ")||"nessuno tra quelli verificabili")}.</p>
          <p>Filtri tecnici approfonditi non superati (ricostruiti): ${esc((r.reconstructed_deep_reasons||[]).join("; ")||"nessuno tra quelli verificabili")}.</p>
          <table class="auditTable54"><thead><tr><th>Seduta</th><th>Volumi rel.</th><th>Prezzo</th><th>Variazione</th><th>Score tecn.</th></tr></thead><tbody>${(r.prior_features||[]).map(x=>`<tr><td>${esc(x.date.slice(5))}</td><td>${esc(n54(x.rvol,"×"))}</td><td>${esc(n54(x.price))}</td><td>${esc(n54(x.change,"%"))}</td><td>${esc(n54(x.technical_raw))}</td></tr>`).join("")}</tbody></table>`:"<p>Dati precedenti insufficienti o non continui.</p>"}
          <small>Ricostruzione tecnica sui prezzi precedenti, non punteggio originario completo. Notizie, liquidità in EUR e altri filtri non ricostruiti. Non dimostra che il rialzo fosse prevedibile.</small>
        </details><small>Rialzo osservato su seduta conclusa; acquisito ${esc(shortDate5(r.observed_at))}.</small></div>`;
      list.append(d);
    }
    if(!filtered.length) list.textContent="Nessun caso verificato per questa selezione.";
    more.hidden=filtered.length<=limit;
  };
  select.addEventListener("change",()=>{limit=20;render()});
  search.addEventListener("input",()=>{limit=20;render()});
  more.addEventListener("click",()=>{limit+=20;render()});
  render();
  const stats=document.createElement("details");
  stats.innerHTML="<summary>Statistiche e limiti della raccolta</summary>";
  for(const [key,value] of Object.entries(cats)){
    const p=document.createElement("p");p.textContent=(categories54[key]||key)+": "+value;stats.append(p);
  }
  const why=totals.reconstructed_broad_filters||{};
  for(const [reason,count] of Object.entries(why)){
    const p=document.createElement("p");p.textContent=reason+": "+count+" casi (ricostruzione, non causa dimostrata)";stats.append(p);
  }
  for(const [reason,count] of Object.entries(totals.not_verified||{})){
    const p=document.createElement("p");p.textContent="Non verificati · "+reason+": "+count;stats.append(p);
  }
  const auditErrors=coverage.reduce((n,c)=>n+(c.audit_errors||0),0);
  if(auditErrors){const p=document.createElement("p");p.textContent="Errori raccolta audit: "+auditErrors;stats.append(p);}
  const note=document.createElement("small");
  note.textContent="Campione descrittivo di rialzi osservati, senza confronto completo con titoli non saliti. Non è un test predittivo e non modifica i segnali.";
  stats.append(note);section.append(stats);
  exportButtons5(section,"audit opportunità giornaliere",state);
}
const style54=document.createElement("style");
style54.textContent=`
#missedDaily54{margin-bottom:20px;padding:8px 0;border-bottom:1px solid color-mix(in srgb,var(--fg) 20%,transparent)}
.auditCounts54{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:5px;margin:12px 0}
.auditCounts54>div{background:color-mix(in srgb,var(--fg) 6%,var(--card));border-radius:8px;padding:8px 4px;text-align:center}
.auditCounts54 strong{display:block;font-size:1.45em}.auditCounts54 small{font-size:.77em}
.auditControls54{display:flex;flex-wrap:wrap;gap:6px;margin:12px 0}
.auditControls54 label{flex:1;min-width:110px;font-size:.8em}.auditControls54 select,.auditControls54 input{display:block;width:100%;margin:4px 0}
.auditCase54{border-top:1px solid color-mix(in srgb,var(--fg) 15%,transparent)}
.auditCase54>summary{display:flex;align-items:center;justify-content:space-between;gap:8px}
.auditCase54>summary span{min-width:0}.auditCase54>summary small{display:block}.auditCase54>summary>strong{flex-shrink:0}
.auditBody54{padding:0 6px 12px}.auditPlot54{display:block;width:100%;height:auto;max-height:160px;margin:6px 0}
.auditTable54{font-size:.76em;table-layout:fixed}.auditTable54 td,.auditTable54 th{padding:5px 2px;text-align:right}.auditTable54 td:first-child,.auditTable54 th:first-child{text-align:left}
#missedDaily54 button[hidden]{display:none}
`;
document.head.append(style54);


// Research-only radar: first observation and subsequent close performance.
function renderRecovery55(page, main) {
  if (page !== "scan") return;
  const section = document.createElement("article");
  section.id = "recovery55";
  section.innerHTML = "<h2>Recuperi tecnici promettenti</h2><p>Osservazione sperimentale, separata dalla TOP 3. Nessun acquisto virtuale o avviso automatico.</p>";
  const state = data.recovery55;
  const rows = Object.values(state?.records || {});
  const active = rows.filter(r => r.status === "active" && !r.stale)
    .sort((a,b) => b.first.rvol-a.first.rvol || b.first.observed_at.localeCompare(a.first.observed_at));
  const recent = rows.filter(r => r.status !== "active" || r.stale)
    .sort((a,b) => b.first.observed_at.localeCompare(a.first.observed_at));
  const banner = document.createElement("p");
  banner.textContent = state?.blocks ? active.length + " in osservazione · " +
    state.completed + " conclusi · " + state.blocks + "/" + state.total_blocks +
    " blocchi con radar · " + shortDate5(state.updated) : "In attesa delle prime scansioni del nuovo radar.";
  section.append(banner);
  const formatVol = v => Number.isFinite(v) ? v.toLocaleString("it-IT",{maximumFractionDigits:2})+"×" : "n/d";
  function addRow(parent,r) {
    const d = document.createElement("details");
    d.className = "recoveryCard55";
    const f = r.first, l = r.latest;
    const label = r.status === "completed" ? "Concluso" : r.status === "blocked" ?
      "Dati sospesi" : r.stale ? "Da aggiornare" : "In osservazione";
    const news = (data.rows || []).find(x => x.symbol === r.symbol && x.news?.status === "available");
    const relevant = (news?.news?.items || []).filter(x => ["catalizzatore possibile","rischio","indiscrezione"].includes(x.label));
    const sector = (data.monitor?.sectors || []).find(x => x.name === r.sector);
    d.innerHTML = `<summary>${esc(r.name)} (${esc(r.symbol)}) · ${esc(label)} · ${percent51(l.return_pct)}</summary>
      <p><small>Prima osservazione: ${esc(shortDate5(f.observed_at))} · chiusura ${esc(f.date)}</small></p>
      <div class="quick51"><div><small>Ribasso precedente</small><strong class="neg51">${percent51(f.drawdown_pct)}</strong></div>
      <div><small>Primo recupero</small><strong class="pos51">${percent51(f.change_pct)}</strong></div>
      <div><small>Volumi al recupero</small><strong>${formatVol(f.rvol)}</strong></div>
      <div><small>Dal prezzo osservato</small><strong class="${l.return_pct < 0 ? "neg51" : "pos51"}">${percent51(l.return_pct)}</strong></div></div>
      <p>Prezzo iniziale: ${esc(price51(f.price,r.currency))} · ultima chiusura: ${esc(price51(l.price,r.currency))} (${esc(l.date)}) · ${esc(l.sessions)}/10 sedute.</p>
      <p>5 sedute: ${percent51(r.horizons?.["5"]?.return_pct)} · 10 sedute: ${percent51(r.horizons?.["10"]?.return_pct)}</p>
      <p>Settore: ${esc(r.sector || "n/d")}${sector && Number.isFinite(sector.median) ? " · mediana dei titoli analizzati a 5 sedute: "+percent51(sector.median) : ""}.</p>
      <p><strong>Catalizzatori e rischi:</strong> ${news ? "Notizie dell'ultima analisi approfondita associata (da verificare).":"Non verificati dal radar tecnico."}</p>
      ${relevant.slice(0,3).map(x=>`<p><small>${esc(x.label)} · ${esc(x.date)} · ${esc(x.title)} ${safeLink(x.url)?`<a href="${esc(x.url)}" target="_blank" rel="noopener">Fonte</a>`:""}</small></p>`).join("")}
      ${r.reason ? "<p>"+esc(r.reason)+"</p>" : ""}
      <small>Rendimento teorico tra chiusure, senza costi, non un prezzo eseguibile o una probabilità di rialzo.</small>`;
    parent.append(d);
  }
  active.slice(0,3).forEach(r=>addRow(section,r));
  if (active.length > 3 || recent.length) {
    const more = document.createElement("details");
    const title = document.createElement("summary");
    title.textContent = "Altre osservazioni e storico recente (" + (Math.max(0,active.length-3)+recent.length) + ")";
    more.append(title);
    [...active.slice(3), ...recent].forEach(r=>addRow(more,r));
    section.append(more);
  }
  if (state?.blocks && !active.length) section.append(document.createTextNode("Nessuna opportunità attiva rilevata nei blocchi disponibili."));
  if (state) exportButtons5(section,"recuperi tecnici",state);
  const optimize = main.querySelector("#optimize51");
  if (optimize) optimize.before(section); else main.append(section);
}


// Independent post-close research, rendered separately from operational signals.
function renderTop30(page, main) {
  if (page !== "history") return;
  const state = data.monitor?.top30;
  const reports = state?.sessions || {};
  const dates = Object.keys(reports).sort().reverse();
  const article = document.createElement("article");
  article.id = "top30";
  article.innerHTML = "<h2>Top 30 rialzi USA</h2><p>Quanti lo scanner aveva già individuato prima del rialzo?</p>";
  main.prepend(article);
  if (!dates.length) {
    const message = document.createElement("p");
    message.textContent = state?.status || "In attesa della prima seduta conclusa.";
    article.append(message);
    return;
  }
  if (state?.last_attempt) {
    const status = document.createElement("small");
    status.textContent = "Ultimo tentativo: " + shortDate5(state.last_attempt) +
      (state.attempted_session ? " · seduta " + state.attempted_session : "") + " · " + (state.status || "");
    article.append(status);
  }
  const label = document.createElement("label");
  label.textContent = "Seduta ";
  const choose = document.createElement("select");
  choose.setAttribute("aria-label", "Seduta Top 30");
  for (const date of dates) {
    const option = document.createElement("option");
    option.value = option.textContent = date;
    choose.append(option);
  }
  label.append(choose); article.append(label);
  const area = document.createElement("div"); article.append(area);
  const labels = {...categories54, intercettata_prima:"Segnalata nei 5 giorni precedenti",
    candidato_generale:"Candidata nella scansione generale"};
  const draw = () => {
    const r = reports[choose.value], sum = r.summary || {};
    const count = r.rows?.length || 0;
    const old = r.ranking_version !== 2;
    area.innerHTML = `${old ? '<p><strong>Classifica precedente alla 5.6.1: non certificata; possibili strumenti non azionari o quotazioni di altre sedute.</strong></p>' : ''}
      <div class="auditCounts54"><div><strong>${count}/30</strong><small>In classifica</small></div>
      <div><strong>${sum.prior_confirmed ?? "—"}</strong><small>Verificate e segnalate prima</small></div>
      <div><strong>${sum.verified || 0}</strong><small>Rialzi verificati</small></div></div>
      <p><small>${esc(r.source || "")} · ${esc(r.scope || "")} · ${esc(r.ranking_status || "")}.${!r.finished || count < 30 ? " Dati parziali." : ""}</small></p>
      <p><strong>${old ? "n/d" : esc(n54(sum.capture_pct,"%"))}</strong> intercettate tra i ${sum.coverage_denominator || 0} casi con rialzo verificato e copertura documentata. Non è una probabilità predittiva.</p>`;
    for (const x of r.rows || []) {
      const row = document.createElement("details");
      row.className = "auditCase54";
      const label = labels[x.category] || "Non valutabile";
      const score = x.signal?.score ?? x.original?.score;
      const rs = Array.isArray(x.original?.reasons) ? x.original.reasons : [];
      row.innerHTML = `<summary><span>${esc(String(x.rank))}. ${esc(x.symbol)} · ${esc(x.name || "")}<small>${esc(label)} · ${esc(x.quality || "")}</small></span><strong class="pos51">+${esc(n54(x.return_pct,"%"))}</strong></summary>
        <div class="auditBody54"><p><strong>Prima del rialzo:</strong> ${esc(n54(x.prior_return_pct,"%"))} in 5 sedute · volume massimo ${esc(n54(x.max_rvol,"×"))}.</p>
        <p>Voto originario: ${esc(n54(score))}${score == null ? "" : "/100"}${x.signal ? " · segnalazione "+esc(shortDate5(x.signal.at)) : x.original ? " · analisi "+esc(shortDate5(x.original.at)) : ""}.</p>
        ${rs.length ? "<p>Motivi registrati: "+esc(rs.join(" · "))+"</p>" : ""}
        ${x.quality_reason ? "<p>"+esc(x.quality_reason)+"</p>" : ""}
        ${x.broad_reasons?.length ? "<p>Filtri precedenti (ricostruiti, non causa certa): "+esc(x.broad_reasons.join(" · "))+"</p>" : ""}
        ${x.days?.length ? `<table class="auditTable54"><thead><tr><th>Seduta</th><th>Prezzo</th><th>Var. %</th><th>Volume rel.</th></tr></thead><tbody>${x.days.map(d=>`<tr><td>${esc(d.date.slice(5))}</td><td>${esc(n54(d.close))}</td><td>${esc(n54(d.change,"%"))}</td><td>${esc(n54(d.rvol,"×"))}</td></tr>`).join("")}</tbody></table>` : "<small>Dati precedenti insufficienti o non verificati.</small>"}
        <small>Notizie non ricostruite. Nessuna modifica alle segnalazioni originali.</small></div>`;
      area.append(row);
    }
  };
  choose.addEventListener("change", draw); draw();
  exportButtons5(article, "audit top 30", state);
}


// 5.6.1: prospective watch cohort, never an operational signal.
function renderNear561(page, main) {
  if (page !== "scan") return;
  const state = data.monitor?.near561;
  const rows = Object.values(state?.records || {}).filter(r =>
    Date.parse(state?.updated) - Date.parse(r.first?.observed) <= 45*86400000
  ).sort((a,b)=>Date.parse(b.first.observed)-Date.parse(a.first.observed)||b.first.score-a.first.score);
  const card = document.createElement("article");
  card.id = "near561";
  card.innerHTML = `<h2>Azioni sotto osservazione</h2><p>Voto 50–59/100, escluse solo per il punteggio. <strong>Non sono segnali di acquisto.</strong></p>
    <small>${state?.updated ? esc(shortDate5(state.updated))+" · "+esc(state.status || "") : "In attesa delle nuove scansioni."} · ${rows.length} osservazioni recenti</small>`;
  if (rows.length) {
    const detail = document.createElement("details");
    detail.innerHTML = `<summary>Vedi i titoli osservati</summary>${rows.slice(0,30).map(r=>`<div class="auditCase54"><strong>${esc(r.symbol)} · ${esc(r.name)}</strong><small>Voto originario ${esc(r.first.score)}/100 · ${esc(shortDate5(r.first.observed))}</small><p>Variazione tra chiusure osservate: ${r.quarantine ? "da verificare (movimento anomalo)" : pct52(r.latest?.return_pct)}.</p></div>`).join("")}
      <small>Prezzi di chiusura in valuta locale, non esecuzioni. Rendimenti indicativi, senza verifica indipendente di rettifiche o sessioni mancanti. Max 30 recenti, elenco completo nell'export.</small>`;
    card.append(detail);
  }
  exportButtons5(card,"azioni sotto osservazione",state ?? null);
  main.append(card);
}
