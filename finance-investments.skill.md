# Finance & Investments

**ID:** sk_cZOc2WX3UfTc  
**Slug:** finance-investments-50deac30754d  
**Descrizione:** Gestione finanziaria e investimenti per aziende alimentari

## Panoramica
Gestione finaziaria aziendale, budgeting, cash flow, tracciamento investimenti e report finanziari per ristoranti e aziende del settore alimentare.

## Funzionalità

### Gestione Budget
- Creazione budget mensile/annuale per ristorante
- Monitoraggio spese vs budget pianificato
- Variance analysis (scostamenti budget vs reale)
- RIPianificazione budget basata su tendenze

### Cash Flow Management
- Monitoraggio cassa in entrata (incassi, pagamenti incassi clienti)
- Monitoraggio cassa in uscita (fornitori, stipendi, costi fissi)
- Previsione cassa futura (next 30/60/90 giorni)
- Allertamento cash flow negativo

### Report Finanziari
- Rendiconto economico (P&L) per periodo (giornaliero, settimanale, mensile)
- Rendiconto della situazione patrimoniale
- Analisi marginalità per menù, piatti, categorie
- Report ROI per campagne marketing

### Tracciamento Investimenti
- Registrazione nuovi investimenti (attrezzature, ristrutturazioni, software)
- Calcolo deprezzamento attrezzature
- ROI (Return on Investment) per ciascun investimento
- Payback period analysis

### Controllo Costi
- Analisi costi fissi (affitto, stipendi, utilities)
- Analisi costi variabili (materie prime, ingredienti, pack)
- Analisi costi per menù/stagione
- Identificazione opportunità risparmio

### Integrazione con Altri Moduli
- Costi food automatici da Food Cost Calculator
- Ricavi da POS system integrato
- Spese fornitori da Inventory & Procurement
- Dati menù da Menu Manager

## Struttura Dati

### Formato Budget Mensile
```yaml
budget_mensile:
  mese: stringa (es. "novembre 2026")
  anno: numero (es. 2026)
  ricavi_obbiettivo: numero
  costi_fissi_obbiettivo: numero
  costi_variabili_obbiettivo: numero
  profitto_obbiettivo: numero
  
  ricavi_reali: numero (opzionale)
  costi_fissi_reali: numero (opzionale)
  costi_variabili_reali: numero (opzionale)
  profitto_reale: numero (opzionale)
  
  variance_ricavi: numero (percentuale)
  variance_costi_fissi: numero (percentuale)
  variance_costi_variabili: numero (percentuale)
  variance_profitto: numero (percentuale)
```

### Esempio Budget Novembre 2026
```
- mese: "novembre"
- anno: 2026
- ricavi_obbiettivo: 25.000€
- costi_fissi_obbiettivo: 8.000€ (affitto 3.000€, stipendi 4.000€, utilities 1.000€)
- costi_variabili_obbiettivo: 10.000€ (food 6.000€, beverage 2.000€, wine 2.000€)
- profitto_obbiettivo: 7.000€

- ricavi_reali: 23.500€  # sotto budget -5.8%
- costi_fissi_reali: 8.200€  # sopra budget +2.5%
- costi_variabili_reali: 9.500€  # sotto budget -5.0%
- profitto_reale: 5.800€  # sotto budget -17.1%

- variance_ricavi: -5.8%
- variance_costi_fissi: +2.5%
- variance_costi_variabili: -5.0%
- variance_profitto: -17.1%
```

### Formato Investimento
```yaml
investimento:
  nome: stringa (es. "Nuovo POS System")
  categoria: 'attrezzatura' | 'ristrutturazione' | 'software' | 'automobile' | 'altro'
  data_acquisto: date
  importo: numero
  vita_utilizzabile: numero (anni)
  valore_residuo: numero (opzionale, importo stimato fine vita)
  categoria_resa: numero (ROI percentuale annuo, opzionale)
  
  calcoli:
    deprezzamento_annuo: numero (importo/anni)
    valore_attuale: numero (importo - deprezzamento_annuo * anni_passati)
    payback_period: numero (mesi per recuperare investimento tramite risparmio/guadagno)
    totale_guadagnato: numero (fino a data corrente)
```

### Esempio Investimento "Nuovo POS System"
```
- nome: "Nuovo POS System"
- categoria: "software"
- data_acquisto: "2026-06-01"
- importo: 3.500€
- vita_utilizzabile: 5 anni
- categoria_resa: 15  # 15% ROI annuo stimato
- calcoli:
  - deprezzamento_annuo: 700€ (3.500/5)
  - valore_attuale: 2.100€ (se 1 anno passato: 3.500 - 700 = 2.800... sistema calcola correttamente)
  - payback_period: 8 mesi (se risparmia 500€/mese sui vecchi processi)
  - totale_guadagnato: 1.200€ ( ROI generato da giugno 2026)
```

### Formato Report P&L Mensile
```yaml
p&l_mensile:
  mese: stringa
  anno: numero
  ricavi_totali: numero
  costo_merce_venta (CMV): numero  # costo cibo + beverage + wine venduti
  lordo_guadagno: numero (ricavi - CMV)
  spese_operativo: numero
  utile_pre_ritorno: numero (lordo_guadagno - spese_operativo)
  imposte: numero (opzionale)
  utile_netto: numero (utile_pre_ritorno - imposte)
```

## Workflow

1. **Setup Iniziale** - Importare dati storici primi mesi/anni
2. **Registra Ricavi** - Ingresso dai POS, eventi speciali, catering
3. **Registra Costi** - Automatico da modulo Inventory (merce), stipendi, affitti, utilities
4. **Genera Report** - P&L, Cash Flow, ROI Investimenti
5. **Analisi Variance** - Scostamenti budget vs reale, cause identificate
6. **Aggiorna Pianificazione** - Modifiche budget/spese basate su analisi
7. **Report per Stakeholder** - Report mensili per ownership/partners

## Note Tecniche
- Tutti i valori in EUR
- Sistema supporta valute multiple per aziende con clientela internazionale
- Integrazione automatica con altri moduli (costi food, ricavi POS)
- Supporto multi-entity per gruppi di ristoranti/aziende
- Allertamento automatico soglie (es. budget sforato >10%, cash flow <0 per 3 giorni consecutivi)

## Integrazioni
- Si integra con POS system per dati ricavi automatici
- Si integra con Inventory & Procurement per costi merce in tempo reale
- Si integra con Food Cost Calculator per costi ingredienti aggiornati
- Si integra con Marketing per ROI campagne
- Compatibile con software contabili (QuickBooks, Xero) per import/export
- Banking API per importazioni estratto conto automatiche

## Esempi

### Registrazione Giornata Incassi
```
Data: 2026-11-23
Ristorante: "Pennaappbac Principal"
Canali:
  - incassi tavola: 4.200€ (80 coperti)
  - incassi takeaway: 800€ (40 ordini)
  - incassi catering: 0€ (nessun evento)
  - totale_giornaliero: 5.000€

Registrato in sistema → Aggiorna cash flow → Report P&L mensile aggiornato
```

### Analisi Costi Variabili (Settimana)
```
Settimana: 17-23 nov 2026
Costo merce vendita (CMV):
  - food: 3.500€ (costo ingredienti da Inventory)
  - beverage: 1.200€
  - wine: 900€
  - totale CMV: 5.600€

Ricavi totali: 12.500€
Lordo guadagno: 6.900€ (5.600 sotto CMV)
Spese operative: 3.200€ (affitto 2.500€, stipendi 500€, utilities 200€)
Utile netto: 3.700€ (29.6% margine lordo)
```

### Report Investimento "Nuovi Forni"
```
- nome: "Forni Industriali Efficient"
- categoria: "attrezzatura"
- data_acquisto: "2026-03-15"
- importo: 15.000€
- vita_utilizzabile: 10 anni
- risparmio_mensile_gas: 200€
- payback_period: 75 mesi (6 anni e 3 mesi per recupero investimento)
- totale_risparmiato_fino_oggi: 2.400€ (12 mesi × 200€)
- deprezzamento_annuo: 1.500€ (15.000/10)
```