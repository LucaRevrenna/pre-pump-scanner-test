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
    "PRE-PUMP-5.0.1-" +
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
  heading.textContent = "PRE-PUMP SCANNER 5.0.1 · Giorno Zero";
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
      ? "Copertura univoca del ciclo corrente · " +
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
  m.prepend(card);
}
function show(p) {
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
