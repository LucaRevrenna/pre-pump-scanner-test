# Riesame mirato prima dell'installazione

Base 772d06a. [Procedura di prova e ripristino](../COLLAUDO.md). V indica prova tecnica locale. P indica limite ancora presente. Il conteggio non certifica la qualità né la redditività.

| ID | Stato | Riscontro |
|---|---|---|
| 2.2 | P | I sei interventi mirati hanno prove di regressione. Una garanzia generale su tutti i rilievi storici richiede l'esercizio. |
| 4.1 | P | Separati controlli, interfaccia e rilancio. Git e il fornitore esterno non costituiscono una transazione unica. |
| 4.11 | V | Un solo show, funzioni di rendering esplicite, registro azioni, esportazione condivisa. Verificate le cinque schede. |
| 5.15 | P | Stati documentati applicati prima della cache. Mancano fonti affidabili per ogni cambio di denominazione. |
| 6.19 | P | Supporto SEC su contatto configurato. Copertura ufficiale estera non garantita. |
| 7.19 | V | test_recover_multiple_days attraversa otto slot e cambio d'ora. Una scansione attuale e nessuna proposta retrodatata. Senza checkpoint iniziale si parte dalle ultime 24 ore. |
| 7.20 | V | SIGKILL locale e ripresa, push simulato, controllo impronta e scadenza. Su runner nuovo si riparte dall'ultimo checkpoint durevole valido, altrimenti dall'inizio. |
| 9.33 | V | test_multiple_splits verifica due eventi, frazione, valore di carico invariato e idempotenza. La simulazione mantiene la frazione senza accrediti inventati. |
| 9.34 | V | test_quarantine_release esige evidenza per evento tardivo. Identità e basi contraddittorie restano bloccate. |
| 12.1 | P | Aggiunto confronto netto su gruppi comuni. Mancano esiti maturi della nuova popolazione. |
| 12.5 | P | Ingresso successivo alla decisione e FX antecedente. Mancano archivi storici completi delle revisioni del fornitore. |
| 12.6 | P | Candidati congelati, esiti irrisolti e TOP 3 irrisolte conteggiati. Possibile distorsione dei gruppi completi e dei titoli usciti dal listino. |
| 12.14 | V | test_comparison_net. Quantità intera, capitale, commissioni sui due lati, attrito e cambio precedente. Eseguibilità simulata senza book reale. |
| 12.16 | P | Riferimenti TOP 3, volume e universo a parità di gruppi. Risultati prospettici da raccogliere. |
| 13.5 | V | Archivio delle quotazioni utilizzate nel replay, revisioni orarie con hash, compatibilità giornaliera e monolitica. Nessun requisito di cattura di tutti i tick. |
| 17.33 | V | CSP, comandi compilati, controlli su contenuto esterno, file pubblicabili e segreti, test browser. Nessuna certificazione indipendente. |
| 19.1 | P | Candidata al collaudo. Installazione, consegne e funzionamento continuo attendono autorizzazione e riscontri. |

## Risultati e confini

8 dei 17 parziali passano a V. Totale 356 V, 9 P, 6 O e 1 A su 372. I sei O riguardano concorrenza reale, Android, stime validate, condivisione e Pages. Nessun blocco riprodotto nelle prove finali. La configurazione Pages non è stata leggibile tramite API (403). Prima del merge confermare GitHub Actions come sorgente e accettare la visibilità pubblica dei dati di prova. Il filtro Pages non rende riservato il repository.

- 102 test Python e Chromium persistente a 1280 e 390 px. Testate anche navigazione, contenuti esterni trattati come testo, link non HTTPS, aggiornamento del worker, permanenza del manuale, ripristino locale e confronto fra JSON completo e gzip dopo decompressione, esclusa la data di generazione.
- Replay su 252 × 78 barre sintetiche di un simbolo senza segnali. Ultima barra aggiunta in 0,174 s rispetto a 2,949 s per tutte le 19.656 barre, con identici libri A–K. Misura del calcolo locale escluso I/O. Il checkpoint riusa i libri solo se l'hash coincide. I segmenti anteriori a 35 giorni vengono caricati su necessità. Dati tardivi invalidano il riuso e consentono la ricostruzione dalla base.
- Ripetuta la crescita di scale_check.growth. Byte compressi a 1, 3, 6 e 12 mesi rispettivamente 1.445.051, 4.341.471, 8.695.556 e 17.404.572. L'indice orario aumenta lo spazio della simulazione a sedute chiuse rispetto a quello giornaliero e riduce la porzione riscritta per aggiornamenti intermedi. Git, note e altre serie non sono inclusi. Nessun taglio delle informazioni. Restano da misurare dimensioni effettive e memoria del telefono su esportazioni molto grandi.
- Ripristino del bundle 4.3.3 in cartella isolata, commit 54632d0, nove hash identici. Verificati anche manifesto precedente, corruzione, correzioni tardive e recupero dei portafogli. Non è stato eseguito alcun ripristino operativo.
- Nessun download massivo ripetuto. Pesi, soglie, trailing sostitutivo e configurazioni invariati. Sono presenti avvisi di deprecazione relativi a NumPy e calendari, da tenere sotto controllo al prossimo aggiornamento delle dipendenze.
