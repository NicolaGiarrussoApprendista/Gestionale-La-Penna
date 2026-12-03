# TEST — modulo 1: magazzino e prezzi

Test di accettatura da eseguire **prima** di scrivere l'interfaccia. Ogni test ha un numero atteso: se il numero non torna, il modulo non è finito.

Stato: `[ ]` da fare · `[✔]` passato · `[✘]` fallito

## Calcolo puro

- [✔] **T1 — Vino settore V** (verificato su Supabase 2026-11-26): `calcola_prezzi('V', 15.50, 5, 50)` restituisce
  `valore_unitario 15,50` · `trasferimento_iva 16,28` · `vendita_botega 23,25` ·
  `prezzo_osteria 46,50` · `prezzo_glovo 34,88` · `prezzo_enoteca 31,00` · `ricarico_enoteca 6,05`.
  Dal 2026-12-02 (D14): stesso risultato con Glovo `35,00`; i valori sopra si ottengono con `p_data = 2026-11-30`.
- [✔] **T2 — Alimentare settore A** (verificato su Supabase 2026-11-26): `calcola_prezzi('A', 12.00, 5, 75)` restituisce
  `12,00` · `12,60` · `21,00` e `null` per Osteria/Glovo/Enoteca/ricarico.
  Nota: la vecchia verifica `12,00 €/kg → 72,00 €/kg` della guida è superata dalla regola D07.
- [✔] **T3 — Prestazioni settore P** (verificato su Supabase 2026-11-26): trasferimento `100,00`, botéga `125,00`.
- [✔] **T4 — Arrotondamento** (deciso D14, 2026-12-02; verificato nel modello `algoritmo/`): prezzi in carta ai 50 centesimi per eccesso, 15,50 × 2,25 = 34,875 → `35,00`; valori fuori carta al centesimo (16,275 → `16,28`).
  **Verificato su Supabase il 2026-12-02** (migrazione D15): `calcola_prezzi('V', 15.50, 5, 50)` → Glovo `35,00`; con `p_data = 2026-11-30` → `34,88`.

## Fonte del prezzo

> 2026-12-02: T5-T10 passano nel modello di riferimento (`algoritmo/test_costi.py`). T5, T6, T7 e T10 passano anche su Supabase: sono stati verificati dalla migrazione D15 con dati di prova, poi cancellati.

- [✔] **T5 — Ultima fattura vince** (Supabase 2026-12-02; anche l'omaggio a prezzo 0 del 30-11 viene ignorato, A2): stesso articolo con fattura 2026-10-31 a 14,00 € e fattura 2026-11-25 a 15,50 €.
  Dopo `prezzo_da_ultima_fattura()` il costo è `15,50` e Osteria `46,50`.
- [✔] **T6 — Storico** (Supabase 2026-12-02; una sola riga anche rilanciando la funzione, A4): T5 crea una riga in `prezzi_storico` con `fonte_fattura_id` pari alla fattura di novembre.
- [✔] **T7 — Nessuna fattura** (Supabase 2026-12-02): articolo senza righe di fattura → la funzione solleva errore esplicito, non scrive 0.
- [ ] **T8 — DDT non tocca i prezzi**: un movimento di giacenza con motivo `fattura` o `scansione` non modifica `valore_unitario` né le derivate.

## Multi-tenancy

- [ ] **T9 — Isolamento**: due ristoranti con lo stesso codice articolo `WINE001` e prezzi diversi (15,50 € e 20,00 €).
  L'utente del primo tenant vede solo 15,50 € → Osteria 46,50 €.
- [✔] **T10 — Cross-tenant negato** (Supabase 2026-12-02: errore esplicito; il trigger A3 rifiuta anche le righe di fattura miste): la funzione `prezzo_da_ultima_fattura()` chiamata con il tenant A su un articolo del tenant B non aggiorna nulla.
  Dal 2026-12-02 sera (migrazione esterna `gestionale_20261127`) l'errore è «Nessuna fattura trovata» invece di quello sul locale; nulla cambia. Le righe miste restano rifiutate da due trigger. Nel modello (risposta 3b, 2026-12-03) le righe di un altro locale sono ignorate, con lo stesso risultato.
- [ ] **T11 — LEGENDA per tenant**: se il tenant B ha ricarico vendita 60 per il settore V, il suo Chianti a 15,50 € ha botéga `24,80`, non `23,25`.

## Import da archivio reale

- [✔] **T12 — LEGENDA nel DB** (verificato su Supabase 2026-11-26): V 5/50, A 5/75, B 5/75, C 5/20, P 0/25. Resta da fare l'import automatico del foglio `ARCHIVIO` dall'xlsx.
- [ ] **T13 — Colonne**: l'export finale contiene `Valore unitario`, `valore trasferimento con IVA`,
  `valore vendita botéga a diretti`, `Prezzo Osteria`, `Prezzo Glovo/Deliveroo`, `Prezzo Enoteca`, `ricarico enoteca`.
- [ ] **T14 — Non distruttivo**: l'archivio originale `Archivio Articoli open - aggiornato (2).xlsx` non viene modificato.

## Comando di verifica rapida

```sql
select * from public.calcola_prezzi('V', 15.50, 5, 50);
select * from public.calcola_prezzi('A', 12.00, 5, 75);
```

Se T1 e T2 passano, il motore di calcolo è corretto e si può passare alla Fase 2 (schermata articoli + import fatture).
