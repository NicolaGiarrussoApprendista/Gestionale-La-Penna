---
name: pennaappbac-restaurant-suite
description: Suite completa per la gestione di ristoranti e aziende alimentari: food cost, menù, inventario, produzione, marketing e finanza. Usala quando servono costi ricette, prezzi di rivendita, carte du jour, scorte o report finanziari.
---

# Pennaappbac Restaurant Management Suite

Obiettivo: gestire in modo integrato inventario, costo del cibo, menù, produzione, marketing e finanza di ristoranti e aziende alimentari.

## Procedura

1. **Attiva i moduli necessari.**
   - Food Cost Calculator: calcolo preciso dei costi food per ricette, prodotti semilavorati e piatti finiti.
   - Menu Manager: menù stagionali (autunno, primavera, estate, inverno) e menù giornalieri (carte du jour).
   - Inventory & Procurement: magazzino, scanning barcode, fatture di acquisto, aggiornamento prezzi.
   - Production & Processes: flussi di produzione, controllo porzioni, efficienza operativa.
   - Marketing & Sales: campagne marketing, promozioni, analisi vendite, engagement clienti.
   - Finance & Investments: gestione finanziaria aziendale, budgeting, cash flow, investimenti, report finanziari.
   - Team & Operations: workforce, processi operativi, metriche performance, coordinamento team.
2. **Importa gli articoli.**
   - Carica articoli con codici, categorie e prezzi iniziali.
   - Usa le macrocategorie: wine, beverage, food, manutenzione, attrezzature, consumabili, cimeli.
3. **Aggiorna i prezzi automaticamente dalle bolle.**
   - Carica le foto delle bolle di acquisto.
   - Prendi l'ultimo prezzo dalla bolla più recente come prezzo corrente.
   - Applica i moltiplicatori per rivendita: wine ×3, beverage ×6, food ×6.
4. **Calcola i costi food.**
   - Crea ricette per prodotti semilavorati con tipo `semilavorato` (ingrediente preparato) o `articolo` (ingrediente grezzo).
   - Calcola costo per porzione e costo per kg.
   - Genera allertamento per le ricette mancanti.
5. **Gestisci i menù.**
   - Crea menù stagionali che cambiano con le stagioni e menù giornalieri (carte du jour) con nuove aggiunte.
   - Collega i costi food ai prezzi di vendita.
6. **Esegui i flussi di produzione.**
   - Esegui le ricette con controllo porzioni.
   - Riduci le scorte alla scansione barcode.
   - Monitora l'efficienza operativa.
7. **Genera il reporting finanziario.**
   - Traccia ricavi e costi.
   - Analizza la marginalità per menù e piatti.
   - Produce report investimenti e ROI.

## Regole

- Tutti i prezzi in EUR.
- I barcode devono essere scansionabili e univoci.
- Ogni ricetta ha tipo `semilavorato` o `articolo`.
- I menù stagionali cambiano con le stagioni; tieni separati i menù giornalieri.
- Integrazione con servizi contabili esterni consigliata.

## Esempi

- Articolo: codice WINE001, nome "Chianti Classico", macrocategoria wine, prezzo_acquisto 15.50, prezzo_rivendita 46.50 (×3 = 46.50).
- Ricetta Salsa Cacio e Pepe: 1L latte €8.00, 1L acqua €1.50, 350g pecorino romano €12.00, 120g burro €5.00, 120g farina 00 €2.00, 1 cucchiaino pepe €0.50 -> totale €29.00.
- Maccheroncini Cacio e Pepe €/pz: salsa cacio pepe 100gr €2.90 + maccheroncini 120gr €1.50 -> €4.40/pz.
