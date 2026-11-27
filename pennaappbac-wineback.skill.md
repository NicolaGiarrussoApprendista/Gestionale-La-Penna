# Pennaapp WineBack

**ID:** sk_t6QS_bO7Mqnv  
**Slug:** pennaapp-wineback-9c4c790ed069  
**Descrizione:** Carta dei vini digitale con filtri intelligenti per sommelier e clienti

## Panoramica
App colorata e interattiva per gestire la carta dei vini. Si collega direttamente all'archivio articoli (macrocategoria **Wine**) e trasforma i dati in una carta dei vini digitale scrollabile, ricercabile e filtratile. Il cuore è un **motore di ricerca guidato a 5 domande** che permette anche a un sommelier junior (o cameriera) di trovare il vino perfetto per il cliente in pochi secondi.

## Funzionalità Principali

### 1. Sincronizzazione Archivio Articoli → WineBack
- **Source of Truth**: Archivio Articoli (macrocategoria `Wine` dalla skill Inventory & Procurement)
- **Sync automatico**: Ogni modifica all'archivio (nuovo vino, prezzo aggiornato, scorta esaurita) si riflette in tempo reale su WineBack
- **Campi mappati dall'archivio**:
  - Codice articolo → ID vino
  - Nome → Etichetta
  - Marchio → Cantina/Produttore
  - Sottocategoria → Tipologia (Rosso, Bianco, Bollicine, Rosato, Dolce, Fortificato)
  - UVaggio/Uvaggio → Vitigni
  - Regione/Zona → Denominazione
  - Annata → Vintage
  - Gradazione alcolica → ABV%
  - Prezzo acquisto → Costo cantina
  - Prezzo rivendita (×3 per wine) → Prezzo carta
  - Barcode → Per inventario rapido
  - Giacenza → Disponibilità tempo reale (badge "ULTIME 3 BOTTIGLIE")
  - Note degustazione → Scheda tecnica
  - Foto etichetta → Visual card

### 2. Carta dei Vini Digitale - Scrollabile
**Visualizzazione principale** (stile "infinite scroll" o paginazione fluida):
- **Card vino** responsive (mobile-first, 1 colonna; tablet 2; desktop 3-4)
- **Info visibili per card**:
  - Foto etichetta (thumb)
  - Nome vino + Annata
  - Cantina + Denominazione
  - Colore badge (Rosso 🔴, Bianco ⚪, Bollicine 🥂, Rosato 🌸, Dolce 🍯)
  - Prezzo carta (prominente)
  - Badge disponibilità: ✅ Disponibile | ⚠️ Poche | ❌ Esaurito
  - Quick-tags: UVaggio, Abbinamento principale, Prezzo fascia

**Ordinamenti disponibili**:
- Prezzo crescente/decrescente
- Alfabetico (Cantina / Vino)
- Per colore (Rosso → Bianco → Bollicine → Rosato → Dolce)
- Per regione
- "Consigliati dallo Chef" (tag manuale)
- "Best seller" (dati POS)

### 3. MOTORE RICERCA GUIDATA - "5 Domande per il Vino Perfetto"
**Il cuore dell'UX**: Un wizard a step che guida l'utente (sommelier junior o cliente) attraverso max 5 domande. **Ogni risposta FILTRA ESCLUDENDO** i vini non compatibili. Il contatore risultati si aggiorna in tempo reale.

#### Flusso Domande (ordinate per potere discriminante):

| Step | Domanda | Opzioni | Logica Filtro (ESCLUSIONE) |
|------|---------|---------|----------------------------|
| **1** | **Colore / Tipologia** | 🔴 Rosso • ⚪ Bianco • 🥂 Bollicine • 🌸 Rosato • 🍯 Dolce/Fortificato | Esclude tutte le altre tipologie |
| **2** | **Fermo o Mosso** | 🍷 Fermo • 🥂 Mosso (Bollicine/Spumante) • 🍾 Champagne/Metodo Classico | Se "Fermo" → esclude Bollicine/Spumanti; se "Mosso" → esclude fermi |
| **3** | **Abbinamento / Momento** | 🍽️ Antipasti • 🍝 Primi • 🥩 Carni rosse • 🐟 Pesce/Crostacei • 🧀 Formaggi • 🍕 Pizza • 🍰 Dolce • 🍻 Aperitivo • 🧘 Meditazione | Esclude vini non taggati per quell'abbinamento (tag multiplo ammesso) |
| **4** | **UVaggio / Vitigno Preferito** | Sangiovese • Nebbiolo • Barbera • Pinot Noir • Merlot • Cabernet • Chardonnay • Sauvignon • Pinot Grigio • Vermentino • Glera • Nero d'Avola • Aglianico • *Altro (cerca...)* | Esclude vini che NON contengono quel vitigno (se blend, conta se presente >15%) |
| **5** | **Fascia Prezzo** | 💚 < 25€ • 💛 25-40€ • 🧡 40-60€ • ❤️ 60-100€ • 💎 > 100€ • 🎯 "Non importa" | Esclude vini fuori fascia |

#### Comportamento UX Chiave:
- **Contatore live**: "Trovati **12** vini su 247" (si aggiorna a ogni click)
- **Skip opzionale**: Utente può saltare una domanda ("Non so / Non importa")
- **Back navigation**: Può tornare indietro e cambiare risposta → rifiltra
- **Reset one-click**: "Ricominci da capo"
- **Risultato finale**: Lista filtrata ordinata per "Best Match" (score: abbinamento + prezzo + disponibilità + rating)

### 4. Scheda Tecnica Vino (Modal/Detail View)
Click su card → apre modal/slide-in con:
- Foto etichetta full-size (zoomabile)
- Scheda completa: Cantina, Regione, Denominazione, Annata, UVaggio %, ABV%, Formato (0.75L, 1.5L, 0.375L)
- Note degustazione strutturate: Colore, Profumo, Gusto, Abbinamenti ideali
- **Storico prezzi** (ultimi 3 DDT caricati)
- **Giacenza reale** + posizione cantina (scaffale/reparto)
- **Badge speciali**: Biologico, Biodinamico, Naturale, Vegan, Presidio Slow Food
- **Azioni**: "Aggiungi al conto tavolo X" • "Segna come consigliato" • "Nascondi carta (esaurito)"

### 5. Modalità "Sommelier Assist" (Per staff)
- Attivabile da header: 🎓 **Modalità Sommelier**
- Mostra: Margine % per vino, Costo cantina, Ultimo acquisto, Rotazione mensile
- Suggerisce: "Alternative simili se esaurito" (stesso uvaggio/regione/prezzo)
- Quick-pairing: "Con questo piatto → questi 3 vini"

### 6. Modalità "Cliente / Tavolo" (QR Code)
- Genera QR code per tavolo → apre carta filtriata solo vini **disponibili** (nasconde esauriti)
- Semplificata: Solo 3 domande (Colore → Abbinamento → Prezzo)
- Cliente sceglie → notifica push a sommelier/sala con tavolo e vino scelto
- "Chiama sommelier" button integrato

## Architettura Dati

### Modello Vino (estende Articolo macrocategoria Wine)
```json
{
  "id": "WINE001",
  "codice_archivio": "WINE001",
  "nome": "Chianti Classico Riserva",
  "annata": 2019,
  "cantina": "Castello di Ama",
  "regione": "Toscana",
  "denominazione": "Chianti Classico DOCG",
  "tipologia": "Rosso",
  "fermo_mosso": "Fermo",
  "uvaggio": [{"vitigno": "Sangiovese", "percentuale": 90}, {"vitigno": "Canaiolo", "percentuale": 10}],
  "vitigno_principale": "Sangiovese",
  "abbinamenti_tag": ["carni_rosse", "formaggi_stagionati", "primi_strutturati", "meditazione"],
  "prezzo_carta": 46.50,
  "prezzo_acquisto": 15.50,
  "margine_pct": 66.7,
  "glicenza": 24,
  "posizione_cantina": "Scaffale A3 - Reparto Rossi Toscana",
  "foto_etichetta_url": "https://cdn.pennaapp.com/wine/WINE001.jpg",
  "note_degustazione": {
    "colore": "Rosso rubino intenso con riflessi granati",
    "profumo": "Frutti rossi maturi, violetta, spezie dolci, tabacco",
    "gusto": "Strutturato, tannini vellutati, finale persistente"
  },
  "certificazioni": ["Biologico"],
  "formati_disponibili": [{"formato": "0.75L", "prezzo": 46.50, "giacenza": 24}, {"formato": "1.5L", "prezzo": 95.00, "giacenza": 3}],
  "best_seller_rank": 3,
  "chef_recommended": true,
  "ultimo_ddt": "2026-11-20",
  "created_at": "2025-03-15",
  "updated_at": "2026-11-23"
}
```

### Indici di Ricerca (per performance filtri)
- `by_tipologia`: Rosso/Bianco/Bollicine/Rosato/Dolce
- `by_fermo_mosso`: Fermo/Mosso
- `by_abbinamento`: Array tag → inverted index
- `by_vitigno_principale`: String exact match
- `by_fascia_prezzo`: Range numerico
- `by_disponibilita`: Boolean (giacenza > 0)

## Integrazioni Pennaapp Ecosystem

| Modulo | Integrazione |
|--------|--------------|
| **Inventory & Procurement** | Sync real-time: giacenza, prezzo acquisto, nuovo DDT → aggiorna prezzo carta (×3) |
| **Food Cost Excel** | Storico prezzi DDT visibile in scheda tecnica |
| **POS System** | Vendite per vino → best seller rank, rotazione, alert "sotto scorta minima" |
| **Menu Seasonal** | Vini in abbinamento piatti stagionali → tag "menu_autunno_2026" |
| **Daily Menus** | Vino del giorno → badge prominente in carta |
| **Food & Beverage Pairing** | Abbinamenti predefiniti per piatti → tag abbinamento |
| **Wine Cellar Manager** | Schede tecniche complete, foto etichette, annate storiche |
| **HR Back** | Token economy: vendita vino consigliato = token per sala |
| **Finance** | Margine per vino, analisi rotazione, investimento cantina |

## Workflow Operativi

### A. Nuovo Vino in Cantina (da DDT)
1. Carico DDT → Inventory aggiorna archivio articoli (macrocategoria Wine)
2. WineBack riceve webhook → crea/aggiorna scheda vino
3. Se nuovo: richiede compilazione campi extra (uvaggio %, abbinamenti, note degustazione, foto)
4. Pubblica automaticamente in carta digitale

### B. Vino Esaurito
1. Giacenza = 0 (da vendita POS o inventario)
2. WineBack: badge ❌ "Esaurito" + nasconde da modalità Cliente/QR
3. Sommelier Assist: suggerisce 3 alternative simili (stesso uvaggio/regione/prezzo ±15%)
4. Alert a acquisti: "Riordino urgente: Chianti Classico Riserva"

### C. Cambio Annata
1. Nuovo DDT con annata diversa
2. WineBack: mantiene scheda storica, crea nuova versione annata
3. Cliente vede "Annata 2019" e "Annata 2020" come opzioni separate
4. Note degustazione specifiche per annata

### D. Inventario Periodico
1. Scan barcode bottiglie → aggiorna giacenza reale
2. WineBack ricalcola disponibilità
3. Report: "Vini fermi da > 6 mesi" → azione: promozione/sconto

## UX/UI Specifiche

### Palette Colori WineBack (coerente Pennaapp)
- **Rosso Vino**: #7B1113 (primary per vini rossi)
- **Oro Bianco**: #D4A843 (per bianchi)
- **Argento Bollicine**: #C0C0C0 (per bollicine)
- **Rosa Rosato**: #E8B4B8 (per rosati)
- **Ambra Dolce**: #C19A6B (per dolci/fortificati)
- **Verde Disponibile**: #2E7D32
- **Arancione Poche**: #F57C00
- **Rosso Esaurito**: #C62828

### Componenti UI Riutilizzabili
- `WineCard` (grid/list view)
- `FilterWizard` (5-step guided search)
- `FilterChips` (filtri attivi visuali, rimovibili singolarmente)
- `WineDetailModal` (scheda tecnica)
- `AvailabilityBadge` (real-time stock)
- `PriceTag` (con margine visibile in modalità sommelier)
- `QRCodeGenerator` (per tavolo)
- `AlternativeSuggester` (quando esaurito)

### Responsive Breakpoints
- **Mobile** (< 640px): 1 colonna, wizard full-screen, bottom sheet per dettaglio
- **Tablet** (640-1024px): 2 colonne, wizard sidebar
- **Desktop** (> 1024px): 3-4 colonne, wizard modal centered

## API Endpoints Richiesti (Pennaapp Backend)

```
GET    /api/wineback/catalogo              # Lista paginata/filtrata
GET    /api/wineback/catalogo/{id}         # Scheda completa
POST   /api/wineback/filtra                # Filtro multiplo (usato da wizard)
GET    /api/wineback/filtri/opzioni        # Opzioni per ogni step wizard (conteggi)
POST   /api/wineback/qr/genera             # Genera QR per tavolo
GET    /api/wineback/alternative/{id}      # Alternative se esaurito
GET    /api/wineback/stats/sommelier       # Stats per modalità sommelier
POST   /api/wineback/sync/archivio         # Webhook da Inventory
```

## Esempi Flusso Utente

### Sommelier Junior - Cliente chiede "Un rosso per la fiorentina, sotto i 50€"
1. Apre WineBack → Modalità Sommelier Assist
2. Step 1: Click 🔴 **Rosso** → Trovati 89 vini
3. Step 2: Click 🍷 **Fermo** → Trovati 89 (tutti fermi)
4. Step 3: Click 🥩 **Carni rosse** → Trovati 34
4. Step 4: Salta (cliente non sa vitigno)
5. Step 5: Click 💛 **25-40€** → **Trovati 8 vini**
6. Risultato: Lista 8 vini ordinati per best match
7. Click primo → Vede scheda, margine 68%, giacenza 12, scaffale A3
8. Consiglia: "Le consiglio il Chianti Classico Riserva 2019, struttura perfetta per la fiorentina"

### Cliente al Tavolo - QR Code
1. Scansiona QR → Apre carta Cliente
2. Step 1: Sceglie 🥂 **Bollicine** (per aperitivo)
3. Step 2: Solo 🥂 **Mosso** disponibile
4. Step 3: Sceglie 🍻 **Aperitivo**
5. Step 4: Salta
5. Step 5: Sceglie 💚 **< 25€**
6. Vede 3 bollicine aperitivo sotto 25€
7. Click "Prosecco Brut" → "Ordina questo vino" → Notifica a sala: "Tavolo 12: Prosecco Brut"

## Metriche di Successo
- ⏱️ **Tempo ricerca sommelier junior**: < 30 secondi per risultato
- 🎯 **Accuratezza suggerimento**: > 90% clienti soddisfatti (survey post-pasto)
- 📈 **Vendita vini "consigliati"**: +25% vs vini non suggeriti
- 🔄 **Rotazione cantina**: Riduzione vini fermi > 6 mesi del 40%
- 💰 **Margine medio vino venduto**: Mantenuto > 65% (target ×3)

## Note Tecniche Implementazione

### Frontend Stack Suggerito
- **React/Vue** + TypeScript
- **TanStack Query** per caching/sync real-time
- **Zustand/Redux** per stato filtri wizard
- **Framer Motion** per animazioni wizard step
- **React Hook Form** per step wizard
- **PWA** per funzionamento offline cantina (service worker)

### Backend
- **Supabase/PostgreSQL** con indici GIN per tag abbinamenti, full-text search su note degustazione
- **Realtime subscriptions** per giacenza live
- **Edge Functions** per wizard filtering (velocità < 100ms)
- **Image CDN** per foto etichette (WebP, responsive sizes)

### Sync Strategy
- **Event-driven**: Inventory → Kafka/Message Queue → WineBack sync
- **Fallback**: Polling ogni 5 min se webhook fallisce
- **Conflict resolution**: Archivio articoli = source of truth per prezzo/giacenza; WineBack = source of truth per campi extra (note, abbinamenti, foto)

---

## Collegamento Diretto: Archivio Articoli Excel (Food Cost Excel Link)
Il modulo **Food Cost Excel Link** (skill `pennaappbac-food-cost-excel`) già gestisce:
- Caricamento foto DDT → aggiornamento prezzo acquisto
- Calcolo automatico prezzo rivendita ×3 per macrocategoria Wine
- File nominati `DDT_YYYY-MM-DD.xlsx` con sovrascrittura same-day

**WineBack si aggancia a questo flusso**: ogni volta che il Food Cost Excel processa un DDT con articoli Wine, emette evento `wine.price.updated` che WineBack consuma per aggiornare `prezzo_carta` e `prezzo_acquisto` in real-time. Nessun doppio inserimento dati.

---

**Status**: Skill definita completamente. Pronta per implementazione frontend + backend API.