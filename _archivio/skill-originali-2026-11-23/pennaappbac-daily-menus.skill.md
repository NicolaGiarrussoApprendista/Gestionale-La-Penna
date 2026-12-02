# Daily Menus Generator

**ID:** sk_fBFLjEm06XUa  
**Slug:** daily-menus-generator-13f827e2cebe  
**Descrizione:** Genera menù giornalieri speciali per osterie (macellaio, pescatore, chef contadino)

## Panoramica
Crea menù giornalieri (carte du jour) per osterie e ristoranti con tre proposte distintive: del macellaio, del pescatore e dello chef che ha incontrato il contadino. Ogni giorno offre combinazioni fresche e stagionali.

## Funzionalità

### 3 Tipologie di Menu Giornaliero

**1. Menu del Macellaio**
- Focus su carni rosse, frattaglie, salumi di qualità
- Piatti a base di manzo, maiale, agnello
- Tagli di qualità spiegati nel menù
- Preparazioni tradizionali e creative
- Esempi: "Tagliata di manzo con rucola e scaglie di parmigiano", "Ossobuco di vitello", "Polpette al sugo del macellaio"

**2. Menu del Pescatore**
- Focus su pesce e frutti di mare freschi
- Pesce del giorno dal mercato locale
- Preparazioni semplici per esaltare freschezza
- Esempi: "Branzino al forno con patate", "Insalata di polpo e patate", "Spaghetti alle vongole"

**3. Menu dello Chef che ha incontrato il contadino**
- Focus su ingredienti a km zero, produzione locale
- Collaborazione diretta con produttori agricoli
- Stagionalità estrema
- Ricette che valorizzano materia prima grezza
- Esempi: "Risotto con riso locale e zafferano del contadino", "Insalata mista orto-coltivata", "Zuppa di verdure di stagione"

### 2. Struttura di Ogni Menu Giornaliero
Ogni menu include:
- Titolo data (es. "Carte du Jour - Lunedì 23 Novembre 2026")
- Tre sezioni distinte (una per ciascuna tipologia)
- Descrizione dettagliata piatto
- Cibo cost calcolato
- Prezzo di vendita suggerito
- Tempo di preparazione
- Ingredienti evidenziati (stagionali/di giornata)
- Note dello chef

### 3. Generazione Automatica Giornaliera
- Nuova generazione ogni giorno alle 00:00
- Basata su disponibilità ingredienti dal Inventory
- Integrazione costi dal Food Cost Calculator
- Selezione casuale o programmata tra tipologie
- Rotazione per evitare ripetizioni eccessive

### 4. Integrazione con Ingredienti di Stagionalità
- Verifica disponibilità frutta/verdura stagione
- Controllo scadenza pesce/ carni
- Suggerimenti basati su ciò che arriva dal fornitore quel giorno
- Collegamento con fornitori locali (ortofrutta, macelleria, pescheria)

## Workflow Giornaliero

### Fase 1: Generazione Mattutina (prima apertura)
```
ore: 08:00
azione: "Genera menu giornaliero"
output: 3 menu distinti pronti per sala
```

### Fase 2: Selezione in Sala
- Giornaliera comunica ai tavoli le 3 opzioni
- Clienti scelgono o assaggiano consigli
- Cucina prepara in base agli ordini

### Fase 3: Aggiornamento Sera
- Verifica avanzi ingredienti
- Note per prossimo giorno
- Feedback clienti annotati

### Fase 4: Chiusura e Preparazione Prossimo
- Aggiornamento sistema disponibilità
- Archiviazione dati giornata
- Generazione prossimo menu (automatica a mezzanotte)

## Integrazioni

### Integrazioni Chiave
- **Inventory & Procurement**: Verifica disponibilità ingredienti in tempo reale
- **Food Cost Calculator**: Costo automatico per ciascun piatto generato
- **Menu Manager**: Inserimento nei menù stagionali se piatto diventa fisso
- **POS System**: Pubblicazione immediata sui sistemi cassa
- **Wine Cellar Manager**: Abbiamo abbinamenti vino suggeriti per ciascun menu

### Flusso Dati
```
Giorno Inizio:
1. Controllo scorte Inventory
2. Calcolo costi Food Cost
3. Generazione 3 menu tipologie
4. Pubblicazione su POS
5. Comunicazione sala ai clienti
6. Cucina inizia preparazione ordini
7. Fine giornata: registrazione avanzi/consumi
8. Archiviazione dati per statistiche
```

## Note Tecniche

### Formato Output Menu Giornaliero
```json
{
  "data": "2026-11-23",
  "menu_del_macellaio": {
    "piatto_principale": "Nome piatto",
    "descrizione": "Descrizione dettagliata",
    "cibo_cost": 4.50,
    "prezzo_ven": 12.00,
    "tempi_preparazione": "20 min",
    "ingredienti_stagionali": ["rughetta", "pomodorini"],
    "allergeni": ["gluten"]
  },
  "menu_del_pescatore": {...},
  "menu_chef_contadino": {...}
}
```

### Rotazione e Variabilità
- Sistema evita ripetizione stesso menu in 7 giorni consecutivi
- Pesata preferenze: alcune tipologie possono apparire con frequenza diversa
- Festività/ricorrenze hanno menu speciali dedicati
- Periodi di bassa stagionalità hanno menu di sopravvivenza (piatti evergreen)

### Aggiornamenti in Tempo Reale
- Se ingrediente chiave esaurito: menu si adatta o sostituisce componente
- Prezzi si aggiornano istantaneamente da Food Cost Calculator
- Disponibilità mostrata ai clienti (es. "ultimi 2 piatti di branzino")

## Esempi

### Esempio Menu Giornaliero - Lunedì 23 Novembre 2026

```
========================================
         CARTE DU JOUR - LUNEDÌ
         23 NOVEMBRE 2026
========================================

----------------------------------------
         MENU DEL MACELLAIO
----------------------------------------

Piatto Principale: "Tagliata di Manzo Al Forno"
Descrizione: Tagliata di scottona di 200g, cotta al momento, condita con rucola fresca, scaglie di parmigiano reggiano DOP, pomodorini confit e un filo di olio extravergine di oliva.
Cibo Cost: €4.20
Prezzo Consigliato: €12.00
Tempo Preparazione: 15 min
Ingredienti Stagionali: Rucola, Pomodorini, Parmigiano
Allergeni: Gluten (presente nel pane di accompagnamento), Latte

----------------------------------------
         MENU DEL PESCATORE
----------------------------------------

Piatto Principale: "Branzino Al Forno Del Giorno"
Descrizione: Branzino fresco del mercato di mattina, cotto intero al forno con patate novelle, olive taggate e erbe aromatiche (rosmarino, timo). Pesce occhiato di circa 400g.
Cibo Cost: €5.80
Prezzo Consigliato: €17.00
Tempo Preparazione: 25 min
Ingredienti Stagionali: Patate novelle, Olive taggate, Rosmarino
Allergeni: Pesce, Certe contee di senape

----------------------------------------
         MENU CHEF CHE INCONTRÒ IL CONTADINO
----------------------------------------

Piatto Principale: "Risotto Col Riso Locale E Zafferano"
Descrizione: Risotto mantecato con riso coltivato localmente nel entro 30km, mantecato con burro di malga e completato con zafferano biologico raccolto dal contadino il mattino stesso. Servito con una spolverata di parmigiano e noce moscata.
Cibo Cost: €4.80
Prezzo Consigliato: €15.00
Tempo Preparazione: 30 min
Ingredienti Stagionali: Riso locale, Zafferano biologico
Allergeni: Gluten (se non certificato senza), Latte (burro)
```

### Esempio Rotazione Settimanale

```
Lunedì:
  - Macellaio: Tagliata manzo
  - Pescatore: Branzino
  - Chef contadino: Risotto zafferano

Martedì:
  - Macellaio: Polpette al sugo
  - Pescatore: Insalata di polpo
  - Chef contadino: Zuppe ortaggi stagione

Mercoledì:
  - Macellaio: Fassona al forno
  - Pescatore: Spaghetti vongole
  - Chef contadino: Insalata mista km0

Giovedì:
  - Macellaio: Costine BBQ
  - Pescatore: Filetto di branzino
  - Chef contadino: Risotto funghi stagione

Venerdì:
  - Macellaio: costolette maiale
  - Pescatore: Caldaro di pesce
  - Chef contadino: Torta di mele km0 (dessert)

Sabato:
  - Macellaio: Bistecca alla fiorentina (porzione grande)
  - Pescatore: Aragosta/ Gamberoni
  - Chef contadino: Piatto forte creativo

Domenica:
  - Macellaio: Arrosto misto famiglia
  - Pescatore: Pesce in Umido
  - Chef contadino: Minestra di legumi
```

## Flussi di Aggiornamento e Manutenzione

### Aggiornamento Giornaliero Automatico (notte)
1. Controllo scorte notturno
2. Verifica costi ingredienti aggiornati
3. Generazione nuovi 3 menu
4. Invio notifica a sala e cucina
5. Archiviazione giorno precedente

### Gestione Eccezioni
- **Ingrediente esaurito**: Menu si adatta o segnala "non disponibile"
- **Festività**: Menu speciali festivi sovrascrittivi automatici
- **Eventi speciali**: Richiesta menù personalizzato
- **Recensioni negative su piatto**: Segnalazione per revisione ricetta

### Analisi Performance Mensile
- Quale tipologia vende di più
- Cibo cost vs prezzo reale margine
- Ingredienti più richiesti vs scorte
- Feedback clienti per ciascuna tipologia
- Ottimizzazione rotazione prossimo mese

## Best Practice

1. **Rotazione intelligente**: Mantenere equilibrio tra le 3 tipologie
2. **Freshness guarantee**: Evidenziare "del giorno" o "di stagione"
3. **Storytelling**: Raccontare provenienza ingredienti (macelleria, pesca, contadino)
4. **Prezzo strategico**: Cibo cost noto, margine sano ma prezzi competitivi
5. **Comunicazione squadra**: Tutta sala/kitchen conosce dettagli menu giornalieri

## Output e Distribuzione

- **Stampa diretta**: Formato tavolo (piegate A5 o cartoncino)
- **Digitale**: Invio WhatsApp/Email gruppo sala
- **POS integration**: Visibile su schermi cucina e cassa
- **QR code**: Link a versione digitale con foto ingredienti
- **Email marketing**: Invio a clienti fissi "Carte du Jour di oggi"

## Integrazioni Avanzate

### Collegamento con Pennaapp Back (HR)
- Ore cucina previste vs menu giornalieri
- Bonus produzione per piatti giornalieri eccellenti
- Tracciamento quale team cucina eccelle su quali tipologie

### Collegamento con Pennaapp Wine
- Abbiamo vino suggerito per ciascun menu giornaliero
- Calcolo calici/bottiglie necessarie per servizio
- Token economy per premiare personale suggerimenti vino

### Collegamento Contabilità
- Costi food giornalieri automatici
- Ricavi giornalieri per tipologia di menu
- Report marginalità per piatti "del giorno"