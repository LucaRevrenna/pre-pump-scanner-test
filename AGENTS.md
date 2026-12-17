# Istruzioni per lo sviluppo

Operare in pre-pump-scanner-test. Usare il checkout isolato disponibile. Creare un worktree soltanto su richiesta. Il riferimento storico è 54632d0. Lo sviluppo 5.0 avviene su development-5.0.

Leggere SPECIFICATION.md, ACCEPTANCE_CHECKLIST.md e KNOWN_ISSUES.md. Mantenere aggiornati TESTING.md e CHANGELOG.md. Non lanciare i moduli operativi nella directory del progetto per i test. Usare le prove isolate documentate. Prima e dopo controllare gli hash dei JSON con git diff 54632d0 -- config42.json 'docs/*.json' se si lavora sullo snapshot iniziale.

Preservare dati, regole delle posizioni aperte e segreti. Non automatizzare promozioni dei modelli, notifiche reali, pubblicazione o merge. Nessun servizio a pagamento. Non presentare una frequenza storica come previsione certa. Non ricostruire segnali che non esistevano al momento dell'osservazione. Salvare la versione originale e registrare qualsiasi migrazione. Evitare di condividere esportazioni dell'utente senza la sua richiesta.
