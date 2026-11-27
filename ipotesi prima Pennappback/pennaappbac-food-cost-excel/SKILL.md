---
name: pennaappbac-food-cost-excel
description: Integra l'archivio articoli con Excel per il calcolo del food cost, caricando foto DDT per aggiornare prezzi e ricette in tempo reale nel file DDT_YYYY-MM-DD.xlsx. Usala per caricare bolle di trasporto, aggiornare prezzi di acquisto e rivendita, generare fogli Excel di food cost o gestire sovrascritture e storico dei DDT.
---

# Food Cost Excel Link

Collega l'archivio articoli del ristorante ai fogli Excel del food cost e aggiorna automaticamente prezzi e ricette dal caricamento delle foto delle bolle di trasporto (DDT).

## Procedura

1. **Collega Excel all'archivio articoli**: importa codice, nome, costo acquisto, rivendita e macrocategoria; esporta automaticamente i costi delle ricette verso Excel; mantieni l'aggiornamento bidirezionale Excel ↔ archivio.
2. **Gestisci il caricamento della foto DDT**: acquisisci foto/scansione della bolla fornitore (minimo 300 DPI), salva la foto temporanea nella cartella import, verifica la leggibilità dei dati (manuale se l'OCR fallisce); estrai prezzi unitari e totali; fornisci l'interfaccia per l'OCR automatico (non incluso nella skill) associando gli articoli esistenti o creandone di nuovi.
3. **Identifica e aggiorna gli articoli**: se l'articolo esiste già → aggiorna `prezzo_acquisto` all'ultimo prezzo della bolla; se è nuovo → crea un nuovo record d'archivio con codice univoco; aggiorna automaticamente tutte le ricette che usano quell'articolo.
4. **Ricalcola il prezzo di rivendita** con i moltiplicatori per macrocategoria: WINE ×3, BEVERAGE ×6, FOOD ×6; INTERVENTI MANUTENZIONE, ATTESSATURE, MATERIALI CONSUMO e CESpiti non sono rivenduti (costo zero).
5. **Salva il file Excel** come `DDT_YYYY-MM-DD.xlsx` (formato data ISO) in `C:\Pennaapp\DDT\` o percorso configurabile, con i fogli `Dati_Originali` (copia esatta della bolla caricata), `Articoli_Aggiornati` (tabella con nuovi prezzi), `Ricette_Mese` (costi piatti aggiornati) e `Dashboard` (KPI e reportistica).
6. **Applica la regola di sovrascrittura same-day**: se il file con quella data esiste già → fai il backup automatico della versione precedente in `storico_DDT_YYYY-MM-DD_ore_minuti.xlsx`, sovrascrivi completamente il file, aggiorna i prezzi con l'ultima bolla caricata (l'ultima in ordine temporale vince) e notifica il cambiamento (es. "DDT 23/11 sovrascritto: nuovo prezzo acquisto articolo X da 15.00€ a 16.50€"); non cancellare i vecchi file, archiviali nella cartella "storico".
7. **Notifica i moduli interessati**: Menu Manager (prezzi piatti e listini aggiornati), Inventory (scorte e prezzi), Finance (report costi), POS/Service (prezzi scaffale/menù sincronizzati in tempo reale senza riapertura cassa); genera un alert se il prezzo varia > 15% rispetto al precedente (richiede conferma).
8. **Genera i fogli automatici**: `Dashboard` (KPI costo medio, margine lordo, incidenza personale, grafici evoluzione costi mensile, avvisi prezzi anomali); `Ricette` (tutte le ricette con costi aggiornati, cibo cost per porzione, prezzo vendita suggerito, margine percentuale); `Acquisti Mese` (tutti i DDT del mese con data, fornitore, articoli, totale e confronto prezzi col mese precedente); `Scorte Consigliate` (livelli da storico consumi, punti riordino, valutazione scorta minima/massima).
9. **Struttura l'Archivio Articoli** in 7 macrocategorie — WINE, BEVERAGE, FOOD, INTERVENTI MANUTENZIONE, ATTESSATURE, MATERIALI CONSUMO, CESpiti — con almeno 500 righe vuote immediatamente sotto ciascuna per facilitare nuove aggiunte; per ogni articolo registra codice univoco, nome, macrocategoria, sottocategorie (es. vino: rossi, bianchi, bollicine), marchio, dipartimento di riferimento, posizione magazzino (temperatura ambiente / cellula positiva / cellula negativa), prezzo acquisto (ultimo DDT), prezzo rivendita (moltiplicatori), barcode, ingredienti collegati per ricette, data ultima modifica prezzo.
10. **Applica best practice e controlli**: carica i DDT almeno settimanalmente; verifica sempre 2 campi chiave (codice articolo e prezzo) dopo il caricamento automatico; mantieni una copia backup settimanale fuori dal percorso automatico; forma chi carica sulla regola della data-stessa; verifica menu e prezzi dopo ogni caricamento.
11. **Prevedi la roadmap futura**: integrazione OCR intelligente con riconoscimento completo delle bolle, app mobile per caricamento DDT in campo, export automatico verso servizi contabili (Sage, QuickBooks), analisi predittiva dei prezzi su storico multi-anno, blockchain per la tracciabilità degli ingredienti di pregio.

## Regole

- Richiede Windows OS, Microsoft Excel 2016 o successivo (formato `.xlsx`), connessione Excel installata sul server, permessi di scrittura sulla cartella DDT e connessione di rete se l'archivio è su cloud/server multipli.
- L'OCR automatico non è incluso: serve software esterno o input manuale dei campi chiave; i file Excel restano bloccati se aperti da altri utenti contemporaneamente; lo storico DDT non è comparabile automaticamente nei grafici trend (richiede operazioni manuali).
- Esegui backup automatico giornaliero della cartella DDT; mantieni le ultime 5 versioni per ogni data sovrascritta; protezione con password dei file sensibili (facoltativa); tieni il registro modifiche con chi ha caricato quale DDT e quando.
- Se nella stessa giornata ci sono più bolle, l'ultima caricata in ordine temporale prevale sempre sul prezzo; conserva i vecchi file nella cartella "storico" invece di eliminarli.

## Esempi

- **Nuovo DDT "Vino Castello" 2026-11-23**: 6 bottiglie Chianti a 15.50€ cad. (WINE001 esistente: 14.80€ → 15.50€, rivendita 46.50€), 3 Barolo a 42.00€ (WINE002 esistente → 126.00€), 12 Pinot Grigio a 12.00€ (nuovo WINE003 → 36.00€); salva `DDT_2026-11-23.xlsx`, notifica "3 articoli aggiornati, 1 nuovo creato" e aggiorna i menu wine con i nuovi costi.
- **Sovrascrittura stessa data**: alle 10:00 il file ha WINE001 a 15.00€ (rivendita 45.00€); alle 15:00 backup `storico_DDT_2026-11-23_15h00.xlsx`, sovrascrittura con 16.50€ (+10%) e notifica "DDT 23/11 ORE 15:00 SOVRASCRITTO: articolo WINE001 da 15.00€ a 16.50€"; ricalcola i prezzi dei piatti correlati.
- **Foglio WINE di Archivio_Articoli.xlsx**: riga 1 intestazioni (Codice, NomeArticolo, Marchio, Macrocat, …, DataUltAgg); righe 2-20 articoli reali (es. WINE01 Chianti Classico, Castello, 23/11/2026); righe 21-500 spazio vuoto garantito per nuovi articoli; dalla riga 501 continua la struttura.
