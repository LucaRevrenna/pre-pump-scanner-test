# PRE-PUMP 5.0 · Riesame prima del collaudo operativo

17 dicembre 2026 · development-5.0 · base 9c818aa · [151 decisioni](review.md) · [372 requisiti](../ACCEPTANCE_CHECKLIST.md)

**Esito condizionato.** 19 dei 36 parziali hanno superato le prove tecniche. Dei 115 in attesa di verifica, 109 hanno superato i controlli descritti. Restano 17 parziali e 6 verifiche operative. Totale 348 V e una voce non applicabile. Ogni V vale entro il perimetro di prova descritto. Le prove su dati costruiti validano il calcolo. Non dimostrano capacità predittiva o disponibilità in produzione.

## Universo e limiti del servizio gratuito

[Misure aggregate](coverage.json). Un passaggio in lettura su 14.513 simboli distinti del file originale, con confronto esatto degli insiemi, in 196 lotti sequenziali progressivi da 5, 20, 50 e poi fino a 75 simboli. Pausa di 1,6 secondi o 4 ogni 25 lotti. Nessuno stop del programma per limitazione o errore HTTP. Il conteggio è dei lotti applicativi e non include eventuali scambi interni di yfinance.

| Metrica | Risultato |
|---|---:|
| Tempo reale / CPU del processo misurata nella prova | 356,203 s / 2,032 s |
| Picco RSS / byte dei lotti locali | 85.004 KiB / 5.705.175 |
| Simboli richiesti | 100% |
| Fotografie azionarie con prezzo, metadati minimi e OHLCV coerenti | 13.063 (90,01%) |
| Età sotto 24 h / da 24 a meno di 96 h / almeno 96 h | 11.666 / 1.039 / 358 |
| Assenti / altro tipo / metadati insufficienti | 133 / 19 / 12 |
| OHLCV incompleti / incoerenti | 4 / 1.282 |

La causa a monte delle incongruenze non è accertata. Una fotografia coerente può essere obsoleta, sospesa o inadatta. Non sostituisce la convalida di identità e storico. Nessun recupero aggressivo dei simboli mancanti.

La prova separata su 24 titoli ha ottenuto storico iniziale per 24, con una seduta mancante nel controllo ulteriore su 9984.T. Analisi valida per 20 (83,33%). Per 0700.HK, 1211.HK, 7203.T e 9984.T mancava Close del 17 dicembre. Intraday 16 su 20, quattro scarti prudenziali per mercato chiuso o barra sospetta (BHP.AX, HAVI.OL, HMD.AX, PLS.AX). Due esecuzioni del simulatore, monitor, postmarket e catalizzatori su copie. Nessun invio. Non si può estrapolare la durata della scansione storica integrale dal test quote. Il download individuale di migliaia di serie in una sessione sarebbe incompatibile con la prudenza richiesta.

Prova offline di broad su quattro partizioni e 60 sedute sintetiche costanti. Primo confronto con l'elenco grezzo fallito. L'ispezione ha rilevato 123 suffissi esclusi e la normalizzazione di 700.HK. Confronto finale con l'insieme eleggibile superato, 14.390 distinti in 158,71 s. Picco del processo combinato con simulazione archivi 504.516 KiB. I dati piatti non attivano analisi profonde.

## Audit, modifiche e prove

- **Alta priorità**. broad non avanza più in caso di eccezione di trasporto. Un lotto di almeno dieci titoli senza alcuna serie utilizzabile interrompe il lavoro. schedule42 evita di lanciare la scansione profonda con una partizione fallita. recovery salva il progresso sul runner operativo ogni dieci lotti. Il test termina realmente un processo con SIGKILL dopo 60 titoli e riparte dagli ultimi cinque. Test del salvataggio remoto con Git simulato. Il recupero richiede impronta compatibile e checkpoint di età inferiore a due ore. Rischio di ripetizione del lavoro successivo all'ultimo salvataggio e in caso di push respinto. Nessuna garanzia di consegna unica in caso di arresto esterno.
- **Alta priorità**. identity verifica ciclo di vita anche prima della cache, suffissi e mercato. hygiene433 conserva i tentativi quando il titolo supera solo il primo controllo. market concentra trasporto, screener e ISIN e sospende gli altri endpoint nello stesso processo dopo un 429 rilevato. Le librerie possono mascherare errori parziali. La sospensione non è condivisa fra processi.
- **Portafogli**. upgrades44 e portfolio rifiutano fattori non positivi, eventi contraddittori e basi incompatibili. La data di seduta governa lo split. Nessun trasferimento automatico su ISIN diverso. Mancanza di quotazione segnalata. Trailing sostitutivo, soglie e pesi invariati. 95 sedute sintetiche con tre scenari per A–K, controlli di cassa e ripresa. Su ENI.MI, 2.212 barre reali da cinque minuti in 22 sedute dal 18 novembre al 17 dicembre, ingressi artificiali, 11 strategie attivate e identità dopo ripresa. Manuale in Chromium con due sequenze EUR simulate in guadagno e perdita. Non equivale a una prova su dispositivo con archivio personale.
- **Notizie e ricerca**. intelligence riconosce segnali linguistici italiani e inglesi, smentite, omonimi e duplicati. Nessun modello a pagamento. quality421 e missed43 conservano chiusure ed estremi della finestra, primo +50% in chiusura e anticipo in sedute rispetto a tale soglia. La tempestività è una definizione descrittiva. cohorts congela candidati e controlli prima degli esiti e distingue osservazioni incomplete. Si confrontano TOP 3 della graduatoria, primi tre per RVOL e universo analizzato su 20 sedute dalla prima apertura successiva. Questo obiettivo differisce dal +20% a 90 sedute. Il confronto usa rendimenti locali con attrito aggregato, senza FX e commissioni. Nel simulatore A–K le commissioni sono incluse. I tre valori di skill degli analoghi +20/90 rilevati nella prova sono 0,0244, 0,0275 e −0,0062. Nessuna promozione del modello.
- **Dashboard ed esportazioni**. Test Chromium a 1280 e 390 px con profili temporanei, controlli di installabilità CDP, cambio worker, offline e download. Ultima misura locale fino alla scheda di stato dopo reload circa 230 e 165 ms. File generale confrontato con la copia pubblicabile, singole strategie e segnale verificati leggendo gli oggetti File, download di storico, portafogli e report di prova. Clipboard, apertura di ChatGPT e Web Share intercettate. Le nuove analisi mantengono la fotografia originale. Le voci assenti nelle vecchie versioni non sono ricostruite. Nessun file inviato a ChatGPT.
- **Installazione**. Controlli statici dei workflow, simulazione dei cinque tipi di evento e test di priorità, recupero, scadenza, duplicati e watchdog. Vedere PROJECT.md. Il watchdog dipende dalla stessa infrastruttura. Le consegne incerte richiedono riscontro esterno.

## Archivi e compatibilità

Round trip JSON e gzip su tutti gli otto JSON in docs e config42.json. Migrazione di data.json con backup legacy, caricamento del precedente ledger monolitico, verifica SHA-256 e rifiuto della sessione corrotta. Hash di tutti i nove originali invariati. Nessuna garanzia per archivi mai forniti. Le curve storiche sospette di A–K conservano il trattamento prudenziale già previsto.

| Mesi | Barre simulate | File compressi | Byte su disco dei contenuti |
|---:|---:|---:|---:|
| 1 | 32.760 | 85 | 1.376.031 |
| 3 | 98.280 | 254 | 4.129.181 |
| 6 | 196.560 | 507 | 8.260.225 |
| 12 | 393.120 | 1.012 | 16.523.222 |

21 giorni per mese, 20 simboli, 78 barre al giorno, tre scansioni semplificate da 145 righe. Scrittura e rilettura integrale ai quattro intervalli. Il ledger riusa sessioni immutate mediante hash, inclusa la regola di ciascun istante. È una misura parziale. Esclude revisioni intraday intermedie, Git, notizie, dati al minuto, curve, storico completo delle analisi e crescita delle coorti. Non è un preventivo annuale della repository.

## Condizioni ancora aperte in ordine di priorità

1. **Sviluppo tecnico**. Misurare e limitare il costo del replay integrale, le revisioni giornaliere intermedie e la crescita degli export. Completare recupero degli slot oltre 24 ore senza retrodatazione, gestione di frazioni e rettifiche multiple con evidenza di fonte, deduplicazione delle interfacce JS e verifica di sicurezza dei gestori inline. Il test locale non simula tutti i guasti dei servizi remoti.
2. **Servizi gratuiti**. Nessuna garanzia di copertura, tempi GitHub, quotazioni, dati societari internazionali o credenziali SEC disponibili. Non aggirare i blocchi. Un cambiamento di ticker richiede una fonte verificata.
3. **Smartphone**. Installazione, aggiornamento e persistenza effettiva del manuale su Android, selettore di condivisione e ricezione ntfy dopo autorizzazione. Test con profilo separato per preservare i dati personali.
4. **Più sedute**. Esecuzione remota dei quattro shard, recupero su runner sostitutivo, osservazione di mercati e festività, code, possibile sovrapposizione, report domenicale e Pages solo dopo autorizzazione.
5. **Mesi di dati**. Verifica delle coorti mature, bias dei delistati e delle osservazioni mancanti, calibrazione, rendimento netto e stabilità fuori campione. Nessun rendimento garantito.
