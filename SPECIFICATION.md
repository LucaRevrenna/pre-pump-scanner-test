# SVILUPPO COMPLETO E DEFINITIVO — PRE-PUMP SCANNER 5.0

## 1. Obiettivo generale

Procedi con lo sviluppo completo della versione PRE-PUMP SCANNER 5.0 del repository LucaRevrenna/pre-pump-scanner-test, partendo dalla versione 4.3.3 e dall'audit tecnico completo effettuato il 17 dicembre 2026.

L'obiettivo è ottenere una piattaforma gratuita, stabile, affidabile, automatizzata e installabile su Android, capace di individuare azioni con potenziale di forte rialzo prima che inizi il movimento significativo.

La priorità non è generare molte segnalazioni, ma individuare poche opportunità di qualità, idealmente le migliori 2-3, e misurare oggettivamente l'efficacia dell'algoritmo.

Questa richiesta sostituisce le precedenti istruzioni di sviluppo e ne integra tutti i requisiti.

## 2. Autonomia di sviluppo

Ti autorizzo a completare autonomamente tutte le fasi, senza chiedere approvazioni intermedie.

- Implementa concretamente le modifiche, non limitarti a suggerirle.
- Risolvi tutti i problemi P0, P1, P2 e P3 individuati nell'audit.
- Individua e correggi eventuali ulteriori bug.
- Esegui i test dopo ogni fase.
- Non eliminare funzionalità esistenti senza una motivazione tecnica documentata.
- Mantieni una checklist permanente dei requisiti.
- Se raggiungi un limite di esecuzione, salva le modifiche e documenta esattamente il punto da cui riprendere.
- Chiedi il mio intervento soltanto in presenza di impedimenti non risolvibili autonomamente o decisioni sostanziali non previste.

## 3. Protezione del progetto

- Lavora esclusivamente sul repository pre-pump-scanner-test.
- Crea un backup completo della versione attuale.
- Utilizza un branch separato denominato development-5.0.
- Non modificare main.
- Non modificare il repository originale pre-pump-scanner.
- Non effettuare merge automatici.
- Non pubblicare la nuova versione senza approvazione.
- Preserva tutti gli archivi, i segnali, le configurazioni e i portafogli esistenti.
- Identifica i risultati storici potenzialmente compromessi dai bug precedenti.
- Non cancellare o correggere retroattivamente dati senza conservare gli originali e documentare le modifiche.
- Non inviare notifiche reali durante lo sviluppo.
- Non attivare workflow operativi dal branch di sviluppo.
- Non esporre credenziali, segreti o topic ntfy.
- Utilizza esclusivamente servizi, librerie e fonti dati gratuite.
- Non introdurre abbonamenti o API a pagamento.

## 4. Architettura e qualità del codice

- Correggi tutti i problemi architetturali evidenziati nell'audit.
- Impedisci l'esecuzione automatica dei moduli durante la loro importazione.
- Separa acquisizione dati, analisi, simulazione, notifiche e pubblicazione.
- Implementa scritture atomiche e validazione degli archivi.
- Conserva l'ultima versione valida dei dati.
- Migliora leggibilità e manutenibilità del codice.
- Rendi riproducibili le dipendenze Python.
- Utilizza versioni delle librerie compatibili e verificate.
- Integra i test automatici nei workflow di sviluppo.
- Uniforma tutti i riferimenti alla versione 5.0.
- Elimina duplicazioni e codice obsoleto soltanto dopo aver verificato che non siano necessari.

## 5. Affidabilità dei dati finanziari

Correggi prioritariamente il problema delle 145 analisi approfondite fallite su 145.

Implementa:

- Gestione centralizzata delle richieste Yahoo Finance.
- Cache persistente dei metadati aziendali già verificati.
- Cache delle quotazioni e dei cambi valutari.
- Riduzione delle richieste duplicate.
- Gestione controllata degli errori 401, 403, 429, 5xx e timeout.
- Backoff progressivo e sospensione temporanea delle richieste in caso di errori ripetuti.
- Distinzione fra indisponibilità del fornitore e strumenti finanziari non validi.
- Quarantena temporanea con motivazione, scadenza e tentativi di recupero.
- Normalizzazione verificata dei ticker internazionali.
- Identificazione delle società e delle borse di quotazione.
- Recupero dell'ISIN separato dall'analisi predittiva, senza bloccare le analisi di titoli già identificati.
- Pulsante per copiare l'ISIN.
- Collegamento corretto a TradingView.
- Esclusione di ETF, ETN, fondi, warrant, diritti, preferred shares, SPAC pre-merger e altri strumenti non coerenti con lo scanner.
- Distinzione fra titoli attivi, sospesi, delistati e rinominati.
- Verifica delle anomalie OHLCV.
- Identificazione di split e reverse split.
- Controllo delle sedute mancanti.
- Verifica dei movimenti percentuali estremi.
- Normalizzazione della liquidità in euro, considerando valute e unità di quotazione.
- Assegnazione stabile dei titoli alle partizioni di scansione.
- Conteggio corretto dei titoli distinti effettivamente analizzati.

Non utilizzare dati inventati, interpolazioni artificiali o identificazioni non verificate.

Mantieni l'obiettivo di monitorare azioni internazionali potenzialmente acquistabili dall'Italia. Non dichiarare verificata la disponibilità su Fineco quando non è possibile confermarla.

## 6. Algoritmo pre-pump

Mantieni l'obiettivo di individuare possibili rialzi del 20%, 50%, 100%, 500% e 1.000%, senza attribuire probabilità non supportate dai dati.

Analizza e migliora:

- Volume relativo RVOL.
- RSI.
- OBV.
- Compressione dei prezzi.
- Momentum.
- Accumulazione.
- Liquidità.
- Breakout.
- Pullback.
- Anomalie intraday.
- Catalizzatori societari.
- Notizie e indiscrezioni.
- Contesto settoriale.
- Analogie storiche.

Correggi il problema delle probabilità individuali matematicamente irraggiungibili.

Non abbassare arbitrariamente le soglie per aumentare il numero di segnali.

Non modificare pesi e parametri operativi senza una validazione cronologica comparativa. Le configurazioni alternative devono essere inizialmente sperimentali e separate.

Mantieni percorsi di qualificazione tecnica e basata sui catalizzatori, senza rendere obbligatoria la presenza di notizie positive.

Migliora l'analisi delle notizie distinguendo:

- Notizie pertinenti alla società.
- Notizie positive.
- Notizie negative.
- Indiscrezioni.
- Annunci ufficiali.
- Negazioni e contesto semantico.
- Notizie non disponibili.
- Notizie non ancora analizzate.

Utilizza fonti gratuite, compresi comunicati societari e SEC EDGAR quando disponibili.

Verifica che ogni candidato qualificato abbia ricevuto i controlli previsti prima della notifica.

Allinea completamente le soglie del backend, della dashboard, dello storico, delle notifiche e dei portafogli.

La TOP 3 deve mostrare i migliori titoli effettivamente qualificati, senza obbligare il sistema a produrre tre segnali quando non esistono opportunità valide.

Mantieni separate le pre-allerte, i segnali qualificati, i titoli in osservazione e i pump già in corso.

## 7. Pianificazione e automazione

Mantieni il funzionamento automatico anche a computer e smartphone spenti.

Conserva la pianificazione concordata:

- Scansione generale mattutina intorno alle 08:07 italiane.
- Scansione generale pomeridiana alle 16:30.
- Scansione generale serale intorno alle 23:07.
- Monitoraggio intraday selettivo dei migliori 20-30 candidati, dei preferiti e delle posizioni aperte.
- Radar americano nell'ultima ora di contrattazione.
- Verifica after-hours intorno alle 20:15 di New York.
- Aggiornamento periodico dell'universo.
- Report settimanale la domenica intorno alle 18:05 italiane.

Gestisci correttamente:

- Fusi orari.
- Ora solare e legale.
- Festività.
- Chiusure anticipate.
- Mercati asiatici, australiani, europei e americani.
- Ritardi di GitHub Actions.
- Scansioni saltate.
- Scansioni parzialmente riuscite.
- Scansioni completamente fallite.
- Concorrenza fra workflow.
- Recupero delle finestre mancanti.
- Checkpoint e ripresa delle elaborazioni.

Distingui sempre ultimo tentativo, ultimo successo e ultima scansione valida.

Implementa un sistema di controllo dello stato operativo e, se tecnicamente possibile gratuitamente, un watchdog indipendente.

Mostra nella dashboard:

- Ultima scansione effettiva.
- Ultima scansione riuscita.
- Prossima scansione prevista.
- Eventuali ritardi.
- Numero di titoli tentati e analizzati.
- Percentuale di successo.
- Errori e motivazioni.
- Stato normale, parziale, degradato o fallito.
- Età dei dati visualizzati.

Una scansione fallita non deve essere considerata completata con successo.

## 8. Notifiche e antispam

Mantieni ntfy come sistema gratuito di notifiche push.

Implementa:

- Coda persistente delle notifiche.
- Identificativi univoci degli eventi.
- Deduplicazione.
- Recupero degli invii falliti.
- Scadenza delle notifiche obsolete.
- Priorità per gli eventi urgenti.
- Cooldown configurabile.
- Distinzione fra pre-allerta, segnale qualificato, pump in corso, rischio e report.
- Limite delle nuove opportunità notificabili.
- Riepilogo dei segnali secondari.
- Protezione contro invii massivi accidentali.

L'obiettivo ordinario rimane ricevere soltanto le 2-3 opportunità migliori, evitando centinaia di notifiche. Le conferme significative e gli avvisi di rischio devono essere gestiti separatamente.

Verifica il sistema utilizzando notifiche simulate, senza invii reali durante il collaudo.

## 9. Simulatore dei portafogli virtuali

Mantieni tutti gli 11 portafogli automatici e il portafoglio manuale.

Configurazione iniziale:

- Capitale di 20.000 euro per portafoglio automatico.
- Investimento di 1.000 euro per operazione.
- Massimo 20 posizioni contemporanee.
- Nessuna leva.
- Nessuna posizione duplicata sullo stesso titolo nello stesso portafoglio.
- Durata massima ordinaria di 90 sedute.

Strategie:

- A: take profit +10%, stop loss -10%.
- B: take profit +20%, stop loss -10%.
- C: take profit +30%, stop loss -10%.
- D: take profit +50%, stop loss -10%.
- E: take profit +100%, stop loss -20%.
- F: trailing stop 10%.
- G: ingresso breakout, take profit +30%, stop loss -10%.
- H: ingresso pullback, take profit +30%, stop loss -10%.
- I: strategia post-market con uscita nella seduta successiva secondo le regole esistenti.
- J: trailing stop 15%.
- K: trailing stop 20%.
- Portafoglio manuale.

Mantieni le impostazioni personalizzabili per ciascun portafoglio.

Il trailing stop deve sostituire lo stop loss fisso quando attivato, come precedentemente concordato. L'eventuale combinazione delle due protezioni deve essere facoltativa.

Il trailing stop rimane disattivato di default nei portafogli ordinari e attivo nei portafogli F, J e K.

Le modifiche delle impostazioni devono riguardare le nuove operazioni, conservando le regole originali delle posizioni già aperte.

Correggi prioritariamente il problema delle operazioni elaborate fuori ordine cronologico.

Implementa:

- Registro globale degli eventi.
- Elaborazione cronologica deterministica.
- Checkpoint coerenti.
- Replay delle operazioni.
- Gestione dei dati ricevuti in ritardo.
- Divieto di utilizzare liquidità futura.
- Prezzo di ingresso realmente disponibile dopo il segnale.
- Gestione dei gap.
- Commissioni, spread e slippage.
- Cambi valutari storici.
- Barre a cinque minuti e, quando disponibili e utili, a un minuto.
- Gestione delle ambiguità intrabar.
- Take profit e stop loss raggiunti durante le candele.
- Gestione corretta dei trailing stop.
- Riconciliazione degli split.
- Recupero delle posizioni in quarantena.
- Gestione delle quotazioni mancanti.
- Indicazione dell'attendibilità dei rendimenti.
- Conservazione permanente delle curve patrimoniali giornaliere.
- Scenari di costo ottimistico, ordinario e prudenziale.

Mantieni la possibilità di ripristinare le impostazioni predefinite.

Per ogni operazione mostra:

- Titolo e ISIN.
- Data e ora del segnale.
- Data e ora dell'ingresso.
- Prezzo di ingresso.
- Quantità.
- Ultimo prezzo.
- Valore della posizione.
- Cambio valutario.
- Costi.
- Take profit.
- Stop loss.
- Trailing stop.
- Rendimento lordo e netto.
- Rendimento in euro e percentuale.
- Massimo e minimo durante l'operazione.
- Data, prezzo e motivo dell'uscita.
- Massimo raggiunto dopo la vendita, separato dal rendimento dell'operazione.

Mantieni il confronto fra portafogli, la possibilità di ordinarli per rendimento e la condivisione individuale e complessiva.

## 10. Sincronizzazione delle quotazioni

Utilizza una gestione coerente dei prezzi fra scanner, storico, intraday e portafogli.

Ogni quotazione deve riportare:

- Timestamp UTC.
- Fonte.
- Mercato.
- Intervallo temporale.
- Stato della candela.
- Valuta.
- Età del dato.

Impedisci che quotazioni obsolete sostituiscano dati più recenti.

Utilizza le ultime candele giornaliere quando la seduta è effettivamente conclusa.

Distingui:

- Rendimento teorico dal prezzo tecnico.
- Rendimento dal momento effettivo della segnalazione.
- Rendimento dalla prima opportunità eseguibile.
- Rendimento lordo.
- Rendimento netto in euro.

Non attribuire allo scanner rialzi avvenuti prima della pubblicazione del segnale.

Mantieni separata l'analisi originale del titolo dall'analisi aggiornata.

## 11. Opportunità mancate

Realizza un sistema completo di analisi delle opportunità non individuate.

Mantieni le tre categorie principali concordate:

- Intercettate.
- Mancate.
- Non monitorate.

Aggiungi sottocategorie per distinguere:

- Anticipate prima dell'accelerazione.
- Intercettate tempestivamente.
- Intercettate tardivamente.
- Mancate nonostante una precedente analisi.
- Non monitorate.
- Non valutabili per dati insufficienti.

Registra anche i candidati analizzati ma scartati.

Per ogni opportunità conserva:

- Data di individuazione.
- Prezzo iniziale.
- Prezzo al momento della segnalazione.
- Rialzo precedente.
- Rialzo successivo.
- Massimo e minimo.
- Tempo di anticipo.
- Analisi disponibili prima del rialzo.
- Punteggi e indicatori originali.
- Motivazione dell'esclusione.
- Andamento dopo 1, 5, 10, 20, 30, 60 e 90 sedute.

Evita duplicazioni dello stesso episodio.

Non classificare come mancata un'opportunità che non era realmente monitorata.

Non classificare come anticipato un rialzo già avvenuto.

Mantieni uno storico permanente, consultabile e condivisibile.

Realizza statistiche sui motivi delle esclusioni, sui falsi positivi e sulle opportunità perse, utilizzabili per migliorare l'algoritmo.

## 12. Machine learning e validazione statistica

Migliora il sistema senza introdurre probabilità arbitrarie.

- Correggi le incongruenze statistiche dell'audit.
- Separa probabilità individuali e aggregate.
- Mostra numerosità dei campioni e incertezza.
- Utilizza validazione cronologica walk-forward.
- Evita look-ahead bias.
- Riduci survivorship bias e distorsioni del campione.
- Confronta i modelli con riferimenti statistici semplici.
- Utilizza Brier Score e Brier Skill Score.
- Verifica la calibrazione delle probabilità.
- Valuta precisione, richiamo e qualità della TOP 3.
- Analizza falsi positivi e falsi negativi.
- Valida gli stessi obiettivi temporali e percentuali utilizzati nel punteggio.
- Distingui probabilità di raggiungere un target e probabilità di raggiungerlo prima dello stop.
- Considera i costi e l'effettiva eseguibilità delle operazioni.
- Valuta rendimento, drawdown e stabilità delle strategie.
- Confronta le configurazioni alternative su dati fuori campione.
- Utilizza benchmark coerenti.

Mantieni come sperimentali le probabilità non adeguatamente validate.

Non utilizzare un modello nel processo decisionale soltanto perché presenta un miglioramento minimo su un singolo campione.

Mostra le stime temporali di un possibile rialzo a 5, 10, 20, 60 e 90 sedute soltanto quando statisticamente supportate.

Le probabilità relative a rialzi del 500% e del 1.000% devono essere indicate come non disponibili quando i campioni sono insufficienti.

Non modificare automaticamente l'algoritmo operativo sulla base delle analisi di ottimizzazione.

## 13. Conservazione dei dati storici

Implementa archivi strutturati e versionati per:

- Universo dei titoli.
- Scansioni.
- Segnali.
- Candidati scartati.
- Quotazioni.
- Operazioni virtuali.
- Curve patrimoniali giornaliere.
- Opportunità mancate.
- Notifiche.
- Errori.
- Report settimanali.
- Validazioni statistiche.
- Configurazioni.
- Ottimizzazioni dell'algoritmo.

Conserva i dati originali delle segnalazioni.

Evita sovrascritture distruttive.

Mantieni gli archivi compatibili con le versioni precedenti attraverso procedure di migrazione testate.

Controlla la crescita degli archivi e del repository per rimanere entro i limiti gratuiti della piattaforma.

## 14. Dashboard e applicazione Android

Mantieni tutte le funzionalità grafiche già implementate.

Migliora:

- Dashboard desktop.
- Dashboard mobile.
- Installabilità PWA.
- Manifest e icone.
- Service worker.
- Aggiornamento automatico della versione.
- Compatibilità Android.
- Leggibilità.
- Allineamento dei pulsanti.
- Velocità di caricamento.
- Gestione degli errori.
- Indicazione dei dati obsoleti.

Mantieni i cinque temi grafici:

- Ice Blue, predefinito.
- Silver Finance.
- Soft Navy.
- Pearl White.
- Petrol Green.

Mantieni le schede dei titoli con:

- Ultimo prezzo.
- Volume relativo.
- Variazione del prezzo.
- RSI con indicatore grafico.
- Punteggio.
- Probabilità, quando disponibili e validate.
- Indicatori verdi, rossi e grigi.
- ISIN.
- Collegamento TradingView.
- Notizie.
- Analisi originale e aggiornata.
- Pulsante per chiudere l'analisi.

Mantieni la TOP 3 come visualizzazione predefinita, espandibile.

Rendi espandibili le sezioni statistiche, il machine learning e le opportunità mancate.

Mantieni la sezione Impostazioni, distinguendo le impostazioni locali da quelle effettivamente applicate al backend.

Non mostrare come operative modifiche che richiedono ancora l'aggiornamento della configurazione su GitHub.

## 15. Condivisione e ottimizzazione con ChatGPT

Mantieni e completa tutte le funzionalità di condivisione.

Nella sezione Ottimizza algoritmo inserisci:

- Pulsante Scarica file per ChatGPT.
- Pulsante Condividi file, compatibile con Android quando supportato.
- Pulsante Copia prompt breve.
- Pulsante Apri ChatGPT in una nuova scheda.

Genera automaticamente un file JSON completo con nome contenente versione, data e ora.

Il file deve essere direttamente allegabile a ChatGPT, senza dover copiare testi molto lunghi.

Deve contenere:

- Versione dello scanner.
- Configurazione effettiva.
- Pesi e soglie dell'algoritmo.
- Segnali.
- Analisi originali.
- Analisi aggiornate.
- Candidati scartati.
- Rendimenti.
- Tutti i 12 portafogli, distinguendo quelli automatici dal manuale.
- Operazioni aperte e chiuse.
- Prezzi di ingresso e uscita.
- Costi.
- Massimi e minimi.
- Opportunità intercettate, mancate e non monitorate.
- Diagnostica.
- Errori.
- Copertura delle scansioni.
- Risultati del machine learning.
- Validazioni statistiche.
- Storico delle ottimizzazioni.
- Versioni precedenti dell'algoritmo.
- Modifiche alle configurazioni.

Per i dati manuali conservati localmente, integra le informazioni nell'esportazione generata dal dispositivo quando disponibili.

Prevedi esportazioni individuali per:

- Singolo titolo.
- Singola segnalazione.
- Storico completo.
- Singolo portafoglio.
- Tutti i portafogli.
- Opportunità mancate.
- Report settimanale.
- Diagnostica completa.

Mantieni JSON e CSV dove appropriato.

Utilizza la condivisione nativa Android quando supportata, con download come alternativa.

Apri ChatGPT in una nuova scheda e utilizza il precompilamento del prompt soltanto quando supportato. Mantieni sempre un pulsante per copiarlo manualmente.

Non inviare automaticamente informazioni a ChatGPT.

Non includere segreti, credenziali o topic ntfy nei file esportati.

Mantieni un archivio permanente delle ottimizzazioni, delle motivazioni delle modifiche e dei risultati ottenuti prima e dopo ogni aggiornamento.

## 16. Documentazione permanente

Crea o aggiorna:

- AGENTS.md
- PROJECT.md
- ROADMAP.md
- CHANGELOG.md
- KNOWN_ISSUES.md
- TESTING.md
- README.md
- ACCEPTANCE_CHECKLIST.md

Documenta:

- Obiettivi del progetto.
- Architettura.
- Funzionamento dell'algoritmo.
- Requisiti funzionali.
- Strategie dei portafogli.
- Scelte tecniche concordate.
- Configurazioni.
- Funzionalità implementate.
- Problemi risolti.
- Limiti residui.
- Procedure di installazione.
- Procedure di aggiornamento.
- Procedure di ripristino.
- Procedure di collaudo.
- Modalità di utilizzo di ChatGPT e Codex.
- Stato delle attività.

La documentazione deve consentire a future sessioni di ChatGPT o Codex di comprendere il progetto senza dover ricostruire tutte le conversazioni precedenti.

## 17. Collaudo completo

Esegui tutti i test esistenti e aggiungi test specifici per ogni problema individuato nell'audit.

Verifica almeno:

- Scansioni generali, approfondite e intraday.
- Download reali da Yahoo Finance su campioni progressivamente più ampi e rappresentativi.
- Metadati aziendali e identificazione dei titoli.
- Rate limiting.
- Errori di rete.
- Dati mancanti.
- Split.
- Cambi valutari.
- Pianificazione.
- Recupero delle scansioni fallite.
- Notifiche simulate.
- Antispam.
- Cronologia globale delle operazioni.
- Replay deterministico.
- Tutti i portafogli.
- Take profit.
- Stop loss.
- Trailing stop.
- Gap.
- Ambiguità intrabar.
- Commissioni e spread.
- Sincronizzazione delle quotazioni.
- Conservazione degli archivi.
- Migrazione dei dati.
- Opportunità mancate.
- Machine learning.
- Validazione delle probabilità.
- Dashboard desktop e mobile.
- Installabilità PWA.
- Condivisione dei file.
- Esportazioni.
- Impostazioni.
- Sicurezza.
- Compatibilità con GitHub Actions e GitHub Pages.

Esegui simulazioni di guasti e test di regressione.

Utilizza copie isolate dei dati.

Non alterare gli archivi operativi durante le prove.

Non inventare risultati dei test.

Non dichiarare superato un test che non è stato effettivamente eseguito.

Per i test che richiedono Android reale, notifiche effettive o più sedute di mercato, indica esattamente cosa è stato verificato e cosa rimane da verificare.

## 18. Audit finale

Al termine dello sviluppo effettua un nuovo audit completo della versione 5.0, preferibilmente con una revisione separata dalla fase di implementazione.

Confronta ogni problema dell'audit del 17 dicembre 2026 con la relativa correzione.

Verifica tutti i requisiti di questo documento.

Classifica ogni requisito come:

- Implementato e verificato.
- Implementato ma da verificare operativamente.
- Parzialmente implementato.
- Non implementato.
- Non applicabile, con motivazione.

Se individui ulteriori problemi risolvibili, correggili e ripeti il collaudo.

Non considerare pronta la versione se rimangono problemi critici irrisolti o funzionalità obbligatorie incomplete.

Distingui i problemi tecnici correggibili dai limiti strutturali dei servizi gratuiti e dai limiti statistici che richiedono osservazioni nel tempo.

## 19. Consegna finale

Consegna:

- Versione PRE-PUMP SCANNER 5.0 completa.
- Branch development-5.0.
- Commit documentati.
- Pull request pronta per la revisione, senza merge automatico, se consentito dall'ambiente.
- Documentazione permanente.
- Backup della versione precedente.
- Elenco completo delle modifiche.
- Risultati effettivi dei test.
- Checklist di accettazione.
- Confronto fra 4.3.3 e 5.0.
- Risultato dell'audit finale.
- Eventuali problemi residui.
- Procedura di pubblicazione.
- Procedura di ripristino.
- Piano di verifica operativa dopo la pubblicazione.

Produci un rapporto finale in italiano, comprensibile anche a una persona senza competenze di programmazione.

Non richiedere approvazioni al termine delle singole fasi.

L'obiettivo è completare tutto il lavoro tecnicamente possibile in un'unica attività di sviluppo, minimizzando la necessità di ulteriori interventi dell'utente.

Non pubblicare la versione 5.0 e non effettuare il merge su main prima della mia approvazione finale.

Procedi ora autonomamente con lo sviluppo completo.