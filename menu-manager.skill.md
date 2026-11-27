# Menu Manager

**ID:** sk_2AIHJ2XKCBSO  
**Slug:** menu-manager-93bf4a089906  
**Descrizione:** Gestione menù stagionali e giornalieri

## Panoramica
Creazione e gestione di menù stagionali (autunno, primavera, estate, inverno) e menù giornalieri (carte du jour). I menù cambiano automaticamente con le stagioni.

## Funzionalità

### Menù Stagionali
- **Autunno 2026**: Piatti caldi, ingredienti di stagione (zucca, castagne, funghi)
- **Primavera 2027**: Ingredienti freschi, asparagi, piselli, erbe aromatiche
- **Estate 2027**: Piatti leggeri, pomodori, zucchine, pesce
- **Inverno 2027-2028**: Comfort food, zuppe, piatti riscaldanti

### Menù Giornalieri (Carte du jour)
- Nuovo menù giornaliero ogni giorno
- Può includere piatti speciali, offerte del giorno
- Collegamento con disponibilità ingredienti

### Gestione Costi
- Costi food automatici dai Food Cost Calculator
- Prezzo di vendita basato su costo + margine
- Report marginalità per menù

## Struttura Dati

### Formato Menù Stagionale
```yaml
menù:
  nome: stringa (es. "Autunno 2026")
  stagione: stringa (es. "autunno 2026")
  piatti: []
    - nome: stringa
      cibo_cost: numero
      ingrediente: []
        - ricetta_o_articolo
        - quantita
        - costo
```

### Esempio: Menù Autunno 2026
```
- Zucca Risotto
  - Costo food: €4.50/pz
  - Ingredienti: riso 80gr, zucca 150gr, parmigiano 30gr, burro 20gr

- Tagliatelle al Castagno
  - Costo food: €5.20/pz
  - Ingredienti: castagne 100gr, farina 00 50gr, uova 1pz, burro 20gr
```

### Formato Menù Giornaliero
```yaml
menù_giornaliero:
  data: date (es. "2026-11-23")
  piatti: []
    - nome: stringa
      cibo_cost: numero
      disponibile: boolean
```

## Workflow

1. **Creazione Nuovo Menù** - Scegliere stagione o data inizio
2. **Aggiunta Piatti** - Aggiungere piatti con costi calcolati
3. **Collegamento Ingredienti** - Collegarsi a ricette dal Food Cost Calculator
4. **Pubblicazione** - Rendere menù attivo per la cucina e il servizio
5. **Cambio Stagionale** - Automatico o manuale cambio menù con stagione

## Note Tecniche
- I menù stagionali cambiano alle date prefissate (es. 1° settembre, 1° marzo)
- I menù giornalieri sono indipendenti e possono essere modificati giornalmente
- I costi food si aggiornano automaticamente dal Food Cost Calculator
- Se ingrediente non ha ricetta → sistema segnala e permette specificazione manuale proporzione
- Ogni piatto deve avere costo food calcolato per poter calcolare prezzo di vendita

## Integrazioni
- Si integra con Food Cost Calculator per costi automatici
- Si integra con Inventory per controllo disponibilità ingredienti
- Output compatibile con Point of Sale sistemi
- Si collega con Finance per report ricavi per menù

## Esempi

### Inizio Menù Autunno 2026
```
Data inizio: 2026-09-01
Menù: "Autunno 2026"
```

### Piatto Inserito nel Menù
```
Nome: "Zucca Risotto"
Cibo Cost: 4.50
Ingredienti:
  - riso: 80gr (articolo)
  - zucca: 150gr (articolo)
  - parmigiano: 30gr (articolo)
  - burro: 20gr (articolo)
```

### Nuovo Menù Giornaliero
```
Data: 2026-11-23
Piatti speciali:
  - "Zuppa di giornata"
  - "Pesce del giorno"
  - "Dolce della casa"
```