---
name: marketing-sales
description: Gestisce campagne marketing, promozioni, analisi vendite, engagement clienti e marginalità per ristoranti e aziende alimentari. Usala quando l'utente chiede di creare una campagna stagionale, un buono sconto, un report ricavi, il ROI di una promozione, il programma fedeltà o promozioni incrociate come "abbina un vino" e happy hour.
---

# Marketing & Sales

Gestisci campagne promozionali, analisi delle vendite e relazione con i clienti: dalla creazione dell'offerta al report finale di ROI.

## Procedura

1. **Crea la campagna** compilando `campagna`: `nome` (es. "Autunno 2026 Special"), `tipo` (`stagionale` | `giornaliera` | `evento_speciale` | `promozione_oraria`), `data_inizio`, `data_fine` (opzionale per campagne indefinite), `obiettivo` (es. "aumentare visitatori week-end"), `piatti_inclusi: []` (array di id piatto), `sconto_offerta` (percentuale o importo fisso), `target_clienti` (es. "nuovi clienti", "fidelizzati"). Genera campagne promozionali stagionali (autunno, primavera, estate, inverno) e offerte legate a menù stagionali (es. "Menù Autunno a prezzo speciale"), oltre a buoni sconto e promozioni per nuovi clienti.
2. **Imposta il pubblico target**: segmenta i clienti in base alla storia visite e alle spese precedenti (nuovi clienti, fidelizzati, clienti_dopo_lavoro).
3. **Lancia la promozione** sui canali social, email e in-restaurant; emetti buoni sconto digitali e codici promozionali (servizi email marketing Mailchimp, SendGrid; integrazioni Facebook Ads, Instagram).
4. **Configura le promozioni incrociate**:
   - "Abbina un vino" basato sulla macrocategoria `wine`;
   - "Sconto menù giornalieri" per incentivare le visite quotidiane;
   - "Happy hour" sulla `beverage category` con ×6 rivendita (es. 18:00-21:00, 20% su beverage e wine, `piatti_inclusi: []` = tutti i beverage).
5. **Monitora i risultati** con report vendite in tempo reale dai dati POS: analizza per piatto, menù e periodo; produci report ricavi giornalieri, settimanali e mensili; confronta la performance dei menù stagionali vs menù giornalieri. Compila `analisi_vendite` con `periodo` ("giornaliera", "settimanale", "mensile"), `totale_ricavi`, `totale_pietanze`, `per_piatto: []` (nome, quantita_venduta, ricavo, cibo_cost, margine percentuale) e `per_categoria: []` (categoria `wine`/`beverage`/`food`, totale_ricavi, percentuale_mix sul totale vendite).
6. **Analizza la marginalità**: confronta costo food vs prezzo vendita per piatto, calcola il margine per categoria (`wine`, `beverage`, `food`) e redige il report ROI delle campagne marketing.
7. **Gestisci l'engagement clienti**:
   - programma fedeltà con punti per visita e sconti dopo N visite (es. "Visita #10 = 10% di sconto sul prossimo pasto", "Dopo 5 visite = piatto omaggio a scelta"), con tracciamento automatico delle visite via telefono o email;
   - newsletter mensili con le novità del menù;
   - gestione recensioni e feedback clienti.
8. **Aggiusta la strategia** in base ai dati di performance raccolti.
9. **Chiudi la campagna** con report finale ROI e learnings.

## Regole

- Tutti i report sono in EUR; usa date ISO (es. "2026-09-01").
- Il sistema calcola automaticamente il margine di ogni piatto come `ricavo - cibo_cost`, espresso in percentuale.
- La segmentazione clienti si basa su storia visite e spese precedenti.
- Integrazione con POS per dati vendite automatici; supporto a buoni sconto digitali e codici promozionali.
- Integrazioni: Menu Manager per promozioni legate a piatti/stagioni; Inventory & Procurement per i report scorte impattate dalle promozioni; Food Cost Calculator per aggiornamento costi in tempo reale delle campagne; POS; email marketing (Mailchimp, SendGrid); social media (Facebook Ads, Instagram).
- Mantieni i termini esatti del dominio: stagioni, `beverage category`, macrocategoria `wine`, ×6 rivendita, carte du jour menù giornalieri.

## Esempi

- Input: campagna autunno -> `- nome: "Autunno 2026 Special"; tipo: "stagionale"; data_inizio: "2026-09-01"; data_fine: "2026-11-30"; obiettivo: "promuovere piatti con ingredienti di stagione"; piatti_inclusi: ["zucca_risotto", "tagliatelle_castagno"]; sconto_offerta: 10; target_clienti: "clienti_fidelizzati"`.
- Input: "Happy Hour Sera" -> `tipo: "promozione_oraria"; data_inizio: "2026-11-23"; data_fine: "2026-12-31"; orario: "18:00-21:00"; sconto_offerta: 20; target_clienti: "clienti_dopo_lavoro"; piatti_inclusi: [] (tutti i beverage)`.
- Input: analisi del 2026-11-21 -> `periodo: "giornaliera"; totale_ricavi: 3.200€; totale_pietanze: 240`; "Maccheroncini Cacio e Pepe": 45 porzioni, ricavo 198€, cibo_cost 198€ (4.40×45), margine 75%; categorie food 2.800€ (87.5%), beverage 350€ (10.9%), wine 50€ (1.6%).
- Input: report 17-23 nov 2026 -> `totale_ricavi: 18.500€; margine medio: 72%`; food 12.000€ (64.9%, margine 70%), beverage 4.000€ (21.6%, margine 80%), wine 2.500€ (13.5%, margine 65%); top 3: "Risotto alla Zucca" 120 porzioni/600€, "Maccheroncini Cacio e Pepe" 95/418€, "Cacio e Pepe Bottiglia Wine" 25 bottiglie/300€.
- Input: programma fedeltà -> "Visita #10 = 10% di sconto sul prossimo pasto", "Dopo 5 visite = piatto omaggio a scelta", tracciamento automatico visite per cliente via telefono o email.
