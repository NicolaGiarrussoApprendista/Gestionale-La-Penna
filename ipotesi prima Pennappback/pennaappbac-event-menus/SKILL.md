---
name: pennaappbac-event-menus
description: Crea menù e preventivi personalizzati per eventi esterni (matrimoni, feste private, eventi aziendali, catering) con quantitativi, allergeni, vini e output operativi. Usala quando chiedono "menù per evento", "preventivo matrimonio", "catering", "menu corporate" o "cena gala".
---

# Event Menus Creator

Genera menù su misura per eventi fuori dal ristorante: piatti personalizzati, requisiti di servizio, quantità calcolate e strutture di prezzo complete.

## Procedura

1. **Identifica la tipologia di evento e applica i suoi requisiti**:
   - *Matrimoni*: menù degustazione per gli sposi, menu tradizionali o personalizzati per ospiti, piatti simbolici (taglio torta, primi piatti simbolo), orari servizio (cocktail, cena, dopo-notte), lista allergeni completa per tutti gli ospiti, menu bambini, menu per famiglie numerose.
   - *Feste private*: compleanni, anniversari, ricorrenze; menu a numero chiuso (prenotati); piatti preferiti dell'ospite/evento; durata e orari flessibili; integrazione torta/dolce finale; regali gastronomici per ospiti.
   - *Eventi aziendali/corporate*: cocktail reception, pranzi di lavoro, cene gala, menù light business, branding personalizzato (logo su piatti/bevande), menu per diete/restrizioni lavorative.
   - *Catering esterno*: servizio senza sala propria, packaging gourmet, montaggio buffet in location esterna, smontaggio e pulizia post-evento, personale di servizio dedicato.
2. **Raccolgli input evento** con i campi: `tipo_evento` (stringa), `data` (YYYY-MM-DD), `ospiti` (intero), `orario_inizio` e `orario_fine` (HH:MM), `budget_per_ospite` (numero, es. 80€ esclusivo vino/bevande), `restrizioni` (array di stringhe, es. vegetariano, senza glutine), `stile` (es. "rustico chic"), `luogo` (se esterno), `branding` (logo, colori tematici).
3. **Struttura il menu evento in tutte le sezioni**:
   - Copertina: nome evento, data e orario, luogo, numero ospiti attesi, branding/event theme.
   - Cocktail/Reception: finger food quantitativi, bevande di benvenuto, tempistiche giro.
   - Pranzo/Cena: antipasti (quantità per tavolo/ospite), primi, secondi, contorni, formaggi e frutta, dolce/torta, caffè e digestivi.
   - Lista allergeni: tabella per ciascun piatto, indicazioni celiachia, alternative per intolleranze.
   - Bevande e vini: lista vini abbinati per piatto, quantità stimate (bottiglie per tavolo), opzioni analcoliche, welcome drink.
   - Costi e preventivo: costo per ospite, costo totale stimato, acconti e modalità di pagamento, note extra.
4. **Calcola i quantitativi automaticamente** da numero ospiti confermati, orario evento (cena breve, serata lunga, tutto il giorno), tipo evento (matrimonio ≠ aziendale), preferenze dietetiche (vegetariano, senza glutine, ecc.) e storico consumi eventi simili. Applica la formula `quantità_piatto = (numero_ospiti × proporzione_tipo_evento) + arrotondamento`, con proporzioni: matrimonio cena completa 1 antipasto + 1 primo + 1 secondo + dolce per ospite; cocktail matrimonio 3-4 finger food a persona; aziendale pranzo 1 antipasto + 1 piatto unico.
5. **Personalizza i piatti**: scegli dal database ricette esistenti o crea nuove ricette, adatta le porzioni all'evento, integra ingredienti di stagione, collega i fornitori per le quantità extra necessarie.
6. **Calcola costi e preventivo**: food cost automatico da Food Cost Calculator, costo bevande da Wine Cellar Manager, margine del ristorante, preventivo consegnato al cliente; verifica le scorte con Inventory (import extra se necessario) e inserisce eventuali piatti fissi post-evento con Menu Manager.
7. **Genera gli output**: PDF preventivo formale brandizzato (5-10 pagine, via email), schede tecniche cucina stampate per la brigata, liste spesa fornitori, schede allergeni per stampa e cucina, checklist servizio con tempistiche e staff necessario, file Excel "Conto Evento" con celle modificabili, branding personalizzato con logo evento/ospiti, modulo feedback digitale (Google Forms/Typeform) e galleria foto per archivio marketing.
8. **Esegui l'evento**: coordina il personale di sala, gestisci cambiamenti last-minute e scorte in tempo reale, raccogli feedback post-evento; invia questionario di soddisfazione a capo evento/sposi, produci report economico (costo effettivo vs preventivo), feedback ingredienti (cosa ha funzionato/meno), archivia il menu per eventi futuri simili e documenta foto/ricordo.
9. **Applica personalizzazioni avanzate e politiche commerciali**: menu tematici per cultura/regione/stagione; gestione automatica di restrizioni dietetiche massali; budget tracking in tempo reale spese vs preventivo; modifiche last-minute registrate con aggiornamento preventivo; pacchetti ripetuti ("5 matrimoni = 5% sconto sul 6°"), tariffe alta/media/bassa stagione, sconti fidelizzazione e referral.
10. **Collega l'ecosistema Pennaapp**: HR Back (ore personale, turni straordinari/evento, bonus produzione), Food Cost (costi ingredienti in tempo reale, margini aggiornati durante la pianificazione, analisi costo per ospite storica), Wine Cellar (selezione vini automatica, calcolo bottiglie, token economy sommelier/servizio), Menu Seasonal (piatti evergreen incorporati), Daily Menus (piatti riusciti trasferiti ai menu giornalieri e feedback dalle prove). Usa inoltre gestionali matrimoniali per coordinamento sposi, noleggi (location/attrezzature/arredi), fotografi/videografi per orari, trasporti per ingredienti freschi, alloggi per destination wedding.

## Regole

- Prima di tutto fai sempre una consultazione preventiva (incontro/call con l'organizzatore) e un contratto chiaro su costi, acconti, cancellazioni, incluso/escluso; applica una politica cambiamenti entro 7-10 giorni dall'evento.
- Mantieni gli stessi standard di qualità del ristorante "normale" e tieni tutto lo staff informato su dettagli del menu e orari.
- Esempio quantità: matrimonio cena completa 120 ospiti → antipasti 120×1=120, primi 120×1=120, secondi 120×1=120, dolci 120×1=120, "bufere" 120×0.1=12 porzioni extra (errore/stoccaggio); totale piatti da preparare 444 porzioni escludendo le bufere.
- Usa i formati di output consigliati: PDF preventivo firmato/brandizzato, Excel conto evento, checklist cartacea giorno evento, modulo feedback digitale, galleria foto marketing.

## Esempi

- Input: matrimonio rustico chic "Matrimonio Rosa e Azzurro", 15 Giugno 2027, 18:00-23:00, 120 ospiti → output: cocktail 18:00-19:30 (caprese 120 pz, bruschetta tartufo 120, wrap salmone 60, mini quiche 80, patatine gourmet 150; Prosecco Brut 15 bottiglie/6L, 80 aperitivi, acqua/soft illimitati); cena 19:30-22:30 (antipasti 120+120, primi 60 risotto tartufo + 60 paccheri cinghiale, secondi 60 filetto al pepe + 60 cosciotto agnello, contorni 120+120, formaggi 40 assaggi, frutta 120, torta nuziale + 80 mini dolci, caffè illimitato); vini (15 Prosecco DOCG, 20 Chianti Classico, 20 Pinot Grigio, 10 Nerello Mascalese, 3 Limoncello); costo €78.50/ospite, food €9.420, bevande €3.200, totale €12.620, acconto 30% (€3.786), saldo 7 giorni prima; 15 vegetariani, 10 senza glutine, 8 intolleranti latticini, 5 pescetariani; tavoli da 10, 8 camerieri + 2 aiuto cuoco + 1 maître.
- Input: evento aziendale "Team Building Day Pennaapp", 23 Novembre 2026, 12:30-14:30, 50 dipendenti → output: ricezione 12:30-13:00 (50 mini sandwich salmone/avocado, 80 sticks verdure con hummus, caraffe acqua aromatizzata illimitate, 50 caffè); pranzo 13:00-14:15 (50 insalate pollo quinoa, 50 pane integrale, 50 frutta, option vegana tofu e senza glutine riso su richiesta); bevande (10 caraffe acqua, soft drink illimitati, caffè/tè, 50 bicchieri vino opt-in); note logistiche (sala convegni Pennaapp, audio/video, 3 camerieri + 1 maître, servizio 1h 15min, allestimento 30 min prima, smontaggio 30 min dopo); preventivo €28/ospite (food €1.400), acconto 50% €700 entro 7 giorni, saldo giorno evento, oppure pacchetto completo €35/ospite (€1.750).
