---
name: pennaappbac-menu-seasonal
description: Crea menù stagionali stampabili completi per osterie e ristoranti (copertina, cucina, pizzeria, vini, bar, serate speciali, allergeni) con PDF e versione digitale. Usala quando chiedono "menu stagionale", "menù autunno", "menù stampabile", "cambio stagione" o "lista vini".
---

# Menu Seasonal Creator

Genera menù stagionali stampabili e digitali coerenti col branding Pennaapp, integrando ricette, costi, vini e allergeni in tutte le sezioni.

## Procedura

1. **Acquisisci i dati della stagione** con il formato JSON: `stagione` (es. "Autunno 2026"), `data_inizio` (2026-09-01), `data_fine` (2026-11-30), `tema_colore` (es. "caldo/arancione"), `font_principal` (es. "Inter Bold"), `font_secondario` (es. "Inter Regular"); per ogni piatto in `piatti` inserisci `nome`, `sezione` (cucina|pizzeria|antipasto|ecc.), `cibo_cost`, `prezzo_ven`, `ingredienti`, `allergeni`; popola `lista_vini` con `bianche`, `bollicine`, `rosse` e la mappa `allergeni` (`piatto_id` → es. `["gluten","nuts"]`).
2. **Costruisci la struttura completa del menù** con tutte le sezioni:
   - Copertina: titolo stagione, logo o grafica coordinata, periodo di validità, eventi speciali stagionali.
   - Cucina: antipasti, primi piatti, secondi piatti, contorni, dolci, con cibo cost e prezzo di vendita per ciascun piatto.
   - Pizzeria (se presente forno a legna/pizza): pizze classiche (Margherita, Marinara, ecc.), pizze gourmet stagionali/creative, pizza al metro/porzioni, tempistiche cottura, costo ingredienti vs prezzo.
   - Liste vini: bianchi e bollicine (etichette locali, nazionali importanti, internazionali; per aperitivo, pesce, dolce) e rossi (leggeri/giovani, corposi/strutturati, da meditazione; abbinamento carni e formaggi).
   - Bar: cocktail signature, soft drink e analcolici, caffetteria, bibite, orari servizio bar.
   - Serate speciali: tema della serata, menù dedicati, promozioni legate, data prossima serata.
   - Allergeni: tabella per piatto, indicazioni cross-contaminazione, personale addestrato, informazioni per celiaci.
3. **Popola le sezioni dai moduli**: importa ricette e costi dal Food Cost Calculator, carica liste vini dal Wine Cellar Manager, inserisci descrizioni piatti dal Menu Manager, carica informazioni allergeni.
4. **Genera automaticamente il layout**: applica template grafico coerente col branding Pennaapp e la palette della stagione, calcola i prezzi di vendita dai margini desiderati con costi food sempre aggiornati, esegui impaginazione automatica con font diversi per sezione, logo personalizzato e note/promozioni speciali; genera PDF per la stampa, versione digitale HTML/QR code e anteprima su schermo.
5. **Distribuisci l'output**: download PDF stampabile A4/A5 (fronte/retro per tavoli), pubblicazione su tablet/menù digitale HTML5, stampa fisica per tavoli, condivisione via email/WhatsApp per eventi, QR code per smartphone e file Excel per cucina (preparazione/gestione scorte); sincronizza i prezzi con il POS e rispetta i formati supportati dal servizio di stampa.
6. **Gestisci il cambio stagione** (manuale o a data prefissata, es. 1 Settembre): archivia il vecchio menù nello "Storico Menù", genera il nuovo dalla template della stagione corrente, aggiorna i costi food dai moduli attivi, pubblica su tutti i canali (stampa e digitale), forma il personale su nuovi articoli/change; mantieni la storia dei menù passati per analisi performance (minimo 2-3 anni).
7. **Esegui modifiche in-stream durante la stagione**: aggiungi piatti temporanei "del giorno", rimuovi piatti la cui stagione ingredienti è terminata, aggiusta i prezzi secondo la variazione del costo ingredienti, aggiorna le liste vini con nuove annate.
8. **Ottimizza qualità e performance**: mantieni coerenza visiva tra stagioni, testa i prezzi con test A/B su piccoli gruppi di clienti, raccogli feedback su piatti nuovi/rimossi, analizza le performance stagionali anno su anno.

## Regole

- Ogni piatto deve riportare sia `cibo_cost` che `prezzo_ven`, oltre a ingredienti e allergeni; per i vini indica tipologia, gradazione, temperatura di servizio e note di degustazione (es. Ferrari Trentodoc Brut: metodo classico, 12.5%, 6-8°C, "perlage fine, note di mela verde"; Gavi di Gavi DOCG: bianco fermo, 12.0%, 10-12°C; Vermentino DOC: bianco fermo, 13.0%, 10-12°C).
- Nella sezione allergeni segnala glutine (con *), crostacei, frutta a guscio, latte e cross-contaminazione; ricorda che lo staff è disponibile per domande sugli ingredienti.
- Usa prezzi in formato italiano (es. € 8,00, € 12,00) e mantieni intestazioni e sottolineature coerenti nel template di stampa.

## Esempi

- Input: "Genera il menù Autunno 2026, 1 Settembre - 30 Novembre" → output: `MENU AUTUNNO 2026` con Antipasti (Crudité di stagione € 8,00; Zucca glassata € 9,50), Primi (Risotto alla zucca € 12,00; Tagliatelle al tartufo € 14,50), Secondi (Filetto al forno € 22,00; Brasato di vitello € 18,50), Contorni (Patate al forno € 5,00; Verdure grigliate € 6,00), Dolci (Tiramisù di stagione € 7,00; Crostata di mele € 6,50); vini bianchi/bollicine (Ferrari Trentodoc € 9,00/bottiglia, Pinot Grigio € 7,50, Vermentino Sardegna € 8,00) e rossi (Chianti Classico € 8,50, Barolo Riserva € 25,00, Nero d'Avola € 7,00); bar (Old Fashioned € 10,00, Negroni € 9,50); nota allergeni con glutine *, crostacei, frutta a guscio, latte e staff disponibile.
- Input: "Aggiorna la lista vini bianchi" → output: tre schede con etichetta, provenienza, tipologia, gradazione, temperatura di servizio e note degustazione di Ferrari Trentodoc Brut, Gavi di Gavi DOCG e Vermentino DOC.
