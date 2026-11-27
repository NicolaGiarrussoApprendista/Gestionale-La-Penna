# Marketing & Sales

**ID:** sk_SbVRCh7mpQo9  
**Slug:** marketing-sales-7a068a149b8f  
**Descrizione:** Marketing e vendite per aziende alimentari

## Panoramica
Gestione campagne marketing, attività promozionali, analisi vendite e engagement clienti per ristoranti e aziende del settore alimentare.

## Funzionalità

### Campagne Marketing
- Creazione campagne promozionali stagionali (autunno, primavera, estate, inverno)
- Offerte legate a menù stagionali (es. "Menù Autunno a prezzo speciale")
- Buoni sconto e promozioni per nuovi clienti

### Gestione Vendite
- Analisi vendite per piatto, menù, periodo
- Report ricavi giornalieri, settimanali, mensili
- Monitoraggio performance menù stagionali vs menù giornalieri

### Engagement Clienti
- Programma fedeltà clienti (punti per visita, sconti dopo N visite)
- Newsletter mensili con novità menù
- Gestione recensioni e feedback clienti

### Promozioni Incrociate
- "Abbina un vino" basato su macrocategoria wine
- "Sconto menù giornalieri" per incentivare visite quotidiane
- "Happy hour" su beverage category (×6 rivendita)

### Analisi Marginalità
- Costo food vs prezzo vendita per piatto
- Marginalità per categoria (wine, beverage, food)
- Report ROI campagne marketing

## Struttura Dati

### Formato Campagna Marketing
```yaml
campagna:
  nome: stringa (es. "Autunno 2026 Special")
  tipo: 'stagionale' | 'giornaliera' | 'evento_speciale'
  data_inizio: date
  data_fine: date (opzionale per campagne indefinite)
  obiettivo: stringa (es. "aumentare visitatori week-end")
  piatti_inclusi: [] (array piatti id)
  sconto_offerta: numero (percentuale o importo fisso)
  target_clienti: stringa (es. "nuovi clienti", "fidelizzati")
```

### Esempio Campagna "Autunno 2026"
```
- nome: "Autunno 2026 Special"
- tipo: "stagionale"
- data_inizio: "2026-09-01"
- data_fine: "2026-11-30"
- obiettivo: "promuovere piatti con ingredienti di stagione"
- piatti_inclusi: ["zucca_risotto", "tagliatelle_castagno"]
- sconto_offerta: 10  # 10% di sconto
- target_clienti: "clienti_fidelizzati"
```

### Formato Analisi Vendite
```yaml
analisi_vendite:
  periodo: stringa (es. "giornaliera", "settimanale", "mensile")
  totale_ricavi: numero
  totale_pietanze: numero
  per_piatto: []
    - nome: stringa
      quantita_venduta: numero
      ricavo: numero
      cibo_cost: numero
      margine: numero (percentuale)
  per_categoria: []
    - categoria: stringa (wine, beverage, food)
      totale_ricavi: numero
      percentuale_mix: numero (percentuale vendite totali)
```

### Esempio Analisi Venerdì Sera
```
periodo: "giornaliera" (data: 2026-11-21)
totale_ricavi: 3.200€
totale_pietanze: 240

per_piatto:
  - nome: "Maccheroncini Cacio e Pepe"
    quantita_venduta: 45
    ricavo: 198€
    cibo_cost: 198€ (4.40×45)
    margine: 75%

per_categoria:
  - categoria: "food"
    totale_ricavi: 2.800€
    percentuale_mix: 87.5%
  - categoria: "beverage"
    totale_ricavi: 350€
    percentuale_mix: 10.9%
  - categoria: "wine"
    totale_ricavi: 50€
    percentuale_mix: 1.6%
```

## Workflow

1. **Crea Nuova Campagna** - Scegliere tipo e obiettivo
2. **Imposta Pubblico Target** - Segmentazione clienti
3. **Lancia Promozione** - Attiva su canali (social, email, in-restaurant)
4. **Monitora Risultati** - Report vendite in tempo reale
5. **Aggiusta Strategia** - Modifiche basate sui dati di performance
6. **Chiudi Campagna** - Report finale ROI e learnings

## Note Tecniche
- Tutti i report in EUR
- Sistema calcola automatico margine per ciascun piatto (ricavo - cibo_cost)
- Segmentazione clienti basata su storia visite, spese precedenti
- Integrazione con POS per dati vendite automatici
- Supporto buoni sconto digitali e codici promozionali

## Integrazioni
- Si integra con Menu Manager per promozioni legate piatti/stagioni
- Si integra con Inventory & Procurement per report scorte impattate da promozioni
- Si collega con Food Cost Calculator per aggiornamento costi in tempo reale campagne
- Si integra con POS sistemi per dati vendite automatici
- Compatibile con servizi email marketing (Mailchimp, SendGrid)
- Social media integrations (Facebook Ads, Instagram)

## Esempi

### Lancio Nuova Campagna "Happy Hour"
```
- nome: "Happy Hour Sera"
- tipo: "promozione_oraria"
- data_inizio: "2026-11-23"
- data_fine: "2026-12-31"
- orario: "18:00-21:00"
- sconto_offerta: 20  # 20% su beverage e wine
- target_clienti: "clienti_dopo_lavoro"
- piatti_inclusi: [] (tutti i beverage)
```

### Report Vendite Settimanale
```
periodo: "settimanale" (lun-Sun, 17-23 nov 2026)
totale_ricavi: 18.500€
margine medio: 72%

Categorie:
  - food: 12.000€ (64.9% ricavi), margine 70%
  - beverage: 4.000€ (21.6% ricavi), margine 80%
  - wine: 2.500€ (13.5% ricavi), margine 65%

Top 3 piatti:
  1. "Risotto alla Zucca" - 120 porzioni, 600€ ricavo
  2. "Maccheroncini Cacio e Pepe" - 95 porzioni, 418€ ricavo
  3. "Cacio e Pepe Bottiglia Wine" - 25 bottiglie, 300€ ricavo
```

### Buono Fedeltà Clienti
```
- "Visita #10 = 10% di sconto sul prossimo pasto"
- "Dopo 5 visite = piatto omaggio a scelta"
- Tracciamento automatico visite per cliente (via telefono o email)
```