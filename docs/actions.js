// Only these compiled actions can run. No string evaluation.
function sharedValue(source) {
  switch (source) {
    case "report()":
      return report();
    case "data.monitor":
      return data.monitor;
    case "data.paper":
      return data.paper;
    case "optimization43()":
      return optimization43();
    case "allBooks43()":
      return allBooks43();
  }
  const book = /^data\.paper\.books\['([A-K])'\]$/.exec(source);
  if (book) return data.paper.books[book[1]];
  throw Error("Origine non ammessa");
}
const handlers = {
  scan() {
    show("scan");
  },
  history() {
    show("history");
  },
  paper() {
    show("paper");
  },
  favorites() {
    show("fav");
  },
  settings() {
    show("settings");
  },
  optimize() {
    show("scan");
    $("optimize51")?.scrollIntoView({ block: "start" });
  },
  refresh() {
    load();
  },
  closeAnalysis() {
    const d = this.closest("details");
    d.open = false;
    d.querySelector("summary").scrollIntoView({ block: "center" });
  },
  shareSource() {
    shareData(sharedValue(this.dataset.source), this.dataset.kind);
  },
  copySource() {
    copyPrompt422(sharedValue(this.dataset.source), this.dataset.kind, this);
  },
  shareCompany() {
    shareData(
      [...data.rows, ...data.history].find(
        (x) => x.symbol === this.dataset.symbol,
      ),
      "azienda",
    );
  },
  copyCompany() {
    copyPrompt422(
      [...data.rows, ...data.history].find(
        (x) => x.symbol === this.dataset.symbol,
      ),
      "azienda",
      this,
    );
  },
  downloadReport() {
    exportData(report(), "report-5.0.1");
  },
  sharePortfolios() {
    shareData(data.paper, "portafogli");
  },
  copyPortfolios() {
    copyPrompt422(data.paper, "portafogli", this);
  },
  exportStrategies() {
    exportData(data.paper, "portafogli");
  },
  shareSignal() {
    shareData(data.history[Number(this.dataset.index)], "azienda");
  },
  copySignal() {
    copyPrompt422(data.history[Number(this.dataset.index)], "azienda", this);
  },
  closeDetails() {
    this.closest("details").open = false;
  },
  changeTheme() {
    theme(this.value);
  },
  buyManual() {
    manualBuy42();
  },
  sellManual() {
    manualSell42(this.dataset.s);
  },
  exportManual() {
    exportData(
      get("manual5-zero01", { cash: 20000, open: {}, closed: [] }),
      "manuale",
    );
  },
  exportCsv() {
    csv42(
      Object.entries(data.paper?.books || {}).flatMap(([k, b]) =>
        b.closed.map((x) => ({ ...x, strategy: k })),
      ),
      "operazioni",
    );
  },
  backup() {
    exportData(data, "backup-scanner");
  },
  changeFont() {
    save("font42", this.value);
    document.body.style.fontSize = this.value + "px";
  },
  downloadConfig() {
    downloadConfig42();
  },
  copyIsin() {
    navigator.clipboard.writeText(this.dataset.isin);
  },
  shareStrategy() {
    shareData(
      {
        strategy: this.dataset.book,
        book: data.paper.books[this.dataset.book],
      },
      "strategia",
    );
  },
  copyStrategy() {
    copyPrompt422(
      {
        strategy: this.dataset.book,
        book: data.paper.books[this.dataset.book],
      },
      "strategia",
      this,
    );
  },
  downloadTrailing() {
    freeConfig();
  },
  saveRules() {
    saveRules42();
  },
  exportAnalysis() {
    exportData(optimization43(), "ottimizzazione43");
  },
  exportMissed() {
    exportData(data.monitor, "opportunita43");
  },
  exportPortfolios() {
    exportData(allBooks43(), "portafogli");
  },
  saveNote() {
    saveOptimization43();
  },
  exportNotes() {
    exportData(
      JSON.parse(localStorage.getItem("optimization5-zero01") || "[]"),
      "ottimizzazioni",
    );
  },
};
for (const event of ["click", "change"])
  document.addEventListener(event, (e) => {
    const node = e.target.closest("[data-" + event + "]");
    if (!node) return;
    const key = node.dataset[event];
    if (Object.hasOwn(handlers, key)) handlers[key].call(node);
  });
load();

