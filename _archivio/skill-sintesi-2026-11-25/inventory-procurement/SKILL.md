---
name: inventory-procurement
description: Gestisce magazzino, scansione barcode, bolle di acquisto con estrazione prezzi OCR, prezzi di rivendita per moltiplicatore e fornitori per aziende alimentari. Usala quando l'utente carica articoli, scansiona barcode, registra una bolla o fattura, chiede alert scorte, suggerimenti di riordino o report fornitori.
---

# Inventory & Procurement

Obiettivo: gestire inventario e approvvigionamento di aziende alimentari e ristorative, dalla scansione barcode all'aggiornamento automatico dei prezzi dalle bolle di acquisto.

## Procedura

1. **Importa gli articoli.** Carica il nuovo inventario con `codice` univoco, `nome`, `macrocategoria`, `marca`, `dipartimenti` (array), `posizioni` (`temperatura_ambiente`, `cella_positiva`, `cella_negativa`), `prezzo_acquisto`, `barcode` univoco e `ingredienti_collegati` (array).
2. **Assegna le macrocategorie.** Classifica ogni articolo tra wine, beverage, food, manutenzione, attrezzature, consumabili, cimeli e registra marca, dipartimenti e posizione di temperatura.
3. **Scansiona i barcode.** Identifica l'articolo tramite barcode, riduci le scorte al momento della scansione, aggiorna lo stato di disponibilità e, se è arrivata una nuova bolla, aggiorna l'ultimo prezzo.
4. **Carica le bolle di acquisto.** Acquisci foto di ricevute/fatture, estrai automaticamente i prezzi dall'immagine tramite OCR (servizio OCR esterno consigliato) e registra `data`, `fornitore` e articoli con `codice`, `quantita`, `prezzo_unitario`, `importo_totale`.
5. **Aggiorna i prezzi.** Usa l'ultimo prezzo della bolla più recente come prezzo corrente; se una bolla contiene prezzi multipli, prendi l'ultimo prezzo listato; calcola `prezzo_rivendita` applicando i moltiplicatori di categoria: Wine ×3, Beverage ×6, Food ×6, altre categorie non rivendibili.
6. **Controlla le scorte.** Genera alert per scorte basse e suggerimenti di riordino.
7. **Traccia i fornitori.** Mantieni l'elenco dei fornitori attivi, la cronologia acquisti per articolo e i termini di pagamento; produci report acquisti per fornitore, articolo e periodo.
8. **Sincronizza i moduli collegati.** Fornisci costi ingredienti aggiornati a Food Cost Calculator, disponibilità ingredienti nei menù a Menu Manager e spese fornitori a Finance; supporta scanner barcode hardware e app mobili.

## Regole

- Tutti i prezzi sono in EUR.
- I barcode devono essere univoci e scansionabili.
- Applica i moltiplicatori solo in base alla macrocategoria: wine ×3, beverage ×6, food ×6; manutenzione, attrezzature, consumabili e cimeli non sono rivendibili.
- Il prezzo corrente è sempre quello della bolla più recente; in caso di più prezzi in una bolla, prevale l'ultimo listato.
- Usa l'OCR per leggere le foto delle bolle, con servizio esterno consigliato.
- Collega gli ingredienti rilevanti in `ingredienti_collegati` per alimentare Food Cost Calculator.

## Esempi

- Input: nuovo articolo WINE002 "Barbera d'Asti", Vietti, cella_positiva, prezzo_acquisto 18.00, barcode "2345678901234". Output: articolo importato in macrocategoria wine con prezzo rivendita calcolato.
- Input: scansione "1234567890123" in cucina. Output: scorta di Chianti Classico ridotta di 1 bottiglia e ultimo acquisto aggiornato se è presente una nuova bolla.
- Input: foto bolla con 6 bottiglie Chianti Classico a 15.50€ cada, totale 93.00€. Output: prezzo acquisto wine aggiornato a 15.50€ e prezzo rivendita automatico 46.50€ (15.50 × 3).
- Input: articolo FOD045 Pecorino Romano, food, cella_negativa, prezzo_acquisto 12.00€/kg, barcode "9876543210987", `ingredienti_collegati: ["ricetta_cacio_pepe"]`. Output: prezzo rivendita 72.00€/kg (12.00 × 6).
