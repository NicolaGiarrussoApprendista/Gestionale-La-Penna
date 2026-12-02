# Event Menus Creator

**ID:** sk_KroAMlhyIibg  
**Slug:** event-menus-creator-7744ea0a1933  
**Descrizione:** Crea menù personalizzati per eventi esterni (matrimoni, corporate, party)

## Panoramica
Genera menù su misura per eventi esterni al ristorante: matrimoni, feste private, eventi aziendali, catering. Include piatti personalizzati, requisiti di servizio e strutture di prezzo.

## Funzionalità

### 1. Tipologie di Eventi Supportate

**Matrimoni**
- Menù degustazione per gli sposi
- Menu tradizionali o personalizzati per ospiti
- Piatti simbolici (taglio torta, primi piatti simbolo)
- Orario servizio (cocktail, cena, dopo-notte)
- Lista allergeni completa per tutti gli ospiti
- Menu bambini
- Menu per famiglie numerose

**Feste Private**
- Compleanni, anniversari, ricorrenze
- Menu a numero chiuso (prenotati)
- Piatti preferiti dell'ospite/evento
- Durata evento e orari flessibili
- Integrazione torta/ dolce finale
- Regali gastronomici per ospiti

**Eventi Aziendali / Corporate**
- Cocktail reception
- Pranzi di lavoro
- Cene gala
- Menù light per eventi business
- Branding personalizzato (logo ristorante su piatti/bevande)
- Menu per diete/restrizioni lavorative

**Catering Esterno**
- Servizio senza sala propria
- Packaging gourmet
- Montaggio buffet in location externa
- Smontaggio e pulizia post-evento
- Personale di servizio dedicato

### 2. Struttura Menu Evento
Ogni menu evento include:

**Copertina Evento**
- Nome evento (es. "Matrimonio degli Sposi")
- Data e orario
- Luogo
- Numero ospiti attesi
- Branding/event theme

**Sezione Cocktail/Reception**
- Finger food quantitativi
- Bevande di benvenuto
- Tempistiche giro

**Sezione Pranzo/Cena**
- Antipasti (quantità per tavolo/ospite)
- Primi piatti
- Secondi piatti
- Contorni
- Formaggi e frutta
- Dolce/torta
- Caffè e digestivi

**Lista Allergeni**
- Tabella per ciascun piatto
- Indicazioni per celiachia
- Alternativa per intolleranze

**Bevande e Vini**
- Lista vini abbinati per ciascun piatto
- Quantità stimata (bottiglie per tavolo)
- Opzioni analcoliche
- Welcome drink

**Costi e Preventivo**
- Costo per ospite
- Costo totale stimato
- Acconti e modalità pagamento
- Note eventuali extra

### 3. Generatore Quantitativi
Calcolo automatico quantità basato su:
- Numero ospiti confermati
- Orario evento (cena breve, serata lunga, tutto il giorno)
- Tipo evento (matrimonio ha consumi diversi da aziendale)
- Preferenze dietetiche (vegetariano, senza glutine, etc.)
- Storico consumi eventi simili

Formula base:
```
quantità_piatto = (numero_ospiti × proporzione_tipo_evento) + arrotondamento
```
Esempi di proporzioni:
- Matrimonio cena completa: 1 antipasto + 1 primo + 1 secondo + dolce per ospite
- Cocktail matrimonio: 3-4 finger food a persona
- Aziendale pranzo: 1 antipasto + 1 piatto unico

### 4. Integrazione con Altre Skill Pennaapp

**Con Food Cost Calculator**: Costo piatti evento calcolati automaticamente
**Con Wine Cellar Manager**: Lista vini abbinamento per evento
**Con Menu Manager**: Eventuali inserimento menù fisso post-evento
**Con Inventory**: Verifica scorte per evento (import extra se necessario)

## Workflow Creazione Menu Evento

### Fase 1: Input Evento
```
tipo_evento: "matrimonio"
data_evento: "2027-06-15"
numero_ospiti: 120
orario_inizio: "18:00"
orario_fine: "23:00"
budget_per_ospite: 80€ (esclusivo vino/bevande)
restrizioni_dietetiche: ["vegetariano", "senza glutine"]
tema_o_stile: "rustico chic"
```

### Fase 2: Personalizzazione Piatti
- Scelta da database ricette esistenti o creazione nuove
- Adattamento porzioni per evento
- Integrazione ingredienti di stagione
- Collegamento con fornitori per quantità extra necessarie

### Fase 3: Calcolo Costi e Preventivo
- Food cost automatico da Food Cost Calculator
- Costo bevande da Wine Cellar Manager
- Margine ristorante calcolato
- Preventivo consegnato al cliente

### Fase 4: Generazione Output
- PDF preventivo formale
- Schede tecniche cucina
- Liste spesa fornitori
- Schedeallergeni per stampa e cucina
- Setup istruzioni servizio (tempistiche, staff necessario)

### Fase 5: Esecuzione Evento
- Coordinamento con personale sala
- Gestione last-minute cambiamenti
- Gestione scorte in tempo reale
- Feedback raccolta post-evento

## Note Tecniche

### Formato Dati Input Evento
```json
{
  "tipo_evento": "stringa",
  "data": "YYYY-MM-DD",
  "ospiti": numero_intero,
  "orario_inizio": "HH:MM",
  "orario_fine": "HH:MM",
  "budget_per_ospite": numero,
  "restrizioni": ["array di stringhe"],
  "stile": "stringa",
  "luogo": "stringa (se esterno al ristorante)",
  "branding": "stringa (logo, colori tematici)"
}
```

### Calcolo Quantità Automatico
```
esempio: matrimonio cena completa 120 ospiti
antipasti: 120 × 1 = 120 porzioni
primi: 120 × 1 = 120 porzioni  
secondi: 120 × 1 = 120 porzioni
dolci: 120 × 1 = 120 porzioni
bufere: 120 × 0.1 = 12 porzioni extra (errore/stoccaggio)
totale piatti da preparare: 444 porzioni (escludendo bufere)
```

### Integrazioni Esterne Consigliate
- **Gestionali matrimoniali**: Per coordination spouse
- **Servizi noleggio**: Location, attrezzature, arredi
- **Fotografi/videografi**: Coordinamento orari
- **Trasporti**: Per ingredienti freschi se evento esterno
- **Alloggi**: Per ospiti esterni/sposi se destination wedding

## Esempi

### Esempio 1: Matrimonio Rustico Chic - 120 Ospiti

```
EVENTO: "Matrimonio Rosa e Azzurro"
DATA: 15 Giugno 2027
ORE: 18:00 - 23:00
OSPITI: 120

MENU STRUTTURA:
----------------------------------------
         COCKTAIL RECEPTION (18:00 - 19:30)
----------------------------------------

Finger Food Quantitativi:
- Caprese su crostino: 120 pezzi
- Bruschetta al tartufo: 120 pezzi
- Wrapp di salmone: 60 pezzi
- Mini quiche verdure: 80 pezzi
- Patatine gourmet: 150 porzioni

Bevande Benvenuto:
- Prosecco Brut: 15 bottiglie (6L)
- Aperitivi vari: 80 pezzi
- Acqua e soft drink: quantità illimitata

----------------------------------------
         CENA SEDUTA (19:30 - 22:30)
----------------------------------------

Antipasti (1 per ospite):
- Insalata di mare e gamberetti: 120 porzioni
- Carpaccio di manzo con rucola: 120 porzioni

Primi (1 per ospite, scelta tra 2):
- Risotto al tartufo bianco: 60 porzioni
- Paccheri al ragù di cinghiale: 60 porzioni

Secondi (1 per ospite, scelta tra 2):
- Filetto di manzo al pepe verde: 60 porzioni
- Cosciotto di agnello al forno: 60 porzioni

Contorni (1 per ospite):
- Patate al forno con erbe: 120 porzioni
- Verdure grigliate di stagione: 120 porzioni

Formaggi e Frutta (1 assaggio):
- Selezione formaggi km0: 40 porzioni (assaggio)
- Frutta di stagione: 120 porzioni

Dolce (1 porzione + torta):
- Torta nuziale "Gli Sposi": 1 torta intera
- Mini dolci assortiti: 80 pezzi

Caffè e Digestivi: Illimitati

----------------------------------------
         LISTA VINI ABBINATE
----------------------------------------

Benvenuto:
- Prosecco Superiore DOCG: 15 bottiglie

Durante Cena:
- Rosso: "Chianti Classico" 20 bottiglie
- Bianco: "Pinot Grigio" 20 bottiglie
- Rosato: "Nerello Mascalese" 10 bottiglie

Dopo Cena/Caffè:
- Limoncello artigianale: 3 bottiglie
- Caffè espresso: quantità illimitata

----------------------------------------
         PREVENTIVO ECONOMICO
----------------------------------------

Costo per ospite: €78.50
Costo totale food: €9.420
Costo totale bevande (vino incluso): €3.200
Costo totale evento: €12.620

Acconto richiesto: 30% (€3.786)
Saldo: 7 giorni prima evento

----------------------------------------
         ALLERGENI E DIETETICO
----------------------------------------

Su 120 ospiti:
- Vegetariano: 15 ospiti (menu dedicato)
- Senza glutine: 10 ospiti (menu dedicato)
- Intolleranza latticini: 8 ospiti (nota su antipasti)
- Pescetariano: 5 ospiti (opzione secondi)

Note: Tavoli da 10 persone, servizio assegnato, personale 
stimato: 8 cameriere + 2 aiuto cuoco + 1 maître
```

### Esempio 2: Evento Aziendale - "Team Building Day" - 50 Partecipanti

```
EVENTO: "Team Building Day Pennaapp"
DATA: 23 Novembre 2026 (venerdì)
ORE: 12:30 - 14:30 (pranzo lavoro)
OSPITI: 50 dipendenti aziendali

MENU STRUTTURA:
----------------------------------------
         COCKTAIL RICEZIONE (12:30 - 13:00)
----------------------------------------

- Mini sandwich salmone e avocado: 50 pezzi
- Sticks di verdure con hummus: 80 pezzi
- Acqua aromatizzata: caraffe illimitate
- Caffè espresso: 50 tazze

----------------------------------------
         PRANZO LAVORO (13:00 - 14:15)
----------------------------------------

Opzione Unica (per efficienza):
- Insalata pollo quinoa e verdure grigliate: 50 porzioni
- Pane integrale: 50 pezzi
- Frutta di stagione: 50 pezzi
- Acqua e soft drink: illimitati

Alternative (su richiesta):
- Opzione vegana: insalata tofu quinoa
- Opzione senza glutine: insalata con riso

----------------------------------------
         BEVANDE
----------------------------------------

- Acqua minerale: caraffe 10
- Soft drink: dispenser illimitato
- Caffè e tè: postazione dedicata
- 1 bicchiere vino a persona (opt-in): 50 bicchieri

----------------------------------------
         NOTE LOGISTICHE
----------------------------------------

Luogo: Sala convegni interna Pennaapp
Attrezzatura: Audio/video per presentazioni
Personale: 3 camerieri + 1 maître
Durata servizio: 1h 15min
Allestimento: 30 min prima, smontaggio 30 min dopo

----------------------------------------
         PREVENTIVO RAPIDO
----------------------------------------

Costo per ospite: €28.00 (solo food)
Costo totale food: €1.400
Acconto 50%: €700 (entro 7 giorni)
Saldo: giorno evento

Oppure pacchetto completo (food + beverage base): €35.00 per ospite
Costo totale: €1.750
```

## Flussi di Lavoro Avanzati

### Personalizzazione Avanzata
- **Menu tematici**: Basati su cultura, regione, stagione
- **Restrizioni dietetiche massali**: Gestione automatica grandi gruppi con esigenze diverse
- **Budget tracking**: Aggiornamento in tempo reale spese vs preventivo
- **Modifiche last-minute**: Sistema registra cambiamenti e aggiorna preventivo

### Post-Evento
- **Questionario soddisfazione**: Inviato a capo evento/sposi
- **Report economico**: Costo effettivo vs preventivo
- **Feedback ingrediente**: Cosa ha funzionato/meno
- **Archivio**: Menu salvato per eventi futuri simili
- **Foto e ricordo**: Documentazione visiva evento

### Sconti e Pacchetti
- **Pacchetti ripetuti**: "5 matrimoni = 5% sconto sul 6°"
- **Stagionalità**: Tariffe diverse alta/media/bassa stagione
- **Fidelizzazione**: Sconti per clienti che organizzano eventi ricorrenti
- **Referral**: Sconto per clienti che portano nuovi eventi

## Best Practice

1. **Consultazione preventiva**: Sempre incontro/call con organizzatore evento
2. **Contratto chiaro**: Costi, acconti, cancellazioni, cosa incluso/escluso
3. **Gestione cambiamenti**: Politica cambiamenti ultimi 7-10 giorni evento
4. **Qualità costante**: Stessi standard servizio ristorante "normale" vs evento
5. **Team coordinato**: Tutto staff informato dettagli menu e orari

## Output e Distribuzione

- **PDF Preventivo**: Formale, brandizzato, invia via email
- **Schede Tecnica Cucina**: Stampa per brigata cucina
- **Liste Spesa**: Per fornitori (eventuali acquisti extra)
- **Checklist Servizio**: Per equipe evento giorno stesso
- **Branding Personalizzato**: Menù con logo evento/ospiti
- **Fogli Excel**: Per gestione numeri e conto economico evento

## Integrazioni Pennaapp Ecosystem

### Collegamento Pennaapp HR Back
- Ore personale evento calcolate
- Turni straordinari/evento gestiti
- Bonus produzione per eventi di successo

### Collegamento Pennaapp Food Cost
- Costi ingredienti evento in tempo reale
- Aggiornamento margini mentre evento si pianifica
- Analisi costo per ospite storica

### Collegamento Pennaapp Wine Cellar
- Selezione vino automatica per evento
- Calcolo bottiglie necessarie
- Token economy sommelier/servizio

### Collegamento Pennaapp Menu Seasonal
- Eventuali menu stagionali elementi incorporati
- Piatti evergreen da menù stagionale inseriti

### Collegamento Pennaapp Daily Menus
- Eventuali piatti riusciti eventi trasferiti a menu giornalieri
- Feedback ricette dalle prove eventi

## Output Consigliati

- PDF preventivo 5-10 pagine firmato/brandizzato
- File Excel "Conto Evento" con tutte le celle modificabili
- Checklist cartacea giorno evento per equipe
- Modulo feedback post-evento digitale (Google Forms/Typeform)
- Galleria foto evento per archivio marketing