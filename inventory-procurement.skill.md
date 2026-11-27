# Inventory & Procurement

**ID:** sk_zn04NhCsmmgL  
**Slug:** inventory-procurement-d897682873ac  
**Descrizione:** Gestione inventario e approvvigionamento

## Panoramica
Gestione magazzino, scanning barcode, fatture di acquisto e aggiornamento automatico prezzi per aziende alimentari e ristorative.

## Funzionalità

### Gestione Archivio Articoli
- Caricamento articoli con codici univoci
- Macrocategorie: wine, beverage, food, manutenzione, attrezzature, consumabili, cimeli
- Dettagli per ciascun articolo: marca, dipartimenti, posizione (temperatura), barcode

### Scansione Barcode
- Riduzione scorte al momento scansione
- Identificazione articolo tramite barcode
- Aggiornamento stato disponibilità

### Aggiornamento Prezzi Automatico
- Caricamento foto bolle di acquisto (ricevute, fatture)
- Estrazione prezzi automatici dall'immagine (OCR support)
- Ultimo prezzo dalla bolla più recente diventa prezzo corrente
- Moltiplicatori per rivendita per categoria:
  - Wine: ×3
  - Beverage: ×6
  - Food: ×6
  - Altre categorie: non rivendibili

### Tracciamento Fornitori
- Elenco fornitori attivi
- Cronologia acquisti per articolo
- Termini di pagamento

## Struttura Dati

### Formato Articolo
```yaml
articolo:
  codice: stringa (es. "WINE001")
  nome: stringa (es. "Chianti Classico")
  macrocategoria: stringa (wine, beverage, food, etc.)
  marca: stringa
  dipartimenti: [] (array dipartimenti)
  posizioni:
    temperatura_ambiente: boolean
    cella_positiva: boolean
    cella_negativa: boolean
  prezzo_acquisto: numero
  prezzo_rivendita: numero (calcolato coi moltiplicatori)
  barcode: stringa (univoco)
  ingredienti_collegati: [] (array ingredienti correlati)
```

### Esempio Articolo Wine
```
- codice: WINE001
  nome: Chianti Classico
  macrocategoria: wine
  marca: Castello di Ama
  temperatura: cella_positiva
  prezzo_acquisto: 15.50
  prezzo_rivendita: 46.50  # 15.50 × 3 = 46.50
  barcode: "1234567890123"
  ingredienti_collegati: []
```

### Esempio Articolo Food
```
- codice: FOD045
  nome: Pecorino Romano
  macrocategoria: food
  marca: Caseificio Sociale
  temperatura: cella_negativa
  prezzo_acquisto: 12.00/kg
  prezzo_rivendita: 72.00/kg  # 12.00 × 6 = 72.00
  barcode: "9876543210987"
  ingredienti_collegati: ["ricetta_cacio_pepe"]
```

### Formato Bollina Acquisto
```yaml
bolletta:
  data: date
  fornitore: stringa
  articoli: []
    - codice: stringa
      quantita: numero
      prezzo_unitario: numero
      importo_totale: numero
```

## Workflow

1. **Import Articoli** - Caricare nuovo inventario con codici e categorie
2. **Scan Barcode** - Ridurre scorte al scansione, aggiornare ultimi prezzo se nuova bolla
3. **Carica Bollette** - Foto ricevute/fatture → estrazione automatica prezzi
4. **Aggiornamento Prezzi** - Sistema applica moltiplicatori per prezzo rivendita
5. **Controllo Scorte** - Alert scorte basse, suggerimenti riordino
6. **Report Fornitori** - Analisi acquisti per fornitore, articolo, periodo

## Note Tecniche
- Tutti i prezzi in EUR
- Barcodes devono essere scansionabili e univoci
- Sistema automaticamente distingue categorie per moltiplicatori rivendita
- Se bolla ha prezzi multipli → prende l'ultimo prezolo listato
- Integrazione con servizi OCR esterni consigliata per lettura foto bollette

## Integrazioni
- Si integra con Food Cost Calculator per costi ingredienti aggiornati
- Si integra con Menu Manager per disponibilità ingredienti nei menù
- Si collega con Finance per report spese fornitori
- Compatibile con scanner barcode hardware e app mobili

## Esempi

### Import Nuovo Articolo
```
- codice: WINE002
  nome: Barbera d'Asti
  macrocategoria: wine
  marca: Vietti
  temperatura: cella_positiva
  prezzo_acquisto: 18.00
  barcode: "2345678901234"
```

### Scansione Barcode in Cucina
```
Scan: "1234567890123" → 
- Riduce scorta di Chianti Classico di 1 bottiglia
- Aggiorna ultimo acquisto se nuova bolla caricata
```

### Caricamento Bolla Acquisto
```
Foto bolla → Sistema estrae:
- 6 bottiglie Chianti Classico a 15.50€/cada
- Totale: 93.00€
- Aggiorna prezzo acquisto wine a 15.50€
- Prezzo rivendita automatico: 46.50€
```