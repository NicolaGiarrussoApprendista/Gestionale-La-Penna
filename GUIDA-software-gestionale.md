# Guida operativa: dal nostro archivio di skill al software gestionale Pennaapp

> **Aggiornata il 2026-12-02 (D12).** Le skill attive sono 5 e stanno in `.agents/skills/` (vedi `INDICE.md`); le altre sono archiviate in `_archivio/` e si riaprono alla loro fase. Dove questa guida e `DECISIONI.md` non coincidono, vale `DECISIONI.md`.

Questo file spiega **esattamente come procedere** per trasformare le 15 skill che abbiamo creato in un software gestionale funzionante.

L'idea chiave è semplice:

> Le skill non sono il software. Sono le **istruzioni di lavoro**.
> Il software nasce quando ogni istruzione diventa un **modulo** (schermata + API + tabella) e tutti i moduli condividono **uno solo database**.

---

## 1. La mappa: da skill a modulo

| Skill | Diventa nel software |
|---|---|
| [pennaappbac-restaurant-suite](_archivio/skill-sintesi-2026-11-25/pennaappbac-restaurant-suite/SKILL.md) | Il "nesso" che orchestra gli altri moduli |
| [inventory-procurement → magazzino-prezzi](.agents/skills/magazzino-prezzi/SKILL.md) | Magazzino, articoli, barcode, bolle/DDT, fornitori |
| [pennaappbac-food-cost-excel → magazzino-prezzi](.agents/skills/magazzino-prezzi/SKILL.md) | Import DDT da Excel/foto, aggiornamento prezzi, storico |
| [food-cost-calculator](.agents/skills/food-cost-calculator/SKILL.md) | Motore costi: ricette, semilavorati, porzione, kg |
| [menu-manager](_archivio/skill-sintesi-2026-11-25/menu-manager/SKILL.md) | Menù stagionali, carte du jour, prezzi di vendita |
| [pennaappbac-menu-seasonal](_archivio/skill-sintesi-2026-11-25/pennaappbac-menu-seasonal/SKILL.md) | Generazione menù stampabile PDF + digitale |
| [pennaappbac-daily-menus](_archivio/skill-sintesi-2026-11-25/pennaappbac-daily-menus/SKILL.md) | Carte du Jour automatiche con rotazione 7 giorni |
| [pennaappbac-event-menus](_archivio/skill-sintesi-2026-11-25/pennaappbac-event-menus/SKILL.md) | Menù e preventivi per eventi/catering |
| [production-processes](_archivio/skill-sintesi-2026-11-25/production-processes/SKILL.md) | Esecuzione ricette, porzioni, scarti, flusso ordini |
| [marketing-sales](_archivio/skill-sintesi-2026-11-25/marketing-sales/SKILL.md) | Campagne, buoni, clienti, fedeltà, ROI |
| [finance-investments](_archivio/skill-sintesi-2026-11-25/finance-investments/SKILL.md) | Budget, cassa, P&L, investimenti, marginalità |
| [pennaappbac-hr-back](_archivio/skill-sintesi-2026-11-25/pennaappbac-hr-back/SKILL.md) | Previsioni incassi, turni 33%/36%, anagrafica |
| [team-operations](_archivio/skill-sintesi-2026-11-25/team-operations/SKILL.md) | Presenze, metriche, formazione, igiene |
| [pennaappbac-food-beverage-pairing](_archivio/skill-sintesi-2026-11-25/pennaappbac-food-beverage-pairing/SKILL.md) | Abbinamenti, vino del giorno, token, briefing |
| [pennaappbac-wineback](_archivio/skill-sintesi-2026-11-25/pennaappbac-wineback/SKILL.md) | Carta vini digitale, wizard 5 domande, QR cliente |

Regola pratica: **una skill = un compito = un modulo**. Non mischiare due compiti nello stesso modulo.

---

## 2. Cosa costruire prima (MVP)

Non partire da tutto insieme. Parti da ciò che sblocca il resto:

**MVP (primo rilascio)**
1. `inventory-procurement` — senza articoli e prezzi non puoi calcolare nulla.
2. `food-cost-calculator` — trasforma gli articoli in costi.
3. `menu-manager` — trasforma i costi in prezzi di vendita.
4. `production-processes` — collega menù, cucina e scorte.
5. `finance-investments` (base) — ricavi, costi, marginalità.
6. `team-operations` (base) — turni e presenze.

**Seconda ondata**
- `marketing-sales`, `pennaappbac-daily-menus`, `pennaappbac-menu-seasonal`, `pennaappbac-event-menus`.

**Terza ondata**
- `pennaappbac-food-beverage-pairing`, `pennaappbac-wineback`, `pennaappbac-food-cost-excel`, HR avanzato con previsioni e 33%/36%.

---

## 3. Architettura consigliata

Scegli una di queste due strade, non entrambe:

- **Tutto in locale**: PostgreSQL + Node/Python, interfaccia React/Vue, stampa PDF locale.
- **Cloud**: Supabase/PostgreSQL + Edge Functions, realtime già incluso (consigliato dalla skill WineBack).

Componenti comuni a entrambe:

- **Frontend**: React o Vue + TypeScript, PWA per tablet/cucina, layout mobile-first per la carta vini.
- **Backend**: API per ogni modulo; webhook per sincronizzare prezzi e giacenze.
- **Database**: un solo schema, con migrazioni versionate.
- **Integrazioni**: POS per gli ordini, servizio OCR esterno per le bolle, Excel `.xlsx`, stampante/PDF, email/WhatsApp.
- **Ruoli**: admin, cucina, sala, bar, contabilità. Ogni ruolo vede solo i propri moduli.

Flusso dei dati da tenere sempre in mente:

```text
Fattura → Articoli → Prezzi (LEGENDA, D07) → Ricette → Food cost
   → Menù → POS / Ordini → Produzione → Scorte
   → Finanza + Marketing + Team

Archivio articoli → WineBack → QR cliente → Suggerimenti sommelier
```

---

## 4. Il modello dati minimo

Qui sotto ci sono le tabelle da creare. I nomi riprendono quelli usati nelle skill, così passi dalla regola al campo senza tradurre.

### Anagrafica e magazzino
- `articoli`: `codice` univoco, `nome`, `macrocategoria`, `marca`, `dipartimenti`, `posizione`, `prezzo_acquisto`, `prezzo_rivendita`, `barcode` univoco, `ingredienti_collegati`.
- `macrocategorie`: `wine`, `beverage`, `food`, `manutenzione`, `attrezzature`, `consumabili`, `cimeli`.
- `fornitori`, `ddt` (`data`, `fornitore`, `foto`), `ddt_righe` (`codice`, `quantita`, `prezzo_unitario`, `importo_totale`).
- `movimenti_scorte`: articolo, quantità, motivo (`scansione`, `produzione`, `scarto`, `ddt`).

### Ricette e costi
- `ricette`: `nome`, `tipo` (`semilavorato` | `articolo`), `versione`, `data_versione`.
- `ricetta_ingredienti`: ricetta, ingrediente, `quantita`, `unita` (`kg`, `g`, `lt`, `pz`), `costo_unitario`.
- `porzioni`: piatto, `porzione_std`, `costo_std`, `costo_reale`, `scostamento`.

### Menù e eventi
- `menu_stagionali`: `nome`, `stagione`, `data_inizio`, `data_fine`.
- `menu_giornalieri`: `data`, `piatti`, `disponibile`.
- `piatti_menu`: piatto, `cibo_cost`, `prezzo_ven`, `allergeni`, `tempi_preparazione`.
- `eventi`: `tipo_evento`, `data`, `ospiti`, `budget_per_ospite`, `restrizioni`, `stile`, `luogo`.
- `preventivi_evento`: quantità calcolate, costi, acconti, saldo.

### Vendite e produzione
- `ordini` / `ordine_righe`: stato (`nuovo`, `in_cucina`, `pronto`, `servito`, `pagato`), tempi.
- `esecuzioni_ricetta`: `ricetta_id`, `stato` (`in_preparazione`, `pronto`, `servito`, `scartato`), ingredienti usati, destinazione.
- `scarti`: ingrediente, quantità, causa (`scadenza`, `errore_preparazione`, `resto`, `altro`).

### Finanza, marketing, team
- `budget`: mese, anno, obiettivi e valori reali, variance percentuali.
- `cashflow`: entrate, uscite, previsione 30/60/90 giorni.
- `investimenti`: importo, vita utile, valore residuo, payback, ROI.
- `campagne`, `buoni_sconto`, `clienti`, `visite`, `punti_fedelta`.
- `dipendenti`, `potenzialita`, `permessi`, `turni`, `presenze`, `metriche_performance`, `checklist_igiene`.

### Vini e pairing
- `vini`: codice archivio, etichetta, cantina, annata, tipologia, uvaggio, ABV%, prezzo carta, giacenza, note.
- `abbinamenti` / `schede_pairing`: piatto, bevanda, note sensoriali, temperatura, bicchiere, token.
- `token`: membro squadra, data, quantità, premio.

Indici importanti: `by_tipologia`, `by_fermo_mosso`, `by_abbinamento`, `by_vitigno_principale`, `by_fascia_prezzo`, `by_disponibilita`.

---

## 5. Regole non negoziabili (copiate dalle skill)

Queste vanno messe nel codice, non solo nel README:

- Tutti i prezzi sono in **EUR**; le date in formato **ISO** (`2026-11-23`).
- Ricarichi dalla **LEGENDA** per settore (V, A, B, C, P), con Osteria ×3, Glovo ×2,25, Enoteca ×2 solo per il vino (D07; formule in `DECISIONI.md`).
- Il prezzo corrente è il prezzo listino dell'**ultima fattura** (D03). Il DDT muove solo la giacenza.
- Ogni cambio di prezzo lascia una riga in `prezzi_storico` con la fattura di origine (sostituisce i backup `storico_DDT_*.xlsx`).
- Barcode **univoci e scansionabili**; la scansione **riduce le scorte**.
- Ogni ricetta ha `tipo` = `semilavorato` oppure `articolo`. Se manca la ricetta di un ingrediente, segnalalo e trattalo come `articolo` in proporzione.
- Ogni modifica di ricetta crea una **nuova versione**.
- Nessun piatto senza `cibo_cost`: da lì nasce il `prezzo_ven`.
- Carte du Jour: **non ripetere lo stesso menù per 7 giorni consecutivi**.
- Allergeni sempre presenti glutine, crostacei, frutta a guscio, latte e cross-contaminazione.
- Costo personale target: **33%** (soluzione A) o **36%** (soluzione B) dei ricavi stimati.
- WineBack: archivio articoli = fonte di verità per prezzo/giacenza; WineBack = fonte di verità per note, abbinamenti e foto.
- OCR **non è incluso**: prevedi un servizio esterno oppure inserimento manuale dei campi chiave.
- Excel richiede Windows + Excel 2016 o successivo e permessi di scrittura sulla cartella DDT.

---

## 6. Procedura esatta, fase per fase

### Fase 0 — Prepara il cantiere

**Fatta il 2026-12-02 (D12).** Non copiare più le skill in blocco: le attive sono già in `.agents\skills`. Comandi originali, solo per memoria:

```powershell
New-Item -ItemType Directory -Force ".agents\skills"
Get-ChildItem "ipotesi prima Pennappback" -Directory | Copy-Item -Destination ".agents\skills" -Recurse -Force
git init
```

Risultato atteso: `.agents\skills\finance-investments\SKILL.md`, ecc.

Poi crea la struttura dell'app:

```powershell
New-Item -ItemType Directory -Force "app\src","app\src\modules","app\migrations","app\tests"
```

Regola: modifichi **una skill alla volta** e solo dopo averla letta per intero.

---

### Fase 1 — Database e funzioni calcolo

**Cosa fare**: crea le tabelle del paragrafo 4 con migrazioni; aggiungi tre funzioni pure (senza effetti collaterali):

1. `calcola_prezzi(settore, costo, %trasferimento, %vendita)` → tutte le derivate della LEGENDA (fatto, D10).
2. `calcola_costo_ricetta(ricetta_id, versione)` → somma ingredienti e restituisce totale, costo/porzione, costo/kg.
3. `calcola_incidenza_personale(costo_totale, ricavi)` → percentuale.

**Skill da leggere**: `inventory-procurement`, `food-cost-calculator`, `pennaappbac-hr-back`.

**Verifica**: inserisci WINE001 Chianti a 15,50 € → il sistema deve restituire 46,50 €.

---

### Fase 2 — Magazzino e bolle

**Cosa fare**:
1. Schermata articoli con i campi di `articoli`.
2. Scanner barcode: identifica articolo, riduce scorta, aggiorna disponibilità.
3. Upload foto DDT → adapter OCR → righe bozza modificabili.
4. Conferma fattura → `prezzo_da_ultima_fattura()` aggiorna il costo e ricalcola le derivate; la bolla/DDT registra solo il movimento di giacenza (D03).
5. Alert scorte basse e suggerimenti riordino.
6. Report acquisti per fornitore/articolo/periodo.

**Skill da leggere**: `inventory-procurement`, `pennaappbac-food-cost-excel`.

**Verifica**: test T5-T14 di `TEST-magazzino.md` (es. fattura con Chianti a 15,50 € → Osteria 46,50 €).

---

### Fase 3 — Motore food cost

**Cosa fare**:
1. CRUD ricette con ingredienti, unità e proporzioni.
2. Distinzione automatica `semilavorato` / `articolo`.
3. Calcolo costo totale, per porzione e per kg.
4. Fallback "articolo" quando manca una ricetta + segnalazione.
5. Versionamento e confronto costi storici.
6. Report marginalità per piatto e categoria.

**Skill da leggere**: `food-cost-calculator`.

**Verifica**: Salsa Cacio e Pepe = 29,00 € totale; Maccheroncini con 100 g di salsa + 120 g pasta = **4,40 €/pz**.

---

### Fase 4 — Menù e prezzi

**Cosa fare**:
1. Genera menù stagionali (autunno, primavera, estate, inverno) e carte du jour.
2. Collega ogni piatto al costo calcolato in Fase 3.
3. Imposta `prezzo_ven = cibo_cost + margine`.
4. Aggiungi stagionalità, ingredienti evidenziati, note chef, allergeni, tempi.
5. Genera PDF stampabile, versione digitale/QR e sincronizzazione POS.
6. Cambio stagione alle date prefissate con archivio storico.
7. Aggiungi i generatori di menù evento e delle 3 Carte du Jour con rotazione 7 giorni.

**Skill da leggere**: `menu-manager`, `pennaappbac-menu-seasonal`, `pennaappbac-daily-menus`, `pennaappbac-event-menus`.

**Verifica**: chiedi "Carte du Jour di lunedì 23 Novembre 2026" → 3 menù distinti, ognuno con costo, prezzo, allergeni e rotazione senza ripetizioni nei 7 giorni.

---

### Fase 5 — Ordini, produzione e scorte

**Cosa fare**:
1. Ricevi ordini dal POS; stati `nuovo → in_cucina → pronto → servito → pagato`.
2. Avvia `esecuzione_ricetta`, verifica ingredienti in magazzino.
3. Registra porzioni e scostamento percentuale.
4. Scarica automaticamente le scorte al completo della ricetta.
5. Registra scarti con causa; traccia tempi di ogni fase; alert ritardi.
6. App mobile per cucina e coordinamento sala.

**Skill da leggere**: `production-processes`, `team-operations`.

**Verifica**: flusso 19:00 ordine → 19:15 in preparazione → 19:30 pronto → 19:45 servito → 19:50 cleanup.

---

### Fase 6 — Finanza, marketing e team

**Cosa fare**:
1. Budget mensile/annuale con variance percentuali e alert oltre 10%.
2. Cash flow con previsione 30/60/90 giorni.
3. P&L con `lordo_guadagno = ricavi - CMV` e `utile_netto`.
4. Investimenti con deprezzamento, payback e ROI.
5. Campagne, buoni, segmentazione clienti, programma fedeltà e report ROI.
6. Turni 33%/36% da previsioni incassi, presenze, potenzialità 1-10, permessi.
7. Checklist igiene giornaliera/settimanale/mensile e temperature.

**Skill da leggere**: `finance-investments`, `marketing-sales`, `pennaappbac-hr-back`, `team-operations`.

**Verifica**: investimento 15.000 € in 10 anni con risparmio 200 €/mese → deprezzamento 1.500 €/anno, payback 75 mesi.

---

### Fase 7 — Vini, abbinamenti e Excel

**Cosa fare**:
1. Sync archivio articoli → `vini`; webhook `wine.price.updated` da Food Cost Excel.
2. Carta scrollabile con card, badge disponibilità e ordinamenti.
3. Wizard a 5 domande con filtri per esclusione e contatore live.
4. Scheda tecnica, Sommelier Assist, modalità cliente con QR e 3 domande.
5. Abbinamenti per categoria piatto, vino del giorno, token economy e briefing 08:00–00:00.
6. Excel bidirezionale con backup same-day e fogli Dashboard/Ricette/Acquisti/Scorte.

**Skill da leggere**: `pennaappbac-wineback`, `pennaappbac-food-beverage-pairing`, `pennaappbac-food-cost-excel`.

**Verifica**: sommelier cerca "rosso per fiorentina sotto i 50 €" → 89 → 89 → 34 → salta → 8 vini ordinati per best match.

---

### Fase 8 — Collaudo e rilascio

1. Esegui la checklist di accettazione qui sotto.
2. Backup automatico giornaliero e registro modifiche (chi, cosa, quando).
3. Assegna i ruoli e forma il personale.
4. Rilascia prima in cucina/magazzino, poi in sala, poi ai clienti via QR.
5. Tieni uno `CHANGELOG.md`: ogni miglioramento nasce da un feedback registrato.

---

## 7. Come chiedere l'implementazione all'AI

Usa questo template, sostituendo `<slug>` e `<fase>`:

```text
Leggi .agents/skills/<slug>/SKILL.md e GUIDA-software-gestionale.md.
Implementa solo il modulo <nome>, fase <fase>.
Rispetta tutte le regole della sezione 5 e usa i campi della sezione 4.
Scrivi anche i test di accettazione con gli esempi numerici della skill.
Non toccare gli altri moduli. Mostrami i file creati e dimmi cosa resta da fare.
```

Esempio reale:

```text
Leggi .agents/skills/food-cost-calculator/SKILL.md.
Implementa il motore di calcolo: 1L latte 8€, 1L acqua 1.50€,
350g pecorino 12€, 120g burro 5€, 120g farina 2€, pepe 0.50€
deve dare 29€; con 100g di salsa + 120g pasta deve dare 4.40€/pz.
Aggiungi versionamento e fallback "articolo".
```

Regole d'oro quando lavori con l'AI:

- **Una skill per volta.**
- Chiedi sempre i **test numerici** prima di passare avanti.
- Chiedi un **diff** prima di accettare modifiche a file esistenti.
- Se due skill danno indicazioni contrastanti (es. token 20/50/60), mantieni il valore del sorgente e segnalalo.

---

## 8. Checklist di accettazione

- [ ] Articolo WINE001 a 15,50 € → rivendita 46,50 €.
- [✔] Articolo settore A a 12,00 € → botéga 21,00 € (T2; la vecchia verifica 72,00 € è superata da D07).
- [ ] Bolla con più prezzi → prevale l'ultimo listato.
- [ ] DDT sovrascritto lo stesso giorno → backup in `storico`.
- [ ] Scansione barcode → scorta ridotta di 1.
- [ ] Salsa Cacio e Pepe → 29,00 €; piatto finale → 4,40 €/pz.
- [ ] Ingrediente senza ricetta → segnalazione + trattamento come `articolo`.
- [ ] Ogni piatto ha `cibo_cost`, `prezzo_ven` e allergeni.
- [ ] Carte du Jour → 3 tipologie e nessuna ripetizione in 7 giorni.
- [ ] Ordine → stati e tempi tracciati; scorte scaricate; scarti registrati.
- [ ] Budget con variance percentuali e alert >10%.
- [ ] Turni generati sia al 33% sia al 36%.
- [ ] Wizard vini a 5 step con contatore e filtri per esclusione.
- [ ] QR cliente mostra solo vini disponibili e notifica il tavolo.
- [ ] Excel con 7 macrocategorie e 500 righe vuote sotto ciascuna.

---

## 9. Il primo passo concreto (quando riprendiamo)

1. Apri il terminale in `configura SOFTWARE pennapp magazzino`.
2. La Fase 0 è fatta: parti dal "Prossimo passo" di `STATO.md`.
3. Poi chiedimi: *"Implementa la Fase 1: schema database e tre funzioni di calcolo, con i test della sezione 8"*.

Da lì il progetto è avviato: ogni fase successiva aggiunge un modulo senza rompere i precedenti.

---

## 10. Lavorare insieme con 30 minuti al giorno

Il vincolo di mezzora non è un problema: cambia solo il **modo di collaborare**. Tu non devi scrivere le scalette da zero. Le scrivo io, tu le approvi o le correggi.

Il principio è:

> Tu porti le **decisioni** (3 minuti). Io porto il **lavoro** (20 minuti). Tu fai l'**ultimo controllo** (7 minuti).

### Il rituale dei 30 minuti

| Minuti | Cosa fai tu | Cosa faccio io |
|---|---|---|
| 0-3 | Scrivi: `scaletta del giorno: Fase X, modulo Y` | Estraggo la skill giusta e la leggo |
| 3-6 | Rispondi a 3 domande a scelta multipla (A/B/C) | Ti propongo solo le decisioni necessarie |
| 6-20 | Niente: lavori altrove | Genero/aggiorno la scaletta e i file |
| 20-27 | Leggi solo i punti evidenziati | Ti mostro output + verifica numerica |
| 27-30 | Dicendo `ok`, `cambia punto N` o `aggiungi vincolo Z` | Aggiorno `STATO.md` e ti indico il passo di domani |

Se quel giorno hai **solo 5 minuti**, scrivi una riga sola:

```text
Fase 2 | scelta: B (OCR esterno) | vincolo: nessun DDT dopo le 18:00
```

Io ricostruisco il resto da `STATO.md`.

### Formato fisso per le scalette

Chiedimi sempre questo formato, così ogni scaletta è leggibile e verificabile:

```text
Obiettivo: <una frase>
Input: <dati necessari>
Passi (max 7): 1) ... 2) ... 3) ...
Regole: <vincoli dalle skill>
Verifica: <numero o stato atteso>
Prossimo passo: <cosa fare domani>
```

Sette passi sono il massimo: oltre diventa difficile da rileggere in mezzora.

### I comandi rapidi che puoi usare

Copia/incolla uno di questi, cambia solo la fase:

```text
Scaletta Fase 3 per food-cost-calculator: 7 passi, ognuno con output e verifica numerica.
```

```text
Ho 30 minuti: fammi 3 domande a scelta multipla, poi scrivi la scaletta del giorno.
```

```text
Riduci la scaletta attuale a 5 passi e dimmi quale posso saltare oggi senza rimpianti.
```

```text
Preparami 3 scalette (Fase 1, 2, 3); ne sceglierò una al giorno.
```

```text
Trasforma la scaletta in un prompt pronto per l'AI, con i test della sezione 8.
```

```text
Aggiorna STATO.md: cosa è fatto, cosa resta, prossimo passo in una riga.
```

### Regole pratiche

- **Una scaletta per modulo**, non una scaletta gigante per tutto il gestionale.
- **Non riscrivere**: correggi. Dimmi `cambia punto 4` invece di riscrivere la scaletta.
- **Chiedimi sempre i numeri**: se la verifica non è un numero (15,50 → 46,50; 29,00 → 4,40), la scaletta non è finita.
- **Batch le decisioni**: è meglio rispondere a 3 domande in 3 minuti che a 10 domande sparse nella settimana.
- **Salta senza sensi di colpa**: se un giorno non puoi, riprendi da `STATO.md`, non da quello che ricordavi a memoria.
- **Una skill alla volta**: se una scaletta tocca due skill, fermati e chiedimi di spezzarla.
- **Segna i conflitti**: quando due skill dicono cose diverse (es. token 20/50/60), annotalo in `STATO.md` e decidi il giorno dopo.

### Cosa ti conviene delegare subito a me

1. Leggere per intero la skill e riassumerla in 7 passi.
2. Trasformare ogni passo in un compito con output e verifica.
3. Preparare i dati di esempio numerici già pronti da incollare.
4. Aggiornare `GUIDA-software-gestionale.md` e `STATO.md` dopo ogni decisione.
5. Ricordarti qual è l'unico passo che conta domani.

Tu devi solo dire **sì**, **no**, o **cambia il punto N**.

---

*File generato come companion di `README.md`. Tutte le regole citate provengono dalle 15 skill in questa cartella.*
