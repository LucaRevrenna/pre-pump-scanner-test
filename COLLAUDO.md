# Installazione controllata della 5.0

Solo dopo approvazione, esclusivamente su [LucaRevrenna/pre-pump-scanner-test](https://github.com/LucaRevrenna/pre-pump-scanner-test). Il repository è pubblico. Tutti i dati versionati, inclusi storico, simulazioni e registri, sono leggibili anche se Pages è spento. Usare solo dati di prova condivisibili. Non caricare il backup del manuale, note private, credenziali o topic.

## 1. Salva il punto di partenza

1. In GitHub → Actions disabilita temporaneamente il workflow operativo precedente e attendi la fine delle esecuzioni. Annota il commit corrente di main e crea un branch di backup da quel commit. Scarica anche una copia completa di Git e conserva le impostazioni. Il riferimento storico provato è 54632d0. Se main è avanzato usa il backup più recente.
2. Dalla vecchia PWA esporta il manuale e il backup dei dati. Conserva il JSON manuale sul telefono e in una seconda posizione privata. Annota liquidità, posizioni, preferiti, eventuali note e configurazione. Il backup Git non include localStorage.
3. In Settings → Secrets and variables → Actions → Variables imposta ENABLE_SCANS, ENABLE_WATCHDOG, ENABLE_PAGES ed ENABLE_PUSH a 0. Verifica che il piano rimanga gratuito. In Settings → Pages accertati che la sorgente sia GitHub Actions. Se è selezionato un branch, fermati prima del merge e configura la sorgente approvata. Il deploy da branch può aggirare il filtro di pubblicazione.

## 2. Aggiorna solo il test

4. Apri la [PR 1](https://github.com/LucaRevrenna/pre-pump-scanner-test/pull/1). Controlla repository, destinazione main, controlli verdi e assenza di modifiche inattese a docs/*.json, config42.json e archive. Se main è avanzato ripeti il collaudo di migrazione su una copia con i dati più recenti. Dopo approvazione integra la PR, senza eliminare development-5.0.
5. Riabilita il workflow Scanner automatico. Con i quattro interruttori a 0 usa Actions → Scanner automatico → Run workflow → main. Questa esecuzione manuale interroga i fornitori e scrive i dati di test su main. Verifica permessi di scrittura del workflow, ultimo successo, copertura, integrità di archive/v5 e dei 11 portafogli. In caso di errori interrompi l'attivazione.
6. Dopo il consenso per la sola PWA di test, abilita ENABLE_PAGES=1. Controlla che l'ambiente github-pages autorizzi main e che il workflow possa distribuire Pages. Alla prossima esecuzione riuscita verifica URL e contenuto pubblicato. Non lanciare scansioni ripetute per accelerare il deploy. Nessun aggiornamento del repository definitivo.

## 3. Scansioni e avvisi

7. Imposta ENABLE_SCANS=1 ed ENABLE_WATCHDOG=1. In Actions verifica Scanner automatico e Verifica freschezza. Il secondo controlla le 09:50, 17:50 e 23:50 UTC nei feriali e fallisce anche per scansione incompleta o vecchia di almeno 12 ore. Attiva gli avvisi di errore di GitHub sul tuo account. Il controllo dipende dalla disponibilità di GitHub. Attendi 7–10 sedute per misurare puntualità, completamento dei quattro shard, report domenicale e consumi.
8. Per ntfy usa un topic casuale nuovo di almeno 32 caratteri alfanumerici e iscriviti nell'app Android. Su ntfy.sh il nome è una chiave condivisa, non un controllo di accesso. Non inviare dati privati. Salvalo solo come secret NTFY_TOPIC, mai in Variables o nel codice. Configura APP_URL con l'URL HTTPS verificato e COOLDOWN_SECONDS=86400. Verifica prima in docs/data.json la coda outbox, perché eventi ancora validi possono essere consegnati. Dopo autorizzazione imposta ENABLE_PUSH=1 e attendi il primo evento valido. Per sospendere imposta 0. Non reinviare manualmente messaggi in stato incerto.

## 4. Android e ChatGPT

9. Apri la PWA online nello stesso profilo Chrome, con lo stesso indirizzo, origine e percorso. Chiudi e riapri la finestra se necessario. Non cancellare i dati del sito. Verifica versione, liquidità, aperte e chiuse. Se il manuale è assente usa Investimenti virtuali → Ripristina manuale da JSON. Il comando compare solo se la chiave è assente. Se sono presenti dati diversi conserva entrambe le copie e interrompi il collaudo.
10. In Ottimizza algoritmo scarica il JSON, esamina dati personali e note, prova Condividi file → ChatGPT con dati di prova e controlla che il file risulti allegato prima di decidere se inviarlo. In alternativa allega il JSON da Download e usa Copia prompt breve. L'archivio .json.gz è facoltativo, da decomprimere prima dell'allegato.

## 5. Ripristino

11. Disabilita i workflow operativi da Actions, porta a 0 i quattro interruttori e attendi la fine dei job. Salva un secondo backup completo della 5.0, incluso il manuale. Un vecchio workflow potrebbe ignorare le nuove variabili.
12. In una copia separata verifica il backup precedente, confronta i nove file originali e prova la versione precedente sui suoi dati. Crea una PR di ripristino sul solo test a partire da main. Ripristina codice e asset dal backup precedente mantenendo separato lo storico 5.0. Se gli schemi sono incompatibili usa i dati coerenti del backup precedente solo dopo aver verificato la copia completa della 5.0. Mai mescolare data.json e manifesti di commit diversi. Non usare force push o reset di main.
13. Dopo revisione verifica la vecchia procedura di pubblicazione con notifiche disabilitate, distribuisci solo se autorizzato e controlla PWA, manuale e ultimo successo prima di riattivare gli orari. La prova locale copre il ripristino dei file e del ledger. Il rollback remoto e quello sul telefono richiedono un ambiente attivo.
