# Food Cost Excel Link

**ID:** sk_0KWhuY0G3zBu  
**Slug:** food-cost-excel-link-4074f44ae7e5  
**Descrizione:** Integrazione Excel per calcoli food cost con aggiornamenti prezzi in tempo reale da caricamento foto DDT

## Panoramica
Integrazione tra l'archivio articoli del ristorante e Excel per il calcolo food cost. Il sistema prevede aggiornamento automatico dei prezzi delle ricette in tempo reale tramite caricamento foto delle bolle di trasporto (DDT), con rinominal automatico del file basato sulla data di caricamento e sovrascrittura se la data è uguale.

## Funzionalità

### 1. Integrazione Excel-Archive
- Collegamento tra tabelle articoli Pennaapp e fogli Excel food cost
- Import automatico dati articoli (codice, nome, costo acquisto, rivendita, macrocategoria)
- Export automatico costi ricette verso Excel per calcolo piatti
- Aggiornamento bidirezionale: cambiamenti Excel riflessi nell'archivio e viceversa

### 2. Caricamento Foto DDT (Documento di Trasporto)
- Importazione foto/scansioni bolle di acquisto fornitore
- Riconoscimento OCR automatico dati (non incluso in questa skill ma interfaccia per)
- Estrazione prezzi unitari e totali dalla bolla
- Associazione automatica articoli esistenti o creazione nuovi se non presenti

### 3. Gestione File per Data di Caricamento
- **Nome file**: `DDT_YYYY-MM-DD.xlsx` (formato data ISO)
- **Regola sovrascrittura**: Se il file con quella data esiste già → sovrascrivi completamente
- **Gestione storico**: Vecchi file non cancellati ma archiviati in cartella "storico"
- **Percorso di salvataggio**: `C:\Pennaapp\DDT\` o percorso configurabile

### 4. Aggiornamento Prezzi in Tempo Reale
- Al caricamento nuovo DDT: prezzo acquisto articolo aggiornato all'ultimo prezzo bolla
- Aggiornamento automatico ricette che usano quell'articolo
- Prezzo di rivendita si aggiorna applicando moltiplicatori categoria (wine ×3, beverage ×6, food ×6)
- Notifica cambiamento prezzo a modulo Menu Manager e Point of Sale

### 5. Macrocategorie e Struttura Articoli
L'archivio articoli include queste macrocategorie con minimo 500 righe di spazio vuoto tra l'una e l'altra per facilitare aggiunte future:

**Macrocategorie (con spazio predisposto):**
1. **WINE** (vino) - spazio 500 righe vuote
2. **BEVERAGE** (bevande) - spazio 500 righe vuote  
3. **FOOD** (cibo) - spazio 500 righe vuote
4. **INTERVENTI MANUTENZIONE** - spazio 500 righe vuote
5. **ATTESSATURE** - spazio 500 righe vuote
6. **MATERIALI CONSUMO** - spazio 500 righe vuote
7. **CESpiti** - spazio 500 righe vuote

**Struttura Articolo Completa:**
- Codice articolo (univoco)
- Nome articolo
- Macrocategoria (una delle sopra)
- Sottocategorie (es. vino: rossi, bianchi, bollicine)
- Marchio
- Dipartimento riferimento
- Posizione magazzino:
  * Temperatura ambiente
  * Cellula positiva
  * Cellula negativa
- Prezzo acquisto (ultimo DDT caricato)
- Prezzo rivendita (calcolato moltiplicatori)
- Barcode
- Ingredienti collegati (per ricette)
- Data ultima modifica prezzo

### 6. Moltiplicatori per Rivendita per Macrocategoria
- **WINE**: prezzo × 3
- **BEVERAGE**: prezzo × 6
- **FOOD**: prezzo × 6
- **INTERVENTI MANUTENZIONE**: non rivenduti (costozero)
- **ATTESSATURE**: non rivenduti
- **MATERIALI CONSUMO**: non rivenduti
- **CESpiti**: non rivenduti

### 7. Funzioni Excel Automatiche
Fogli Excel generati automaticamente:

**Foglio "Dashboard"**
- KPI principali: costo medio, margine lordo, incidenza personale
- Grafici evoluzione costi mensile
- Avvisi prezzi anomali

**Foglio "Ricette"**
- Tutte le ricette piatti con costi aggiornati
- Cibo cost per porzione
- Prezzo vendita suggerito
- Margine percentuale

**Foglio "Acquisti Mese"**
- Elenco tutti DDT caricati mese in corso
- Per ciascun DDT: data, fornitore, articoli, totale
- Confronto prezzi vs mese precedente

**Foglio "Scorte Consigliate"**
- Livelli scorta suggeriti basati su storico consumi
- Punti riordino
- Valutazione scorta minima/massima

## Workflow Caricamento DDT

### Fase 1: Preparazione Caricamento
1. Scansione/foto bolla fornitore (minimo 300 DPI)
2. Salvataggio foto temporanea cartella import
3. Verifica leggibilità dati (manuale se OCR fallisce)

### Fase 2: Elaborazione Sistema
1. Lettura dati bolla (OCR o input manuale campi chiave)
2. Identificazione articoli dalla bolla:
   - Se articolo esiste già → aggiornare prezzo_acquisto
   - Se articolo nuovo → creare nuovo record archivio
3. Calcolo nuovo prezzo rivendita moltiplicatori
4. Aggiornamento file Excel corrispondente
5. Notifica cambiamento ai moduli interessati

### Fase 3: Output e Notifiche
- File Excel aggiornato salvato
- Notifica modulo Menu Manager: prezzi piatti aggiornati
- Notifica modulo Inventory: scorte e prezzi aggiornati
- Notifica modulo Finance: report costi aggiornati
- Alert se prezzo varia > 15% rispetto precedente (richiede conferma)

## Note Tecniche

### Formato File Excel Salvato
```
Nome: DDT_2026-11-23.xlsx
Percorso: C:\Pennaapp\DDT\ (o percorso configurabile)
Fogli inclusi:
  - Dati_Originali: copia esatta dati bolla caricata
  - Articoli_Aggiornati: tabella articoli con nuovi prezzi
  - Ricette_Mese: costo piatti basati su articoli aggiornati
  - Dashboard: KPI e reportistica
```

### Gestione Data Stessa Sovrascrittura
```
Scenario: Carico DDT data 2026-11-23 per la seconda volta
Azioni sistema:
1. Verifico se file DDT_2026-11-23.xlsx esiste già → SÌ
2. Backup automatico versione precedente in cartella "storico_DDT_2026-11-23_ore_minuti.xlsx"
3. Sovrascrivo nuovo file DDT_2026-11-23.xlsx con nuovi dati bolla
4. Aggiorno prezzi articoli basati sull'ultima bolla (quindi l'ultima vale)
5. Notifico: "DDT 23/11 sovrascritto: nuovo prezzo acquisto articolo X da 15.00€ a 16.50€"
```

### Spazio Vuoto 500 Righe per Macrocategoria
```
Descrizione: Ogni macrocategorie nell'archivio articoli ha riservato
           uno spazio di almeno 500 righe vuote immediatamente sottostanti
           per facilitare l'aggiunta di nuovi articoli senza dover ristrutturare
           l'intero foglio di calcolo.

Esempio struttura WINE (prime 20 righe mostrate, resto vuoto):
----------------------------------------
| Codice | Nome         | Marchio | ... |
|--------|--------------|---------|-----|
| WINE01 | Chianti Classico | Castello | ... |
| WINE02 | Barolo        | Vietti   | ... |
| WINE03 | ....          | ....     | ... |
| ...    | ....          | ....     | ... |
| WINE20 | (vuoto)      | (vuoto)  | ... |
| WINE21 | (vuoto)      | (vuoto)  | ... |
| ...    | ...           | ...      | ... |
| WINE500| (vuoto)      | (vuoto)  | ... |
----------------------------------------
Spazio vuoto garantito righe 21-500 per nuovi ingressi
```

## Integrazioni

### Integrazioni Pennaapp Ecosystem

**Con Menu Manager**: 
- Prezzi piatti sempre aggiornati basati su costi ricette correnti
- Aggiornamento automatico listini prezzi quando DDT caricati

**Con Inventory & Procurement**:
- Scorte articoli aggiornate con nuovi prezzi acquisto
- Previsione riordino basata sui nuovi costi
- Integrazione con scanning barcode punto vendita

**Con Pennaapp HR Back**:
- Costo orario personale calcolato sui nuovi costi operativi
- Budget periodo considerato variazione costi materia prima

**Con Pennaapp Finance**:
- Report costi periodici automatizzati
- Analisi marginalità per piatto mese su mese
- Previsione budget considerato variazione costi

**Con Pennaapp POS/Service**:
- Prezzi scaffale/menù sincronizzati in tempo reale
- Aggiornamento rapido senza riapertura cassa

## Note Importanti

### Limitazioni Attuali
- Richiede connessione Excel installata sul server
- OCR automatico non incluso (necessario software esterno o input manuale campi chiave)
- File Excel bloccati se aperti da altri utenti contemporaneamente
- Storico DDT conservato ma non comparabile automaticamente grafici trend (richiede manuale)

### Requisiti di Sistema
- Windows OS (file percorso configurato per Windows)
- Microsoft Excel 2016 o successive (formato .xlsx)
- Permessi di scrittura cartella DDT
- Connessione rete se archivio su cloud/servidor multipli

### Sicurezza e Backup
- Backup automatico giornaliero cartella DDT
- Versioning file: mantieni ultime 5 versioni per data sovrascritta
- Password protezione file Excel sensibili (facoltativo)
- Registro modifiche: chi ha caricato quale DDT e quando

## Esempi

### Esempio 1: Caricamento Nuovo DDT

```
CARICAMENTO: DDT fornitore "Vino Castello"
DATA CARICAMENTO: 23 Novembre 2026 (2026-11-23)

CONTENUTO BOLLA:
- 6 bottiglie Chianti Classico a 15.50€ cad
- 3 bottiglie Barolo a 42.00€ cad  
- 12 bottiglie Pinot Grigio a 12.00€ cad

AZIONI SISTEMA:
1. Legge 6 × 15.50 = 93.00€ totale
2. Articolo WINE001 "Chianti Classico" esiste già
   → Aggiorna prezzo_acquisto: 15.50€ (era 14.80€)
3. Calcolo nuovo prezzo_rivendita: 15.50 × 3 = 46.50€
4. Articolo WINE002 "Barolo" esiste già
   → Aggiorna prezzo_acquisto: 42.00€ (nuovo fornitore)
5. Calcolo nuovo prezzo_rivendita: 42.00 × 3 = 126.00€
6. Articolo WINE003 "Pinot Grigio" NON esiste
   → Crea nuovo record archivio con:
   codice: WINE003, nome: Pinot Grigio, macrocategoria: WINE
   prezzo_acquisto: 12.00€, prezzo_rivendita: 36.00€ (×3)
7. Aggiorna file Excel DDT_2026-11-23.xlsx
8. Notifica: "DDT 23/11 caricato: 3 articoli aggiornati, 1 nuovo creato"
9. Aggiorna menu: prezzi piatti Wine ora basati su nuovi costi

RISULTATO FINALE:
- 3 articoli archivio prezzi aggiornati
- 1 nuovo articolo Wine creato
- File Excel pronto per reportistica
- MenuManager: 3 piatti wine cost aggiornati automaticamente
```

### Esempio 2: Sovrascrittura Stessa Data

```
SCENARIO: Carico DDT data 23 Novembre 2026 ore 10:00
PRIMO CARICAMENTO (ore 10:00):
- Sistema crea file DDT_2026-11-23.xlsx
- Articolo WINE001 prezzo 15.00€ (da questa bolla)
- Prezo rivendita calcolato 45.00€

SECONDO CARICAMENTO: Stesso giorno 23 Novembre 2026 ore 15:00 (stesso fornitore, nuova bolla)
AZIONI SISTEMA:
1. Verifica: file DDT_2026-11-23.xlsx esistente → SÌ
2. Backup: copia precedente in storico_DDT_2026-11-23_15h00.xlsx
3. Sovrascrivi: nuovo contenuto sovrascrive file esistente
4. Aggiornamento: WINE001 nuovo prezzo 16.50€ (da nuova bolla)
   Vecchio: 15.00€ → Nuova: 16.50€ (+10%)
5. Notifica: "DDT 23/11 ORE 15:00 SOVRASCRITTO: articolo WINE001 da 15.00€ a 16.50€"
6. Aggiornamento prezzi piatti correlati

RISULTATO: L'ultima bolla caricata quel giorno vince sul prezzo.
Se nella stessa giornata ci sono multiple bolle, l'ultima in temporale vale.
```

### Esempio 3: Struttura Foglio Articoli (WINE con 500 righe spazio)

```
FOGLIO: Archivio_Articoli.xlsx
Foglio: WINE

RIGA 1:  intestazioni
| Codice | NomeArticolo | Marchio | Macrocat | ... | DataUltAgg |

RIGA 2-20: Articoli reali (esistenti)
| WINE01 | Chianti Classico | Castello | WINE | ... | 23/11/2026 |

RIGA 21-500: SPAZIO VUOTO (garantito per nuovi articoli)
| (vuoto) | (vuoto) | (vuoto) | (vuoto) | ... | (vuoto) |
| (vuoto) | (vuoto) | (vuoto) | (vuoto) | ... | (vuoto) |
| ...                                                        | ... | ... | ... | ... | ... |
| (vuoto) | (vuoto) | (vuoto) | (vuoto) | ... | (vuoto) |

RIGA 501: Inizio nuova sezione o continuazione
| (vuoto) | ... (se struttura continua oltre 500 righe) |
```

## Best Practice

1. **Caricamento costante**: Caricare DDT almeno settimanalmente per prezzi sempre aggiornati
2. **Verifica OCR**: Controllare sempre 2 campi chiave (codice articolo e prezzo) dopo caricamento automatico
3. **Backup manuale**: Mantenere copia backup settimanale cartella DDT fuori dal percorso automatico
4. **Formazione staff**: Chi carica DDT deve sapere regola sovrascrittura data-stessa
5. **Aggiornamento menù**: Verificare dopo ciascun caricamento che menu/prezzi siano corretti

## Roadmap Futura

- Integrazione OCR intelligente (riconoscimento automatico bolle completa)
- App mobile per caricamento DDT in campo (fornitori esterni)
- Integrazione con servizi contabili (Sage, QuickBooks) esport automatico
- Analisi predittiva prezzi basati su storico DDT multi-anno
- Integrazione con blockchain tracciamento provenienza ingredienti pregio