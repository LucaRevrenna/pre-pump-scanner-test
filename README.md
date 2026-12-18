# PRE-PUMP SCANNER 5.0

## Aggiornamento 5.0.1

La 5.0 è installata sul repository di test. La patch conserva il Giorno Zero già attivo. Per l'aggiornamento usare esclusivamente la prima sezione di [COLLAUDO.md](COLLAUDO.md).

[Rapporto post-installazione](reports/5.0.1.md)

[Collaudo del solo repository di test](COLLAUDO.md) · [Riesame mirato](reports/preinstall.md)

Branch di sviluppo per il monitoraggio sperimentale di azioni internazionali. Nessun collegamento a broker o ordine reale. Il ramo operativo rimane separato. Leggere [limiti](KNOWN_ISSUES.md) e [checklist](ACCEPTANCE_CHECKLIST.md) prima di un rilascio.

## Installazione locale

Usare Python 3.12 su Linux, nella radice del checkout.

```bash
python3.12 -m venv ../venv-scanner
source ../venv-scanner/bin/activate
python -m pip install -r requirements.txt
python -m pip check
python -m unittest discover
python -m playwright install chromium
python browser_check.py
```

Per una copia locale filtrata eseguire una volta `python storage.py` in un checkout di prova senza .site preesistente, quindi `python -m http.server 8000 --bind 127.0.0.1 --directory .site`. La dashboard parte in attesa del [Giorno Zero](GIORNO_ZERO.md). Dati nuovi richiedono un aggiornamento controllato. Non lanciare schedule42.py per il collaudo.

## Uso

La prima schermata mostra al massimo tre qualificati e permette di espandere gli altri. I filtri personali possono nascondere risultati. La disponibilità su Fineco è un'indicazione inserita dall'utente. In Impostazioni si salvano le preferenze locali e si esportano i parametri del server. L'esportazione non li attiva. Le posizioni già aperte mantengono le regole originali.

Su Chrome Android, dopo l'eventuale pubblicazione HTTPS, aprire la dashboard, usare Installa app o il menu del browser e riaprire l'app online per popolare la cache. In modalità offline controllare l'età dei dati. Preferiti e portafoglio manuale dipendono dal dispositivo e dal profilo. Esportarli prima di cancellare i dati del browser.

In Ottimizza algoritmo scaricare il JSON, esaminarlo, copiare il prompt breve e allegare il file manualmente a ChatGPT. Il file può contenere dati personali delle operazioni e note. La condivisione nativa dipende dal dispositivo. Codex può esaminare la proposta e confrontarla con la checklist. Nessuna modifica dell'algoritmo viene applicata dal pulsante.

## Pubblicazione futura, solo dopo approvazione

1. Controllare PR, CI, archivio, costi e limiti del piano gratuito. La pubblicazione va sospesa se il piano richiede spesa. Verificare che GitHub Pages usi GitHub Actions e che i permessi di scrittura siano limitati al processo autorizzato.
2. Sospendere temporaneamente le scansioni e creare un nuovo backup della punta operativa e dei dati browser. Confrontare main corrente con la base del branch. Conservare separatamente i JSON precedenti e il replay LEGACY. Seguire la procedura di avvio singolo in COLLAUDO.md. Non ripristinare file vecchi sopra lo stato corrente.
3. Provare la migrazione in copia, completare i controlli in ROADMAP.md, verificare gli esiti e ottenere l'approvazione esplicita. Solo allora integrare il codice. Le pianificazioni richiedono ENABLE_SCANS=1. Non configurare NTFY_TOPIC durante le prove senza notifiche.
4. Dopo l'attivazione approvata osservare l'esecuzione di ogni finestra, gli errori, il watchdog e il confronto tra l'artefatto filtrato e la dashboard. Verificare l'installazione su Android. Attivare le consegne solo dopo verifica delle code e autorizzazione.

## Ripristino

Il backup locale esterno è /workspace/pre-pump-433.bundle. Per verificarlo eseguire `git bundle verify /workspace/pre-pump-433.bundle` e per ispezionarlo usare `git clone /workspace/pre-pump-433.bundle /tmp/revisione-433` con destinazione nuova. Anche il commit 54632d0 conserva il punto di partenza. Il bundle include la storia Git del checkout, non impostazioni GitHub, segreti né localStorage. Per un rollback futuro disabilitare le esecuzioni, salvare lo stato più recente, provare la versione precedente in isolamento e riportare solo il codice con una PR di ripristino. Conservare sempre dati e checkpoint 5.0 separatamente. Non azzerare il branch operativo.

[Progetto](PROJECT.md) · [Test](TESTING.md) · [Registro](CHANGELOG.md) · [Piano](ROADMAP.md) · [Specifiche](SPECIFICATION.md) · [Audit](AUDIT_5.md)
