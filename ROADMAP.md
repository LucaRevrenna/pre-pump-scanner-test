# Piano di verifica e prosecuzione

## Aggiornamento 5.0.1

Prima dell'installazione controllare le variabili Actions e i test della PR. Dopo autorizzazione collaudare un'apertura USA, rotazione delle quattro partizioni, Android reale e condivisione in una conversazione esistente. Raccogliere esiti prospettici per più mesi prima di valutare qualsiasi promozione ML.

[Rapporto post-installazione](reports/5.0.1.md)

## Prima del rilascio

- P0. Rivedere i controlli della PR e ripetere su una copia aggiornata di main. Verificare integrità economica, compatibilità dei checkpoint e blocco delle operazioni se mancano dati. Provare recupero dopo interruzione forzata e cambio di configurazione con dati tardivi.
- P1. Misurare una partizione reale in ambiente di prova autorizzato, senza notifiche. Confrontare tempi, errori, copertura e consumi del piano gratuito. Ridurre la partizione o spostare il checkpoint su un artefatto privato se necessario. Controllare dimensione di archive/v5, .site e crescita Git. Definire rotazione con backup ripristinabile prima di rimuovere dati.
- P1. Verificare fonti, mercati sospesi, split, eventuale EDGAR, broker e casi legacy con evidenze indipendenti. Provare Android reale e condivisione di file innocui. Eseguire revisione di sicurezza dei dati pubblici.
- P2. Raccogliere esiti maturi con classificazione punto per punto delle opportunità, campioni di esclusi e benchmark allineati per mercato e orizzonte. Confrontare solo offline le configurazioni. Nessuna modifica automatica di soglie, pesi o strategie.

## Dopo eventuale approvazione e pubblicazione

Seguire README.md. Verificare i tre slot italiani, sessione asiatica, giorni di chiusura, ultima ora USA e verifica after-hours. Controllare l'ultima scansione valida, la coda e l'ordine del replay dopo ogni slot. Dopo sette giorni controllare report, limite messaggi e watchdog. A 30, 60 e 90 sedute confrontare segnali, massimo prima dello stop, costi, capitale, drawdown e probabilità. Sospendere la produzione se ci sono dati regressivi, duplicazioni o perdita dello stato.
