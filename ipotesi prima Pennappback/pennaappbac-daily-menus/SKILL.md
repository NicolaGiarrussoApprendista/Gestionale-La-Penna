---
name: pennaappbac-daily-menus
description: Genera le Carte du Jour giornaliere per osterie con tre menu distinti (macellaio, pescatore, chef-contadino), costi, prezzi, rotazione e distribuzione. Usala quando chiedono "menu del giorno", "carte du jour", menù giornaliero o speciali del giorno.
---

# Daily Menus Generator

Genera ogni giorno tre proposte fresche e stagionali per sala e cucina: menu del macellaio, del pescatore e dello chef che ha incontrato il contadino, con food cost, prezzi e integrazioni Pennaapp.

## Procedura

1. **Genera le 3 tipologie di menu giornaliero** (una sezione ciascuna):
   - *Macellaio*: carni rosse, frattaglie, salumi di qualità; manzo, maiale, agnello; tagli di qualità spiegati nel menù; preparazioni tradizionali e creative (es. "Tagliata di manzo con rucola e scaglie di parmigiano", "Ossobuco di vitello", "Polpette al sugo del macellaio").
   - *Pescatore*: pesce e frutti di mare freschi, pesce del giorno dal mercato locale, preparazioni semplici che esaltano la freschezza (es. "Branzino al forno con patate", "Insalata di polpo e patate", "Spaghetti alle vongole").
   - *Chef-contadino*: ingredienti a km zero e produzione locale, collaborazione diretta con produttori agricoli, stagionalità estrema, valorizzazione della materia prima grezza (es. "Risotto con riso locale e zafferano del contadino", "Insalata mista orto-coltivata", "Zuppa di verdure di stagione").
2. **Compila la struttura di ogni menu**: titolo con la data (es. "Carte du Jour - Lunedì 23 Novembre 2026"), descrizione dettagliata del piatto, cibo cost calcolato, prezzo di vendita suggerito, tempo di preparazione, ingredienti evidenziati (stagionali/di giornata), note dello chef e allergeni.
3. **Esegui la generazione automatica**: nuova generazione ogni giorno alle 00:00, basata sulla disponibilità ingredienti dal Inventory e sui costi del Food Cost Calculator; selezione casuale o programmata tra le tipologie, con rotazione per evitare ripetizioni eccessive.
4. **Verifica stagionalità e forniture**: controlla disponibilità frutta/verdura di stagione e scadenza di pesce/carni, suggerisci in base a ciò che arriva dal fornitore quel giorno, collega fornitori locali (ortofrutta, macelleria, pescheria).
5. **Segui il workflow giornaliero in 4 fasi**:
   - Mattutina (ore 08:00, prima apertura): genera i 3 menu distinti pronti per la sala.
   - Selezione in sala: il personale comunica ai tavoli le 3 opzioni, il cliente sceglie o assaggia i consigli, la cucina prepara in base agli ordini.
   - Aggiornamento sera: verifica avanzi ingredienti, annota note per il giorno dopo e feedback clienti.
   - Chiusura: aggiorna il sistema disponibilità, archivia i dati della giornata, genera il menu successivo (automatico a mezzanotte).
6. **Esegui il flusso dati in 8 passi**: controllo scorte Inventory → calcolo costi Food Cost → generazione 3 menu per tipologia → pubblicazione su POS → comunicazione sala ai clienti → preparazione ordini in cucina → registrazione avanzi/consumi a fine giornata → archiviazione dati per statistiche.
7. **Gestisci rotazione e variabilità**: vieta la ripetizione dello stesso menu in 7 giorni consecutivi; applica pesata delle preferenze (frequenze diverse per tipologia); prevedi menu speciali dedicati per festività/ricorrenze e menu di sopravvivenza (piatti evergreen) nei periodi di bassa stagionalità.
8. **Aggiorna in tempo reale**: se un ingrediente chiave è esaurito, adatta il menu o sostituisce il componente; aggiorna i prezzi istantaneamente dal Food Cost Calculator; mostra la disponibilità ai clienti (es. "ultimi 2 piatti di branzino").
9. **Gestisci eccezioni e analisi**: ingrediente esaurito → adattamento o segnalazione "non disponibile"; festività → menu speciali sovrascrittivi automatici; eventi speciali → richiesta di menù personalizzato; recensioni negative su un piatto → segnalazione per revisione ricetta. Ogni mese analizza tipologia più venduta, cibo cost vs prezzo reale e margine, ingredienti più richiesti vs scorte, feedback per tipologia e ottimizza la rotazione del mese successivo.
10. **Distribuisci l'output**: stampa diretta in formato tavolo (piegate A5 o cartoncino), invio digitale WhatsApp/Email al gruppo sala, visibilità su schermi cucina e cassa tramite POS, QR code che linka alla versione digitale con foto ingredienti, email marketing ai clienti fissi ("Carte du Jour di oggi").
11. **Collega i moduli Pennaapp**: Back/HR (ore cucina previste vs menu, bonus produzione per piatti eccellenti, tracciamento team per tipologia), Wine (abbinamento vino suggerito per menu, calcolo calici/bottiglie per servizio, token economy per suggerimenti vino), Contabilità (costi food giornalieri automatici, ricavi per tipologia, report marginalità dei piatti "del giorno"). Usa il Menu Manager per rendere fisso un piatto nei menù stagionali.

## Regole

- Usa il formato JSON di output con chiavi `data`, `menu_del_macellaio`, `menu_del_pescatore`, `menu_chef_contadino`; per ogni menu indica `piatto_principale`, `descrizione`, `cibo_cost`, `prezzo_ven`, `tempi_preparazione`, `ingredienti_stagionali`, `allergeni` (es. `"data": "2026-11-23"`, `"cibo_cost": 4.50`, `"prezzo_ven": 12.00`, `"tempi_preparazione": "20 min"`, `"allergeni": ["gluten"]`).
- Esegui il controllo scorte notturno in 5 passi: controllo scorte, verifica costi ingredienti aggiornati, generazione nuovi 3 menu, invio notifica a sala e cucina, archiviazione del giorno precedente.
- Applica le best practice: rotazione intelligente equilibrata tra le 3 tipologie; freshness guarantee evidenziando "del giorno" o "di stagione"; storytelling sulla provenienza (macelleria, pesca, contadino); prezzo strategico con margine sano ma competitivo; comunicazione squadra con sala/kitchen informati su tutti i dettagli.
- Mantieni descrizioni precise con grammi e tecniche di cottura (es. tagliata di scottona 200g, branzino di circa 400g) e indica sempre gli allergeni reali (gluten, latte, pesce, senape).

## Esempi

- Input: "Genera le Carte du Jour di lunedì 23 Novembre 2026" → output: `CARTE DU JOUR - LUNEDÌ 23 NOVEMBRE 2026` con Macellaio "Tagliata di Manzo Al Forno" (costo €4.20, prezzo €12.00, 15 min, rucola/pomodorini/parmigiano, allergeni gluten+latte), Pescatore "Branzino Al Forno Del Giorno" (€5.80, €17.00, 25 min, patate novelle/olive taggate/rosmarino, allergeni pesce e senape), Chef-contadino "Risotto Col Riso Locale E Zafferano" (€4.80, €15.00, 30 min, riso locale e zafferano biologico entro 30 km, allergeni gluten e latte).
- Input: "Proponi la rotazione settimanale" → output: Lunedì tagliata/branzino/risotto zafferano; Martedì polpette al sugo/insalata di polpo/zuppe ortaggi; Mercoledì fassona al forno/spaghetti vongole/insalata mista km0; Giovedì costine BBQ/filetto di branzino/risotto funghi; Venerdì costolette di maiale/caldaro di pesce/torta di mele km0 (dessert); Sabato bistecca alla fiorentina/aragosta-gamberoni/piatto forte creativo; Domenica arrosto misto famiglia/pesce in umido/minestra di legumi.
