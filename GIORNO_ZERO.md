# Giorno Zero della 5.0

## Copia recuperabile

**LEGACY — PRE 5.0 — DATI SPERIMENTALI NON VALIDATI**

Il commit `755ae7037269e52bf6efa1f22b4922b7fd6e6e88` contiene la copia integrale precedente, incluse quattro segnalazioni e undici portafogli. Il bundle Git privato di sicurezza è stato verificato e ripristinato separatamente. I nove file di dati e configurazione coincidono con il manifesto [dayzero.json](dayzero.json) e la base operativa `54632d0`. Mantenere anche lo ZIP privato. Per estrarre il solo snapshot da un clone completo, fuori dalla cartella pubblicata, usare

```bash
git archive --format=zip -o ../LEGACY-PRE-5.0.zip 755ae7037269e52bf6efa1f22b4922b7fd6e6e88
python - <<'PY'
import hashlib, json, zipfile
with zipfile.ZipFile('../LEGACY-PRE-5.0.zip') as archive:
    for name, digest in json.load(open('dayzero.json'))['sha256'].items():
        assert hashlib.sha256(archive.read(name)).hexdigest() == digest, name
PY
```

Per confrontare la base prima del merge, usare `git diff --exit-code 755ae70 origin/main -- config42.json 'docs/*.json' archive` dopo aver aggiornato i riferimenti. Qualunque differenza richiede una nuova verifica. Mai copiare il contenuto LEGACY nella directory attiva.

## Stato e avvio

La preparazione è già avvenuta su development-5.0. Restano invariati configurazione, strategie, trailing sostitutivo, documentazione dei collaudi e 14.513 simboli univoci controllati per formato e integrità. Questo controllo non certifica la negoziabilità corrente. Nessuna cache aziendale precedente viene importata.

Le sei sostituzioni in docs riguardano data, candidates, optimizations, quarantine433, events42 e validation42. I primi quattro ripartono vuoti o con lo stato iniziale. Gli ultimi due contengono esclusivamente ricerca finanziaria. Report e registri periodici vengono creati al primo utilizzo. Liquidità e patrimonio coincidono per tutti gli 11 libri, senza posizioni né costi. Rendimento e drawdown derivano dalla nuova curva. Il manuale e le note locali usano chiavi nuove. Il vecchio spazio resta sul dispositivo.

Seguire [COLLAUDO.md](COLLAUDO.md) dopo autorizzazione. Prima dell'avvio `experiment.started` è nullo. Solo il primo dispatch con `start_zero` crea l'origine UTC e il primo punto di ciascuna curva. Le scansioni confrontano origine e impronte SHA-256 prima dei lavori. Gli aggiornamenti salvano insieme stato e impronte. Il checkpoint intermedio dipende anche dall'origine. In caso di discordanza fermarsi e recuperare un commit completo dello stesso esperimento. Le protezioni coprono errori accidentali, non la sostituzione deliberata dell'intero repository.

I giorni seguono le date civili di Roma. Le sedute contano le chiusure NYSE successive all'avvio, inclusa quella del giorno iniziale se ancora aperto. I contatori sono aggiornati all'ultima elaborazione, anche offline. Segnali ordinari e post-market sono distinti. Una prima scansione prima di una nuova chiusura può produrre zero righe operative. Le osservazioni precedenti servono agli indicatori tecnici. I JSON di analisi riportano `experiment`. Gli elenchi esportati sono in `payload`. Il formato del file di configurazione rimane invariato.

## Ricerca sperimentale

Non erano presenti serie OHLCV grezze nel checkout. Il programma isolato `rebuild_training.py` usa una cartella nuova, un campione mirato e richieste distanziate a Yahoo Finance. Non è un job pianificato. Identità, controlli OHLCV, finestre sospette, split e maturazione a 90 sedute seguono il motore 5.0. Nessuna etichetta deriva dai vecchi risultati operativi.

[Esito riproducibile sui vettori salvati](reports/training-zero.json). Su 107 simboli, 104 elaborati, 100 con eventi, due esclusioni ValueError e un ProviderError. Su 466 eventi, 338 di addestramento e 97 di verifica dal 12 giugno 2025. I 31 con esito sovrapposto alla separazione temporale sono esclusi. Brier rialzo 0,2702 contro 0,2631 e ribasso 0,2278 contro 0,2263. Valori inferiori sono migliori. Nessun modello accettato. Il campione mirato non rappresenta l'universo internazionale. Le probabilità restano sperimentali e la valutazione prospettica parte da zero.
