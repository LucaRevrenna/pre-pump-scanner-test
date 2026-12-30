# Registro delle modifiche

## Aggiornamento 5.0.1

Corretti gli scarti intraday silenziosi e la gestione delle barre senza volume. Aggiunti audit cronologico, contatori di ciclo, attese dei portafogli, registri tabellari, orari italiani e condivisione diretta del JSON. Mantenuti dati, soglie, pesi, trailing sostitutivo e origine del 17 dicembre 2026.

[Rapporto post-installazione](reports/5.0.1.md)

## 5.0 in sviluppo · 17 dicembre 2026

Base 4.3.3, commit 54632d0. Le versioni storiche nei dati e nei testi di collaudo restano quelle originarie. I nomi dei file numerati rimangono compatibili con le importazioni precedenti.

- 5e53de0 introduce salvataggi atomici, isolamento degli script e dipendenze vincolate. Necessari per riprodurre le prove.
- 7aff38b introduce il trasporto Yahoo, cache, diagnostica delle identità, guardie temporali, replay dal checkpoint e coda. Protegge l'ultima scansione valida e i risultati storici.
- 4861136 introduce controllo e recupero finestre, distribuzione separata, verifiche GitHub e ricerca walk-forward. Le stime non attivano nuovi pesi.
- d2ba825 allinea i filtri al backend e introduce esportazione per dispositivo, diagnostica e PWA offline.
- 48750aa aggiunge dati al minuto, registri di configurazione, integrazione opzionale SEC, collaudo Yahoo e regressioni.
- Revisione finale con codice svizzero EBS, segnalazione della colonna OHLCV mancante, acquisizione sequenziale, prezzi del manuale separati dalla classifica, test di migrazione e recupero e prove browser aggiuntive.

Le motivazioni, i risultati prima e dopo e i limiti sono in AUDIT_5.md e TESTING.md. Una variazione del campione o della liquidità in euro può cambiare la classifica anche a parità di pesi.

## 5.0 · Riesame preoperativo

Trasporto Yahoo e quarantena, ripresa dei lotti, controlli del workflow, split, sessioni del replay deduplicate, confronto prospettico e notizie IT/EN. Esportazioni, controllo della PWA e test di scala su copie. Pesi e soglie di selezione invariati. [Audit](reports/audit.md).

## 5.0 · Preparazione al collaudo

Replay incrementale e archivio orario, basi condivise, frazioni e rettifiche multiple, costi netti delle coorti, recupero oltre 24 ore, esportazione compatta e gzip, comandi JS senza script inline e ripristino manuale locale. Scansioni, pubblicazione, watchdog e push richiedono attivazione esplicita. [Istruzioni](COLLAUDO.md).

## 5.0 — Giorno Zero in attesa di autorizzazione

Separazione degli archivi PRE 5.0, nuovi portafogli e registri, protezione del primo avvio, controlli temporali, nuova cache PWA, esportazioni datate e ricostruzione finanziaria sperimentale. [Dettagli e recupero](GIORNO_ZERO.md).


## 5.1 · Interfaccia semplificata – 19 dicembre 2026

- Motore e schema dei dati 5.0.1 invariati: nessuna modifica a pesi, filtri, strategie, Giorno Zero, configurazione o automazioni.
- Dashboard compatta, diagnostica espandibile; schede azienda con descrizione in italiano basata su classificazione e termini presenti nel profilo Yahoo, estratto originale a richiesta, ragioni del segnale, target degli analisti (solo dati disponibili) e frequenze storiche visuali.
- Selettore 5/10/20/60/90 sedute, percentuali mancanti esplicite; rischio di ribasso separato. Nessuna promozione del modello predittivo.
- Metadati display-only dal get_info già richiesto, aggiornati con la normale cache; nessuna interrogazione in più. I target acquisiti non sono una previsione del prezzo e non entrano nello score.
- Portafogli A–K in tabella, dettagli conservati; rendimento netto di liquidazione stimato accanto al valore patrimoniale, esportazioni invariate.
- PWA cache 510. File di analisi con versione interfaccia 5.1 e campo interfaceVersion separato dalla versione del motore 5.0.1. Storage locale e schema export invariati.
- Nessun merge o deploy automatico: PR separata, verifiche prima della promozione manuale.


## 5.2 · Confronto con SWDA – 21 dicembre 2026

Aggiunge una sezione derivata benchmark52. SWDA.MI (EUR, IE00B4L5Y983), rendimento
prezzo da osservazione del segnale, differenza in punti percentuali, FX storico
precedente disponibile, orizzonti di 5/10/20/60/90 sedute complete, medie, mediane,
conteggi e coorti mensili a 20 sedute. Comparazione A–K dal Giorno Zero con
buy & hold teorico a parità di capitale, costi e drawdown campionato.
Il job benchmark è indipendente e limitato a 180 secondi, dopo il portafoglio;
non cambia le strategie, le soglie, il calendario o gli archivi esistenti.
Rendimento delle azioni senza dividendi; fiscalità esclusa. Maturazione e
dati mancanti visibili; nessun nuovo segnale retroattivo o portafoglio.
Export completo e report settimanale includono benchmark52; cache PWA 520.


## 5.3 · Grafici dei portafogli virtuali – 25 dicembre 2026

All'apertura di ciascuna strategia A–K compare il rendimento percentuale
rispetto al capitale iniziale. Vista giornaliera dall'inizio (storico
permanente) e dettaglio delle rilevazioni recenti (curva fino a 3000 punti);
selezione interattiva di data, percentuale e valore in euro. Nessuna stima
sostituisce dati mancanti. Valore patrimoniale rilevato, non netto di una
liquidazione ipotetica. Interfaccia e cache PWA 530; motore 5.0.1, confronto
SWDA 5.2, dati, strategie, Giorno Zero e automazioni invariati.

## 5.4 · Audit dei rialzi giornalieri – 26 dicembre 2026

Raccoglie rialzi di chiusura ≥15% nelle ultime 5 sedute disponibili durante
la normale scansione a blocchi, indipendentemente dal filtro candidati.
Riutilizza i dati OHLCV; verifica identità, calendario, barra conclusa al
momento dell'acquisizione, seduta precedente e split/movimenti sospetti.
L'audit indipendente dopo la scansione conserva i casi verificati e la coda
dei non verificati, collega i registri effettivi e l'archivio broad e mostra
prezzo/volume dei 30 giorni precedenti, indicatori e score tecnico grezzo
delle 5 sedute precedenti. Distingue ricostruzioni e segnali/analisi originali.
Storico, filtri di ricerca e export completo; cache 540. Le opportunità
≥50% in 20 sedute restano immutate. Nessun segnale, posizione, cambio soglia,
notifica o promozione algoritmo generati dall'audit.


## 5.4.1 · Voto originale nello Storico – 27 dicembre 2026

Accanto al nome di ogni azienda nello Storico appare il voto assegnato
alla segnalazione, da original_analysis.score (score originale della riga
per i record precedenti senza snapshot); mai da current_analysis. Se il
voto non è disponibile o non è valido: n/d. Interfaccia e cache 541;
nessuna modifica del motore, dei dati, delle strategie o del Giorno Zero.


## 5.5 · Recuperi tecnici promettenti

Radar prospettico separato dai segnali qualificati, sui blocchi broad esistenti.
Ribasso dal picco almeno 20% (40–60 sedute precedenti), minimo recente nelle
10 sedute precedenti, recupero dal minimo 5–25%, seduta +3–15%, RVOL >=1,5,
liquidità >=100.000 EUR e strumenti verificati. Le soglie sono sperimentali.
Conserva prima osservazione, segue 10 sedute concluse anche sotto i filtri
ordinari e registra rendimenti delle chiusure a 5/10 sedute. Archivio broad
immutabile e finestra dashboard 45 giorni. Settore e notizie già disponibili
sono contesto, non condizioni di acquisto. Tre casi in evidenza e storico
espandibile, export dedicato/completo, cache 550. Nessun segnale, push o
operazione; algoritmo operativo, storico, Giorno Zero invariati.


## 5.6 – Audit Top 30 USA (proposta)
- Classifica giornaliera indipendente dallo scanner su azioni USA, senza soglia +15%, dopo la chiusura regolare.
- Confronto con segnali originali e copertura nei cinque giorni precedenti; stato dei dati, ricostruzione OHLCV senza look-ahead, archivi immutabili.
- Storico, selezione seduta, dettaglio, export per ChatGPT; 60 sedute recenti nell'app, archivi completi separati.
- Nessun cambiamento a segnali, strategie, portafogli, Giorno Zero o notifiche. Classifica del fornitore, non classifica certificata di ogni borsa.


## 5.6.1

Top 30: filtro directory NasdaqTrader e data seduta, paginazione limitata, ricostruzione precedente indipendente. Benchmark: sole sedute concluse, diagnostica e confronto atomico; quota liquidità. Coorte osservativa 50–59 separata. Nessun cambio soglia, storico, config o portafogli.
