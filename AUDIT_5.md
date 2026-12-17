# Revisione finale 5.0 rispetto alla base 54632d0

Revisione separata dell'implementazione e delle prove, effettuata dallo stesso autore il 17/12/2026. Non costituisce una certificazione indipendente. Stato proposto per revisione, rilascio sospeso. Vedere TESTING.md per i campioni e ACCEPTANCE_CHECKLIST.md per i requisiti.

## Confronto

| Area | Prima | Evidenza in sviluppo |
|---|---|---|
| Identità | 145 su 145 identificazioni incomplete nello snapshot | Errori trasporto conservati. Nel campione da 24 tutte le identità hanno superato la verifica, 20 analisi valide. I campioni e gli ambienti differiscono. |
| Storico | Quattro proposte, una sola operazione chiusa | Stesso stato originale. Nessuna prova per attribuire maggiori rendimenti alla versione nuova. |
| Replay | Tutte le curve passano dal 16 dicembre 10:45 al 14 dicembre 17:05 UTC | legacy_audit segnala A–K. Riesecuzione globale cronologica dopo il confine storico. Il caso con capitale occupato e barra tardiva dà ora lo stesso risultato. |
| Score | Soglia backend 60, filtro minimo 65 | Minimo 60, precedenti punteggi 62–64 visualizzabili. Un link diretto fuori classifica resta separato. |
| Test | 29 unitari, nessun controllo GitHub dedicato | 71 locali e browser. Workflow di prova senza consegna o deploy. |
| Stime | Validazione principale +10/10 | Aggiunto +20/90, anche prima dello stop, con separazione temporale. Vantaggio non stabile. |

## Riscontro di ogni rilievo

V = corretto e verificato nel perimetro di test, O = implementato da verificare operativamente, P = parziale. Le lettere non attestano un esito in produzione.

| Rilievo | Stato | Modifica, evidenza e limite |
|---|---|---|
| ARCH-01 | V | Import di broad, run e intraday senza esecuzione. |
| ARCH-02 | P | storage.py con controlli e sostituzione atomica, revisioni e checkpoint separati. data.json resta aggregato. |
| ARCH-03 | P | Moduli formattati e responsabilità separate. Rimangono estensioni JS a strati. |
| ARCH-04 | V | requirements.txt chiuso, installazione pulita e Actions. |
| ALG-01 | V | 15 anni individuali, 5 aggregati, distanza 90 e minimo 30 preservati. La disponibilità resta condizionata alla storia. |
| ALG-02 | V | Cambio precedente e unità in market.py, test pence. |
| ALG-03 | V | Chiusura della sessione, test prima e dopo e giorno corto. |
| ALG-04 | V | Controllo di tutti i segnali tecnici, esclusione delle notizie non verificate. |
| ALG-05 | P | Pertinenza, negazioni e fonti. Classificatore lessicale senza comprensione completa. |
| ALG-06 | P | Nessun nuovo peso decisionale. Confronti tecnici su finestre separate, manca controfattuale completo delle notizie. |
| DATA-01 | V | Timeout e codici HTTP conservati, metadati in cache, 145 errori simulati. Causa originaria dei 145 non ricostruibile. |
| DATA-02 | V | Ultimo successo separato, dati validi preservati su fallimento. |
| DATA-03 | O | Partizione stabile per hash. La rotazione intera richiede quattro aggiornamenti validi. |
| DATA-04 | P | Diagnostica colonna e data, calendario e suffisso. Alcuni lotti generali scartano ancora serie con anomalie. |
| DATA-05 | P | market.py per dati principali e cache. Alcuni percorsi secondari restano specifici della fonte. |
| DATA-06 | P | Ciclo di vita con fonti documentate, senza inferire delisting in automatico. |
| SCH-01 | O | Recupero di tutte le finestre principali nelle ultime 24 ore. |
| SCH-02 | O | Orario GitHub, ora locale e calendario. Resta da verificare la puntualità reale. |
| SCH-03 | P | Un solo scrittore, timeout e checkpoint. Nessuna garanzia contro cancellazione del runner. |
| SCH-04 | O | Calendari internazionali e sessione USA ridotta. Copertura dei mercati minori da verificare. |
| NOT-01 | V | Coda persistente, tentativi e scadenza con trasporto simulato. |
| NOT-02 | P | Intenzione persistita prima dell'invio. Un esito remoto incerto richiede riconciliazione. |
| NOT-03 | V | Limite per gruppo e giorno italiano, con limite di tre per ciclo. |
| NOT-04 | O | Priorità rischio e pump, conferme separate. Nessun invio reale. |
| PORT-01 | V | Registro cronologico, riproducibilità fra esecuzioni e limite temporale verificati. Dati precedenti mantenuti. |
| PORT-02 | P | Marcatura lacune, sostituzione di barre sospette, mancata copertura non sempre quantificabile. |
| PORT-03 | V | G e H attendono la barra successiva, nessuna entrata sulla conferma stessa. |
| PORT-04 | P | Nuovo tentativo con evidenza di split. Eventi non documentati conservano l'incertezza. |
| PORT-05 | P | Scenari di sensibilità e cambio, nessun book ordini. |
| EXIT-01 | P | Raffinamento a un minuto con controllo della coerenza OHLC. L'ordine interno al minuto può restare ambiguo. |
| EXIT-02 | V | Il trailing sostituisce lo stop per scelta esplicita, regressione coperta. Combinazione opzionale non implementata. |
| EXIT-03 | P | Evitati gli estremi successivi all'uscita. Il massimo pre-uscita nella barra può restare ignoto. |
| SYNC-01 | V | Confronto UTC e blocco prudenziale su prezzi legacy della stessa seduta. |
| SYNC-02 | O | Distinzione prezzo tecnico, segnale osservato, prima esecuzione e valore netto. |
| SYNC-03 | P | Nessun ritorno retrodatato presentato come eseguibile. L'istante di consegna al telefono resta sconosciuto. |
| SYNC-04 | V | Fine barra oraria limitata alla chiusura del mercato. |
| MISS-01 | P | Sottocategorie e movimento precedente. Il confine di metà rialzo è descrittivo. |
| MISS-02 | O | Finestre per sedute quando il mercato è noto, fallback di tre giorni per il legacy. |
| MISS-03 | P | Motivazioni e frequenze, attribuzione causale non dimostrata. |
| ML-01 | V | Misura diretta +20/90 con Brier, skill e calibrazione. |
| ML-02 | V | Obiettivo prima dello stop separato. Esclusione dei pareggi non risolvibili. |
| ML-03 | P | Archiviazione universi e scarti futura, distorsioni pregresse non eliminabili. |
| ML-04 | V | Tre finestre per le analisi tecniche, logistica dimostrativa separata. |
| HIST-01 | O | Chiusure giornaliere d'ora in avanti oltre le 3.000 osservazioni recenti. |
| HIST-02 | P | Revisioni compresse e snapshot, rotazione a lungo termine ancora da misurare. |
| HIST-03 | V | Versione, configurazione, hash delle dipendenze, script, workflow operativo e frontend. |
| UI-01 | V | Soglia 60 e classifica provate con Chromium. |
| UI-02 | V | Stato distinto, età, conteggi, motivi e prossima finestra. |
| UI-03 | P | Registro separato e vendita simulata senza riga corrente. Il dispositivo non può far seguire autonomamente il titolo al server statico. |
| UI-04 | V | Regole lette dalla configurazione, dettagli per posizione. |
| UI-05 | V | Ricaricamento senza rete e avviso offline sul profilo Chromium di prova. |
| SEC-01 | O | Artefatto filtrato, nessun segreto richiesto dal browser. Verificare visibilità repository. |
| SEC-02 | O | Topic solo nel processo dedicato. Accesso privato al servizio dipende dal provider. |
| SEC-03 | P | Redazione, testo sicuro e casi browser. Restano handler inline e assenza di CSP rigorosa. |
| TEST-01 | V | Workflow GitHub verificato. |
| TEST-02 | V | Timeout, errori HTTP, cache, perdita totale di copertura, retry. |
| TEST-03 | P | Prove integrate su copie, mancano più sedute reali e test di durata. |

La prova non ha esercitato un conto reale. Gli identificativi delle segnalazioni potenzialmente coinvolte comprendono RNTZ, HAVI.OL, HMD.AX, SSL.MI e SNDL in base ai portafogli dello snapshot. Il rischio riguarda anche la curva del portafoglio senza eseguiti. Non è stato applicato alcun ricalcolo retroattivo ai dati operativi.
