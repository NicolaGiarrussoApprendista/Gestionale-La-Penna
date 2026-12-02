# Pennaappbac Restaurant Management Suite

**ID:** sk_pBUgR06G0FJ_  
**Slug:** pennaappbac-restaurant-management-suite-17d5d9810f33  
**Descrizione:** Suite completa per la gestione di ristoranti e aziende alimentari

## Panoramica
Sistema completo per gestire ristoranti e aziende nel settore alimentare, coprendo inventario, costo del cibo, menù, produzione, marketing e finanza.

## Moduli Inclusi

1. **Food Cost Calculator** - Calcolo preciso dei costi food per ricette, prodotti semilavorati e piatti finiti
2. **Menu Manager** - Gestione di menù stagionali (autunno, primavera, estate, inverno) e menù giornalieri (carte du jour)
3. **Inventory & Procurement** - Gestione magazzino, scanning barcode, fatture di acquisto, aggiornamento automatico prezzi
4. **Production & Processes** - Flussi di produzione, controllo porzioni, efficienza operativa
5. **Marketing & Sales** - Campagne marketing, attività promozionali, analisi vendite, engagement clienti
6. **Finance & Investments** - Gestione finaziaria aziendale, budgeting, cash flow, tracciamento investimenti, report finanziari
7. **Team & Operations** - Gestione workforce, processi operativi, metriche performance, coordinamento team

## Workflow Principali

### Import Articoli
- Caricare articoli con codici, categorie e prezzi iniziali
- Support macrocategorie: wine, beverage, food, manutenzione, attrezzature, consumabili, cimeli

### Aggiornamento Prezzi Automatico
- Caricare foto delle bolle di acquisto
- L'ultimo prezzo dalla bolla più recente diventa il prezzo corrente
- Moltiplicatori per rivendita: wine ×3, beverage ×6, food ×6

### Calcolo Costi Food
- Ricette per prodotti semilavorati (tipo: semilavorato | articolo)
- Costo per porzione e costo per kg
- Allertamento ricette mancanti

### Gestione Menù
- Menù stagionali che cambiano con le stagioni
- Menù giornalieri (carte du jour) con nuove aggiunte
- Collegamento costi food ai prezzi di vendita

### Flussi di Produzione
- Esecuzione ricette con controllo porzioni
- Riduzione scorte al scansione barcode
- Monitoraggio efficienza operativa

### Reporting Finanziario
- Tracciamento ricavi e costi
- Analisi marginalità per menù e piatti
- Report investimenti e ROI

## Note Tecniche
- Tutti i prezzi in EUR
- Barcodes devono essere scansionabili e univoci
- Ricette tipo: semilavorato (ingrediente preparato) o articolo (ingrediente grezzo)
- Menù stagionali cambiano con le stagioni
- Integrazione con servizi contabili esterni consigliata

## Esempi

### Aggiunta Articolo
```yaml
- codice: WINE001
  nome: Chianti Classico
  macrocategoria: wine
  prezzo_acquisto: 15.50
  prezzo_rivendita: 46.50  # ×3 = 46.50
```

### Ricetta Salsa Cacio e Pepe
```
- 1L latte: €8.00
- 1L acqua: €1.50
- 350g pecorino romano: €12.00
- 120g burro: €5.00
- 120g farina 00: €2.00
- 1 cucchiaino pepe: €0.50
Totale: €29.00
```

### Maccheroncini Cacio e Pepe €/pz
```
- Salsa cacio pepe 100gr: €2.90
- Maccheroncini 120gr: €1.50
Totale: €4.40/pz
```