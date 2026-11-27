---
name: menu-manager
description: Crea e gestisce menù stagionali (autunno, primavera, estate, inverno) e menù giornalieri (carte du jour), con costi food, disponibilità ingredienti e marginalità. Usala quando l'utente chiede di creare un menù, avviare una nuova stagione, comporre la carta del giorno, collegare ricette o impostare il prezzo di vendita dei piatti.
---

# Menu Manager

Crea e aggiorna i menù della struttura: stagionali e giornalieri (carte du jour), con costi food calcolati automaticamente e cambio stagionale.

## Procedura

1. **Crea il menù** scegliendo la stagione o la data di inizio; compila `menù` con `nome` (es. "Autunno 2026"), `stagione` (es. "autunno 2026") e `piatti: []`, dove ogni piatto ha `nome`, `cibo_cost` e `ingrediente: []` con `ricetta_o_articolo`, `quantita`, `costo`.
2. **Definisci i menù stagionali**:
   - Autunno 2026: piatti caldi, ingredienti di stagione (zucca, castagne, funghi);
   - Primavera 2027: ingredienti freschi, asparagi, piselli, erbe aromatiche;
   - Estate 2027: piatti leggeri, pomodori, zucchine, pesce;
   - Inverno 2027-2028: comfort food, zuppe, piatti riscaldanti.
3. **Aggiungi i piatti con costi calcolati**: es. "Zucca Risotto" €4.50/pz (riso 80gr, zucca 150gr, parmigiano 30gr, burro 20gr); "Tagliatelle al Castagno" €5.20/pz (castagne 100gr, farina 00 50gr, uova 1pz, burro 20gr).
4. **Collega gli ingredienti** alle ricette del Food Cost Calculator; se un ingrediente non ha ricetta, segnalalo e permetti la specificazione manuale della proporzione.
5. **Crea il menù giornaliero (carte du jour)** con `menù_giornaliero`: `data` (es. "2026-11-23"), `piatti: []` con `nome`, `cibo_cost`, `disponibile` (boolean). Genera un nuovo menù ogni giorno, includi piatti speciali e offerte del giorno e verifica la disponibilità ingredienti.
6. **Gestisci costi e prezzi**: importa i costi food automatici dal Food Cost Calculator, imposta il prezzo di vendita come costo + margine e produci il report marginalità per menù.
7. **Pubblica il menù** rendendolo attivo per cucina e servizio; genera output compatibile con i sistemi Point of Sale.
8. **Esegui il cambio stagionale** automatico o manuale alle date prefissate (es. 1° settembre, 1° marzo).

## Regole

- Ogni piatto deve avere un costo food calcolato per poter calcolare il prezzo di vendita.
- I menù stagionali cambiano alle date prefissate (es. 1° settembre, 1° marzo); i menù giornalieri sono indipendenti e modificabili ogni giorno.
- I costi food si aggiornano automaticamente dal Food Cost Calculator.
- Se un ingrediente non ha ricetta, il sistema segnala la mancanza e consente la specificazione manuale della proporzione.
- Integrazioni: Food Cost Calculator per i costi automatici, Inventory per il controllo disponibilità ingredienti, Point of Sale per l'output, Finance per i report ricavi per menù.
- Usa date in formato ISO (es. "2026-11-23") e mantieni i termini tecnici `cibo_cost`, `disponibile`, "carte du jour".

## Esempi

- Input: "Avvia menù autunno" -> Data inizio: 2026-09-01; Menù: "Autunno 2026".
- Input: piatto inserito -> `Nome: "Zucca Risotto"; Cibo Cost: 4.50; Ingredienti: riso 80gr (articolo), zucca 150gr (articolo), parmigiano 30gr (articolo), burro 20gr (articolo)`.
- Input: "Nuovo menù giornaliero per il 2026-11-23" -> `Data: 2026-11-23`; piatti speciali: "Zuppa di giornata", "Pesce del giorno", "Dolce della casa".
- Input: "Tagliatelle al Castagno" -> `Costo food: €5.20/pz`; ingredienti: castagne 100gr, farina 00 50gr, uova 1pz, burro 20gr.
