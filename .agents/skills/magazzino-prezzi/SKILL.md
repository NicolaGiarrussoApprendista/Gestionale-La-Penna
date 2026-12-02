---
name: magazzino-prezzi
description: Gestisce il modulo 1 del gestionale Pennaapp — articoli, fornitori, fatture, giacenze e prezzi derivati dalla LEGENDA su Supabase. Usala quando si importa l'archivio articoli o le fatture PDF, si aggiorna un prezzo, si registra un DDT o un movimento di magazzino, o si eseguono i test T1-T14.
---

# Magazzino e prezzi

Sostituisce `inventory-procurement` e `pennaappbac-food-cost-excel` (archiviate in `_archivio/`), che contraddicevano le decisioni D03 e D07.
Fonte delle regole: `DECISIONI.md`. Schema: `schema-magazzino.sql`. Test: `TEST-magazzino.md`.

## Procedura

1. **Leggi prima** `STATO.md` (prossimo passo) e la sezione "Regole canoniche del modulo 1" di `DECISIONI.md`.
2. **Importa l'archivio articoli** dal foglio `ARCHIVIO` di `elabora fatture/Archivio Articoli open - aggiornato (2).xlsx` nella tabella `articoli`, con `tenant_id`. Il file originale non si modifica mai (T14).
3. **Importa le fatture** PDF da `elabora fatture/10 Fornitori/<fornitore>/` in `fatture` e `fatture_righe`. Comincia da un solo fornitore; passa agli altri solo se le righe estratte sono corrette.
4. **Aggiorna il prezzo** di un articolo solo con `prezzo_da_ultima_fattura(tenant, articolo)`: vince la fattura con data più recente; ogni cambio scrive una riga in `prezzi_storico` con `fonte_fattura_id`.
5. **Ricalcola le derivate** con `calcola_prezzi(settore, costo, %trasferimento, %vendita)`, leggendo le percentuali dalla `leggenda_ricarichi` del tenant.
6. **Registra i DDT e le scansioni** solo come `movimenti_scorte`: cambiano la giacenza, mai il prezzo.
7. **Verifica** con i test di `TEST-magazzino.md`; segna `[✔]` solo se il numero torna, con la data.
8. **Chiudi** aggiornando `STATO.md` (fatto, prossimo passo in una riga).

## Regole

- Prezzo corrente = prezzo listino dell'**ultima fattura** (D03). Il DDT non tocca i prezzi.
- Ricarichi dalla `LEGENDA` (D07), non moltiplicatori generici. Settori: V 5/50 · A 5/75 · B 5/75 · C 5/20 · P 0/25.
- Solo settore V: Osteria = costo × 3 · Glovo = × 2,25 · Enoteca = × 2 · ricarico enoteca = (enoteca − enoteca × 0,75) × 0,78.
- Euro con 2 decimali, date ISO (`2026-12-02`).
- `tenant_id` in ogni tabella e policy `tenant_isolato` (D01, D08).
- Nessuna nuova funzione `security definer` richiamabile da anon.
- Se un dato non c'è (articolo senza fattura), errore esplicito: mai scrivere 0 (T7).

## Esempi

- `calcola_prezzi('V', 15.50, 5, 50)` → 15,50 · 16,28 · 23,25 · Osteria 46,50 · Glovo 34,88 · Enoteca 31,00 · ricarico 6,05.
- `calcola_prezzi('A', 12.00, 5, 75)` → 12,00 · 12,60 · botéga 21,00 · Osteria/Glovo/Enoteca `null`.
- Fatture 2026-10-31 a 14,00 € e 2026-11-25 a 15,50 € per lo stesso articolo → costo 15,50, Osteria 46,50 (T5).
