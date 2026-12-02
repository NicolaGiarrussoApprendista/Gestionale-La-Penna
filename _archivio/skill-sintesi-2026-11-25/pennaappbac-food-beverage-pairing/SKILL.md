---
name: pennaappbac-food-beverage-pairing
description: Crea abbinamenti cibo-bevanda (vino, beer, cocktail), schede tecniche piatto-bevanda, vino del giorno e token economy per il briefing pre-servizio di sala e cucina. Usala per briefing serali, abbinamenti ai piatti, selezione del vino del giorno o assegnazione di token al personale di sala.
---

# Food & Beverage Pairing

Genera il sistema di abbinamenti e il briefing giornaliero sala-cucina, includendo schede tecniche, vino del giorno, token economy e integrazioni con gli altri moduli Pennaapp.

## Procedura

1. **Assegna gli abbinamenti per categoria di piatto** secondo la tabella:
   - Antipasti: Bianco fresco e aromatico (Pinot Grigio, Vermentino); Lager leggere; aperitivi (Spritz, Negroni).
   - Primi piatti: Bianco strutturato (Chardonnay, Fiano) per cremosi, Rosso leggero (Chianti) per sughi di pomodoro; Ale medie; analcolici fruttati.
   - Secondi piatti: Rosso corposo (Sangiovese, Nebbiolo, Cabernet); Stout o Brown Ale per carni rosse; whiskey-based per carni alla griglia.
   - Secondi di pesce: Bianco aromatico (Vermentino, Sauvignon) o Rosato; Pilsner leggere; gin-based.
   - Dolci: Dolce (Moscato, Passito) o Vin Santo; beer da dessert; Limoncello o limoncello-based.
2. **Seleziona il vino del giorno**: 1 bottiglia consigliata per Bianco, Rosso e Rosato + 1 spumante/Metodo Classico per Bollicine; per ciascuna indica etichetta e cantina, annata, gradazione alcolica, note degustazione, piatti consigliati, prezzo al pubblico, quantità disponibile in scorta.
3. **Configura la token economy per la sala**: assegna 1 token per abbinamento corretto suggerito e venduto, 1 token per bottiglia/vino consigliato al tavolo, 1 token per recensione positiva che menziona il vino consigliato; calcola i token mensili e i premi (buoni, giorni di ferie aggiuntive, cene aziendali).
4. **Compila le schede tecniche piatto-bevanda** per ogni piatto del menù giornaliero/stagionale: nome piatto, cibo cost, prezzo di vendita, 3 abbinamenti vino + 3 beer + 3 cocktail prioritari, note sensoriali (perché funziona l'abbinamento), temperatura di servizio ideale, bicchiere consigliato.
5. **Formatta la scheda in JSON** con `piatto_id` (es. `rec_001`), `nome_piatto`, `cibo_cost`, `prezzo_ven`, array `abbinamenti` con `tipo`, `etichetta`, `cantina`, `annata`, `gr_alcolica`, `note`, `temp_servizio`, `bicchiere`, `token_se_venduto` (1 per vino, 0.5 per beer/cocktail) e `token_disponibili_oggi` (es. 50 token totali squadra).
6. **Prepara il briefing giornaliero (15 min prima del servizio)** in 4 fasi:
   - 30 min prima: caricare il menù dal Daily Menus Generator, selezionare il vino dal Wine Cellar Manager, calcolare i token giornalieri disponibili, preparare slide o documentazione.
   - 15 min prima: presentare 3 piatti con abbinamento, vino del giorno e quantità disponibile, token in palio, modifiche al menù, promozioni/piatti da spingere, distribuire le info "chi suggerisce cosa", Q&A rapide.
   - Durante il servizio: consigliare gli abbinamenti ai tavoli, assegnare token automaticamente se il cliente accetta, aggiornare in tempo reale in caso di esaurimento scorte.
   - A chiusura: conteggiare i token per squadra, aggiornare la dashboard, riconoscere i top performer, riportare quali abbinamenti hanno funzionato meglio.
7. **Sincronizza le integrazioni**: Daily Menus Generator (abbinamenti auto-generati, vino del giorno dal pool, token da vendite); Wine Cellar Manager (pool vini, schede tecniche, scorte in tempo reale, nuove annate/etichette); Food Cost Calculator (cibo cost, prezzo di vendita suggerito, marginalità vino/piatto); HR Back (token → buste paga/premi mensili, report sala, turni e performance); Menu Seasonal (nuovi abbinamenti al cambio stagione, archivio storico per analisi annue).
8. **Segui il flusso orario completo**: 08:00 caricare il menù da Daily Menus Generator; 08:30 Wine Cellar Manager propone 3 vini candidati; 09:00 assegnare gli abbinamenti ai 3 piatti principali; 09:15 briefing sala; 19:30 inizio servizio e consigli ai tavoli; 23:00 conteggio token; 23:30 dashboard aggiornata; 23:45 report serata ed eventuale premio; 00:00 reset token giornalieri/mensili.
9. **Distribuisci gli output**: slide briefing di 1-2 pagine a serata, dashboard token visibile in back office sala, schede tecniche stampate per cucina e sala, bigliettini token fisici o digitali, report mensile PDF a management e squadra.

## Regole

- Assegna token solo se il suggerimento vino è stato accettato dal cliente; non superare 50 token al mese per singolo membro; esegui il reset il primo giorno di ogni mese; mantieni la dashboard visibile a tutto il personale di sala.
- `token_system`: reset `00:00 giornaliero` o `01 del mese`; vino venduto 1 token/bottiglia; beer venduta 0.5 token/bottiglia; cocktail venduto 0.5 token/bicchiere; token massimo giornaliero 20 e mensile 50 per membro; premio a 40 token (buono €20); top performer a 60 token (cena aziendale).
- Temperature e bicchieri: Bianco 8-10°C, bicchiere stretto per preservare gli aromatici; Rosso 16-18°C, bicchiere largo per areazione; Rosato 10-12°C come il bianco; Bollicine 6-8°C, flute per il perlage; Birra chiara 5-7°C, tulipano; Birra scura 8-10°C, pinta; Cocktail a temperatura ambiente o con ghiaccio secondo ricetta.
- Aggiorna la squadra mensilmente sui nuovi abbinamenti; non forzare l'abbinamento se il cliente ha preferenze diverse; se non sei sicuro, suggerisci "domanda al sommelier"; usa lo stesso approccio in tutta la squadra per evitare contraddizioni; chiedi feedback ai clienti e sollecita recensioni positive.
- Collegamenti rapidi in app: vino del giorno da Wine Cellar Manager, menù del giorno da Daily Menus Generator, piaceri e premi da HR Back, costi e marginalità da Food Cost Calculator.

## Esempi

- **Scheda "Tagliata di Manzo Al Forno"** (12.00€, cibo cost 4.20€): Chianti Classico 2018 Tenuta San Guido, 13.5%, tannini morbidi che tagliano il grasso, 16-18°C, bicchiere Bordeaux a bordo grande, +1 token, margine 65%; Brown Ale "L'Artigianale Rossa" a 10-12°C in pinta, +0.5 token; Old Fashioned al Pepe Nero, +0.5 token.
- **Briefing serale 23 NOV 2026, ore 19:30 (servizio 20:00)**: team di 5; Vermentino DOCG Cantina Costantino (20 bottiglie, antipasti di mare/primi di pesce, 5 token in palio); Chianti Classico 2017 Tenuta X (30 bottiglie, secondi carne/formaggi stagionati, 8 token); piatti Tagliata 12.00€, Risotto ai frutti di mare 13.50€, Tiramisù 8.00€ con i relativi abbinamenti; 50 token squadra, obiettivo 40 token = buono €20; azioni: ricaricare il Vermentino, verificare le 20 bottiglie di Chianti, scegliere i vini del giorno per domani.
- **Dashboard mensile Novembre 2026**: membri con token giornalieri/mensili e premi (Maria 18/85, Luca 12/72, Giovanni 10/65, Francesca 15/55, Paolo 8/48 in attesa); totale 320 token, media 64; abbinamenti più venduti Chianti Classico (45) e Vermentino (38); piatti top Tagliata (52) e Risotto frutti di mare (38); obiettivo 350 token per il viaggio squadra; reset a 0 il mese successivo.
