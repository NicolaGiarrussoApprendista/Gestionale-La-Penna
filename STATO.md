# STATO — Pennaapp gestionale

Aggiornato il: 2026-12-03

Questo è il file canonicale di memoria del progetto. Il vecchio template è archiviato in `_archivio/STATO-vecchio-template.md`; da ora si aggiorna **qui** a ogni sessione.

## Oggi

- **Fase / modulo**: Fase 1 completata, Fase 2 iniziata — modulo `magazzino e prezzi`
- **Deciso**: D01-D11 in [DECISIONI.md](DECISIONI.md). Soprattutto: ultima fattura vince, formule della `LEGENDA`, multi-tenant reale, nessun POS per ora, `restaurant_settings` corretto
- **Fatto**: quattro documenti scritti; tre migrazioni applicate al progetto Supabase `Pennapp` (`twidnymuuavqkworqcix`): 8 tabelle nuove, LEGENDA seed, funzioni `calcola_prezzi` e `prezzo_da_ultima_fattura`, RLS per tenant, indici e `search_path` esplicito; correzione di `restaurant_settings` con RENAME
- **Risolto**: bug pre-esistente di `restaurant_settings` — colonne rinominate ai nomi attesi dall'app e `get_public_config()` verificato (`Pennapp`, `notification_email` `drivenikgiarru@gmail.com`, 40 coperti, slot 30 min, chiuso il lunedì, orari 12:00-14:30 e 19:00-22:30)
- **Verifica numerica**: Chianti 15,50 € (settore V) → Osteria 46,50 € · Enoteca 31,00 € · Glovo 34,88 € · trasferimento 16,28 € · botéga 23,25 € · ricarico enoteca 6,05 € — **verificato su Supabase**
- **Ispezione**: nessun nuovo advisory di sicurezza; restano 7+7 warning pre-esistenti su funzioni `security definer` e la protezione password disattivata
- **Automazione**: creato/aggiornato il nodo Supabase nello scenario Make giornaliero (`pennaappbac-make-scenario-daily.json`): prezzi da ultima fattura, giacenza da `movimenti_scorte`, DDT solo movimento di scorta; ID e riferimenti verificati

## Riordino del 2026-12-02

- Skill: 5 attive in `.agents/skills/` (vedi `INDICE.md`), 30 file archiviati in `_archivio/` con motivo misurato (D12).
- `GUIDA-software-gestionale.md` spostata in radice e corretta su D03/D07; `.gitignore` in radice; intestazione di `schema-magazzino.sql` aggiornata (applicato).
- Controllo: `python .agents/skills/controllo-qualita/misura_skill.py` → 0 violazioni su 5.

## Algoritmo generale (dal 2026-12-02, D13)

- Passo 1: motore prezzi con regole come configurazione. Identico a `calcola_prezzi` su 3000 costi e provato anche su valute e imposte di altri paesi.
- Passo 1.1: D14, prezzi in carta ai 50 centesimi per eccesso (Glovo Chianti 35,00 €).
- Passo 2: costo dell'articolo dalle fatture con storico eventi. T5-T10 passano nel modello, sul database restano da fare.
- 35 prove OK. Trovati 4 difetti (A1-A4) nella funzione del database.
- Correzione D15 **applicata su Supabase** il 2026-12-02: D14 e A1-A4 sono attivi sul database; T4, T5, T6, T7 e T10 passano sul database.
- Avvisi di Supabase: `v_orders_today` (ERROR) e `set_updated_at` corretti con D16. Con D17 gli avvisi sulle funzioni SECURITY DEFINER scendono da 7+7 a 4+5: quelli rimasti sono funzioni che il sito deve poter usare. Resta da attivare la protezione delle password trapelate, dal pannello Auth di Supabase.
- 2026-12-03, D18: risposte 1b (ricarico sul prezzo esatto), 21-1 (LEGENDA dal 21-01-2026), 3b (nota di credito solo scorte). Modello aggiornato, 37 prove OK; migrazione `migrazione-2026-12-03-risposte-1b-3b.sql` **applicata e verificata su Supabase**.
- Trovate 10 migrazioni applicate il 2026-12-02 sera che non sono in questa cartella (gestionale, sito, sala, mobile, Pennassist, semi dei locali e delle pizze). Hanno cambiato il flusso dei prezzi (trigger) e portato gli avvisi Supabase a 10+22. `schema-magazzino.sql` **riallineato** il 2026-12-03 (fotografia del database); divergenze decise con D19 (1a, 2b, 3b): modello aggiornato, 40 prove OK; migrazione `migrazione-2026-12-03-storico-alla-data-fattura.sql` **applicata e verificata su Supabase**.
- Dettagli in `algoritmo/REGISTRO.md`.

## Prossimo passo (una riga sola)

Algoritmo passo 3: dal documento all'articolo (impronta anti-doppione, unità e conversioni, coda «da verificare»).

## Scaletta del giorno

```text
Obiettivo: fissare le regole del modulo magazzino e prezzi prima di scrivere l'interfaccia.
Input: LEGENDA dell'archivio articoli, ricalcolaDerivate() di aggiorna-prezzi.js, 9 decisioni.
Passi (max 7): 1) registro decisioni 2) risolvo conflitti 3) leggo LEGENDA 4) estraggo formule
               5) scrivo schema multi-tenant 6) scrivo test numerici 7) aggiorno STATO.md.
Regole: una sola fonte di verità, ultima fattura vince, tutte le colonne derivate, euro e date ISO.
Verifica: 15,50 € → 46,50 € / 31,00 € / 34,88 €; settore A 12,00 € → 21,00 € botéga.
Prossimo passo: importare archivio articoli e fatture PDF, verificando T5–T14 (30 min/giorno).
```

## Decisioni prese

| Data | Decisione | Fase |
|---|---|---|
| 2026-11-26 | Uso interno → vendita dopo; `tenant_id` da subito | 0 |
| 2026-11-26 | Primo modulo: magazzino e prezzi | 1-2 |
| 2026-11-26 | Prezzo = ultima fattura listino (il DDT non cambia prezzi) | 2 |
| 2026-11-26 | Vendite da POS API; adapter dopo il modulo 1 | 5 |
| 2026-11-26 | Ritmo ibrido: sessione lunga + 30 min/giorno | 0 |
| 2026-11-26 | Supabase `Pennapp` come unico database | 0 |
| 2026-11-26 | Tutte le colonne derivate secondo la `LEGENDA` | 1 |
| 2026-11-26 | Pilota: 2+ locali / marchi → multi-tenancy reale | 0 |
| 2026-11-26 | Token e 33%/36%: da decidere in sessione | 6 |
| 2026-11-26 | `restaurant_settings`: correzione con RENAME approvata, `get_public_config()` verificato | 0 |

## Conflitti e correzioni

- Token economy: 20/giorno · 50/mese · premio a 60 — mantenere i valori del sorgente finché non decidiamo.
- Costo personale target: 33% (soluzione A) o 36% (soluzione B).
- Arrotondamento a 2 decimali da confermare: lo schema proposto usa `round(x, 2)`.
- Ruoli DB: oggi `owner`/`staff`; passaggio ad `admin`/`cucina`/`sala`/`bar`/`contabilità` da programmare.
- POS: serve nome e documentazione API per l'adapter.
- Guida operativa: la verifica `12,00 €/kg → 72,00 €/kg` è superata dalla regola `LEGENDA` (`21,00 €` botéga); va aggiornata con approvazione.
- [✔] **Risolto**: `restaurant_settings` rinominato ai nomi canonicali con RENAME approvato (D11); `get_public_config()` verificato — vedi "Oggi".
- Advisory pre-esistenti: 7 funzioni `security definer` eseguibili da anon e 7 da authenticated;protezione contro password trapelate disattivata. Non introdotti da questa migrazione.

## Moduli completati

- [✔] Fase 0 — cantiere e `.agents/skills` (2026-12-02, D12: 5 skill attive, resto in `_archivio/`)
- [✔] Fase 1 — database e funzioni di calcolo (migrazione applicata, T1/T2/T3/T12 passati)
- [ ] Fase 2 — magazzino e bolle (schema pronto; mancano import archivio, lettura PDF e interfaccia)
- [ ] Fase 3 — motore food cost
- [ ] Fase 4 — menù e prezzi
- [ ] Fase 5 — ordini, produzione e scorte
- [ ] Fase 6 — finanza, marketing e team
- [ ] Fase 7 — vini, abbinamenti e Excel
- [ ] Fase 8 — collaudo e rilascio
