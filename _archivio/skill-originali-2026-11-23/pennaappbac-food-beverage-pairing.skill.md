# Food & Beverage Pairing

**ID:** sk_U_cXAFZctGwF  
**Slug:** food-beverage-pairing-f2b4612e45c8  
**Descrizione:** Crea abbinamenti food and beverage per briefing pre-servizio sala cucina

## Panoramica
Sistema di abbinamenti cibo-vino e cibo-bevanda per briefing pre-servizio giornaliero tra sala e cucina. Include schede tecniche, vino del giorno e economia token per premiare il personale.

## Funzionalità

### 1. Abbinamenti Food & Beverage per Piatto
Ogni piatto del menù ha abbinamenti suggeriti:

**Abbinamenti per Categoria Piatto**

**Antipasti**
- Vino: Bianco fresco e aromatico (Pinot Grigio, Vermentino)
- Beer: Lager leggere
- Cocktail: Aperitivi (Spritz, Negroni)

**Primi Piatti**
- Vino: Bianco strutturato (Chardonnay, Fiano) per cremosi; Rosso leggero (Chianti) per sughi di pomodoro
- Beer: Ale medie
- Cocktail: Analcolici fruttati

**Secondi Piatti**
- Vino: Rosso corposo (Sangiovese, Nebbiolo, Cabernet)
- Beer: Stout o Brown Ale per carni rosse
- Cocktail: Whiskey-based per carni alla griglia

**Secondi di Pesce**
- Vino: Bianco aromatico (Vermentino, Sauvignon) o Rosato
- Beer: Pilsner leggere
- Cocktail: Gin-based

**Dolci**
- Vino: Dolce (Moscato, Passito) o Vin Santo
- Beer: Beer da dessert
- Cocktail: Limoncello, Limoncello-based

### 2. Vino del Giorno
Selezione giornaliera di vino da offrire in sala:
- **Vino Bianco del Giorno**: 1 bottiglia consigliata
- **Vino Rosso del Giorno**: 1 bottiglia consigliata  
- **Vino Rosato del Giorno**: 1 bottiglia consigliata
- **Bollicine del Giorno**: 1 spumante/Metodo Classico

Caratteristiche per ciascuna:
- Etichetta e cantina
- Annata
- Gradazione alcolica
- Note degustazione
- Piatti consigliati abbinamento
- Prezzo al pubblico
- Quantità disponibile scorta

### 3. Token Economy per Sala
Sistema di token per premiare personale di sala:
- **Token per Abbinamento Corretto**: 1 token per piatto suggerito e venduto con abbinamento giusto
- **Token per Vendita Consigliata**: 1 token per bottiglia/vino consigliato al tavolo
- **Token per Feedback Positivo**: 1 token per recensione positiva menzionando vino consigliato
- **Token Mensili**: Totale token accumulati mese
- **Premi Mensili**: Buoni, giorni di ferie aggiuntive, cene aziendali basate su token accumulati

Regole token:
- Token assegnati solo se suggerimento vino è stato preso dal cliente
- Token non cumulabili oltre 50 al mese per singolo membro
- Reset token primo giorno di ogni mese
- Dashboard visibile a tutto personale sala

### 4. Schede Tecniche Piatto-Bevanda
Per ciascun piatto del menù giornaliero/stagionale:
- Nome piatto
- Cibo cost
- Prezzo di vendita
- 3 abbinamenti vino prioritari
- 3 abbinamenti beer prioritari
- 3 abbinamenti cocktail prioritari
- Note sensoriali (perché funziona l'abbinamento)
- Temperatura servizio ideale
- Bicchiere consigliato

### 5. Briefing Pre-Servizio (Daily)
Riunione 15min prima servizio con:
- Presentazione 3 piatti del giorno con abbinamenti
- Vino del giorno e quantità disponibile
- Token giornalieri in palio
- eventuali modifiche menù
- Promozioni o piatti da spingere

## Workflow del Briefing Giornaliero

### Fase 1: Preparazione (30 min prima servizio)
1. Caricare menù giorno corrente dal Daily Menus Generator
2. Selezionare vino del giorno dal Wine Cellar Manager
3. Calcolare token giornalieri disponibili
4. Preparare slide o documentazione briefing

### Fase 2: Briefing Squadra (15 min prima servizio)
- Presentazione piatto 1 + abbinamento vino/bevanda
- Presentazione piatto 2 + abbinamento vino/bevanda  
- Presentazione piatto 3 + abbinamento vino/bevanda
- Distribuzione token info: chi suggerisce cosa
- Q&A rapide da parte squadra

### Fase 3: Durante Servizio
- Staff sala consiglia abbinamenti ai tavoli
- Clienti che prendono consiglio → token assegnati automaticamente
- Modifiche in tempo reale se esaurimento scorte

### Fase 4: Chiusura Serata
- Conteo token assegnati per squadra
- Aggiornamento dashboard token accumulati
- Premio/riconoscimento eventuali top performer
- Report serata: quali abbinamenti hanno funzionato meglio

## Integrazioni

### Integrazioni Chiave Pennaapp

**Con Daily Menus Generator**: 
- Abbinamenti auto-generati per ciascun menu giornaliero
- Vino del giorno selezionato dal pool disponibile
- Aggiornamento token in base vendite

**Con Wine Cellar Manager**:
- Pool vini disponibili da cui scegliere vino del giorno
- Schede tecniche vino già definite
- Aggiornamento scorte in tempo reale
- Nuova annata/etichette inserite automaticamente

**Con Food Cost Calculator**:
- Cibo cost piatto base per calcolo margine abbinamento
- Prezzo di vendita suggerito considerando abbinamento
- Analisi marginalità per ciascun abbinamento vino/piatto

**Con Pennaapp HR Back**:
- Token economy collegata buste paga/premi mensili
- Report produzione sala basata token
- Collegamento con turni e performance personale

**Con Pennaapp Menu Seasonal**:
- Aggiornamento abbonamenti per menù stagionali
- Nuovi abbinamenti quando menù cambia stagione
- Archivio abbinamenti storici per analisi annue

## Note Tecniche

### Formato Output Scheda Piatto-Bevanda
```json
{
  "piatto_id": "rec_001",
  "nome_piatto": "Tagliata di Manzo Al Forno",
  "cibo_cost": 4.20,
  "prezzo_ven": 12.00,
  "abbinamenti": [
    {
      "tipo": "vino",
      "etichetta": "Chianti Classico Riserva",
      "cantina": "Tenuta X",
      "annata": 2018,
      "gr_alcolica": 13.5,
      "note": "Tannini morbidi tagliano grasso manzo",
      "temp_servizio": "16-18°C",
      "bicchiere": "Bordo grande",
      "token_se_venduto": 1
    },
    {
      "tipo": "beer",
      "etichetta": "Lager Artigianale Y",
      "note": "Refermentazione bassa esalta sapidità",
      "token_se_venduto": 0.5  // mezzo token
    },
    {
      "tipo": "cocktail",
      "etichetta": "Old Fashioned Classico",
      "note": "Whiskey bilancia piccante del piatto",
      "token_se_venduto": 0.5
    }
  ],
  "token_disponibili_oggi": 50  // token totali squadra oggi
}
```

### Regole Token Economy
```yaml
token_system:
  reset_orario: "00:00 giornaliero" o "01 del mese"
  token_vin_venduto: 1 token/bottiglia
  token_beer_venduta: 0.5 token/bottiglia  
  token_cocktail_venduto: 0.5 token/bicchiere
  token_max_giornaliero: 20 per singolo membro
  token_max_mensile: 50 per singolo membro
  premio_soglia_mensile: 40 token (attiva buono €20)
  premio_top_performer: 60 token (attiva cena aziendale)
```

### Temperature e Bicchieri Consigliati
```text
Vino Bianco: 8-10°C, bicchiere stretto per preservare aromatici
Vino Rosso: 16-18°C, bicchiere largo perareazione aromi
Vino Rosato: 10-12°C, simile vino bianco
Bollicine: 6-8°C, flute per preservare perlage
Birra Chiara: 5-7°C, bicchiere tulipano
Birra Scura: 8-10°C, bicchiere pinta
Cocktail: Temperatura ambiente o ghiaccio a seconda ricetta
```

## Esempi

### Esempio 1: Scheda Abbinamento Piatto "Tagliata di Manzo"

```
PIATTO: Tagliata di Manzo Al Forno (12.00€, Cibo Cost: 4.20€)

ABBINAMENTI CONSIGLIATI:

1. VINO: "Chianti Classico 2018 - Tenuta San Guido"
   - Tipologia: Rosso Toscano
   - Gradazione: 13.5%
   - Perché funziona: Tannini morbidi tagliano il grasso della carne, note di ciliegia rossa completano sapore
   - Temperatura: 16-18°C
   - Bicchiere: Bordo grande "Bordeaux"
   - Token: +1 se bottiglia venduta
   - Margine: 65% (prezzo 12€ - costo 4.2€ - costo vino 2€)

2. BEER: "L'Artigianale Rossa - Microbirrificio Z"
   - Tipologia: Brown Ale
   - Perché funziona: Note di caramello e cioccolato ricordano la carne alla griglia
   - Temperatura: 10-12°C
   - Bicchiere: Pint
   - Token: +0.5 se venduta

3. COCKTAIL: "Old Fashioned al Pepe Nero"
   - Perché funziona: Whiskey e pecco nero esaltano sapore affumicato della carne
   - Token: +0.5 se venduto
```

### Esempio 2: Briefing Serale (Documento)

```
========================================
         BRIEFING SERALE - 23 NOV 2026
         ORE 19:30 (servizio 20:00)
========================================

TEAM: Sala (5 persone)
VINO DEL GIORNO:
- Bianco: "Vermentino DOCG - Cantina Costantino" 
  - 20 bottiglie disponibili
  - Abbinamento: Antipasti di mare, primi di pesce
  - Token in palio: 5 (uno per ciascun componente team se vendute tutte)

- Rosso: "Chianti Classico 2017 - Tenuta X"
  - 30 bottiglie disponibili
  - Abbinamento: Secondi carne, formaggi stagionati
  - Token in palio: 8 (distribuiti per 2 a testa minimo)

MENU SERA (3 piatti):

1. TAGLIATA DI MANZO (12.00€)
   - Abbinamento Consigliato: Chianti Classico
   - Token disponibili: 1 a suggerimento
   - Status: 3 ordinati ieri su 10 tavoli

2. RISOTTO AI FRUTTI DI MARE (13.50€)
   - Abbinamento Consigliato: Vermentino
   - Token disponibili: 1 a suggerimento
   - Status: 2 ordinati ieri

3. TIRAMISÙ CLASSICO (8.00€)
   - Abbinamento Consigliato: Vin Santo
   - Token disponibili: 1 a suggerimento
   - Status: 1 ordinato ieri

TOKEN ECONOMIA OGGI:
- Squadra ha 50 token disponibili
- Obiettivo: raggiungere 40 token = buono €20 squadra
- Top performer ieri: Maria (3 token), Luca (2 token)

AZIONI NOTTE:
- Ricaricare scorta Vermentino domani mattina
- Verificare 20 bottiglie Chianti finite ieri
- Nuova selezione vino del giorno per domani
```

### Esempio 3: Dashboard Token Mensile

```
MESE: Novembre 2026
Squadra Sala: 5 membri

Membro       | Token GG | Token ML | Premio
--------------|----------|----------|--------
Maria         | 18       | 85       | €40 buono
Luca          | 12       | 72       | €40 buono
Giovanni      | 10       | 65       | €40 buono
Francesca     | 15       | 55       | €40 buono
Paolo         | 8        | 48       | In attesa

STATISTICHE:
- Totale token mese: 320
- Media per membro: 64
- Abbinamenti più venduti: Chianti Classico (45 bottle), Vermentino (38 bottle)
- Piatti top con abbinamento: Tagliata (52 sold), Risotto Frutti di Mare (38 sold)
- Obiettivo mese prossimo: 350 token totali (per viaggio squadra)

AGGIORNAMENTO SUCCESSIVO:
- Nuovo mese ricomincia da 0 token
- Maria top performer: possibile bonus aggiuntivo q1/q2
- Luca vicino soglia 70 token: rischia di perdere premio se non sale
```

## Best Practice

1. **Formazione continua**: Aggiornamento squadra su nuovi abbinamenti mensilmente
2. **Flessibilità**: Non forzare abbinamento se cliente ha preferenze diverse
3. **Onestà**: Se non sicuri su abbinamento, suggerire "domanda al sommelier"
4. **Costanza**: Stesso approccio per tutta squadra, evitare contraddizioni
5. **Feedback**: Chiedere a clienti se abbinamento piacevano (positive review requests)

## Output Consigliati

- **Slide Briefing**: Documento 1-2 pagine per serata
- **Dashboard Token**: Visibile in back office sala (app o monitor)
- **Schede Tecniche**: Stampate per cucina e sala (piatto + abbinamenti)
- **Bigliettini Token**: Fisici o digitali da assegnare al momento vendita
- **Report Mensile**: PDF inviato a management e squadra

## Integrazione nell'Ecosistema Pennaapp

### Nel Contesto "Pennaapp Completo":
1. **Entrata**: Daily MenusGenerator crea piatto giornaliero
2. **Processo**: Wine Cellar Manager fornisce vino del giorno pool
3. **Abbinamento**: Food & Beverage Pairing skill assegna abbinamenti + token
4. **Vendita**: Sala suggerisce ai tavoli → token assegnati sistema automatico
5. **Esito**: HR Back registra token → premi mensili calcolati
6. **Analisi**: Finance vede margini abbinamento → prossima selezione vino

### Flusso Completo Giornaliero:
```
08:00 - Caricare menu giornaliero da Daily Menus Generator
08:30 - Wine Cellar Manager propone 3 vini candidati "del giorno"
09:00 - Food & Beverage Pairing assegna abbinamenti a 3 piatti principali
09:15 - Briefing sala: presentazione piatti + abbinamenti + token regole
19:30 - Service starts: staff consiglia abbonamenti ai tavoli
23:00 - Service ends: conteo token assegnati automatici
23:30 - Dashboard aggiornata: quanti token ha presa squadra stasera
23:45 - Report serata generato, premio se soglia raggiunta
00:00 - Reset token giornalieri/mensili
```

## Collegamenti Rapidi (All'interno dell'app Pennaapp)

- **Vino del giorno**: Dalla Wine Cellar Manager section
- **Menu del giorno**: Dalla Daily Menus Generator section  
- **Piaceri e premi**: Dalla HR Back section token economy
- **Costi e marginali**: Dal Food Cost Calculator integration