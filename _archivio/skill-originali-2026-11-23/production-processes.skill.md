# Production & Processes

**ID:** sk_wdwMyQDt4aNp  
**Slug:** production-processes-2092b545f800  
**Descrizione:** Processi produttivi e gestione operativa

## Panoramica
Gestione workflow produttivi, controllo porzioni, efficienza operativa e coordinamento tra cucina e magazzino per aziende alimentari e ristorative.

## Funzionalità

### Esecuzione Ricette
- Avvio ricette dal Food Cost Calculator
- Controllo ingredienti necessari vs disponibilità
- Riduzione automatica scorne al completamento
- Monitoraggio tempo esecuzione

### Controllo Porzioni
- Porzioni standard per ciascun piatto
- Variazioni porzioni (porzione grande, piccola, bambino)
- Monitoraggio scostamento costo porzione vs costo atteso

### Flusso Operativo Cucina
- Ordine servizio → cucina → uscita piatto
- Track time each stage (order → ready → served)
- Alert ritardi o problemi produzione

### Gestione Scarti
- Registrazione scarti produzione
- Cause scarti (scadenza, errore preparazione, resto)
- Analisi percentuale scarti su totale produzione

### Coordinamento Sala & Cucina
- Stati piatti: in preparazione, pronto, servito
- Comunicazione modifiche ordini
- Gestione richieste speciali clienti

## Struttura Dati

### Formato Esecuzione Ricetta
```yaml
esecuzione_ricetta:
  ricetta_id: stringa
  stato: 'in_preparazione' | 'pronto' | 'servito' | 'scartato'
  tempo_inizio: timestamp
  tempo_fine: timestamp (opzionale)
  ingredienti_usati: []
    - ingrediente_id: stringa
      quantita_usata: numero
  piatto_destinazione: stringa (es. "tavolo_5")
```

### Esempio Esecuzione "Maccheroncini Cacio e Pepe"
```
- ricetta_id: "rec_001"
- stato: "pronto"
- tempo_inizio: "2026-11-23T19:00:00"
- ingredienti_usati:
  - ingrediente_id: "salsa_cacio_pepe"
    quantita_usata: 100
  - ingrediente_id: "maccheroncini"
    quantita_usata: 120
- piatto_destinazione: "tavolo_12"
```

### Formato Controllo Porzioni
```yaml
porzione:
  piatto_id: stringa
  porzione_std: numero (es. 120gr)
  quantita_servita: numero
  scostamento: numero (percentuale)
  costo_std: numero
  costo_reale: numero
```

### Formato Gestione Scarti
```yaml
scarto:
  ricetta_id: stringa
  ingrediente_id: stringa
  quantita_scartata: numero
  causa: 'scadenza' | 'errore_preparazione' | 'resto' | 'altro'
  data: date
  note: stringa (opzionale)
```

## Workflow

1. **Avvia Produzione** - Selezionare ricetta/piatto da produrre
2. **Verifica Ingredienti** - Sistema controlla disponibilità magazzino
3. **Esecuzione Cucina** - Cooking team segue ricetta passo-passo
4. **Riduzione Scorte** - Al completamento, scorte magazzino aggiornate automaticamente
5. **Controllo Qualità** - Ispezione piatto prima uscita
6. **Registrazione Scarti** - Se presente, registrare scarto con causa
7. **Stato Finale** - Piatto marcato come "servito" o "scartato"

## Note Tecniche
- Tutti i tempi in formato orario (HH:MM:SS o timestamp)
- Sistema calcola automatico costo reale vs costo standard per piatto
- Percentuale scarti target giornaliera/mensile configurabile
- Integrazione con sistemi POS per ordini in arrivo
- Supporta ricette complesse con più fasi di preparazione

## Integrazioni
- Si integra con Food Cost Calculator per costi ingredienti in tempo reale
- Si integra con Inventory & Procurement per aggiornamento scorte automatico
- Si collega con Menu Manager per disponibilità menù attivi
- Compatibile con sistemi POS (Point of Sale) ristorativi
- App mobile per coordinamento cucina

## Esempi

### Avvia Piatto Serata
```
Piatto: "Maccheroncini Cacio e Pepe"
Ricetta: "rec_001"
Verifica ingredienti:
  - salsa cacio pepe: disponibile 500gr ✓
  - maccheroncini: disponibile 2kg ✓
Avvia produzione → Tempo stimato: 15 minuti
```

### Registrazione Scarto
```
Piatto: "Risotto alla Zucca"
Ingrediente scartato: "zucca" 50gr
Causa: "errore_preparazione" (riso non cotto a dovere)
Note: "Ripristinare cottura, scarto 50gr su 200gr previsti"
```

### Controllo Porzioni
```
Piatto: "Zucca Risotto"
Porzione standard: 250gr
Quantità servita: 240gr
Scostamento: -4% (sotto porzione standard)
Costo standard: €4.50/pz
Costo reale: €4.32/pz (risparmio 4%)
```

### Flussore Serata Service
```
19:00 - Ordine arrivato in cucina
19:15 - Piatti in preparazione
19:30 - Primo piatto pronto
19:45 - Tutti i piatti serviti ai tavoli
19:50 - Cleanup cucina, preparazione prossima serata
```