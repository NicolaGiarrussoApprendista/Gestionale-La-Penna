# Menu Seasonal Creator

**ID:** sk_d2bWIJxGaXo7  
**Slug:** menu-seasonal-creator-e9fda5fd48fa  
**Descrizione:** Crea menù stagionali stampabili per osterie/ristoranti

## Panoramica
Genera menù stagionali stampabili completi per osterie e ristoranti, includendo tutte le sezioni necessarie: copertina, cucina, pizzeria, liste vini (bianche e bollicine/rosse), bar, serate speciali e informazioni allergeni.

## Funzionalità

### 1. Struttura Menù Stagionale Completa
Ogni menù stagionale include le seguenti sezioni:

**Copertina**
- Titolo stagione (es. "Autunno 2026")
- Logo o grafica coordinata
- Periodo di validità
- Eventi speciali stagionali

**Sezione Cucina**
- Antipasti
- Primi piatti
- Secondi piatti
- Contorni
- Dolci
- Cibo cost e prezzo di vendita per ciascun piatto

**Sezione Pizzeria** (per osterie con forno a legna/pizza)
- Pizza classiche (Margherita, Marinara, etc.)
- Pizza gourmet (stagionali, creative)
- Pizza al metro / porzioni
- Tempistiche cottura
- Costo ingredienti vs prezzo

**Liste Vini**
- **Vini Bianchi e Bollicine**
  * Etichette locali
  * Etichette nazionali importanti
  * Etichette internazionali
  * Per aperitivo
  * Per pesce
  * Per dolce
- **Vini Rossi**
  * Leggeri e giovani
  * Corposi e strutturati
  * Da meditazione
  * Abbino carni
  * Abbino formaggi

**Sezione Bar**
- Cocktail signature
- Soft drink e analcolici
- Caffetteria
- Bibite
- Orari servizio bar

**Serate Speciali**
- Temi della serata
- Menù dedicati
- Promozioni legate
- Data prossima serata

**Allergeni**
- Tabella allergeni per piatto
- Indicazioni cross-contaminazione
- Personale addestrato
- Informazioni per celiaci

### 2. Generazione Automatica
- Template grafico coerente branding Pennaapp
- Integrazione costi food dal Food Cost Calculator
- Prezzi di vendita basati su margini desiderati
- Aggiornamento automatico quando stagioni cambiano

### 3. Personalizzazioni
- Scelta palette colori per stagione
- Font diversi per ciascuna sezione
- Inserzione logo personalizzato
- Aggiunta note speciali o promozioni

## Workflow di Creazione

### Fase 1: Input Stagione
```
stagione: "Autunno 2026"
data_inizio: "2026-09-01"
data_fine: "2026-11-30"
tema_colore: "caldo/arancione"
font_principal: "Inter Bold"
font_secondario: "Inter Regular"
```

### Fase 2: Popolazione Sezioni
- Importare ricette e costi dal Food Cost Calculator
- Caricare liste vini dal Wine Cellar Manager
- Inserire descrizioni piatti dal Menu Manager
- Caricare informazioni allergeni

### Fase 3: Impaginazione Automatica
- Applicazione template styling stagione
- Generazione PDF per stampa
- Creazione versione digitale (HTML/QR code)
- Anteprima su schermo

### Fase 4: Output e Distribuzione
- Download PDF stampabile A4/A5
- Pubblicazione su tablet/menù digitale
- Stampa fisica per tavoli
- Condivisione via email/WA per eventi

## Note Tecniche

### Formato Dati Input
```json
{
  "stagione": "stringa",
  "piatti": [
    {
      "nome": "stringa",
      "sezione": "cucina|pizzeria|antipasto|etc.",
      "cibo_cost": "numero",
      "prezzo_ven": "numero",
      "ingredienti": ["stringa"],
      "allergeni": ["stringa"]
    }
  ],
  "lista_vini": {
    "bianche": ["etichetta1", "etichetta2"],
    "bollicine": ["etichetta3"],
    "rosse": ["etichetta4", "etichetta5"]
  },
  "allergeni": {
    "piatto_id": ["gluten", "nuts", "etc."]
  }
}
```

### Aggiornamento Automatico Stagioni
- Cambio stagione attivabile manualmente o su data prefissata
- Vecchio menù archiviato storicamente
- Nuovo menù generato in base template stagione corrente
- Mantenimento storia menù passati per analisi performance

### Integrazioni Consigliate
- Food Cost Calculator: prezzi piatti sempre aggiornati
- Wine Cellar Manager: liste vini dettagliate
- Menu Manager: piatti già definiti e costati
- POS system: prezzi sincronizzati
- Ink/Stampa: formati output supportati

## Esempi

### Template Menù Autunno 2026 (Bozza Struttura)

```
========================================
          MENU AUTUNNO 2026
         1 Settembre - 30 Novembre
========================================

ANTIPASTI
~~~~~~~~~~
1. Cruditè di stagione... € 8,00
2. Zucca glassata... € 9,50

Primi Piatti
~~~~~~~~~~~~
1. Risotto alla zucca... € 12,00
2. Tagliatelle al tartufo... € 14,50

Secondi Piatti
~~~~~~~~~~~~~~
1. Filetto al forno... € 22,00
2. Brasato di vitello... € 18,50

Contorni
~~~~~~~~~~
1. Patate al forno... € 5,00
2. Verdure grigliate... € 6,00

Dolci
~~~~~~~
1. Tiramisù di stagione... € 7,00
2. Crostata di mele... € 6,50

----------------------------------------
         LISTE VINI
----------------------------------------

VINI BIANCHI E BOLLICINE
-----------------------
1. "Ferrari Trentodoc"... € 9,00 / bottiglia
2. "Pinot Grigio delle... € 7,50
3. "Vermentino Sardegna"... € 8,00

VINI ROSSI
----------
1. "Chianti Classico"... € 8,50
2. "Barolo Riserva"... € 25,00
3. "Nero d'Avola"... € 7,00

----------------------------------------
          BAR E SERVIZI
----------------------------------------

Cocktail della Casa:
- Old Fashioned... € 10,00
- Negroni... € 9,50

----------------------------------------
         ALLERGENI
----------------------------------------

Nota: Alcuni piatti possono contenere:
- Glutine (indicati con *)
- Crostacei
- Frutta a guscio
- Latte

Staff disponibile per domande su ingredienti.
```

### Impostazione Lista Vini Bianchi

```
1. "Ferrari Trentodoc Brut" - Metodo Classico Trentino
   - Tipologia: Spumante metodo classico
   - Gradazione: 12.5%
   - Temperatura servizio: 6-8°C
   - Note degustazione: "Perlage fine, note di mela verde..."
   
2. "Gavi di Gavi DOCG" - Piemonte
   - Tipologia: Bianco fermo
   - Gradazione: 12.0%
   - Temperatura servizio: 10-12°C
   - Note degustazione: "Fresco, minerale, note di..."
   
3. "Vermentino DOC" - Sardegna
   - Tipologia: Bianco fermo
   - Gradazione: 13.0%
   - Temperatura servizio: 10-12°C
   - Note degustazione: "Aromatico, salmastro, corpo..."
```

## Flussi di Aggiornamento Stagionale

### Cambio Stagionale Automatico (es. 1 Settembre)
1. Archiviare menù stagione precedente in "Storico Menù"
2. Generare nuovo menù stagione corrente da template
3. Aggiornare costi food dai moduli attivi
4. Pubblicare nuovo menù su tutti canali (stampa, digitale)
5. Formazione personale su nuovi articoli/change

### Modifiche In-Stream (Durante Stagione)
- Aggiunta piatti temporanei "del giorno"
- Rimozione piatti terminata stagione ingredienti
- Ajuste prezzi basati variazione costo ingredienti
- Aggiornamento liste vini con nuove annate

## Best Practice

1. Mantenere coerenza visiva tra tutte le stagioni
2. Testare prezzi con test A/B su piccoli gruppi clienti
3. Raccogliere feedback sui piatti nuovi/rimossi
4. Analizzare performance stagionali anno su anno
5. Mantenere storico menù per 2-3 anni minimo per analisi

## Output Consigliati

- PDF A4 fronte/retro per stampa tavoli
- File digitale HTML5 per menù su tablet
- Versioni QR code per menù smartphone
- File Excel per cucina (preparazione/gestione scorte)