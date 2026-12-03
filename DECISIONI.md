# DECISIONI — Pennaapp gestionale

Registro unico e canonico. Ogni scelta è scritta qui con data; se una skill o un vecchio file dice qualcosa di diverso, **vale questo file** e il vecchio file va aggiornato.

Aggiornato il: 2026-12-03

## Decisioni prese

| ID | Data | Decisione | Origine | Conseguenza |
|---|---|---|---|---|
| D01 | 2026-11-26 | Uso interno prima, vendita ad altri ristoranti dopo | Risposta 1 | `tenant_id` in ogni tabella fin dal giorno 1, anche con un solo locale |
| D02 | 2026-11-26 | Primo modulo: magazzino e prezzi | Risposta 2 | Fase 1-2 della guida; sblocca food cost e menù |
| D03 | 2026-11-26 | Prezzo corrente = prezzo listino dell'**ultima fattura** | Risposta 3 | La logica di `elabora fatture` diventa funzione DB; il DDT resta movimento di giacenza |
| D04 | 2026-11-26 | Vendite da POS con API | Risposta 4 | Adapter `vendite` progettato ora, connettore dopo il modulo 1; nessun POS specifico ancora dichiarato |
| D05 | 2026-11-26 | Ritmo ibrido: una sessione lunga di architettura + 30 min/giorno | Risposta 5 | Questa sessione scrive i documenti; poi `STATO.md` guida ogni giorno |
| D06 | 2026-11-26 | Supabase del progetto `Pennapp` come unico database | Risposta 6 | Nuove migrazioni nello stesso progetto; nessun DB parallelo |
| D07 | 2026-11-26 | Aggiornare **tutte** le colonne derivate della `LEGENDA` | Risposta 7 | Formule vere prese da `aggiorna-prezzi.js` (vedi sotto), non i moltiplicatori ×6 generici |
| D08 | 2026-11-26 | Ristorante pilota: 2+ locali o più marchi | Risposta 8 | Multi-tenancy reale: articoli, prezzi, fornitori e utenti separati per locale |
| D09 | 2026-11-26 | Token economy e costo personale: da decidere in sessione | Risposta 9 | Valori 20/50/60 e 33%/36% restano **aperti**, non assunti |
| D10 | 2026-11-26 | Migrazione Fase 1 applicata al progetto Supabase `Pennapp` | Approvazione esplicita | 8 tabelle, LEGENDA, funzioni, RLS, indici; T1/T2/T3/T12 verificati |
| D11 | 2026-11-26 | Correggere `restaurant_settings` con `RENAME COLUMN` | Approvazione "Sì, correggi con RENAME" | Nomi canonicali ripristinati; `get_public_config()` verificato |
| D12 | 2026-12-02 | Skill attive solo se passano K1-K6 (necessarie ora, coerenti, non ridondanti, verificabili, ancorate, ≤150 righe) | Richiesta "tieni le skill necessarie a un ambiente pulito" | 5 attive in `.agents/skills/` (sessione-di-lavoro, controllo-qualita, create-skill, magazzino-prezzi, food-cost-calculator); le 15 originali e le 15 sintesi in `_archivio/`; misura ripetibile con `misura_skill.py`; Fase 0 chiusa |
| D13 | 2026-12-02 | Algoritmo generale in `algoritmo/`, un passo per volta: regole di prezzo come configurazione con data di validità, codice Python come modello di riferimento verificato contro la funzione SQL | Richiesta "costruisci un algoritmo lungimirante e applicabile a tutte le possibilità", con delega su tempi e modi | Diario in `algoritmo/REGISTRO.md`; passo 1 (motore prezzi) verificato con 15 prove; le regole passeranno in tabelle Supabase al passo 8. Posizione della cartella provvisoria finché non si decide dove nasce il codice (`app/` o `Pennapp/`) |
| D14 | 2026-12-02 | Prezzi in carta (Osteria, Glovo, Enoteca) arrotondati **ai 50 centesimi per eccesso**; gli altri valori al centesimo | Risposta "b" alla domanda sull'arrotondamento da menù | Chianti 15,50 €: Glovo 34,88 → **35,00 €**; Osteria 46,50 e Enoteca 31,00 invariati. Nuova versione delle regole valida dal 2026-12-02 (la precedente resta per ricalcolare i prezzi passati). Ricarico enoteca calcolato sul prezzo in carta arrotondato (scelta provvisoria, **sostituita da D18**: prezzo esatto). **`calcola_prezzi` su Supabase non è ancora allineata**: va aggiornata con approvazione |
| D15 | 2026-12-02 | Correggere A1-A4 e allineare D14 sul database | Risposta "Sì, correggi" | Migrazione `migrazione-2026-12-02-D14-A1-A4.sql`: transazione unica con verifiche che annullano tutto se falliscono. **Applicata su Supabase `Pennapp` il 2026-12-02** (nome `magazzino_d14_a1_a4`) dopo il collegamento del connettore; verifiche interne superate; T4, T5, T6, T7 e T10 passano sul database |
| D16 | 2026-12-02 | Chiudere l'esposizione della vista ordini e fissare `set_updated_at` | Risposta "Sì, sistemale" | `v_orders_today` (nome, telefono, email clienti, ID Stripe) era SECURITY DEFINER e leggibile/scrivibile da `anon`: ora `security_invoker`, solo `SELECT` per `authenticated`, filtrata dalle regole staff di `orders`. `set_updated_at` con `search_path` fisso. `orders` era vuota: nessun dato esposto. Migrazione `sicurezza_ordini_vista_e_trigger` applicata e verificata; i due avvisi Supabase sono spariti |
| D17 | 2026-12-02 | Chiudere `handle_new_user`, `rls_auto_enable` e `is_staff` alle chiamate dal sito | Risposta "Sì, chiudile" | `handle_new_user` e `rls_auto_enable` (sono trigger): nessun ruolo del sito può chiamarle, i trigger restano attivi. `is_staff`: tolta ad `anon`, **lasciata ad `authenticated`** perché la usano le regole di `bookings` e `restaurant_settings`. Restano volutamente aperte `staff_exists`, `get_public_config`, `get_availability`, `create_public_booking` (servono al sito senza login). Avvisi Supabase da 7+7 a 4+5 |
| D18 | 2026-12-03 | Ricarico enoteca sul prezzo enoteca **esatto** (1b); LEGENDA in uso dal **21-01-2026**; la **nota di credito** muove solo le scorte, non il costo (3b) | Risposte "1b", "21-1", "3b" | Modello `algoritmo/` aggiornato, 37 prove OK. Chiude la scelta provvisoria di D14. Migrazione `migrazione-2026-12-03-risposte-1b-3b.sql` **applicata il 2026-12-03** ("Sì, applicala"): `calcola_prezzi` corretta, colonna `fatture.tipo`, costo solo dalle fatture anche nei trigger introdotti dalla migrazione esterna `gestionale_20261127`. Anno del 21-1 interpretato come 2026 |
| D19 | 2026-12-03 | Divergenze modello-database: **1a** prezzi dello storico con le regole alla data della fattura; **2b** se si cancella l'unica fattura torna il costo di prima (anche manuale); **3b** righe di un altro locale ignorate | Risposte "1a", "2b", "3b" | Modello: `costo_manuale` e filtro sul locale, 40 prove OK. Database: `migrazione-2026-12-03-storico-alla-data-fattura.sql` per 1a, **applicata il 2026-12-03** ("Sì, applicala") (2b e 3b sono già il comportamento del database) |

## Conflitti risolti

| Conflitto | Vecchie indicazioni | Regola canonica ora |
|---|---|---|
| Fonte del prezzo | Skill: "bolla più recente" · Strumento: "ultima fattura" | **Ultima fattura listino** (D03). Il DDT non tocca i prezzi. |
| Moltiplicatori | Skill: wine ×3, beverage ×6, food ×6 · Strumento: Osteria ×3, Enoteca ×2, Glovo ×2.25, ricarichi da `LEGENDA` | **Formule della `LEGENDA`** (D07). La verifica `12,00 €/kg → 72,00 €/kg` della guida è superata: con settore A il valore vendita botéga è `12,00 × 1,75 = 21,00 €`. |
| Numero di skill | Manifest: 14 · Guida e cartella: 15 · Due serie diverse (complete e sintesi) | **5 skill attive** in `.agents/skills/INDICE.md` (D12). Manifest e master overview archiviati |
| Pilastri | `MEMORY.md`: 9 · Master overview: 8 | **9 pilastri**; l'ottavo elenco del master overview è un riepilogo, non la lista completa |
| Nomi del progetto | `Pennapp`, `Pennaappbac`, `elabora fatture`, prototipo e-commerce | Un solo gestionale **Pennaapp**; gli altri diventano moduli o prototipi archiviati |
| Nomi delle colonne di `restaurant_settings` | Valori usati come nomi: `Osteria dal Penna`, `3463718917`, `nikgiarru@gmail.com`, `drivenikgiarru3@gmail.com`, `10`, `Lunedi` | Nomi canonicali `restaurant_name`, `phone`, `address`, `notification_email`, `max_covers_per_service`, `closed_days` (D11) |

## Regole canoniche del modulo 1 (magazzino e prezzi)

Settori e ricarichi letti dal foglio `LEGENDA` di `Archivio Articoli open - aggiornato (2).xlsx`:

| Settore | Descrizione | % ricarico trasferimento | % ricarico vendita | Range codici |
|---|---|---:|---:|---|
| V | Vino | 5 | 50 | 0-999 |
| A | Alimentare | 5 | 75 | 2000-2999 |
| B | Bar | 5 | 75 | 1000-1999 |
| C | Cespiti | 5 | 20 | 5000-5999 |
| P | Prestazioni | 0 | 25 | 3000-3100 |

Formule (da `aggiorna-prezzi.js`, funzione `ricalcolaDerivate`):

```text
Valore unitario             = costo
valore trasferimento con IVA = costo × (1 + %trasferimento/100)
valore vendita botéga a diretti = costo × (1 + %vendita/100)

SE settore = V:
  Prezzo Osteria        = costo × 3
  Prezzo Glovo/Deliveroo = costo × 2,25
  Prezzo Enoteca        = costo × 2
  ricarico enoteca      = (enoteca - enoteca×0,75) × (1 - 0,22)
ALTRIMENTI:
  Osteria, Glovo, Enoteca, ricarico enoteca = non applicabili
```

Verifica numerica: Chianti a 15,50 €, settore V → Osteria 46,50 €, Enoteca 31,00 €, Glovo 34,88 €, trasferimento 16,28 €, botéga 23,25 €, ricarico enoteca 6,05 €.

## Ancora da decidere in sessione

- Token economy: 20/giorno · 50/mese · premio a 60 — quali valori sono canonici?
- Costo personale target: 33% (soluzione A) o 36% (soluzione B)?
- ~~Arrotondamento a 2 decimali: confermato?~~ Deciso con D14 (carta ai 50 centesimi per eccesso, il resto al centesimo).
- Ruoli DB: `owner`/`staff` oggi; quando passare ad `admin`/`cucina`/`sala`/`bar`/`contabilità`?
- Repository canonico: le skill vivono ora in `.agents/skills` della cartella attuale (D12). Resta da decidere se il codice del gestionale nasce in una nuova `app/` o dentro `Pennapp/`.
- Quale POS: serve nome e documentazione API per l'adapter (D04 è solo "con API").

## Problemi trovati durante l'ispezione di Supabase

- `restaurant_settings` aveva colonne con nomi errati: `Osteria dal Penna`, `3463718917`, `nikgiarru@gmail.com`, `drivenikgiarru3@gmail.com`, `10`, `Lunedi`. **RISOLTO il 2026-11-26 con RENAME approvato (D11)**: ora i nomi sono `restaurant_name`, `phone`, `address`, `notification_email`, `max_covers_per_service`, `closed_days`. `select public.get_public_config()` restituisce `restaurant_name: "Pennapp"`, `notification_email: "drivenikgiarru@gmail.com"`, `max_covers_per_service: 40`, `slot_minutes: 30`, `closed_days: [1]`, orari `12:00-14:30` e `19:00-22:30`.
- 7 funzioni `security definer` eseguibili da anon e 7 da authenticated (pre-esistenti: `create_public_booking`, `get_availability`, `get_public_config`, `handle_new_user`, `is_staff`, `rls_auto_enable`, `staff_exists`). Alcune sono volute per la prenotazione pubblica; `handle_new_user`, `is_staff` e `rls_auto_enable` andrebbero limitate.
- Protezione contro password trapelate disattivata in Auth.
- Un FK senza indice su `bookings` e quattro policy con `auth.uid()` non wrapped in `(select ...)`: advisory pre-esistenti, non toccati.
- 2026-12-02, trovati dal modello `algoritmo/` (dettagli in `algoritmo/REGISTRO.md`, passo 2). **Corretti il 2026-12-02** con la migrazione D15:
  - A1: `prezzo_da_ultima_fattura` arrotonda il costo a 2 decimali.
  - A2: una riga a prezzo 0 diventa il nuovo costo.
  - A3: manca un vincolo tra il locale della fattura e quello dell'articolo.
  - A4: lo storico prezzi riceve una riga anche se il costo non è cambiato.
- Le nuove tabelle hanno RLS attivo con policy `tenant_isolato`; `prezzo_da_ultima_fattura()` non è richiamabile via RPC da anon/authenticated.

## Prossimo passo

Ritmo 30 minuti/giorno: importare archivio articoli e fatture PDF nel nuovo schema, poi verificare T5–T14.
