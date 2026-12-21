# Progetto 5.0

## Aggiornamento 5.0.1

La 5.0.1 separa le barre regolari di cinque minuti dagli avvisi orari. portfolio.py deriva le attese dal ledger senza inserire ordini. storage.py arricchisce solo la copia filtrata della dashboard con calendario, copertura e audit ML. Il ciclo riparte dalla partizione 0. Le chiavi locali e l'identificativo dell'esperimento rimangono invariati.

[Rapporto post-installazione](reports/5.0.1.md)

## Flusso e regole

GitHub Actions pianifica schedule42.py. Il workflow operativo è limitato a main. In development-5.0 è previsto soltanto checks.yml. Il watchdog è un controllo separato di freschezza sullo stesso servizio. Non può rilevare un'indisponibilità totale di GitHub durante il guasto.

universe.py unisce Nasdaq Trader, screener internazionali Yahoo e SYMBOLS. instrument_status.json facoltativo mappa simboli normalizzati a oggetti con status (attivo, sospeso, delistato, rinominato), source HTTPS, as_of ed eventuale new_symbol. Occorre verificare la fonte prima dell'inserimento. L'assenza di dati non prova la cessazione delle negoziazioni.

broad.py partiziona per SHA-256 e salva lo stato dei lotti. I titoli interessanti richiedono identità, seduta conclusa e controvalore in euro. market.py usa calendari locali, storico Yahoo con cache temporanea, metadati con validità di 24 ore e cambio antecedente la seduta. Gli errori del fornitore sono separati dalle esclusioni. I file nella cache sono ricostruibili. FEED e disponibilità del provider non sono garantiti.

run.py seleziona fino a 100 candidati per volume oltre alla lista configurata. Non accetta come valido un tentativo con zero risultati o con meno del 50% di successi. Il 50% è una scelta prudenziale di salute operativa, indipendente dallo score. Le finestre 08:07, 16:30 e 23:07 in Italia sono recuperate tramite controllo orario dall’ultimo successo o dal primo slot fallito registrato. I recuperi multipli producono una fotografia attuale, senza segnali retrodatati. Senza evidenze iniziali si parte dalle ultime 24 ore.

engine.py calcola RVOL su 20 sedute precedenti, RSI 14, OBV su cinque, compressione 10/20 e resistenza sulle dieci sedute precedenti. Richiede RVOL almeno 3, variazione da −5 a +12%, cinque sedute da −20 a +25%, almeno 100.000 EUR. Punteggio tecnico con massimi 25/20/20/20/15. intelligence.py usa 0,5 × tecnico + 0,8 × notizie (massimo 25 prima della ponderazione) + 0,3 × frequenza percentuale degli analoghi +20% entro 90 sedute. Minimo 60, analoghi sufficienti, segnale tecnico e controllo notizie. Una notizia positiva non è necessaria. Fino a tre proposte. I titoli scartati conservano le motivazioni. La classificazione delle notizie è euristica.

Gli eventi individuali usano fino a 15 anni per raggiungere eventualmente 30 esempi separati da 90 sedute. Gli eventi aggregati nuovi restano limitati alla finestra quinquennale. Si conservano gli eventi già maturati. Almeno 50 analoghi di 20 aziende, massimo tre per simbolo. Le stime non sono garanzie di profitto. validation5.py separa tre blocchi temporali escludendo dal training eventi non maturati. Le metriche di classificazione usano il superamento della frequenza di riferimento. ml42.py mantiene il modello dimostrativo separato. Nessuna ottimizzazione automatica.

## Portafogli

A/B/C/D usano target 10/20/30/50 e stop 10. E usa target 100 e stop 20. F/J/K usano trailing 10/15/20. G e H usano breakout e pullback con esecuzione successiva e target 30, stop 10. I esce alla prima apertura osservabile della seduta seguente. Il trailing sostituisce lo stop fisso. Il portafoglio manuale usa localStorage e quotazioni EUR. Nessuna trasmissione automatica del portafoglio manuale al server.

config42.json imposta capital 20000, stake 1000, max_positions 20, max_sessions 90 ed entry_expiry_days 14. strategies è una mappa facoltativa da A a K di tp, sl, trail percentuali positivi o null. I parametri sono fotografati all'ingresso. Costi di esecuzione ordinari dello 0,2% per lato oltre alla commissione 0,19% con minimo 2,95 e massimo 19 euro. Gli scenari 0,1% e 0,5% misurano la sensibilità sullo stesso scambio, senza ricalcolare quantità ed esecuzione.

portfolio.py congela lo stato precedente, segnala inversioni e riproduce gli eventi successivi a livello globale. Il registro gzip contiene base, segnali, regole e barre. L'hash salvato in data.json deve combaciare. L'analisi di una barra può usare cinque minuti singoli completi e coerenti. In caso contrario si usa la regola prudenziale OHLC. Una marcatura sospetta richiede verifica. sync43.py protegge la sequenza UTC. Il rendimento dal prezzo tecnico, quello dal segnale e quello dalla prima apertura eseguibile sono distinti dai rendimenti netti.

## Persistenza e configurazione del server

storage.py valida e sostituisce atomicamente i singoli file. archive/v5 conserva revisioni compresse per categoria e mese e il checkpoint del replay. La cronologia Git conserva le versioni precedenti del checkpoint. Non è un database transazionale multi-file. La pubblicazione crea .site con un elenco esplicito di file e rimuove la coda e i campi sensibili noti. Se il repository è pubblico anche gli archivi Git possono essere letti. Non scrivere dati riservati nel repository.

Variabili facoltative SYMBOLS e FAVORITES con ticker separati da virgola, APP_URL per il link HTTPS, SEC_USER_AGENT con un contatto valido per EDGAR (www.sec.gov e data.sec.gov), COOLDOWN_SECONDS nel processo di consegna. L'assenza di un contatto disattiva EDGAR. ENABLE_PUSH deve essere impostata esplicitamente a 1 solo dopo autorizzazione. NTFY_TOPIC va solo nei segreti GitHub. deliver.py salva l'intenzione prima di inviare per ridurre i duplicati. Gli invii interrotti in fase sending richiedono riconciliazione. Verificare i permessi GitHub prima del rilascio.

Gli indicatori aggiuntivi sono sperimentali e non modificano la graduatoria. Momentum a 20 sedute, flusso monetario relativo al range ponderato per volume a 20 sedute, variazione settimanale relativa alla mediana dei concorrenti del settore analizzati nella stessa seduta. La dispersione dei rendimenti giornalieri e la sensibilità ai costi si riferiscono ai dati disponibili, senza annualizzazione.

## Comandi di installazione e controllo 5.0

Le variabili GitHub Actions ENABLE_SCANS, ENABLE_WATCHDOG ed ENABLE_PAGES attivano rispettivamente le scansioni pianificate, il controllo e il deploy solo se impostate a 1. Disattivare le scansioni ferma anche il watchdog, mentre workflow_dispatch resta disponibile su main. Per una prova senza pubblicazione e consegne usare ENABLE_PAGES=0 e ENABLE_PUSH=0. L'invio richiede ENABLE_PUSH=1 e secret NTFY_TOPIC, con COOLDOWN_SECONDS intero non negativo, APP_URL HTTPS e canale privato. Verificare permessi Actions, contents write e Pages con sorgente Actions prima di una futura abilitazione. Non inserire segreti negli archivi. Nessun interruttore modifica i permessi GitHub.

Il checkpoint intermedio è limitato al file archive/v5/broad_progress.json e richiede runner GitHub, main e SCANNER_CHECKPOINT=1 nel workflow operativo. Le sessioni compresse del replay devono essere conservate insieme al manifesto. Per il ripristino usare una copia coerente dello stesso commit. Il riepilogo delle coorti è in monitor.research.forward. [Metodi e limiti](reports/audit.md).


### 5.2 – valutazione indipendente del mercato

SWDA.MI è il benchmark EUR scelto dall'utente. Il modulo benchmark52.py,
eseguito separatamente dopo portfolio.py, usa solo informazioni osservabili
e non contribuisce allo score. Stato derivato in data.benchmark52, separato
da storico e ledger, con riferimenti temporali, confronto per segnale,
orizzonti fissi e buy & hold teorico per A–K dal Giorno Zero. Nessuna modifica
a investimenti virtuali o limiti. Nessun nuovo portafoglio. Le comparazioni
con dati assenti restano mancanti. Esportazioni di ricerca includono il
benchmark, il campione e la definizione; metodologie e limiti in KNOWN_ISSUES.md.
