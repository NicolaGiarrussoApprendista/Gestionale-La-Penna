---
name: food-cost-calculator
description: Calcola il costo food di ricette, semilavorati, piatti finiti e interi menù, con analisi per porzione, per kg e marginalità. Usala quando l'utente chiede il costo di una ricetta, il food cost per porzione, il margine di un piatto o un report dei costi del menù.
---

# Food Cost Calculator

Obiettivo: determinare con precisione il costo food di ricette, prodotti semilavorati e piatti finiti, supportando analisi per porzione, per kg e per intero menù.

Stato: modulo della **Fase 3**, non ancora costruito. Si parte solo quando i test T1-T14 di `TEST-magazzino.md` sono tutti passati.

## Procedura

1. **Importa gli ingredienti.** Prendi il costo unitario di ogni articolo da `articoli.valore_unitario` (aggiornato da `prezzo_da_ultima_fattura()`, decisione D03): non inserirlo a mano e non leggerlo da un DDT. Indica `tipo` (`semilavorato` | `articolo`) e `unita` tra kg, g, lt, pz; il sistema distingue automaticamente semilavorato vs articolo.
2. **Definisci le ricette.** Per ogni ricetta registra `nome`, `ingrediente`, `tipo`, `quantita`, `unita`, `costo_unitario` e `costo_totale`; specifica quantità e tipo di ciascun ingrediente.
3. **Calcola i costi.** Calcola automaticamente il costo totale per unità di misura (kg, pezzo, litro) dei semilavorati e il costo della porzione singola dei piatti finiti, combinando gli ingredienti con le proporzioni definite.
4. **Gestisci i semilavorati mancanti.** Se non trovi una ricetta per un ingrediente, segnalalo come ingrediente `articolo` da usare in proporzione.
5. **Analizza i piatti e il menù.** Produce il costo totale di ciascun piatto del menù, il report per categoria di piatto, l'analisi di marginalità per singolo piatto e l'identificazione degli ingredienti con costo più alto.
6. **Versiona le ricette.** Registra ogni modifica alle ricette con versionamento, mantenendo i costi storici confrontabili.
7. **Esponi i costi agli altri moduli.** Salva i costi nel database Supabase `Pennapp` (stesso schema, con `tenant_id`), così il futuro modulo menù (Fase 4) li legge senza copie. Non integrare moduli che non esistono ancora.

Dati di prova reali: i fogli in `Food cost/` (`FOOD_COST_Menu_Autunno_2026 CUCINA.xlsx`, `…PIZZERIA .xlsx`) e `foodcost.2027.xlsx`. Leggerli, mai modificarli.

## Regole

- Esprimi tutti i prezzi in EUR.
- Usa solo le unità ammesse kg, g, lt, pz e mantieni `tipo` sempre `semilavorato` o `articolo`.
- Calcola il costo della porzione in base alle proporzioni esatte degli ingredienti, non a stime.
- Un ingrediente privo di ricetta va trattato come `articolo` in proporzione, mai come semilavorato.
- Ogni modifica di ricetta richiede una nuova versione.
- Ogni tabella ha `tenant_id` e la policy `tenant_isolato` (D01, D08).
- Arrotondamento: come `calcola_prezzi`, `round(x, 2)` (vedi decisioni aperte in `DECISIONI.md`).

## Esempi

- Input: Salsa Cacio e Pepe — 1L latte 8.00€, 1L acqua 1.50€, 350g pecorino romano 12.00€, 120g burro 5.00€, 120g farina 00 2.00€, 1 cucchiaino pepe 0.50€. Output: costo totale 29.00€.
- Input: Maccheroncini Cacio e Pepe — salsa cacio pepe 100gr 2.90€ + maccheroncini 120gr 1.50€. Output: 4.40€/pz.
