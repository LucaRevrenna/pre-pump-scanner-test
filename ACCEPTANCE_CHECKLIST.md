# Checklist di accettazione 5.0

## Aggiornamento 5.0.1

Addendum separato dalle 372 voci originali. Verificati localmente integrità, calendario, due segnali, ledger, copertura delle due partizioni, riproduzione ML, dashboard, esportazioni, aggiornamento PWA e modalità offline. Verificate quotazioni reali USA a mercati chiusi ed europee a mercati aperti. Restano aperti test Android, apertura USA, configurazione effettiva Actions, nuove sedute e validazione statistica.

[Rapporto post-installazione](reports/5.0.1.md)

[Ultimo riesame dei 17 parziali](reports/preinstall.md) · [Riesame dei 151 residui](reports/review.md) · [Nuovo collaudo](reports/audit.md)

Una riga per voce puntata della specifica, nello stesso ordine. Il riepilogo di ogni sezione comprende anche i vincoli in prosa. Riscontri in [audit](AUDIT_5.md) e [collaudo](TESTING.md).

V = implementato e verificato nel perimetro di prova. O = implementato ma da verificare operativamente. P = parzialmente implementato. N = non implementato. A = non applicabile con motivazione. Il collaudo di un componente non prova la redditività.

## 1. Obiettivo generale

P · Piattaforma in revisione. Qualità prospettica non dimostrata.


## 2. Autonomia di sviluppo

P · Restano controlli operativi. Nessuna interruzione per limite di esecuzione.

| Rif. | Stato | Requisito |
|---|---|---|
| 2.1 | V | Implementa concretamente le modifiche, non limitarti a suggerirle. |
| 2.2 | P | Risolvi tutti i problemi P0, P1, P2 e P3 individuati nell'audit. |
| 2.3 | V | Individua e correggi eventuali ulteriori bug. |
| 2.4 | V | Esegui i test dopo ogni fase. |
| 2.5 | V | Non eliminare funzionalità esistenti senza una motivazione tecnica documentata. |
| 2.6 | V | Mantieni una checklist permanente dei requisiti. |
| 2.7 | A | Se raggiungi un limite di esecuzione, salva le modifiche e documenta esattamente il punto da cui riprendere. |
| 2.8 | V | Chiedi il mio intervento soltanto in presenza di impedimenti non risolvibili autonomamente o decisioni sostanziali non previste. |

## 3. Protezione del progetto

V · Base Git 54632d0, backup verificato. Nessun accesso ai dati locali degli utenti.

| Rif. | Stato | Requisito |
|---|---|---|
| 3.1 | V | Lavora esclusivamente sul repository pre-pump-scanner-test. |
| 3.2 | V | Crea un backup completo della versione attuale. |
| 3.3 | V | Utilizza un branch separato denominato development-5.0. |
| 3.4 | V | Non modificare main. |
| 3.5 | V | Non modificare il repository originale pre-pump-scanner. |
| 3.6 | V | Non effettuare merge automatici. |
| 3.7 | V | Non pubblicare la nuova versione senza approvazione. |
| 3.8 | V | Preserva tutti gli archivi, i segnali, le configurazioni e i portafogli esistenti. |
| 3.9 | V | Identifica i risultati storici potenzialmente compromessi dai bug precedenti. |
| 3.10 | V | Non cancellare o correggere retroattivamente dati senza conservare gli originali e documentare le modifiche. |
| 3.11 | V | Non inviare notifiche reali durante lo sviluppo. |
| 3.12 | V | Non attivare workflow operativi dal branch di sviluppo. |
| 3.13 | V | Non esporre credenziali, segreti o topic ntfy. |
| 3.14 | V | Utilizza esclusivamente servizi, librerie e fonti dati gratuite. |
| 3.15 | V | Non introdurre abbonamenti o API a pagamento. |

## 4. Architettura e qualità del codice

P · storage.py e workflow di prova. Restano i limiti ARCH-02 e ARCH-03.

| Rif. | Stato | Requisito |
|---|---|---|
| 4.1 | P | Correggi tutti i problemi architetturali evidenziati nell'audit. |
| 4.2 | V | Impedisci l'esecuzione automatica dei moduli durante la loro importazione. |
| 4.3 | V | Separa acquisizione dati, analisi, simulazione, notifiche e pubblicazione. |
| 4.4 | V | Implementa scritture atomiche e validazione degli archivi. |
| 4.5 | V | Conserva l'ultima versione valida dei dati. |
| 4.6 | V | Migliora leggibilità e manutenibilità del codice. |
| 4.7 | V | Rendi riproducibili le dipendenze Python. |
| 4.8 | V | Utilizza versioni delle librerie compatibili e verificate. |
| 4.9 | V | Integra i test automatici nei workflow di sviluppo. |
| 4.10 | V | Uniforma tutti i riferimenti alla versione 5.0. |
| 4.11 | V | Elimina duplicazioni e codice obsoleto soltanto dopo aver verificato che non siano necessari. |

## 5. Affidabilità dei dati finanziari

P · market.py, identity.py, broad.py. Fineco rimane un elenco personale.

| Rif. | Stato | Requisito |
|---|---|---|
| 5.1 | V | Gestione centralizzata delle richieste Yahoo Finance. |
| 5.2 | V | Cache persistente dei metadati aziendali già verificati. |
| 5.3 | V | Cache delle quotazioni e dei cambi valutari. |
| 5.4 | V | Riduzione delle richieste duplicate. |
| 5.5 | V | Gestione controllata degli errori 401, 403, 429, 5xx e timeout. |
| 5.6 | V | Backoff progressivo e sospensione temporanea delle richieste in caso di errori ripetuti. |
| 5.7 | V | Distinzione fra indisponibilità del fornitore e strumenti finanziari non validi. |
| 5.8 | V | Quarantena temporanea con motivazione, scadenza e tentativi di recupero. |
| 5.9 | V | Normalizzazione verificata dei ticker internazionali. |
| 5.10 | V | Identificazione delle società e delle borse di quotazione. |
| 5.11 | V | Recupero dell'ISIN separato dall'analisi predittiva, senza bloccare le analisi di titoli già identificati. |
| 5.12 | V | Pulsante per copiare l'ISIN. |
| 5.13 | V | Collegamento corretto a TradingView. |
| 5.14 | V | Esclusione di ETF, ETN, fondi, warrant, diritti, preferred shares, SPAC pre-merger e altri strumenti non coerenti con lo scanner. |
| 5.15 | P | Distinzione fra titoli attivi, sospesi, delistati e rinominati. |
| 5.16 | V | Verifica delle anomalie OHLCV. |
| 5.17 | V | Identificazione di split e reverse split. |
| 5.18 | V | Controllo delle sedute mancanti. |
| 5.19 | V | Verifica dei movimenti percentuali estremi. |
| 5.20 | V | Normalizzazione della liquidità in euro, considerando valute e unità di quotazione. |
| 5.21 | V | Assegnazione stabile dei titoli alle partizioni di scansione. |
| 5.22 | V | Conteggio corretto dei titoli distinti effettivamente analizzati. |

## 6. Algoritmo pre-pump

P · engine.py e intelligence.py. Pesi invariati. Notizie, settori e scenari alternativi richiedono riscontri.

| Rif. | Stato | Requisito |
|---|---|---|
| 6.1 | V | Volume relativo RVOL. |
| 6.2 | V | RSI. |
| 6.3 | V | OBV. |
| 6.4 | V | Compressione dei prezzi. |
| 6.5 | V | Momentum. |
| 6.6 | V | Accumulazione. |
| 6.7 | V | Liquidità. |
| 6.8 | V | Breakout. |
| 6.9 | V | Pullback. |
| 6.10 | V | Anomalie intraday. |
| 6.11 | V | Catalizzatori societari. |
| 6.12 | V | Notizie e indiscrezioni. |
| 6.13 | V | Contesto settoriale. |
| 6.14 | V | Analogie storiche. |
| 6.15 | V | Notizie pertinenti alla società. |
| 6.16 | V | Notizie positive. |
| 6.17 | V | Notizie negative. |
| 6.18 | V | Indiscrezioni. |
| 6.19 | P | Annunci ufficiali. |
| 6.20 | V | Negazioni e contesto semantico. |
| 6.21 | V | Notizie non disponibili. |
| 6.22 | V | Notizie non ancora analizzate. |

## 7. Pianificazione e automazione

O · schedule42.py e watchdog.yml. Verifiche cron sintetiche. Concorrenza reale da misurare.

| Rif. | Stato | Requisito |
|---|---|---|
| 7.1 | V | Scansione generale mattutina intorno alle 08:07 italiane. |
| 7.2 | V | Scansione generale pomeridiana alle 16:30. |
| 7.3 | V | Scansione generale serale intorno alle 23:07. |
| 7.4 | V | Monitoraggio intraday selettivo dei migliori 20-30 candidati, dei preferiti e delle posizioni aperte. |
| 7.5 | V | Radar americano nell'ultima ora di contrattazione. |
| 7.6 | V | Verifica after-hours intorno alle 20:15 di New York. |
| 7.7 | V | Aggiornamento periodico dell'universo. |
| 7.8 | V | Report settimanale la domenica intorno alle 18:05 italiane. |
| 7.9 | V | Fusi orari. |
| 7.10 | V | Ora solare e legale. |
| 7.11 | V | Festività. |
| 7.12 | V | Chiusure anticipate. |
| 7.13 | V | Mercati asiatici, australiani, europei e americani. |
| 7.14 | V | Ritardi di GitHub Actions. |
| 7.15 | V | Scansioni saltate. |
| 7.16 | V | Scansioni parzialmente riuscite. |
| 7.17 | V | Scansioni completamente fallite. |
| 7.18 | O | Concorrenza fra workflow. |
| 7.19 | V | Recupero delle finestre mancanti. |
| 7.20 | V | Checkpoint e ripresa delle elaborazioni. |
| 7.21 | V | Ultima scansione effettiva. |
| 7.22 | V | Ultima scansione riuscita. |
| 7.23 | V | Prossima scansione prevista. |
| 7.24 | V | Eventuali ritardi. |
| 7.25 | V | Numero di titoli tentati e analizzati. |
| 7.26 | V | Percentuale di successo. |
| 7.27 | V | Errori e motivazioni. |
| 7.28 | V | Stato normale, parziale, degradato o fallito. |
| 7.29 | V | Età dei dati visualizzati. |

## 8. Notifiche e antispam

O · antispam421.py e deliver.py. Solo prove simulate.

| Rif. | Stato | Requisito |
|---|---|---|
| 8.1 | V | Coda persistente delle notifiche. |
| 8.2 | V | Identificativi univoci degli eventi. |
| 8.3 | V | Deduplicazione. |
| 8.4 | V | Recupero degli invii falliti. |
| 8.5 | V | Scadenza delle notifiche obsolete. |
| 8.6 | V | Priorità per gli eventi urgenti. |
| 8.7 | V | Cooldown configurabile. |
| 8.8 | V | Distinzione fra pre-allerta, segnale qualificato, pump in corso, rischio e report. |
| 8.9 | V | Limite delle nuove opportunità notificabili. |
| 8.10 | V | Riepilogo dei segnali secondari. |
| 8.11 | V | Protezione contro invii massivi accidentali. |

## 9. Simulatore dei portafogli virtuali

P · portfolio.py e execution43.py. Campi completi dipendono da disponibilità, base storica e granularità. Combinazione SL e trailing facoltativa non implementata.

| Rif. | Stato | Requisito |
|---|---|---|
| 9.1 | V | Capitale di 20.000 euro per portafoglio automatico. |
| 9.2 | V | Investimento di 1.000 euro per operazione. |
| 9.3 | V | Massimo 20 posizioni contemporanee. |
| 9.4 | V | Nessuna leva. |
| 9.5 | V | Nessuna posizione duplicata sullo stesso titolo nello stesso portafoglio. |
| 9.6 | V | Durata massima ordinaria di 90 sedute. |
| 9.7 | V | A: take profit +10%, stop loss -10%. |
| 9.8 | V | B: take profit +20%, stop loss -10%. |
| 9.9 | V | C: take profit +30%, stop loss -10%. |
| 9.10 | V | D: take profit +50%, stop loss -10%. |
| 9.11 | V | E: take profit +100%, stop loss -20%. |
| 9.12 | V | F: trailing stop 10%. |
| 9.13 | V | G: ingresso breakout, take profit +30%, stop loss -10%. |
| 9.14 | V | H: ingresso pullback, take profit +30%, stop loss -10%. |
| 9.15 | V | I: strategia post-market con uscita nella seduta successiva secondo le regole esistenti. |
| 9.16 | V | J: trailing stop 15%. |
| 9.17 | V | K: trailing stop 20%. |
| 9.18 | V | Portafoglio manuale. |
| 9.19 | V | Registro globale degli eventi. |
| 9.20 | V | Elaborazione cronologica deterministica. |
| 9.21 | V | Checkpoint coerenti. |
| 9.22 | V | Replay delle operazioni. |
| 9.23 | V | Gestione dei dati ricevuti in ritardo. |
| 9.24 | V | Divieto di utilizzare liquidità futura. |
| 9.25 | V | Prezzo di ingresso realmente disponibile dopo il segnale. |
| 9.26 | V | Gestione dei gap. |
| 9.27 | V | Commissioni, spread e slippage. |
| 9.28 | V | Cambi valutari storici. |
| 9.29 | V | Barre a cinque minuti e, quando disponibili e utili, a un minuto. |
| 9.30 | V | Gestione delle ambiguità intrabar. |
| 9.31 | V | Take profit e stop loss raggiunti durante le candele. |
| 9.32 | V | Gestione corretta dei trailing stop. |
| 9.33 | V | Riconciliazione degli split. |
| 9.34 | V | Recupero delle posizioni in quarantena. |
| 9.35 | V | Gestione delle quotazioni mancanti. |
| 9.36 | V | Indicazione dell'attendibilità dei rendimenti. |
| 9.37 | V | Conservazione permanente delle curve patrimoniali giornaliere. |
| 9.38 | V | Scenari di costo ottimistico, ordinario e prudenziale. |
| 9.39 | V | Titolo e ISIN. |
| 9.40 | V | Data e ora del segnale. |
| 9.41 | V | Data e ora dell'ingresso. |
| 9.42 | V | Prezzo di ingresso. |
| 9.43 | V | Quantità. |
| 9.44 | V | Ultimo prezzo. |
| 9.45 | V | Valore della posizione. |
| 9.46 | V | Cambio valutario. |
| 9.47 | V | Costi. |
| 9.48 | V | Take profit. |
| 9.49 | V | Stop loss. |
| 9.50 | V | Trailing stop. |
| 9.51 | V | Rendimento lordo e netto. |
| 9.52 | V | Rendimento in euro e percentuale. |
| 9.53 | V | Massimo e minimo durante l'operazione. |
| 9.54 | V | Data, prezzo e motivo dell'uscita. |
| 9.55 | V | Massimo raggiunto dopo la vendita, separato dal rendimento dell'operazione. |

## 10. Sincronizzazione delle quotazioni

P · sync43.py. Campi mancanti nel legacy, età calcolata dalla UI.

| Rif. | Stato | Requisito |
|---|---|---|
| 10.1 | V | Timestamp UTC. |
| 10.2 | V | Fonte. |
| 10.3 | V | Mercato. |
| 10.4 | V | Intervallo temporale. |
| 10.5 | V | Stato della candela. |
| 10.6 | V | Valuta. |
| 10.7 | V | Età del dato. |
| 10.8 | V | Rendimento teorico dal prezzo tecnico. |
| 10.9 | V | Rendimento dal momento effettivo della segnalazione. |
| 10.10 | V | Rendimento dalla prima opportunità eseguibile. |
| 10.11 | V | Rendimento lordo. |
| 10.12 | V | Rendimento netto in euro. |

## 11. Opportunità mancate

P · missed43.py e monitor.py. Episodi iniziali senza evidenza pregressa.

| Rif. | Stato | Requisito |
|---|---|---|
| 11.1 | V | Intercettate. |
| 11.2 | V | Mancate. |
| 11.3 | V | Non monitorate. |
| 11.4 | V | Anticipate prima dell'accelerazione. |
| 11.5 | V | Intercettate tempestivamente. |
| 11.6 | V | Intercettate tardivamente. |
| 11.7 | V | Mancate nonostante una precedente analisi. |
| 11.8 | V | Non monitorate. |
| 11.9 | V | Non valutabili per dati insufficienti. |
| 11.10 | V | Data di individuazione. |
| 11.11 | V | Prezzo iniziale. |
| 11.12 | V | Prezzo al momento della segnalazione. |
| 11.13 | V | Rialzo precedente. |
| 11.14 | V | Rialzo successivo. |
| 11.15 | V | Massimo e minimo. |
| 11.16 | V | Tempo di anticipo. |
| 11.17 | V | Analisi disponibili prima del rialzo. |
| 11.18 | V | Punteggi e indicatori originali. |
| 11.19 | V | Motivazione dell'esclusione. |
| 11.20 | V | Andamento dopo 1, 5, 10, 20, 30, 60 e 90 sedute. |

## 12. Machine learning e validazione statistica

P · validation5.py. Alternative tecniche su tre finestre. Nessuna promozione automatica. Mancano confronti economici completi.

| Rif. | Stato | Requisito |
|---|---|---|
| 12.1 | P | Correggi le incongruenze statistiche dell'audit. |
| 12.2 | V | Separa probabilità individuali e aggregate. |
| 12.3 | V | Mostra numerosità dei campioni e incertezza. |
| 12.4 | V | Utilizza validazione cronologica walk-forward. |
| 12.5 | P | Evita look-ahead bias. |
| 12.6 | P | Riduci survivorship bias e distorsioni del campione. |
| 12.7 | V | Confronta i modelli con riferimenti statistici semplici. |
| 12.8 | V | Utilizza Brier Score e Brier Skill Score. |
| 12.9 | V | Verifica la calibrazione delle probabilità. |
| 12.10 | V | Valuta precisione, richiamo e qualità della TOP 3. |
| 12.11 | V | Analizza falsi positivi e falsi negativi. |
| 12.12 | V | Valida gli stessi obiettivi temporali e percentuali utilizzati nel punteggio. |
| 12.13 | V | Distingui probabilità di raggiungere un target e probabilità di raggiungerlo prima dello stop. |
| 12.14 | V | Considera i costi e l'effettiva eseguibilità delle operazioni. |
| 12.15 | V | Valuta rendimento, drawdown e stabilità delle strategie. |
| 12.16 | P | Confronta le configurazioni alternative su dati fuori campione. |
| 12.17 | V | Utilizza benchmark coerenti. |

## 13. Conservazione dei dati storici

P · storage.py e Git. Ripristino su copie. Dimensionamento pluriennale da verificare.

| Rif. | Stato | Requisito |
|---|---|---|
| 13.1 | V | Universo dei titoli. |
| 13.2 | V | Scansioni. |
| 13.3 | V | Segnali. |
| 13.4 | V | Candidati scartati. |
| 13.5 | V | Quotazioni. |
| 13.6 | V | Operazioni virtuali. |
| 13.7 | V | Curve patrimoniali giornaliere. |
| 13.8 | V | Opportunità mancate. |
| 13.9 | V | Notifiche. |
| 13.10 | V | Errori. |
| 13.11 | V | Report settimanali. |
| 13.12 | V | Validazioni statistiche. |
| 13.13 | V | Configurazioni. |
| 13.14 | V | Ottimizzazioni dell'algoritmo. |

## 14. Dashboard e applicazione Android

O · browser_check.py desktop e schermo mobile. Nessun hardware Android.

| Rif. | Stato | Requisito |
|---|---|---|
| 14.1 | V | Dashboard desktop. |
| 14.2 | V | Dashboard mobile. |
| 14.3 | V | Installabilità PWA. |
| 14.4 | V | Manifest e icone. |
| 14.5 | V | Service worker. |
| 14.6 | V | Aggiornamento automatico della versione. |
| 14.7 | O | Compatibilità Android. |
| 14.8 | V | Leggibilità. |
| 14.9 | V | Allineamento dei pulsanti. |
| 14.10 | V | Velocità di caricamento. |
| 14.11 | V | Gestione degli errori. |
| 14.12 | V | Indicazione dei dati obsoleti. |
| 14.13 | V | Ice Blue, predefinito. |
| 14.14 | V | Silver Finance. |
| 14.15 | V | Soft Navy. |
| 14.16 | V | Pearl White. |
| 14.17 | V | Petrol Green. |
| 14.18 | V | Ultimo prezzo. |
| 14.19 | V | Volume relativo. |
| 14.20 | V | Variazione del prezzo. |
| 14.21 | V | RSI con indicatore grafico. |
| 14.22 | V | Punteggio. |
| 14.23 | O | Probabilità, quando disponibili e validate. |
| 14.24 | V | Indicatori verdi, rossi e grigi. |
| 14.25 | V | ISIN. |
| 14.26 | V | Collegamento TradingView. |
| 14.27 | V | Notizie. |
| 14.28 | V | Analisi originale e aggiornata. |
| 14.29 | V | Pulsante per chiudere l'analisi. |

## 15. Condivisione e ottimizzazione con ChatGPT

O · app5.js. File generato dal dispositivo. Valori mancanti se non osservabili, nessun invio automatico.

| Rif. | Stato | Requisito |
|---|---|---|
| 15.1 | V | Pulsante Scarica file per ChatGPT. |
| 15.2 | O | Pulsante Condividi file, compatibile con Android quando supportato. |
| 15.3 | V | Pulsante Copia prompt breve. |
| 15.4 | V | Pulsante Apri ChatGPT in una nuova scheda. |
| 15.5 | V | Versione dello scanner. |
| 15.6 | V | Configurazione effettiva. |
| 15.7 | V | Pesi e soglie dell'algoritmo. |
| 15.8 | V | Segnali. |
| 15.9 | V | Analisi originali. |
| 15.10 | V | Analisi aggiornate. |
| 15.11 | V | Candidati scartati. |
| 15.12 | V | Rendimenti. |
| 15.13 | V | Tutti i 12 portafogli, distinguendo quelli automatici dal manuale. |
| 15.14 | V | Operazioni aperte e chiuse. |
| 15.15 | V | Prezzi di ingresso e uscita. |
| 15.16 | V | Costi. |
| 15.17 | V | Massimi e minimi. |
| 15.18 | V | Opportunità intercettate, mancate e non monitorate. |
| 15.19 | V | Diagnostica. |
| 15.20 | V | Errori. |
| 15.21 | V | Copertura delle scansioni. |
| 15.22 | V | Risultati del machine learning. |
| 15.23 | V | Validazioni statistiche. |
| 15.24 | V | Storico delle ottimizzazioni. |
| 15.25 | V | Versioni precedenti dell'algoritmo. |
| 15.26 | V | Modifiche alle configurazioni. |
| 15.27 | V | Singolo titolo. |
| 15.28 | V | Singola segnalazione. |
| 15.29 | V | Storico completo. |
| 15.30 | V | Singolo portafoglio. |
| 15.31 | V | Tutti i portafogli. |
| 15.32 | V | Opportunità mancate. |
| 15.33 | V | Report settimanale. |
| 15.34 | V | Diagnostica completa. |

## 16. Documentazione permanente

V · Documentazione nel branch. SPECIFICATION.md è il testo originale.

| Rif. | Stato | Requisito |
|---|---|---|
| 16.1 | V | AGENTS.md |
| 16.2 | V | PROJECT.md |
| 16.3 | V | ROADMAP.md |
| 16.4 | V | CHANGELOG.md |
| 16.5 | V | KNOWN_ISSUES.md |
| 16.6 | V | TESTING.md |
| 16.7 | V | README.md |
| 16.8 | V | ACCEPTANCE_CHECKLIST.md |
| 16.9 | V | Obiettivi del progetto. |
| 16.10 | V | Architettura. |
| 16.11 | V | Funzionamento dell'algoritmo. |
| 16.12 | V | Requisiti funzionali. |
| 16.13 | V | Strategie dei portafogli. |
| 16.14 | V | Scelte tecniche concordate. |
| 16.15 | V | Configurazioni. |
| 16.16 | V | Funzionalità implementate. |
| 16.17 | V | Problemi risolti. |
| 16.18 | V | Limiti residui. |
| 16.19 | V | Procedure di installazione. |
| 16.20 | V | Procedure di aggiornamento. |
| 16.21 | V | Procedure di ripristino. |
| 16.22 | V | Procedure di collaudo. |
| 16.23 | V | Modalità di utilizzo di ChatGPT e Codex. |
| 16.24 | V | Stato delle attività. |

## 17. Collaudo completo

P · Prove documentate in TESTING.md. A · Invii, deploy e merge esclusi su richiesta.

| Rif. | Stato | Requisito |
|---|---|---|
| 17.1 | V | Scansioni generali, approfondite e intraday. |
| 17.2 | V | Download reali da Yahoo Finance su campioni progressivamente più ampi e rappresentativi. |
| 17.3 | V | Metadati aziendali e identificazione dei titoli. |
| 17.4 | V | Rate limiting. |
| 17.5 | V | Errori di rete. |
| 17.6 | V | Dati mancanti. |
| 17.7 | V | Split. |
| 17.8 | V | Cambi valutari. |
| 17.9 | V | Pianificazione. |
| 17.10 | V | Recupero delle scansioni fallite. |
| 17.11 | V | Notifiche simulate. |
| 17.12 | V | Antispam. |
| 17.13 | V | Cronologia globale delle operazioni. |
| 17.14 | V | Replay deterministico. |
| 17.15 | V | Tutti i portafogli. |
| 17.16 | V | Take profit. |
| 17.17 | V | Stop loss. |
| 17.18 | V | Trailing stop. |
| 17.19 | V | Gap. |
| 17.20 | V | Ambiguità intrabar. |
| 17.21 | V | Commissioni e spread. |
| 17.22 | V | Sincronizzazione delle quotazioni. |
| 17.23 | V | Conservazione degli archivi. |
| 17.24 | V | Migrazione dei dati. |
| 17.25 | V | Opportunità mancate. |
| 17.26 | V | Machine learning. |
| 17.27 | V | Validazione delle probabilità. |
| 17.28 | V | Dashboard desktop e mobile. |
| 17.29 | V | Installabilità PWA. |
| 17.30 | O | Condivisione dei file. |
| 17.31 | V | Esportazioni. |
| 17.32 | V | Impostazioni. |
| 17.33 | V | Sicurezza. |
| 17.34 | O | Compatibilità con GitHub Actions e GitHub Pages. |

## 18. Audit finale

V · AUDIT_5.md confronta i rilievi. Le cinque voci della specifica sono la legenda e non requisiti applicativi.


## 19. Consegna finale

P · Rilascio sospeso. PR per sola revisione, nessun merge.

| Rif. | Stato | Requisito |
|---|---|---|
| 19.1 | P | Versione PRE-PUMP SCANNER 5.0 completa. |
| 19.2 | V | Branch development-5.0. |
| 19.3 | V | Commit documentati. |
| 19.4 | V | Pull request pronta per la revisione, senza merge automatico, se consentito dall'ambiente. |
| 19.5 | V | Documentazione permanente. |
| 19.6 | V | Backup della versione precedente. |
| 19.7 | V | Elenco completo delle modifiche. |
| 19.8 | V | Risultati effettivi dei test. |
| 19.9 | V | Checklist di accettazione. |
| 19.10 | V | Confronto fra 4.3.3 e 5.0. |
| 19.11 | V | Risultato dell'audit finale. |
| 19.12 | V | Eventuali problemi residui. |
| 19.13 | V | Procedura di pubblicazione. |
| 19.14 | V | Procedura di ripristino. |
| 19.15 | V | Piano di verifica operativa dopo la pubblicazione. |


## Addendum 5.1 – Interfaccia

| Requisito | Stato |
|---|---|
| Dashboard compatta con diagnostica chiusa | O |
| Scheda semplice e analisi tecnica conservata | O |
| Profilo, consenso e valuta con gestione dei dati mancanti | V (fixture sintetiche); O (Yahoo reale) |
| Barre frequenze storiche, orizzonti e rischio senza inventare stime | V (test JS); O (browser) |
| Conservazione schema, archivi e Giorno Zero | O (verifica CI e diff PR) |
| Portafogli compatti, export completo e PWA | O (browser/CI/Android) |


## Addendum 5.2 – Benchmark

- V (fixture sintetiche): confronto EUR as-of, nessun prezzo futuro, n/d su
  assenze, costi stimati e preservazione storico e portafogli.
- O: recupero SWDA reale, orizzonti e aggregati prospettici, grafici ed export
  su Android; verificare CI e successivo ciclo normale.
- V: integrazione derivata senza modifiche a strategie, capitale, dati
  esistenti, configurazione, notifiche, Giorno Zero o calendario.


## Addendum 5.3 – Grafici portafogli

- O (browser CI): grafico accessibile dall'apertura di ogni strategia A–K,
  ritorno percentuale e valore EUR, vista giornaliera e dettaglio recente,
  stato senza dati, interazione desktop/mobile.
- V (scope): nessun nuovo dato persistito e nessuna modifica alle strategie,
  Giorno Zero, archivi o motore. Confronto SWDA invariato.

## Addendum 5.4 – Audit giornaliero

- V (fixture): raccolta indipendente dal filtro operativo, soglia 15%,
  sedute concluse, esclusione rettifiche sospette e dati senza continuità,
  analisi as-of e separazione delle evidenze originali, coda e deduplica.
- O (CI/mobile e ciclo reale): interfaccia ricerca/filtri/export, copertura dei
  blocchi, accodamento al normale monitor, durata, aggiornamento dati.
- O (studio successivo): controllo non-rialzi comparabile, validazione
  prospettica e nessuna promozione automatica del modello.


## Addendum 5.6 – Audit Top 30 USA
- V (fixture): classifica senza soglia +15%, esclusioni, orari e score originali, finestra cinque sedute, volumi antecedenti, denominatore esplicito, dati mancanti.
- O: conferma classifica e quote live, CI completa e browser mobile; nessuna modifica operativa prima del collaudo.


## 5.6.1

Verificare Top 30 con directory e seduta corrente, profili precedenti senza look-ahead, separazione coorte radar da storico e paper, SWDA senza candela aperta, compatibilità UI 5.6.1, nessun file dati/config modificato nella PR. Confermare i provider alla prossima scansione.
