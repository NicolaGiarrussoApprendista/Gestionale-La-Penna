# REGISTRO — un passo per volta

Ogni passo: cosa è cambiato, perché, come è stato verificato, cosa resta aperto. Le righe non si cancellano: si aggiungono.

## Mappa dei passi

| Passo | Stadio | Contenuto | Stato |
|---|---|---|---|
| 1 | 0 + 4 | Regole come configurazione con date di validità; motore prezzi generale | ✔ 2026-12-02 |
| 1.1 | 4 | Decisione D14: carta ai 50 centesimi per eccesso, come nuova versione delle regole | ✔ 2026-12-02 |
| 2 | 3 | Costo da documenti: ultima fattura (D03) o media ponderata; storico eventi «costo cambiato» | ✔ 2026-12-02 |
| 3 | 1 + 2 | Documento → righe → articolo: impronta anti-doppione, unità di misura e conversioni, coda «da verificare» | prossimo |
| 4 | 5 | Ricette: costo porzione, semilavorati annidati, rese e cali, blocco dei cicli (test Cacio e Pepe 4,40 €/pz) | |
| 5 | 6 | Prezzo piatto e menù: food cost % target o margine, soglie | |
| 6 | 7 | Vendite e scorte: giacenza come somma di movimenti, adattatore POS generico (D04) | |
| 7 | 8 | Controllo: allarmi e azioni | |
| 8 | — | Trasferimento su Supabase: regole in tabelle, stessi test sul database | |

## Passo 1 — 2026-12-02 — regole come dati e motore prezzi

**Cambiato**
- Nuova cartella `algoritmo/` (D13): `README.md` (catena in 8 stadi, 7 invarianti), `motore_prezzi.py`, `config/`, `test_motore_prezzi.py`, questo registro.
- La LEGENDA (D07) è scritta come configurazione in `config/osteria-dal-penna.json`, non come codice: settori, intervalli di codici, ricarichi, canali.
- Il motore conosce 7 operazioni generiche: `ricarico`, `moltiplica`, `margine`, `percento`, `togli_percento`, `somma`, `imposta`. Arrotondamento configurabile: al decimale della valuta, a multipli (`passo` + `su`/`giu`/`vicino`), o a finali fissi (`,95`).
- Le regole hanno `valida_dal`: un prezzo di una data passata si ricalcola con le regole di allora.

**Perché**
- Per servire qualunque locale senza toccare il codice: valuta, imposte, canali e ricarichi cambiano da paese a paese, le operazioni no.

**Verificato** (`python -m unittest discover algoritmo` → 15 prove, tutte OK)
- T1, T2, T3, T4 e T11 di `TEST-magazzino.md` danno gli stessi numeri già verificati su Supabase.
- Equivalenza con `public.calcola_prezzi` (SQL) su 3000 costi casuali a 4 decimali, tutti i settori: nessuna differenza.
- Locali inventati (Tokyo in yen con imposta 10%/8% e multipli di 10; New York con imposta fuori prezzo e finali ,95; valuta a 3 decimali): numeri attesi.
- Errori espliciti per costo mancante o negativo, settore sconosciuto, parametro mancante, operazione sconosciuta, base non ancora calcolata, numeri in virgola mobile, data prima delle regole.
- **Difetto trovato e corretto durante il passo**: i residui della divisione (1 ÷ 0,75 × 3 = 3,999…) spostavano di uno scatto gli arrotondamenti «su» e «giù». Correzione: pulizia a 6 decimali oltre quelli della valuta prima di arrotondare. Prova di controllo: togliendo la correzione il test fallisce (3 invece di 4); rimettendola passa.

**Aperto**
- T4 resta da confermare come scelta di business: mezzo centesimo per eccesso (34,875 → 34,88) è ciò che fa oggi il database. → Risolto al passo 1.1 (D14).
- Il database usa ancora la funzione con le regole scritte nel codice SQL; il passaggio alle regole in tabella è il passo 8.

## Passo 1.1 — 2026-12-02 — arrotondamento dei prezzi in carta (D14)

**Cambiato**
- Risposta "b": Osteria, Glovo ed Enoteca si arrotondano ai 50 centesimi per eccesso; gli altri valori restano al centesimo.
- La regola è una **nuova versione** valida dal 2026-12-02. La versione del 26-11 resta identica, così i prezzi già calcolati si possono rifare.
- Nuova opzione del motore `base_arrotondata`: il ricarico enoteca si calcola sul prezzo in carta arrotondato, cioè su quello che il cliente paga davvero. È una scelta provvisoria di Claude, da confermare.

**Verificato** (18 prove sul motore)
- Chianti 15,50 €: Glovo 35,00 € (prima 34,88 €). Osteria 46,50 € ed Enoteca 31,00 € restano uguali perché sono già multipli di 0,50.
- Prima del 02-12 il motore è ancora identico alla funzione SQL su 3000 costi casuali. Dal 02-12 applica D14 su 3000 costi.

**Aperto**
- La funzione `calcola_prezzi` su Supabase dà ancora 34,88 €. Va allineata, ma solo con la tua approvazione.

## Passo 2 — 2026-12-02 — costo dell'articolo dai documenti (`costi.py`)

**Cambiato**
- `costo_articolo()` calcola il costo alla data scelta. La politica si sceglie nella configurazione del locale:
  - `ultima_fattura` (D03, predefinita);
  - `media_ponderata`, anche limitata agli ultimi N giorni.
- `storico_costi()` crea un evento «costo cambiato» per ogni variazione vera. Ogni evento contiene il costo prima e dopo, la variazione %, il documento di origine e i prezzi calcolati con le regole valide in quella data.
- Regole nuove, ognuna con la sua prova:
  - **Il DDT non dà mai un costo.** Muove solo la giacenza.
  - **Le righe a prezzo 0 (omaggi, sconto merce) non diventano un costo 0.**
  - **Il costo si salva con 4 decimali**, che servono per i costi al grammo.
  - **Le date future non cambiano il passato.**
  - **Un documento importato due volte conta una volta.** Se le due copie sono diverse, il calcolo si ferma.
  - **A parità di data vince l'ultima registrazione**, in qualunque ordine arrivino le righe.
  - **Una fattura in valuta estera richiede il cambio.**
  - **Una riga di un altro locale ferma il calcolo.**

**Verificato** (34 prove in tutto, tutte OK)
- I test T5, T6, T7, T8, T9 e T10 di `TEST-magazzino.md` passano nel modello. Sul database restano da rifare.
- Prova di controllo con 5 versioni volutamente rotte del modulo: tutte scoperte.
  - Una prima era sopravvissuta: «ordine senza registrazione». La prova sui documenti della stessa data passava per caso, perché i nomi dei documenti erano già in ordine alfabetico. L'ho corretta, e ora quella versione rotta viene scoperta.

**Difetti trovati nella funzione del database** (non toccata; da correggere al passo 8 o prima, con approvazione)
- A1: `prezzo_da_ultima_fattura` scrive `valore_unitario` arrotondato a 2 decimali in una colonna che ne ha 4. Il pepe a 0,029 €/g diventerebbe 0,03 €/g, cioè +3,4% sul food cost.
- A2: una riga a prezzo 0 (omaggio) diventa il nuovo costo.
- A3: nessun vincolo impedisce che la riga di una fattura del locale A punti a un articolo del locale B. In quel caso lo storico prezzi riceverebbe una riga mista.
- A4: lo storico prezzi riceve una riga a ogni chiamata, anche se il costo non è cambiato.

**Aperto**
- Le note di credito (prezzi negativi) per ora fermano il calcolo. La regola va decisa.
- La LEGENDA è registrata come valida dal 26-11-2026, quindi gli eventi precedenti hanno il costo ma non i prezzi. Se la LEGENDA era già in uso prima, basta anticipare `valida_dal`.
- Il metodo FIFO arriverà con le scorte (passo 6).

## Passo 2.1 — 2026-12-02 — correzione A1-A4 e allineamento D14 sul database (approvata: "Sì, correggi")

**Cambiato**
- Nuovo file `migrazione-2026-12-02-D14-A1-A4.sql` in radice, accanto a `schema-magazzino.sql`:
  - `arrotonda_su(x, passo)`;
  - `calcola_prezzi` con un quinto argomento `p_data`, che vale oggi se non viene indicato. Fino al 01-12 dà i numeri di prima, dal 02-12 applica D14 e il costo a 4 decimali.
  - `prezzo_da_ultima_fattura` corretta:
    - A1: costo a 4 decimali;
    - A2: le righe a prezzo 0 vengono ignorate;
    - A3: controlla che l'articolo sia del locale;
    - A4: scrive lo storico solo se qualcosa cambia;
    - l'ordine resta deterministico anche a parità di data.
  - Trigger A3 su `fatture_righe`. Le righe già presenti che violano la regola vengono solo segnalate, non toccate.
- `schema-magazzino.sql` aggiornato con le stesse funzioni, così rilanciarlo non ricrea la vecchia versione.
- Modello Python allineato su A1: nella versione D14 il costo esce a 4 decimali (opzione `decimali` per singola uscita). In tutto 35 prove, tutte OK.

**Sicurezza della migrazione**
- È tutta in una transazione. Alla fine crea dati di prova temporanei (due locali, 4 articoli, 4 fatture), controlla T1, T2, T5, T6, T7, T10, D14 e A1-A4 con `assert` e poi li cancella. Se un solo controllo fallisce, il database resta com'era.
- Si può rilanciare.

**Non fatto**
- **Non applicata.** Questa sessione non ha accesso a Supabase: niente connettore Supabase, niente CLI o `psql`, e nel `.env` c'è solo la chiave pubblica.
- Il codice SQL non è stato eseguito da nessuna parte, perché qui non c'è un Postgres locale. L'ho riletto confrontandolo con la sintassi di Postgres 15, e i numeri attesi coincidono con quelli del modello Python.

### Passo 2.1 — applicazione (2026-12-02, dopo il collegamento del connettore Supabase)

- Progetto verificato: `Pennapp` (`twidnymuuavqkworqcix`), con Postgres 17, non 15 come avevo supposto (la differenza non cambia nulla per questa migrazione).
- Stato prima di applicare: 1 locale, 0 articoli, 0 fatture, nessuna riga mista. L'unica funzione che chiamava `calcola_prezzi` era `prezzo_da_ultima_fattura`, riscritta nella stessa migrazione.
- Migrazione `magazzino_d14_a1_a4` applicata senza `begin`/`commit`, perché lo strumento di Supabase apre già una transazione. **Riuscita**: tutti gli `assert` interni sono passati.
- Verifica esterna con interrogazioni separate:
  - le 4 funzioni nuove e il trigger esistono;
  - i conteggi sono uguali a prima, quindi i dati di prova sono stati cancellati;
  - `calcola_prezzi('V', 15.50, 5, 50)` dà Glovo 35, con `p_data = 2026-11-30` dà 34,88;
  - con il pepe a 0,029 il costo resta 0,029;
  - `prezzo_da_ultima_fattura` può essere eseguita solo da `postgres` e `service_role`.
- Avvisi di sicurezza: nessuno sulle funzioni nuove. Due avvisi già presenti ma non annotati prima: `v_orders_today` (vista SECURITY DEFINER, ERROR) e `set_updated_at` (search_path mutabile). Non li ho toccati.

## Fuori dall'algoritmo — 2026-12-02 — sicurezza ordini (D16, approvata: "Sì, sistemale")

- **Trovato**: `v_orders_today` era una vista SECURITY DEFINER con nome, telefono ed email dei clienti e gli ID Stripe.
  - Aggirava le regole «solo staff» di `orders`.
  - `anon` aveva permessi di lettura e di scrittura.
  - `orders` aveva 0 righe, quindi nessun dato è uscito.
  - Nessun file del progetto usa la vista.
- **Corretto** (migrazione `sicurezza_ordini_vista_e_trigger`, file `migrazione-2026-12-02-sicurezza-ordini.sql`):
  - `security_invoker = true`;
  - tolti tutti i permessi ad `anon`; `authenticated` ha solo `SELECT`;
  - `set_updated_at` ora ha un `search_path` fisso.
- **Verificato**:
  - controlli interni superati;
  - la prova del trigger su una pizza è stata annullata e non ha cambiato dati veri;
  - `has_table_privilege` conferma: `anon` non può leggere né scrivere, `authenticated` può solo leggere;
  - i due avvisi sono spariti dai controlli di sicurezza di Supabase.
- **Da sapere**: un'app che leggesse questa vista con la chiave pubblica senza login ora riceverebbe un errore di permesso. Deve accedere con un utente staff.

## Fuori dall'algoritmo — 2026-12-02 — chiusura di 3 funzioni (D17, approvata: "Sì, chiudile")

- **Trovato prima di agire**: `is_staff()` è usata dalle regole di accesso `authenticated` di `bookings` e `restaurant_settings`. Togliendola anche agli utenti con login, lo staff non avrebbe più visto le prenotazioni. Per questo resta disponibile ad `authenticated`, e l'avviso relativo resta: è voluto.
- **Corretto** (migrazione `chiudi_funzioni_security_definer`, file `migrazione-2026-12-02-chiudi-funzioni.sql`):
  - `handle_new_user` e `rls_auto_enable` non sono più eseguibili da `public`, `anon` e `authenticated`;
  - `is_staff` non è più eseguibile da `anon` né da `public`.
- **Verificato**:
  - permessi controllati con `has_function_privilege`;
  - prova impersonando il profilo staff (1 profilo presente): `is_staff()` è vero e lo staff vede tutte le prenotazioni (sono 0, quindi il confronto non è stato messo alla prova sui dati);
  - prova come visitatore anonimo: `get_public_config` e `staff_exists` funzionano, `is_staff` viene rifiutata;
  - i trigger `on_auth_user_created` ed `ensure_rls` sono ancora attivi;
  - avvisi Supabase scesi da 7+7 a 4+5.
- **Non provato direttamente**: una registrazione vera, perché avrebbe creato un utente. Il trigger continua a funzionare per come lavora Postgres, che controlla il permesso di esecuzione solo quando il trigger viene creato.

## Passo 2.2 — 2026-12-03 — risposte dell'utente: 1b, 21-1, 3b

- **1b, ricarico enoteca sul prezzo esatto.** Corregge la scelta provvisoria di D14 (ricarico sul prezzo in carta arrotondato).
  - Tolto `base_arrotondata` da `ricarico_enoteca` nella versione 2026-12-02.
  - Ho corretto la versione esistente invece di crearne una nuova (eccezione all'invariante 5). Motivo: su Supabase `articoli`, `fatture` e `prezzi_storico` hanno 0 righe, quindi nessun prezzo è mai stato calcolato con la regola provvisoria e nessun prezzo passato cambia.
  - Esempio: costo 15,60 € → enoteca in carta 31,50 €, ricarico **6,08 €** (prima 6,14 €). Chianti 15,50 € invariato (6,05 €).
- **21-1, LEGENDA in uso dal 21-01-2026.** La prima versione delle regole ora vale dal `2026-01-21` invece che dal 26-11.
  - Interpretato come 21 gennaio **2026** (l'anno non era scritto).
  - Effetto: le fatture tra il 21-01 e il 25-11 ora producono prezzi nello storico; prima del 21-01 il costo viene registrato ma i prezzi restano vuoti.
  - Il database non ha date di validità per la LEGENDA: arriveranno con il passo 8 (regole in tabelle).
- **3b, la nota di credito muove solo le scorte.** Nel modello una riga con tipo `nota_credito` non cambia il costo, come il DDT.
  - Una riga di **fattura** con prezzo negativo resta un errore, che ora dice di registrarla come nota di credito.
  - Il movimento di scorta della nota arriverà con il passo 6.
- **Prove**: 37 OK (+2: nota di credito, fattura prima della LEGENDA). Mutazioni scoperte: rimettere `base_arrotondata` (3 prove falliscono), riportare la data al 26-11 (3 prove), contare la nota come fattura (1 prova).
- **Database**: migrazione `risposte_1b_3b_ricarico_nota_credito` (file `migrazione-2026-12-03-risposte-1b-3b.sql`) **applicata il 2026-12-03** dopo "Sì, applicala".
  - `calcola_prezzi` con il ricarico sul prezzo esatto: 15,60 € → ricarico 6,08 €.
  - Nuova colonna `fatture.tipo` (`fattura` | `nota_credito`, predefinito `fattura`); il tipo non si cambia se il documento ha già righe.
  - Il costo viene solo dalle fatture: in `prezzo_da_ultima_fattura` e nei tre trigger che la richiamano (riga inserita, data cambiata, documento cancellato).
  - Verifiche interne superate con dati di prova poi cancellati: nota dopo la fattura, nota su articolo senza fatture, data della nota cambiata, cambio di tipo bloccato, cancellazione della fattura con ripiego sulla fattura precedente. Dopo: 0 locali di prova, 0 articoli, 0 fatture.
- **Trovato durante l'applicazione**: il 2026-12-02 alle 23:33 UTC, dopo D17, sono state applicate 10 migrazioni che non sono in questa cartella: `gestionale_20261127`, `sito_20261128`, `sala_20261129`, `operativita_mobile_20261130` (2 parti), `sicurezza_pennassist_20261201`, due correzioni dei profili, `ordini_asporto_sito`, `seme_locali_dal_penna`, `seme_pizze_del_sito`.
  - Hanno cambiato il flusso dei prezzi. `prezzo_da_ultima_fattura` aggiorna solo il costo; le derivate le calcola il trigger `articoli_derivate` e lo storico lo scrive `articoli_storico`; `ristoranti_legenda` crea la LEGENDA di ogni nuovo locale.
  - I primi due tentativi di applicazione sono stati fermati dalle verifiche e annullati, senza cambiare nulla: la mia funzione avrebbe sovrascritto quella nuova e duplicato lo storico. La migrazione è stata riscritta sopra lo stato reale del database.
  - Da allineare: `schema-magazzino.sql` e il modello `algoritmo/` descrivono ancora il flusso del 2 dicembre. Con la nuova funzione, un articolo di un altro locale non dà più errore esplicito (T10): non aggiorna niente e non dice niente. Il trigger `fatture_righe_stesso_tenant` impedisce comunque di mescolare i locali.
  - Avvisi Supabase sulle funzioni SECURITY DEFINER saliti da 4+5 a 10+22, tutti per funzioni nuove di quelle migrazioni (`sito_*`, `registra_*`, `carica_bolla`, ...). Nessuno per le funzioni toccate qui.

## Passo 2.3 — 2026-12-03 — riallineamento al database (risposta "Sì, riallinea")

- **`schema-magazzino.sql` riscritto** come **fotografia** del database letta dal catalogo di Postgres. Non è più uno script da rilanciare: il database si ricostruisce con le migrazioni registrate su Supabase.
  - Contiene 9 tabelle del modulo: ristoranti, accessi_locali, leggenda_ricarichi, fornitori, articoli, fatture, fatture_righe, movimenti_scorte, prezzi_storico. Contiene anche la vista `articoli_con_giacenza` e tutte le funzioni, i trigger e le regole di accesso del modulo.
  - In testa: il flusso del prezzo, l'ordine delle migrazioni e l'elenco delle altre 24 tabelle e viste, che appartengono ad altri moduli.
  - Novità rispetto al file vecchio:
    - più locali per utente (`accessi_locali`, intestazione `x-pennapp-locale`);
    - per le fatture si legge, si scrive e si modifica nel proprio locale, ma cancella solo il titolare;
    - il numero di fattura è unico per anno;
    - nuove colonne `autore`, `scorta_minima`, contenuto in kg/lt, `prezzo_carta`;
    - il movimento di scorta ammette `ddt`.
- **Modello**: +2 prove (fattura cancellata, data cambiata) che rispecchiano i nuovi trigger: 39 OK. Nuova sezione «Confronto con il database» in `README.md`, con le 3 divergenze ancora aperte: prezzi dello storico alla data di oggi invece che a quella della fattura, ripiego sul valore precedente, nessun errore per l'articolo di un altro locale.
- **Resta per il passo 6**: `movimenti_scorte.motivo` non prevede ancora la nota di credito (3b: la nota muove le scorte).

## Passo 2.4 — 2026-12-03 — divergenze decise: 1a, 2b, 3b (D19)

- **1a, storico alla data della fattura.** Il modello lo faceva già. Per il database ho preparato `migrazione-2026-12-03-storico-alla-data-fattura.sql`: `articoli_storico` calcola i prezzi con le regole della data della fattura di origine; senza fattura, cioè costo manuale o ripiego, usa le regole di oggi.
  - Verifiche incluse: fattura del 25-11 caricata oggi → articolo Glovo 35,00 (regole di oggi), storico Glovo 34,88 (regole del 25-11); costo manuale → storico con le regole di oggi; T10.
  - Primo tentativo bloccato dal controllo dei permessi di Claude Code. **Applicata il 2026-12-03** dopo "Sì, applicala" (migrazione `storico_prezzi_alla_data_fattura`): verifiche interne superate, dati di prova cancellati (0 locali di prova, 0 articoli, 0 fatture, 0 righe di storico). `schema-magazzino.sql` aggiornato.
- **2b, ripiego sul costo di prima.** `costo_articolo` e `storico_costi` accettano `costo_manuale`. Vale solo se non resta nessuna fattura; la fattura vince sempre. Senza fatture e senza costo manuale resta l'errore di T7.
- **3b, righe di un altro locale ignorate.** `_righe_utili` le scarta invece di fermarsi. Il risultato coincide con il database: per il locale non c'è nessuna fattura e l'errore è lo stesso.
- **Correzione di un errore mio (passo 2.3)**: avevo scritto che il database, su un articolo di un altro locale, «non aggiorna nulla e non lo segnala». In realtà si ferma con «Nessuna fattura trovata», perché non trova fatture di quel locale per l'articolo. Corretti `schema-magazzino.sql`, `TEST-magazzino.md` e `README.md`. La migrazione 1a lo verifica.
- **Prove**: 40 OK (+1: costo manuale). Mutazioni scoperte: fermarsi sulle righe estranee (1 prova), ignorare il costo manuale (1 prova), non partire dal costo manuale nello storico (1 prova).
