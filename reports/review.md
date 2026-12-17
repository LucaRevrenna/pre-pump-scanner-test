# Riesame dei 151 requisiti residui

Base 9c818aa. V indica il riscontro tecnico nel perimetro descritto. O richiede verifica operativa. P resta parziale. Le prove con dati sintetici verificano il calcolo e non dimostrano validità predittiva.

| ID | Prima | Ora | Specifica | Prova o limite |
|---|---|---|---|---|
| 2.2 | P | P | Risolvi tutti i problemi P0, P1, P2 e P3 individuati nell'audit. | Restano debito delle interfacce JS, crescita del replay e limiti di copertura documentati in KNOWN_ISSUES. |
| 2.3 | P | V | Individua e correggi eventuali ulteriori bug. | Correzioni riprodotte su quarantena, ripresa del lotto e split. test_acceptance e test_v5. |
| 4.1 | P | P | Correggi tutti i problemi architetturali evidenziati nell'audit. | Restano debito delle interfacce JS, crescita del replay e limiti di copertura documentati in KNOWN_ISSUES. |
| 4.6 | P | V | Migliora leggibilità e manutenibilità del codice. | Separati recovery e cohorts, eliminato doppio calcolo delle opportunità in monitor. Black sui moduli modificati. |
| 4.11 | P | P | Elimina duplicazioni e codice obsoleto soltanto dopo aver verificato che non siano necessari. | Restano debito delle interfacce JS, crescita del replay e limiti di copertura documentati in KNOWN_ISSUES. |
| 5.1 | P | V | Gestione centralizzata delle richieste Yahoo Finance. | market.request anche per screen, storico collettivo e ISIN. test_limit_cross_endpoint blocca altri endpoint nel processo. |
| 5.2 | O | V | Cache persistente dei metadati aziendali già verificati. | test_cache in test_v5 e test_acceptance. Due letture con una sola chiamata, incluse valute. |
| 5.3 | O | V | Cache delle quotazioni e dei cambi valutari. | test_cache in test_v5 e test_acceptance. Due letture con una sola chiamata, incluse valute. |
| 5.4 | O | V | Riduzione delle richieste duplicate. | test_cache in test_v5 e test_acceptance. Due letture con una sola chiamata, incluse valute. |
| 5.8 | O | V | Quarantena temporanea con motivazione, scadenza e tentativi di recupero. | test_quarantine_recovery. Due errori consecutivi, scadenza, nuovo tentativo e rimozione. |
| 5.9 | P | V | Normalizzazione verificata dei ticker internazionali. | test_venues e test_symbols. Suffix per borse supportate, 700.HK, 24 casi live e rifiuto incongruenze. |
| 5.10 | O | V | Identificazione delle società e delle borse di quotazione. | test_venues e test_symbols. Suffix per borse supportate, 700.HK, 24 casi live e rifiuto incongruenze. |
| 5.11 | O | V | Recupero dell'ISIN separato dall'analisi predittiva, senza bloccare le analisi di titoli già identificati. | test_isin_outage, test_isin. Assenza del servizio tollerata, checksum controllato. |
| 5.12 | O | V | Pulsante per copiare l'ISIN. | browser_check. Copia ISIN simulata, dominio TradingView controllato. Nessuna apertura di siti esterni. |
| 5.13 | O | V | Collegamento corretto a TradingView. | browser_check. Copia ISIN simulata, dominio TradingView controllato. Nessuna apertura di siti esterni. |
| 5.14 | O | V | Esclusione di ETF, ETN, fondi, warrant, diritti, preferred shares, SPAC pre-merger e altri strumenti non coerenti con lo scanner. | test_instruments e test_symbols. 123 suffissi esclusi nella prova di scala. Rimangono possibili errori del fornitore. |
| 5.15 | P | P | Distinzione fra titoli attivi, sospesi, delistati e rinominati. | test_venues applica gli stati documentati prima della cache. Mancano evidenze indipendenti per tutti i cambi di denominazione. |
| 5.18 | O | V | Controllo delle sedute mancanti. | test_calendar e live_check. Scarto di seduta assente per 9984.T. |
| 6.9 | O | V | Pullback. | test_eleven. Breakout, rientro e acquisto H sulla barra seguente. Riscontro anche su ENI. |
| 6.11 | O | V | Catalizzatori societari. | test_news in due suite. Titolo pertinente, omonimo, punteggi, duplicati, smentita, rischio e indiscrezione. Euristica IT/EN. |
| 6.12 | P | V | Notizie e indiscrezioni. | test_news in due suite. Titolo pertinente, omonimo, punteggi, duplicati, smentita, rischio e indiscrezione. Euristica IT/EN. |
| 6.13 | O | V | Contesto settoriale. | test_sector. Scarto rispetto alla mediana dei pari alla stessa data, senza il titolo stesso. |
| 6.15 | P | V | Notizie pertinenti alla società. | test_news in due suite. Titolo pertinente, omonimo, punteggi, duplicati, smentita, rischio e indiscrezione. Euristica IT/EN. |
| 6.16 | O | V | Notizie positive. | test_news in due suite. Titolo pertinente, omonimo, punteggi, duplicati, smentita, rischio e indiscrezione. Euristica IT/EN. |
| 6.17 | O | V | Notizie negative. | test_news in due suite. Titolo pertinente, omonimo, punteggi, duplicati, smentita, rischio e indiscrezione. Euristica IT/EN. |
| 6.18 | O | V | Indiscrezioni. | test_news in due suite. Titolo pertinente, omonimo, punteggi, duplicati, smentita, rischio e indiscrezione. Euristica IT/EN. |
| 6.19 | P | P | Annunci ufficiali. | Dominio SEC e percorso filings. Copertura ufficiale estera non dimostrata. |
| 6.20 | O | V | Negazioni e contesto semantico. | test_news in due suite. Titolo pertinente, omonimo, punteggi, duplicati, smentita, rischio e indiscrezione. Euristica IT/EN. |
| 7.1 | O | V | Scansione generale mattutina intorno alle 08:07 italiane. | test_calendar_slots. Instradamento pianificato e ritardo simulato in inverno ed estate. Orari di esecuzione reali da misurare. |
| 7.2 | O | V | Scansione generale pomeridiana alle 16:30. | test_calendar_slots. Instradamento pianificato e ritardo simulato in inverno ed estate. Orari di esecuzione reali da misurare. |
| 7.3 | O | V | Scansione generale serale intorno alle 23:07. | test_calendar_slots. Instradamento pianificato e ritardo simulato in inverno ed estate. Orari di esecuzione reali da misurare. |
| 7.4 | O | V | Monitoraggio intraday selettivo dei migliori 20-30 candidati, dei preferiti e delle posizioni aperte. | test_selective verifica 30 candidati, preferiti, deduplica e storico. live_check con 16 aggiornamenti su 20. |
| 7.5 | O | V | Radar americano nell'ultima ora di contrattazione. | test_calendar_slots. Instradamento pianificato e ritardo simulato in inverno ed estate. Orari di esecuzione reali da misurare. |
| 7.6 | O | V | Verifica after-hours intorno alle 20:15 di New York. | test_calendar_slots. Instradamento pianificato e ritardo simulato in inverno ed estate. Orari di esecuzione reali da misurare. |
| 7.7 | O | V | Aggiornamento periodico dell'universo. | test_calendar_slots. Instradamento pianificato e ritardo simulato in inverno ed estate. Orari di esecuzione reali da misurare. |
| 7.8 | O | V | Report settimanale la domenica intorno alle 18:05 italiane. | test_calendar_slots. Instradamento pianificato e ritardo simulato in inverno ed estate. Orari di esecuzione reali da misurare. |
| 7.10 | O | V | Ora solare e legale. | test_calendar_slots. Instradamento pianificato e ritardo simulato in inverno ed estate. Orari di esecuzione reali da misurare. |
| 7.13 | P | V | Mercati asiatici, australiani, europei e americani. | test_calendar_slots su calendari supportati e live_check su quattro aree. Disponibilità locale variabile. |
| 7.14 | O | V | Ritardi di GitHub Actions. | test_calendar_slots. Instradamento pianificato e ritardo simulato in inverno ed estate. Orari di esecuzione reali da misurare. |
| 7.15 | O | V | Scansioni saltate. | test_windows, test_schedule_failure, test_zero e test_runner_kill. Prossima finestra e recupero entro 24 ore. |
| 7.18 | O | O | Concorrenza fra workflow. | Concorrenza configurata e arresto SIGKILL locale superato. Persistenza remota simulata, salto oltre 24 ore e runner reale ancora da verificare. |
| 7.19 | P | P | Recupero delle finestre mancanti. | Concorrenza configurata e arresto SIGKILL locale superato. Persistenza remota simulata, salto oltre 24 ore e runner reale ancora da verificare. |
| 7.20 | P | P | Checkpoint e ripresa delle elaborazioni. | Concorrenza configurata e arresto SIGKILL locale superato. Persistenza remota simulata, salto oltre 24 ore e runner reale ancora da verificare. |
| 7.23 | O | V | Prossima scansione prevista. | test_windows, test_schedule_failure, test_zero e test_runner_kill. Prossima finestra e recupero entro 24 ore. |
| 7.24 | O | V | Eventuali ritardi. | test_windows, test_schedule_failure, test_zero e test_runner_kill. Prossima finestra e recupero entro 24 ore. |
| 8.4 | O | V | Recupero degli invii falliti. | test_priority_retry, test_outbox e test_limit_duplicates_cooldown. Cinque tipi, trasporto simulato, priorità urgenti, ritentativo. |
| 8.6 | O | V | Priorità per gli eventi urgenti. | test_priority_retry, test_outbox e test_limit_duplicates_cooldown. Cinque tipi, trasporto simulato, priorità urgenti, ritentativo. |
| 8.7 | O | V | Cooldown configurabile. | test_priority_retry, test_outbox e test_limit_duplicates_cooldown. Cinque tipi, trasporto simulato, priorità urgenti, ritentativo. |
| 8.8 | P | V | Distinzione fra pre-allerta, segnale qualificato, pump in corso, rischio e report. | test_priority_retry, test_outbox e test_limit_duplicates_cooldown. Cinque tipi, trasporto simulato, priorità urgenti, ritentativo. |
| 8.10 | O | V | Riepilogo dei segnali secondari. | test_secondary e browser_check. Cinque qualificati, tre proposte e due secondari elencati. |
| 9.6 | O | V | Durata massima ordinaria di 90 sedute. | test_eleven, test_costs, history_check e browser_check. Replay, costi e JSON a confronto. ISIN, estremi e FX storici limitati a quanto osservato. |
| 9.14 | O | V | H: ingresso pullback, take profit +30%, stop loss -10%. | test_eleven. Breakout, rientro e acquisto H sulla barra seguente. Riscontro anche su ENI. |
| 9.27 | P | V | Commissioni, spread e slippage. | test_eleven riconcilia lordo, costo aggregato di spread e slippage e commissioni. Nessuna misura del book reale. |
| 9.32 | O | V | Gestione corretta dei trailing stop. | test_eleven, test_costs, history_check e browser_check. Replay, costi e JSON a confronto. ISIN, estremi e FX storici limitati a quanto osservato. |
| 9.33 | P | P | Riconciliazione degli split. | test_split e test_ambiguous. Rettifica univoca e reverse split verificati. Serve evidenza per basi incerte, frazioni e più eventi. |
| 9.34 | P | P | Recupero delle posizioni in quarantena. | test_split e test_ambiguous. Rettifica univoca e reverse split verificati. Serve evidenza per basi incerte, frazioni e più eventi. |
| 9.35 | O | V | Gestione delle quotazioni mancanti. | test_replay_recovered_unsafe, test_zero e browser_check. Ultimo valore conservato e affidabilità esplicita. |
| 9.36 | O | V | Indicazione dell'attendibilità dei rendimenti. | test_replay_recovered_unsafe, test_zero e browser_check. Ultimo valore conservato e affidabilità esplicita. |
| 9.39 | O | V | Titolo e ISIN. | test_eleven, test_costs, history_check e browser_check. Replay, costi e JSON a confronto. ISIN, estremi e FX storici limitati a quanto osservato. |
| 9.40 | O | V | Data e ora del segnale. | test_eleven, test_costs, history_check e browser_check. Replay, costi e JSON a confronto. ISIN, estremi e FX storici limitati a quanto osservato. |
| 9.41 | O | V | Data e ora dell'ingresso. | test_eleven, test_costs, history_check e browser_check. Replay, costi e JSON a confronto. ISIN, estremi e FX storici limitati a quanto osservato. |
| 9.42 | O | V | Prezzo di ingresso. | test_eleven, test_costs, history_check e browser_check. Replay, costi e JSON a confronto. ISIN, estremi e FX storici limitati a quanto osservato. |
| 9.43 | O | V | Quantità. | test_eleven, test_costs, history_check e browser_check. Replay, costi e JSON a confronto. ISIN, estremi e FX storici limitati a quanto osservato. |
| 9.44 | O | V | Ultimo prezzo. | test_eleven, test_costs, history_check e browser_check. Replay, costi e JSON a confronto. ISIN, estremi e FX storici limitati a quanto osservato. |
| 9.45 | O | V | Valore della posizione. | test_eleven, test_costs, history_check e browser_check. Replay, costi e JSON a confronto. ISIN, estremi e FX storici limitati a quanto osservato. |
| 9.46 | O | V | Cambio valutario. | test_eleven, test_costs, history_check e browser_check. Replay, costi e JSON a confronto. ISIN, estremi e FX storici limitati a quanto osservato. |
| 9.47 | O | V | Costi. | test_eleven, test_costs, history_check e browser_check. Replay, costi e JSON a confronto. ISIN, estremi e FX storici limitati a quanto osservato. |
| 9.48 | O | V | Take profit. | test_eleven, test_costs, history_check e browser_check. Replay, costi e JSON a confronto. ISIN, estremi e FX storici limitati a quanto osservato. |
| 9.49 | O | V | Stop loss. | test_eleven, test_costs, history_check e browser_check. Replay, costi e JSON a confronto. ISIN, estremi e FX storici limitati a quanto osservato. |
| 9.51 | O | V | Rendimento lordo e netto. | test_eleven, test_costs, history_check e browser_check. Replay, costi e JSON a confronto. ISIN, estremi e FX storici limitati a quanto osservato. |
| 9.52 | O | V | Rendimento in euro e percentuale. | test_eleven, test_costs, history_check e browser_check. Replay, costi e JSON a confronto. ISIN, estremi e FX storici limitati a quanto osservato. |
| 9.53 | O | V | Massimo e minimo durante l'operazione. | test_eleven, test_costs, history_check e browser_check. Replay, costi e JSON a confronto. ISIN, estremi e FX storici limitati a quanto osservato. |
| 9.54 | O | V | Data, prezzo e motivo dell'uscita. | test_eleven, test_costs, history_check e browser_check. Replay, costi e JSON a confronto. ISIN, estremi e FX storici limitati a quanto osservato. |
| 9.55 | O | V | Massimo raggiunto dopo la vendita, separato dal rendimento dell'operazione. | test_eleven, test_costs, history_check e browser_check. Replay, costi e JSON a confronto. ISIN, estremi e FX storici limitati a quanto osservato. |
| 10.1 | O | V | Timestamp UTC. | test_quote_fields, test_clock, test_sync e browser_check. Barra chiusa, timestamp, età visualizzata e rendimenti con basi separate. |
| 10.2 | O | V | Fonte. | test_quote_fields, test_clock, test_sync e browser_check. Barra chiusa, timestamp, età visualizzata e rendimenti con basi separate. |
| 10.3 | O | V | Mercato. | test_quote_fields, test_clock, test_sync e browser_check. Barra chiusa, timestamp, età visualizzata e rendimenti con basi separate. |
| 10.4 | O | V | Intervallo temporale. | test_quote_fields, test_clock, test_sync e browser_check. Barra chiusa, timestamp, età visualizzata e rendimenti con basi separate. |
| 10.5 | O | V | Stato della candela. | test_quote_fields, test_clock, test_sync e browser_check. Barra chiusa, timestamp, età visualizzata e rendimenti con basi separate. |
| 10.6 | O | V | Valuta. | test_quote_fields, test_clock, test_sync e browser_check. Barra chiusa, timestamp, età visualizzata e rendimenti con basi separate. |
| 10.7 | O | V | Età del dato. | test_quote_fields, test_clock, test_sync e browser_check. Barra chiusa, timestamp, età visualizzata e rendimenti con basi separate. |
| 10.9 | O | V | Rendimento dal momento effettivo della segnalazione. | test_quote_fields, test_clock, test_sync e browser_check. Barra chiusa, timestamp, età visualizzata e rendimenti con basi separate. |
| 10.10 | O | V | Rendimento dalla prima opportunità eseguibile. | test_quote_fields, test_clock, test_sync e browser_check. Barra chiusa, timestamp, età visualizzata e rendimenti con basi separate. |
| 11.4 | P | V | Anticipate prima dell'accelerazione. | test_timing, test_nonmonitored e test_completion43. Finestra di 21 chiusure, anticipo in sedute, prezzo ed evidenza pregressa. Tempestività descrittiva. |
| 11.5 | O | V | Intercettate tempestivamente. | test_timing, test_nonmonitored e test_completion43. Finestra di 21 chiusure, anticipo in sedute, prezzo ed evidenza pregressa. Tempestività descrittiva. |
| 11.6 | P | V | Intercettate tardivamente. | test_timing, test_nonmonitored e test_completion43. Finestra di 21 chiusure, anticipo in sedute, prezzo ed evidenza pregressa. Tempestività descrittiva. |
| 11.9 | P | V | Non valutabili per dati insufficienti. | test_timing, test_nonmonitored e test_completion43. Finestra di 21 chiusure, anticipo in sedute, prezzo ed evidenza pregressa. Tempestività descrittiva. |
| 11.10 | O | V | Data di individuazione. | test_timing, test_nonmonitored e test_completion43. Finestra di 21 chiusure, anticipo in sedute, prezzo ed evidenza pregressa. Tempestività descrittiva. |
| 11.11 | O | V | Prezzo iniziale. | test_timing, test_nonmonitored e test_completion43. Finestra di 21 chiusure, anticipo in sedute, prezzo ed evidenza pregressa. Tempestività descrittiva. |
| 11.12 | O | V | Prezzo al momento della segnalazione. | test_timing, test_nonmonitored e test_completion43. Finestra di 21 chiusure, anticipo in sedute, prezzo ed evidenza pregressa. Tempestività descrittiva. |
| 11.13 | O | V | Rialzo precedente. | test_timing, test_nonmonitored e test_completion43. Finestra di 21 chiusure, anticipo in sedute, prezzo ed evidenza pregressa. Tempestività descrittiva. |
| 11.14 | O | V | Rialzo successivo. | test_timing, test_nonmonitored e test_completion43. Finestra di 21 chiusure, anticipo in sedute, prezzo ed evidenza pregressa. Tempestività descrittiva. |
| 11.15 | O | V | Massimo e minimo. | test_timing, test_nonmonitored e test_completion43. Finestra di 21 chiusure, anticipo in sedute, prezzo ed evidenza pregressa. Tempestività descrittiva. |
| 11.16 | P | V | Tempo di anticipo. | test_timing, test_nonmonitored e test_completion43. Finestra di 21 chiusure, anticipo in sedute, prezzo ed evidenza pregressa. Tempestività descrittiva. |
| 11.17 | O | V | Analisi disponibili prima del rialzo. | test_timing, test_nonmonitored e test_completion43. Finestra di 21 chiusure, anticipo in sedute, prezzo ed evidenza pregressa. Tempestività descrittiva. |
| 11.18 | O | V | Punteggi e indicatori originali. | test_timing, test_nonmonitored e test_completion43. Finestra di 21 chiusure, anticipo in sedute, prezzo ed evidenza pregressa. Tempestività descrittiva. |
| 11.19 | O | V | Motivazione dell'esclusione. | test_timing, test_nonmonitored e test_completion43. Finestra di 21 chiusure, anticipo in sedute, prezzo ed evidenza pregressa. Tempestività descrittiva. |
| 11.20 | O | V | Andamento dopo 1, 5, 10, 20, 30, 60 e 90 sedute. | test_horizons. 90 osservazioni simulate, controllate tutte le sette scadenze. |
| 12.1 | P | P | Correggi le incongruenze statistiche dell'audit. | Confronto prospettico e tre finestre storiche. Restano bias di selezione, gruppi incompleti e costi effettivi fuori campione. |
| 12.3 | O | V | Mostra numerosità dei campioni e incertezza. | test_before, test_rare e test_cohorts. Campioni e intervalli Wilson, stime sperimentali. |
| 12.5 | P | P | Evita look-ahead bias. | Confronto prospettico e tre finestre storiche. Restano bias di selezione, gruppi incompleti e costi effettivi fuori campione. |
| 12.6 | P | P | Riduci survivorship bias e distorsioni del campione. | Confronto prospettico e tre finestre storiche. Restano bias di selezione, gruppi incompleti e costi effettivi fuori campione. |
| 12.10 | P | V | Valuta precisione, richiamo e qualità della TOP 3. | test_cohorts. Gruppo congelato, TP, FP, FN, richiamo e confronto sulla stessa finestra di 20 sedute. Nessun risultato prospettico maturo rivendicato. |
| 12.11 | P | V | Analizza falsi positivi e falsi negativi. | test_cohorts. Gruppo congelato, TP, FP, FN, richiamo e confronto sulla stessa finestra di 20 sedute. Nessun risultato prospettico maturo rivendicato. |
| 12.14 | P | P | Considera i costi e l'effettiva eseguibilità delle operazioni. | Confronto prospettico e tre finestre storiche. Restano bias di selezione, gruppi incompleti e costi effettivi fuori campione. |
| 12.15 | P | V | Valuta rendimento, drawdown e stabilità delle strategie. | validation5.summary e live_check monitor. Rendimenti, drawdown e volatilità delle curve. Legacy da verificare. |
| 12.16 | P | P | Confronta le configurazioni alternative su dati fuori campione. | Confronto prospettico e tre finestre storiche. Restano bias di selezione, gruppi incompleti e costi effettivi fuori campione. |
| 12.17 | P | V | Utilizza benchmark coerenti. | test_cohorts. Gruppo congelato, TP, FP, FN, richiamo e confronto sulla stessa finestra di 20 sedute. Nessun risultato prospettico maturo rivendicato. |
| 13.1 | O | V | Universo dei titoli. | test_all_archives, test_config_snapshot e browser_check. Round trip dei file disponibili e versioni simulate. |
| 13.5 | P | P | Quotazioni. | Replay segmentato con verifica SHA-256. Nessun archivio integrale dei tick di tutto il mercato. |
| 13.6 | O | V | Operazioni virtuali. | test_eleven, test_costs, history_check e browser_check. Replay, costi e JSON a confronto. ISIN, estremi e FX storici limitati a quanto osservato. |
| 13.7 | O | V | Curve patrimoniali giornaliere. | test_eleven, test_costs, history_check e browser_check. Replay, costi e JSON a confronto. ISIN, estremi e FX storici limitati a quanto osservato. |
| 13.8 | O | V | Opportunità mancate. | test_timing, test_nonmonitored e test_completion43. Finestra di 21 chiusure, anticipo in sedute, prezzo ed evidenza pregressa. Tempestività descrittiva. |
| 13.9 | O | V | Notifiche. | test_outbox, test_priority_retry, test_failed_scan_145. Stato della coda ed errori registrati, dati privati esclusi da Pages. |
| 13.10 | O | V | Errori. | test_outbox, test_priority_retry, test_failed_scan_145. Stato della coda ed errori registrati, dati privati esclusi da Pages. |
| 13.13 | O | V | Configurazioni. | test_all_archives, test_config_snapshot e browser_check. Round trip dei file disponibili e versioni simulate. |
| 13.14 | O | V | Ottimizzazioni dell'algoritmo. | test_all_archives, test_config_snapshot e browser_check. Round trip dei file disponibili e versioni simulate. |
| 14.3 | O | V | Installabilità PWA. | browser_check. Chromium persistente, manifest e icone, nessun errore CDP, cambio worker con reload e riapertura offline. Installazione fisica separata. |
| 14.4 | O | V | Manifest e icone. | browser_check. Chromium persistente, manifest e icone, nessun errore CDP, cambio worker con reload e riapertura offline. Installazione fisica separata. |
| 14.6 | O | V | Aggiornamento automatico della versione. | browser_check. Chromium persistente, manifest e icone, nessun errore CDP, cambio worker con reload e riapertura offline. Installazione fisica separata. |
| 14.7 | O | O | Compatibilità Android. | browser_check con Web Share simulato. Richiesta prova nativa Android. |
| 14.9 | O | V | Allineamento dei pulsanti. | browser_check a 390 e 1280 px. Nessun overflow orizzontale, serializzazione differita e tempi locali misurati sul campione. |
| 14.10 | P | V | Velocità di caricamento. | browser_check a 390 e 1280 px. Nessun overflow orizzontale, serializzazione differita e tempi locali misurati sul campione. |
| 14.23 | O | O | Probabilità, quando disponibili e validate. | test_rare ed etichetta sperimentale. Validazione prospettica non disponibile. |
| 14.25 | O | V | ISIN. | browser_check. Copia ISIN simulata, dominio TradingView controllato. Nessuna apertura di siti esterni. |
| 14.26 | O | V | Collegamento TradingView. | browser_check. Copia ISIN simulata, dominio TradingView controllato. Nessuna apertura di siti esterni. |
| 14.27 | O | V | Notizie. | browser_check e test_news. Confronto strutturale con dati disponibili, singolo segnale, storico, strategie A–K, manuale, report simulato e diagnostica. Campi ignoti nulli. |
| 14.28 | O | V | Analisi originale e aggiornata. | browser_check e test_news. Confronto strutturale con dati disponibili, singolo segnale, storico, strategie A–K, manuale, report simulato e diagnostica. Campi ignoti nulli. |
| 15.2 | O | O | Pulsante Condividi file, compatibile con Android quando supportato. | browser_check con Web Share simulato. Richiesta prova nativa Android. |
| 15.3 | O | V | Pulsante Copia prompt breve. | browser_check intercetta clipboard e window.open e controlla testo, URL e isolamento della scheda. |
| 15.4 | O | V | Pulsante Apri ChatGPT in una nuova scheda. | browser_check intercetta clipboard e window.open e controlla testo, URL e isolamento della scheda. |
| 15.11 | O | V | Candidati scartati. | browser_check e test_news. Confronto strutturale con dati disponibili, singolo segnale, storico, strategie A–K, manuale, report simulato e diagnostica. Campi ignoti nulli. |
| 15.17 | P | V | Massimi e minimi. | browser_check e test_news. Confronto strutturale con dati disponibili, singolo segnale, storico, strategie A–K, manuale, report simulato e diagnostica. Campi ignoti nulli. |
| 15.18 | O | V | Opportunità intercettate, mancate e non monitorate. | browser_check e test_news. Confronto strutturale con dati disponibili, singolo segnale, storico, strategie A–K, manuale, report simulato e diagnostica. Campi ignoti nulli. |
| 15.23 | O | V | Validazioni statistiche. | browser_check e test_news. Confronto strutturale con dati disponibili, singolo segnale, storico, strategie A–K, manuale, report simulato e diagnostica. Campi ignoti nulli. |
| 15.24 | O | V | Storico delle ottimizzazioni. | test_all_archives, test_config_snapshot e browser_check. Round trip dei file disponibili e versioni simulate. |
| 15.25 | O | V | Versioni precedenti dell'algoritmo. | test_all_archives, test_config_snapshot e browser_check. Round trip dei file disponibili e versioni simulate. |
| 15.26 | O | V | Modifiche alle configurazioni. | test_all_archives, test_config_snapshot e browser_check. Round trip dei file disponibili e versioni simulate. |
| 15.28 | O | V | Singola segnalazione. | browser_check e test_news. Confronto strutturale con dati disponibili, singolo segnale, storico, strategie A–K, manuale, report simulato e diagnostica. Campi ignoti nulli. |
| 15.29 | O | V | Storico completo. | browser_check e test_news. Confronto strutturale con dati disponibili, singolo segnale, storico, strategie A–K, manuale, report simulato e diagnostica. Campi ignoti nulli. |
| 15.30 | O | V | Singolo portafoglio. | browser_check e test_news. Confronto strutturale con dati disponibili, singolo segnale, storico, strategie A–K, manuale, report simulato e diagnostica. Campi ignoti nulli. |
| 15.31 | O | V | Tutti i portafogli. | browser_check e test_news. Confronto strutturale con dati disponibili, singolo segnale, storico, strategie A–K, manuale, report simulato e diagnostica. Campi ignoti nulli. |
| 15.33 | O | V | Report settimanale. | browser_check e test_news. Confronto strutturale con dati disponibili, singolo segnale, storico, strategie A–K, manuale, report simulato e diagnostica. Campi ignoti nulli. |
| 15.34 | O | V | Diagnostica completa. | browser_check e test_news. Confronto strutturale con dati disponibili, singolo segnale, storico, strategie A–K, manuale, report simulato e diagnostica. Campi ignoti nulli. |
| 17.10 | O | V | Recupero delle scansioni fallite. | test_windows, test_schedule_failure, test_zero e test_runner_kill. Prossima finestra e recupero entro 24 ore. |
| 17.15 | O | V | Tutti i portafogli. | test_eleven, test_costs, history_check e browser_check. Replay, costi e JSON a confronto. ISIN, estremi e FX storici limitati a quanto osservato. |
| 17.29 | O | V | Installabilità PWA. | browser_check. Chromium persistente, manifest e icone, nessun errore CDP, cambio worker con reload e riapertura offline. Installazione fisica separata. |
| 17.30 | O | O | Condivisione dei file. | browser_check con Web Share simulato. Richiesta prova nativa Android. |
| 17.33 | P | P | Sicurezza. | Filtraggio dei campi, test offline, build locale e CI. Nessun deploy né verifica indipendente di sicurezza. |
| 17.34 | O | O | Compatibilità con GitHub Actions e GitHub Pages. | Filtraggio dei campi, test offline, build locale e CI. Nessun deploy né verifica indipendente di sicurezza. |
| 19.1 | P | P | Versione PRE-PUMP SCANNER 5.0 completa. | Restano debito delle interfacce JS, crescita del replay e limiti di copertura documentati in KNOWN_ISSUES. |
