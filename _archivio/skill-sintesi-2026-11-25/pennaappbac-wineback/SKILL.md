---
name: pennaappbac-wineback
description: Gestisce la carta dei vini digitale con sincronizzazione dall'archivio articoli, ricerca guidata a 5 domande, schede tecniche, modalità Sommelier Assist e QR code per i clienti al tavolo. Usala per filtrare vini per colore, abbinamento e prezzo, pubblicare nuove annate, suggerire alternative esaurite o configurare API e UI della carta.
---

# Pennaapp WineBack

Realizza la carta dei vini digitale interattiva collegata all'archivio articoli (macrocategoria `Wine`), con wizard di ricerca guidata e disponibilità in tempo reale.

## Procedura

1. **Sincronizza l'archivio articoli (source of truth)**: mappa Codice articolo→ID vino, Nome→Etichetta, Marchio→Cantina/Produttore, Sottocategoria→Tipologia (Rosso, Bianco, Bollicine, Rosato, Dolce, Fortificato), UVaggio→Vitigni, Regione/Zona→Denominazione, Annata→Vintage, Gradazione alcolica→ABV%, Prezzo acquisto→Costo cantina, Prezzo rivendita ×3→Prezzo carta, Barcode→inventario rapido, Giacenza→disponibilità (badge "ULTIME 3 BOTTIGLIE"), Note degustazione→scheda tecnica, Foto etichetta→visual card; rifletti ogni modifica in tempo reale via webhook.
2. **Renderizza la carta scrollabile**: card responsive mobile-first (1 colonna <640px, 2 tablet 640-1024px, 3-4 desktop >1024px) con foto etichetta, nome + annata, cantina + denominazione, badge colore (Rosso 🔴, Bianco ⚪, Bollicine 🥂, Rosato 🌸, Dolce 🍯), prezzo carta prominente, badge disponibilità (✅ Disponibile, ⚠️ Poche, ❌ Esaurito) e quick-tag UVaggio/abbinamento principale/fascia prezzo; abilita gli ordinamenti per prezzo crescente/decrescente, alfabetico (Cantina/Vino), colore (Rosso→Bianco→Bollicine→Rosato→Dolce), regione, "Consigliati dallo Chef" (tag manuale) e "Best seller" (dati POS).
3. **Implementa il wizard "5 Domande per il Vino Perfetto"**: ogni risposta filtra per esclusione e aggiorna il contatore; disponi gli step per potere discriminante:
   - Step 1 Colore/Tipologia: 🔴 Rosso, ⚪ Bianco, 🥂 Bollicine, 🌸 Rosato, 🍯 Dolce/Fortificato → esclude tutte le altre tipologie.
   - Step 2 Fermo o Mosso: 🍷 Fermo, 🥂 Mosso (Bollicine/Spumante), 🍾 Champagne/Metodo Classico → se Fermo esclude bollicine/spumanti, se Mosso esclude i fermi.
   - Step 3 Abbinamento/Momento: 🍽️ Antipasti, 🍝 Primi, 🥩 Carni rosse, 🐟 Pesce/Crostacei, 🧀 Formaggi, 🍕 Pizza, 🍰 Dolce, 🍻 Aperitivo, 🧘 Meditazione → esclude vini non taggati (tag multipli ammessi).
   - Step 4 Uvaggio/Vitigno: Sangiovese, Nebbiolo, Barbera, Pinot Noir, Merlot, Cabernet, Chardonnay, Sauvignon, Pinot Grigio, Vermentino, Glera, Nero d'Avola, Aglianico, Altro (cerca...) → esclude vini senza il vitigno (nei blend conta se presente >15%).
   - Step 5 Fascia prezzo: 💚 <25€, 💛 25-40€, 🧡 40-60€, ❤️ 60-100€, 💎 >100€, 🎯 "Non importa" → esclude i vini fuori fascia.
4. **Completa l'UX del wizard**: contatore live ("Trovati 12 vini su 247"), skip opzionale ("Non so / Non importa"), back navigation con rifiltraggio, reset one-click ("Ricominci da capo"), risultato finale ordinato per Best Match (score = abbinamento + prezzo + disponibilità + rating); usa `FilterChips` per i filtri attivi visuali e rimovibili singolarmente.
5. **Apri la scheda tecnica del vino** al click sulla card: foto etichetta full-size zoomabile, cantina, regione, denominazione, annata, uvaggio %, ABV%, formato (0.75L, 1.5L, 0.375L), note degustazione strutturate (colore, profumo, gusto, abbinamenti ideali), storico prezzi degli ultimi 3 DDT, giacenza reale e posizione cantina (scaffale/reparto), badge speciali (Biologico, Biodinamico, Naturale, Vegan, Presidio Slow Food); azioni "Aggiungi al conto tavolo X", "Segna come consigliato", "Nascondi carta (esaurito)".
6. **Attiva la Modalità Sommelier Assist** (🎓 dall'header) per lo staff: mostra margine %, costo cantina, ultimo acquisto e rotazione mensile; suggerisce alternative simili se esaurito (stesso uvaggio/regione/prezzo) e il quick-pairing "Con questo piatto → questi 3 vini".
7. **Genera la Modalità Cliente/Tavolo via QR code**: apre una carta filtrata solo sui vini disponibili (nasconde gli esauriti), con wizard semplificato a 3 domande (Colore→Abbinamento→Prezzo); la scelta invia una notifica push a sommelier/sala con tavolo e vino scelto; include il pulsante "Chiama sommelier".
8. **Gestisci i workflow operativi**:
   - Nuovo vino da DDT: carica DDT → Inventory aggiorna l'archivio Wine → webhook crea/aggiorna la scheda → se è nuovo richiedi uvaggio %, abbinamenti, note degustazione e foto → pubblica automaticamente in carta.
   - Vino esaurito: giacenza = 0 da POS o inventario → badge ❌ "Esaurito" e nascondi dalla modalità Cliente/QR → proponi 3 alternative simili (stesso uvaggio/regione/prezzo ±15%) → alert acquisti "Riordino urgente: Chianti Classico Riserva".
   - Cambio annata: nuovo DDT con annata diversa → mantieni la scheda storica e crea una nuova versione → mostra "Annata 2019" e "Annata 2020" come opzioni separate, con note degustazione specifiche.
   - Inventario periodico: scan barcode bottiglie → aggiorna la giacenza reale → ricalcola la disponibilità → report "Vini fermi da > 6 mesi" da promuovere/scontare.
9. **Modella i dati del vino** con `id`, `codice_archivio`, nome, annata, cantina, regione, denominazione, tipologia, `fermo_mosso`, uvaggio [{vitigno, percentuale}], `vitigno_principale`, `abbinamenti_tag`, `prezzo_carta`, `prezzo_acquisto`, `margine_pct`, giacenza, `posizione_cantina`, `foto_etichetta_url`, `note_degustazione` (colore/profumo/gusto), certificazioni, `formati_disponibili`, `best_seller_rank`, `chef_recommended`, `ultimo_ddt`, created_at/updated_at; indicizza con `by_tipologia`, `by_fermo_mosso`, `by_abbinamento` (inverted index), `by_vitigno_principale` (exact match), `by_fascia_prezzo` (range), `by_disponibilita` (giacenza > 0).
10. **Collega i moduli Pennaapp**: Inventory & Procurement (sync real-time giacenza/prezzi, nuovo DDT → prezzo carta ×3); Food Cost Excel (storico prezzi DDT in scheda); POS System (vendite → best seller rank, rotazione, alert sotto scorta minima); Menu Seasonal (tag `menu_autunno_2026`); Daily Menus (badge vino del giorno); Food & Beverage Pairing (tag abbinamento); Wine Cellar Manager (schede tecniche, foto, annate storiche); HR Back (token per vendita vino consigliato); Finance (margine, rotazione, investimento cantina).
11. **Predispone le API**: `GET /api/wineback/catalogo` (lista paginata/filtrata), `GET /api/wineback/catalogo/{id}`, `POST /api/wineback/filtra`, `GET /api/wineback/filtri/opzioni` (conteggi per step), `POST /api/wineback/qr/genera`, `GET /api/wineback/alternative/{id}`, `GET /api/wineback/stats/sommelier`, `POST /api/wineback/sync/archivio` (webhook da Inventory).
12. **Usa i componenti e lo stack previsti**: `WineCard`, `FilterWizard` (5 step), `FilterChips`, `WineDetailModal`, `AvailabilityBadge`, `PriceTag`, `QRCodeGenerator`, `AlternativeSuggester`; React/Vue + TypeScript, TanStack Query, Zustand/Redux, Framer Motion, React Hook Form, PWA offline; Supabase/PostgreSQL con indici GIN e full-text search, realtime subscriptions, Edge Functions (<100ms), Image CDN WebP responsive; sync event-driven Inventory → Kafka/Message Queue → WineBack con fallback polling ogni 5 min.

## Regole

- Palette WineBack: Rosso Vino #7B1113, Oro Bianco #D4A843, Argento Bollicine #C0C0C0, Rosa Rosato #E8B4B8, Ambra Dolce #C19A6B, Verde Disponibile #2E7D32, Arancione Poche #F57C00, Rosso Esaurito #C62828.
- Archivio articoli = source of truth per prezzo/giacenza; WineBack = source of truth per campi extra (note, abbinamenti, foto); consuma l'evento `wine.price.updated` emesso da Food Cost Excel Link quando un DDT contiene articoli Wine, aggiornando `prezzo_carta` e `prezzo_acquisto` in tempo reale senza doppio inserimento dati.
- Rispetta le metriche: ricerca sommelier junior < 30 secondi, accuratezza > 90% clienti soddisfatti (survey post-pasto), vini consigliati +25% di vendita, riduzione del 40% dei vini fermi > 6 mesi, margine medio > 65% (target ×3).
- Mostra solo vini disponibili nella modalità Cliente; non inventare uvaggi o note mancanti: richiedi la compilazione dei campi extra prima della pubblicazione in carta.

## Esempi

- **Sommelier junior, cliente chiede "un rosso per la fiorentina, sotto i 50€"**: Step 1 🔴 Rosso → 89 vini; Step 2 🍷 Fermo → 89; Step 3 🥩 Carni rosse → 34; Step 4 salta (vitigno sconosciuto); Step 5 💛 25-40€ → 8 vini ordinati per best match; click sul primo → margine 68%, giacenza 12, scaffale A3; consiglio "Le consiglio il Chianti Classico Riserva 2019, struttura perfetta per la fiorentina".
- **Cliente al tavolo con QR code**: scansiona QR → carta Cliente; 🥂 Bollicine → 🥂 Mosso → 🍻 Aperitivo → salta → 💚 <25€ → 3 bollicine aperitivo; click "Prosecco Brut" → "Ordina questo vino" → notifica in sala "Tavolo 12: Prosecco Brut".
