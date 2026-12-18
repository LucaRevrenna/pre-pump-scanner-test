# Aggiornamento 5.0 → 5.0.1 sul solo repository di test

**Il Giorno Zero è già avviato. Lasciare start_zero deselezionato in ogni esecuzione.** La sezione storica più sotto riguarda soltanto la vecchia installazione.

1. Attendere l'autorizzazione. Controllare i quattro interruttori nelle Variables di GitHub Actions. Prima dell'aggiornamento tenere ENABLE_SCANS, ENABLE_WATCHDOG, ENABLE_PUSH ed ENABLE_PAGES a 0 e attendere la fine dei job. Annotare la punta di main e salvare backup completo e dati locali in privato.
2. Verificare i test della PR, eseguire `python dayzero.py verify` sulla copia aggiornata e confrontare con main i JSON della dashboard, archive, dayzero.json e config42.json. Se main ha acquisito nuove scansioni mantenere integralmente il suo stato e ripetere i test sul risultato combinato. Non importare lo stato di preparazione 095d70c né i dati LEGACY.
3. Solo dopo consenso integrare la PR. Con la sola pubblicazione autorizzata abilitare ENABLE_PAGES. Il workflow manuale Scanner automatico su main effettua anche una scansione reale e salva lo stato. Avviarlo esclusivamente quando è autorizzata anche tale scansione, sempre senza start_zero. Non abilitare pianificazione, watchdog o notifiche per il collaudo.
4. Verificare l'origine del 17/12/2026 alle 21:48:29 italiane, TASK e BEEP, il capitale, i segnali in attesa o gli esiti reali successivi. La prima chiusura NYSE era parziale. Controllare che nessuna entrata preceda la proposta. Confrontare orari, esito intraday e copertura. Alla prossima seduta USA verificare i primi cinque minuti conclusi e la prima barra oraria completa, considerando il ritardo Yahoo. Ripetere dopo la chiusura.
5. Riaprire online la PWA Android senza cancellare i dati. Verificare versione, portafoglio manuale e note. Provare Ottimizza algoritmo, salvataggio, allegato tramite + nella chat esistente e riapertura offline. Ispezionare il contenuto prima di qualsiasi condivisione. Verificare i quattro interruttori su GitHub prima di eventuali future attivazioni autorizzate.

## Rollback della patch

Fermare automazioni e pubblicazione, salvare lo stato più recente e il manuale privato. In un ramo di ripristino dalla punta corrente annullare esclusivamente le modifiche della patch al codice, agli asset e ai workflow tramite PR. Conservare tutti i JSON operativi e i registri correnti, anche quelli creati dopo l'aggiornamento. Verificare origine, impronte, replay e compatibilità in copia. Usare una nuova revisione della cache PWA per il ripristino. Dopo autorizzazione integrare e ripubblicare verificando nuovamente lo smartphone. Non riportare main a un vecchio commit e non rilanciare l'inizializzazione.

---

## Archivio storico della prima installazione, da non ripetere

### Installazione controllata della 5.0

Solo dopo approvazione, esclusivamente su [LucaRevrenna/pre-pump-scanner-test](https://github.com/LucaRevrenna/pre-pump-scanner-test). Il repository è pubblico. Tutti i dati versionati, inclusi storico, simulazioni e registri, sono leggibili anche se Pages è spento. Usare solo dati di prova condivisibili. Non caricare il backup del manuale, note private, credenziali o topic.

## 1. Salva il punto di partenza

1. In GitHub → Actions disabilita temporaneamente il workflow operativo precedente e attendi la fine delle esecuzioni. Annota il commit corrente di main e crea un branch di backup da quel commit. Scarica anche una copia completa di Git e conserva le impostazioni. Il riferimento storico provato è 54632d0. Se main è avanzato usa il backup più recente.
2. Il manuale precedente è inutilizzato. Eventuali dati locali vanno conservati sul dispositivo o in un backup privato. La 5.0 utilizza chiavi separate per il manuale e le note.
3. In Settings → Secrets and variables → Actions → Variables imposta ENABLE_SCANS, ENABLE_WATCHDOG, ENABLE_PAGES ed ENABLE_PUSH a 0. Verifica che il piano rimanga gratuito. In Settings → Pages accertati che la sorgente sia GitHub Actions. Se è selezionato un branch, fermati prima del merge e configura la sorgente approvata. Il deploy da branch può aggirare il filtro di pubblicazione.

## 2. Aggiorna solo il test

4. Controlla la [PR 1](https://github.com/LucaRevrenna/pre-pump-scanner-test/pull/1), i test verdi e i nove hash LEGACY descritti in [Giorno Zero](GIORNO_ZERO.md). Se main è avanzato sospendi la procedura e verifica nuovamente il backup. Sono attesi sei JSON cambiati in docs. Integra solo dopo autorizzazione, mantenendo la cronologia Git e development-5.0.
5. Riabilita Scanner automatico con i quattro interruttori a 0. Solo per il primo avvio autorizzato seleziona Actions → Scanner automatico → Run workflow → main e spunta start_zero. Il workflow registra e salva l’ora UTC prima delle richieste ai fornitori. Controlla il commit di avvio, archive/v5/origin.json, gli 11 portafogli, la prima scansione e la copertura. Se il commit è presente e la scansione fallisce, riprova senza spunta. Se è assente, verifica la causa e lo stato remoto prima di riprovare. Non cancellare mai i marcatori.
6. Dopo il consenso per la sola PWA di test, abilita ENABLE_PAGES=1. Controlla che l'ambiente github-pages autorizzi main e che il workflow possa distribuire Pages. Alla prossima esecuzione riuscita verifica URL e contenuto pubblicato. Non lanciare scansioni ripetute per accelerare il deploy. Nessun aggiornamento del repository definitivo.

## 3. Scansioni e avvisi

7. Imposta ENABLE_SCANS=1 ed ENABLE_WATCHDOG=1. In Actions verifica Scanner automatico e Verifica freschezza. Il secondo controlla le 09:50, 17:50 e 23:50 UTC nei feriali e fallisce anche per scansione incompleta o vecchia di almeno 12 ore. Attiva gli avvisi di errore di GitHub sul tuo account. Il controllo dipende dalla disponibilità di GitHub. Attendi 7–10 sedute per misurare puntualità, completamento dei quattro shard, report domenicale e consumi.
8. Per ntfy usa un topic casuale nuovo di almeno 32 caratteri alfanumerici e iscriviti nell'app Android. Su ntfy.sh il nome è una chiave condivisa, non un controllo di accesso. Non inviare dati privati. Salvalo solo come secret NTFY_TOPIC, mai in Variables o nel codice. Configura APP_URL con l'URL HTTPS verificato e COOLDOWN_SECONDS=86400. Verifica prima in docs/data.json la coda outbox, perché eventi ancora validi possono essere consegnati. Dopo autorizzazione imposta ENABLE_PUSH=1 e attendi il primo evento valido. Per sospendere imposta 0. Non reinviare manualmente messaggi in stato incerto.

## 4. Android e ChatGPT

9. Riapri la PWA online sullo stesso percorso senza cancellare i dati del sito. Verifica versione, istante iniziale, giorni, sedute NYSE, contatori e risultati dei portafogli. Il manuale nuovo parte vuoto. Il ripristino accetta solo un backup della stessa sperimentazione. Lascia intatti i dati locali precedenti.
10. In Ottimizza algoritmo scarica il JSON, esamina dati personali e note, prova Condividi file → ChatGPT con dati di prova e controlla che il file risulti allegato prima di decidere se inviarlo. In alternativa allega il JSON da Download e usa Copia prompt breve. L'archivio .json.gz è facoltativo, da decomprimere prima dell'allegato.

## 5. Ripristino

11. Disabilita i workflow operativi da Actions, porta a 0 i quattro interruttori e attendi la fine dei job. Salva un secondo backup completo della 5.0, incluso il manuale. Un vecchio workflow potrebbe ignorare le nuove variabili.
12. In una copia separata verifica il backup precedente, confronta i nove file originali e prova la versione precedente sui suoi dati. Crea una PR di ripristino sul solo test a partire da main. Ripristina codice e asset dal backup precedente mantenendo separato lo storico 5.0. Se gli schemi sono incompatibili usa i dati coerenti del backup precedente solo dopo aver verificato la copia completa della 5.0. Mai mescolare data.json e manifesti di commit diversi. Non usare force push o reset di main.
13. Dopo revisione verifica la vecchia procedura di pubblicazione con notifiche disabilitate, distribuisci solo se autorizzato e controlla PWA, manuale e ultimo successo prima di riattivare gli orari. La prova locale copre il ripristino dei file e del ledger. Il rollback remoto e quello sul telefono richiedono un ambiente attivo.
