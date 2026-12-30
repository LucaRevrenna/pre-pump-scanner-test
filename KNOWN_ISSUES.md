# Limiti aperti e condizioni di rilascio

## Aggiornamento 5.0.1

La 5.0 è installata nel test. La patch 5.0.1 richiede approvazione. I prezzi gratuiti possono essere differiti e gli ISIN assenti. Mancano conferme di continuità storica, significatività ML, condivisione Android reale e prova all'apertura USA. L'API delle variabili GitHub ha risposto 403. Le sezioni precedenti alla patch restano documentazione storica.

[Rapporto post-installazione](reports/5.0.1.md)

**Rilascio sospeso.** L'esito locale dimostra le proprietà testate e non certifica l'intera produzione.

1. Misurati il carico delle fotografie Yahoo e un sottoinsieme simulato degli archivi in [audit](reports/audit.md). Restano da misurare esercizio e crescita reali. Il replay ricostruisce dalla base congelata in caso di invalidazione del checkpoint. La crescita di CPU, memoria, cronologia Git e dei JSON della dashboard richiede prove di durata e rotazione verificabile. La cache GitHub e i checkpoint locali non garantiscono la ripresa dopo l'arresto forzato del runner prima del commit.
2. Lo stato 4.3.3 contiene zero analisi valide nell'ultima fotografia. Il ramo non ricostruisce un precedente elenco valido assente. Le curve storiche di tutti gli 11 portafogli sono sospette. Non c'è evidenza per ricostruire tutte le esecuzioni precedenti. Le anomalie vengono segnalate al primo replay in copia. Non sostituire i risultati storici.
3. Yahoo non garantisce continuità, metadati, ISIN, notizie, precisione dei volumi o profondità intraday. Il filtro chiude l'accesso a strumenti non identificati. Le regole sui nomi possono escludere società legittime. Stati di listing non confermati restano da verificare. SEC richiede accesso ai domini e contatto configurato. La pertinenza dei titoli di notizia è euristica.
4. Il riordino riproduce le barre archiviate. Una prima osservazione mancante, quotazioni conflittuali dello stesso istante, split non riconciliabili, lacune fra sessioni e ambiguità al minuto richiedono ulteriore evidenza. La prima barra osservata non garantisce un prezzo eseguibile. Commissioni e spread stimati non comprendono fiscalità e dividendi. L'ISIN può mancare. I campi storici non osservabili rimangono assenti. Il portafoglio manuale dipende dai dati EUR osservati e dal browser.
5. Le consegne con esito incerto non vengono reinviate automaticamente. Il registro del server non può rendere transazionale un servizio esterno. Verificare ntfy solo in un successivo collaudo autorizzato. Il watchdog condivide l'infrastruttura GitHub. Allerte GitHub dipendono dalle preferenze dell'account.
6. Indicatori predittivi sperimentali. Gli eventi non rappresentano integralmente i titoli storicamente delistati. Le analogie possono variare con l'universo, gli eventi correlati e le revisioni Yahoo. Non esiste prova di redditività netta. Le configurazioni alternative di trading e la qualità della TOP 3 richiedono dati prospettici maturi. Il criterio temporale delle opportunità è descrittivo.
7. Collaudo hardware Android, quote gratuite, autorizzazioni Pages, archiviazione prolungata, report domenicale e account ntfy restano da verificare. I gestori inline sono stati sostituiti da azioni predefinite e CSP. Restano i rischi dei dati pubblici e dell’HTML dinamico. La redazione dei campi noti non può riconoscere ogni segreto digitato nelle note. Non inserire mai credenziali nelle note. Una repository pubblica rende visibili i file versionati indipendentemente da Pages.


## 5.1

Il consenso analisti, quando disponibile, è acquisito dai metadati gratuiti Yahoo, non validato contro fonti indipendenti; è respinto se mancano minimo/media/massimo, conteggio, valuta coerente o freschezza. Il timestamp è di acquisizione, non la data effettiva di aggiornamento delle stime degli analisti. Per le vecchie analisi non si modifica il dato storico; il profilo arriva alle analisi successive al normale rinnovo della cache. Descrizione italiana orientativa da settore/industria e termini rilevati nel profilo, non traduzione integrale o ricerca specifica automatica. Per approfondire è presente l'estratto originale e il link Yahoo. I campioni storici non sono probabilità predittive validate; nessun target è una certezza. Collaudo browser/CI e aggiornamento Android da verificare prima del rilascio operativo.


## 5.2

SWDA.MI è un ETF sui mercati sviluppati, non tutto il mondo (emergenti esclusi).
Quotazioni storiche ricostruite da Yahoo non equivalgono a prezzi eseguibili
in tempo reale. Ultimo prezzo disponibile prima dell'istante di riferimento,
con calendario di Milano e tolleranza 15 minuti in seduta; a mercati sfalsati
i mark possono avere orari diversi. Le chiusure daily SWDA sono associate
alla chiusura calendario + 10 minuti per l'asta; non è il timestamp effettivo
del provider. Dati mancanti o sospetti producono n/d; l'ETF non entra nello
scanner azionario. Titoli in valute diverse convertiti con cambio daily
antecedente, non FX intraday. Rendimento azioni non include dividendi; SWDA
ad accumulazione incorpora reinvestimento. Costi di liquidazione simulati
per A–K e SWDA, fiscalità esclusa. Portafoglio manuale locale non confrontato.
La curva drawdown è il campione recente dei portafogli, non l'intera storia.
Campioni di segnalazioni ripetute e sovrapposte non sono indipendenti.
I risultati non sono prova di vantaggio futuro. Verifica Yahoo reale e Android
fisico dopo approvazione, con dati osservati nelle sedute successive.


## 5.3

Il grafico usa i valori patrimoniali registrati (non il netto ipotetico
di liquidazione), con ultimo valore daily in UTC e dettaglio recente
fino a 3000 rilevazioni archiviate; orari del dettaglio in Italia.
Non ricostruisce giornate mancanti; le linee collegano punti registrati,
non rappresentano i valori non osservati. Il portafoglio manuale non
ha la stessa serie persistente e non riceve questo grafico.

## 5.4

L'audit 15% giornaliero è retrospettivo sulle ultime 5 barre dei blocchi
effettivamente scaricati; non è uno scanner intraday universale né una
garanzia di copertura. Rileva sedute concluse, non massimi intraday.
Le verifiche usano metadati gratuiti, calendario e dati OHLCV del provider;
le identità aggiuntive sono limitate a 8 per ciclo e i retry a 3 per
osservazione, con coda persistente e job separato (180 s).
La lettura prove broad è limitata a 250 snapshot dei mesi pertinenti.
Il 30 giorni precedente è contestuale; se bucato/sospetto non si ricostruisce.
Lo score tecnico non equivale allo score completo; notizie storiche,
liquidità EUR e cause dei filtri non sono inventate. Mancanza di evidenza
non prova mancato monitoraggio; una segnalazione nella seduta non dimostra
che fosse anteriore all'accelerazione. Il campione dei rialzi non costituisce
un backtest: confronto non-rialzi e validazione fuori campione sono necessari
prima di modificare la selezione. Incremento del JSON da controllare.
Nessuna modifica retroattiva a storico, portafogli o Giorno Zero.


## 5.5

Il radar è prospettico sui blocchi broad scaricati e sulle identità/cambi
già recuperati dalla scansione ordinaria. Non garantisce copertura completa,
non fa ulteriori richieste news o fondamentali e non modifica i filtri
ordinari. La data di chiusura è distinta dall'istante di osservazione;
rendimenti tra chiusure non sono prezzi eseguibili. Dati mancanti, split
e rettifiche del prezzo iniziale non generano risultati inventati. Le soglie
sono ipotesi e non è dimostrato che catturino rialzi come ALOY in futuro.
Le osservazioni restano negli snapshot broad; la vista recente conserva 45
giorni. Dopo la promozione occorrono nuove scansioni dei blocchi per popolarla.


## 5.6 – Top 30 USA
Classifica Yahoo screener US Equity, senza soglia di prezzo o capitalizzazione, filtrata per borse USA e nomi strumenti; classificazione preliminare, non garanzia di copertura esaustiva o esclusione di ogni strumento ambiguo. Se provider non raggiungibile, orario incoerente, rettifica sospetta o barra mancante, l'audit non inventa un risultato; non può ricostruire la classifica definitiva di una seduta già superata. Nessun recupero automatico di notizie storiche. Frequenze solo descrittive; studio con controlli e falsi positivi ancora necessario. Attivazione dopo verifica CI e ciclo reale.


## 5.6.1

Directory corrente NasdaqTrader e Yahoo non garantiscono copertura completa né identità storica; se directory non disponibile l'audit non inventa risultati. Confronti SWDA precedenti conservati in caso di errore, nuova validazione richiede dato dell'ultima seduta conclusa. Coorte 50–59 non altera segnali o portafogli, segue solo nuove osservazioni deep e variazioni indicative non rettificate; nessuna prova di superiorità. Benchmark interamente investito, non corretto per la quota di liquidità. Intervalli mancanti dei portafogli restano incompleti.
