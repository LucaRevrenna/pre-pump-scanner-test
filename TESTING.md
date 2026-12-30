# Collaudo eseguito il 17 dicembre 2026

## Aggiornamento 5.0.1

Da un clone con cronologia completa usare `python dayzero.py verify`, `python -m unittest discover`, `python browser_check.py` e `python audit501.py`. Il confronto usa le fotografie 095d70c, 0edfd01 e 0d3146b. I test sintetici non contattano Yahoo. Per la verifica manuale a mercati aperti confrontare le barre concluse con il calendario locale, registrare il ritardo e controllare che le barre senza scambi non causino operazioni. I test Chromium simulano Web Share e usano una copia locale filtrata.

[Rapporto post-installazione](reports/5.0.1.md)

## Riproduzione

Usare i comandi in README.md in una copia isolata. `python -m unittest discover` include 29 test preesistenti e 42 aggiuntivi. `python browser_check.py` costruisce l'artefatto locale in una directory temporanea, avvia un server locale e usa Chromium. `python live_check.py` e `python live_check.py --wide` sono facoltativi e usano Yahoo in lettura. Non eseguono deliver.py o il workflow. Servono rete e tempo di mercato adeguato. Con tutte le borse chiuse l'asserzione sulle barre intraday può fallire. Queste prove utilizzano copie temporanee, azzerano la quarantena solo nella copia e limitano l'universo. I risultati cambiano con l'orario.

## Evidenze

- Backup Git verificato. Configurazione e otto JSON in docs identici byte per byte alla base. I dati reali del dispositivo non sono disponibili.
- Python 3.12.14, pandas 2.3.3, yfinance 1.8.0. Installazione pulita da requirements.txt riuscita e pip check senza incompatibilità. NumPy e calendari emettono avvisi di deprecazione. I 71 test sono passati localmente. Sono inclusi errori simulati 401, 403, 429, 503 e timeout, attesa progressiva, 145 errori su 145, strumenti esclusi, cache, quarantena, cambi e pence, sedute, replay incrementale, ritardi e timezone, recupero barre, migrazione, configurazione, costi, target, gap, trailing, minuti, test statistici, antispam, scadenze e blocco invii.
- [Prima CI GitHub](https://github.com/LucaRevrenna/pre-pump-scanner-test/actions/runs/50113774929) riuscita su 48750aa con 59 test, generazione .site e Chromium. Per il risultato della punta consultare i controlli della PR.
- Chromium locale a 1280×844 e 390×844, verifica delle cinque sezioni principali, nessun overflow orizzontale nelle viste provate, selezione dei temi, filtro 60, download dei 12 portafogli, condivisione nativa simulata, acquisto e vendita manuali fittizi, redazione, registrazione del service worker e riavvio offline. Nessun dispositivo Android fisico, nessuna trasmissione a ChatGPT.
- Yahoo in lettura. Prima verifica con AAPL, MSFT, NVDA, ENI.MI, VOD.L, 0700.HK, 7203.T, BHP.AX, HMD.AX, HAVI.OL, SSL.MI e RNTZ. Per ciascuno metadati e serie 1d/5m non vuote. L'analisi di qualità nel campione a 12 ha accettato 10 titoli. Aggiunti SAP.DE, OR.PA, RY.TO, ASML.AS, NESN.SW, 9984.T, PLS.AX, 1211.HK, AZN.L, GME, AMC e LUNR.
- Primo test ampliato con 19/24 approfondite. Il codice EBS di NESN.SW richiedeva il calendario XSWX. Un test successivo ha mostrato una contesa SQLite di yfinance. Ripetendo in sequenza il download generale ha ricevuto serie per 24/24. Un controllo successivo del filtro generale ha segnalato una seduta mancante per 9984.T. Analisi approfondite valide 20/24. 0700.HK, 7203.T, 9984.T e 1211.HK senza Close il 17 dicembre anche nelle interrogazioni a 1 mese, 3 mesi e 15 anni. Intraday 17/20 con tre esclusioni per barra sospetta o mercato chiuso (BHP.AX, HMD.AX, PLS.AX). Doppia elaborazione portafogli senza errori riportati, seguita da monitor, radar e calendario. Il radar fuori finestra non dimostra l'esecuzione di una vera operazione after-hours.
- Brier Skill Score delle analogie sul +20% entro 90 sedute nel campione ampliato, rispetto alla frequenza di training. Finestre con inizio 17/05/2024, 17/01/2025 e 19/09/2025, rispettivamente +0,02437, +0,02747 e −0,00620. Segno non stabile. Queste finestre riguardano il pool storico esteso nel collaudo, non 24 previsioni future.
- La ripetizione del test live su cbe0667 ha confermato 24 serie, 20 approfondite e 17 aggiornamenti intraday. La modifica successiva riguarda solo il collaudo browser e i documenti. La [CI della PR](https://github.com/LucaRevrenna/pre-pump-scanner-test/actions/runs/50115821995) ha superato i controlli. Per evitare download lenti nella CI parallela si preferisce il browser installato sul runner. Il backup è stato anche clonato in una cartella temporanea e verificato sui nove JSON. Nessuna prova di un intero universo da 14.513 simboli o di una settimana di automazione. Nessuna notifica reale, nessun deploy. I test su dati fittizi non certificano la puntualità dei prezzi.

## Riesame successivo alla base 9c818aa

94 test locali con python -m unittest discover. python browser_check.py usa profili Chromium persistenti in cartella temporanea. python scale_check.py verifica persistenza e universo offline. Le prove facoltative python history_check.py, python live_check.py --wide e python universe_check.py interrogano Yahoo in lettura. Eseguirle separatamente rispettando i limiti. L'ultima scrive nella directory temporanea indicata a console. Non versionare risposte grezze. [Risultati e limiti](reports/audit.md) e [matrice delle prove](reports/review.md).

## Verifica preinstallazione

[Prove mirate](reports/preinstall.md). Eseguire python -m unittest discover, python browser_check.py e, per la sola crescita, python -c "from scale_check import growth; growth()". I test di test_ready.py non inviano messaggi e non richiedono Yahoo. Il backup 4.3.3 è stato clonato in una cartella temporanea e confrontato tramite SHA-256.

## Giorno Zero

Eseguire `python dayzero.py verify`, `python -m unittest discover` e `python browser_check.py`. I test in test_dayzero.py lavorano in cartelle temporanee, controllano anche il calendario, la ripetizione del dispatch, le impronte LEGACY se il commit è disponibile e la prima selezione con osservazioni simulate. Il workflow di verifica scarica la cronologia completa. Chromium prova lo stato in attesa e poi una copia sintetica avviata. Per i risultati del campione finanziario vedere [GIORNO_ZERO.md](GIORNO_ZERO.md).


## 5.1 – Interfaccia semplificata

Prove locali eseguite su copia: `python -m unittest -v test_company_profile` (3/3), `node test_ui51.cjs` (logica di preventivi/consenso, orizzonti, frequenze mancanti, prezzi e escaping), `node --check docs/*.js` (singoli file), compilazione Python dei file modificati. Il browser Chromium locale non è utilizzabile (eseguibile mancante), e non sono installate tutte le dipendenze del motore. Il collaudo di regressione completo resta al workflow Test isolati della PR. Aggiornato browser_check.py per verificare card, orizzonte, target e diagnostica collassata oltre ai test PWA/esportazioni precedenti. Nessuna prova Android fisica, nessuna chiamata Yahoo reale nel collaudo 5.1, nessun invio, nessuna pubblicazione. Prima del merge controllare esito CI e confronto file rispetto al main corrente. Dopo il merge aggiornare l'app e attendere la normale cache metadata (fino a circa 24 h) per i profili dei titoli.


## 5.2 · Benchmark SWDA

Prove sintetiche isolate: `python -m unittest -v test_benchmark52` verifica
assenza di look-ahead, dati mancanti, base prezzo effettivamente segnalato
invece di prezzo tecnico, FX, differenze, costi, drawdown e conservazione
di storico/portafogli. `node --check docs/*.js` per singoli file; compilazione
Python del nuovo modulo e integrazione. Browser_check include fixture benchmark
e verifica versione, vista storico/portafogli ed export. CI completa richiesta
prima del merge; nessun download Yahoo live o verifica Android fisica in locale.


## 5.3 · Grafici portafogli

Browser_check.py verifica nelle due dimensioni desktop e smartphone: presenza
dei grafici A–K, apertura su richiesta, caso senza dati, disegno Canvas,
valori percentuali e in EUR, passaggio da vista daily a recente, selezione
interattiva, priorità allo storico daily, esclusione dei campioni invalidi,
deduplicazione, integrità del book e assenza di overflow orizzontale.
Fixture sintetiche isolate; nessuna interrogazione aggiuntiva a Yahoo.
Resta da verificare la PWA sul dispositivo Android fisico prima dell'uso.

## 5.4 · Audit delle opportunità giornaliere

`python -m unittest -v test_missed54`: prove isolate su fixture sintetiche,
senza richieste esterne; verifica raccolta prima del rialzo, chiusura ridotta,
split, lacune, Giorno Zero, categorie basate su orari effettivi, assenza di
look-ahead, coda e deduplicazione, lettura archivio compressa e non mutazione.
`python -m py_compile broad.py missed54.py schedule42.py browser_check.py`,
`node --check docs/app5.js` e `node --check docs/sw.js`.
Browser_check verifica UI, grafico, ricerca, filtro categorie, export e
larghezza desktop/mobile, con fixture. CI isolata richiesta prima del merge.
Quota Yahoo, tempo reale di raccolta, copertura e crescita da verificare
nelle scansioni successive; nessun invio o deploy durante il collaudo.


## 5.4.1 · Voto originale nello Storico

Browser_check.py verifica a 1280 e 390 pixel il voto visibile accanto al
nome, lo snapshot originale in presenza di un voto attuale diverso, i dati
mancanti, la compatibilità con record privi di snapshot e l'assenza di
overflow. Nessun aggiornamento dello storico; fixture sintetiche isolate.
CI completa richiesta prima del merge; nessun dispositivo Android fisico.


## 5.5 · Radar recuperi tecnici

`python -m unittest -v test_recovery55`: fixture OHLCV sintetiche,
filtri, split, identità, prime osservazioni non retrodatate, maturazione
5/10 sedute, prezzo revisionato, dati mancanti, record immutati, staleness.
Browser_check prova radar e export desktop/mobile. Compilazione Python e
Node syntax check; CI isolata richiesta prima del merge. Nessun dato live,
notifica o deploy durante il collaudo.


## 5.6 – Top 30 USA
`python -m unittest -v test_top30`: cinque test isolati passati in locale; ranking senza soglia, esclusione ETF / timestamp stale, punteggi originali, finestra as-of e assenza di look-ahead, denominatore e riconciliazione.
Compilazione Python e Node syntax check passati. Test Browser_check aggiunto per export, selezione seduta, dettaglio, dati parziali e mobile; CI completa e controllo Yahoo reale necessari prima dell'attivazione. Nessuna chiamata reale ai provider, notifica o deploy durante lo sviluppo.


## 5.6.1

Prove isolate test_top30, test_benchmark52, test_near561: esclusioni directory, timestamp stale, storico prima di evento non confermato, candela SWDA incompleta, assenza seduta, isolamento radar e quarantena. Browser fixture e CI richieste prima del merge; occorre una scansione reale per verificare i provider.
