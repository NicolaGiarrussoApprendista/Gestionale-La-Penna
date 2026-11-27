---
name: production-processes
description: Gestisce i processi produttivi di cucina: esecuzione ricette, controllo porzioni, flusso operativo, gestione scarti e coordinamento sala/cucina. Usala quando l'utente chiede di avviare una produzione, verificare ingredienti, tracciare tempi di servizio, registrare uno scarto o controllare lo scostamento del costo porzione.
---

# Production & Processes

Coordina workflow produttivi, porzioni, efficienza operativa e collegamento tra cucina e magazzino per ristoranti e aziende alimentari.

## Procedura

1. **Avvia la produzione** selezionando la ricetta/piatto dal Food Cost Calculator; compila `esecuzione_ricetta` con `ricetta_id`, `stato` (`in_preparazione` | `pronto` | `servito` | `scartato`), `tempo_inizio`, `tempo_fine` (opzionale), `ingredienti_usati: []` (`ingrediente_id`, `quantita_usata`) e `piatto_destinazione` (es. "tavolo_5"). Supporta ricette complesse con più fasi di preparazione.
2. **Verifica gli ingredienti** necessari rispetto alla disponibilità in magazzino, interfacciandosi con Inventory & Procurement (es. salsa cacio pepe 500gr disponibile ✓, maccheroncini 2kg disponibili ✓).
3. **Esegui in cucina** seguendo la ricetta passo-passo con il supporto dell'app mobile di coordinamento; monitora il tempo di esecuzione (es. 15 minuti stimati).
4. **Controlla le porzioni**: registra `porzione` con `piatto_id`, `porzione_std` (es. 120gr o 250gr), `quantita_servita`, `scostamento` percentuale, `costo_std`, `costo_reale`; prevedi variazioni di porzione (grande, piccola, bambino) e monitora lo scostamento costo porzione vs costo atteso.
5. **Riduci le scorte** automaticamente al completamento della ricetta, aggiornando il magazzino.
6. **Controlla la qualità** con ispezione del piatto prima dell'uscita dalla cucina.
7. **Registra gli scarti** con `scarto`: `ricetta_id`, `ingrediente_id`, `quantita_scartata`, `causa` (`scadenza` | `errore_preparazione` | `resto` | `altro`), `data`, `note` (opzionale); analizza la percentuale di scarti sul totale della produzione.
8. **Coordina sala e cucina**: aggiorna gli stati del piatto in_preparazione → pronto → servito, comunica le modifiche agli ordini e gestisci le richieste speciali dei clienti; traccia il flusso ordine servizio → cucina → uscita piatto con i tempi di ogni stage (order → ready → served) e invia alert per ritardi o problemi di produzione.
9. **Imposta lo stato finale** del piatto come "servito" o "scartato".

## Regole

- Tutti i tempi sono in formato orario (HH:MM:SS o timestamp).
- Il sistema calcola automaticamente il costo reale vs il costo standard per piatto.
- La percentuale scarti target giornaliera/mensile è configurabile.
- Integrazioni: POS per gli ordini in arrivo, Food Cost Calculator per costi ingredienti in tempo reale, Inventory & Procurement per aggiornamento scorte automatico, Menu Manager per disponibilità menù attivi, app mobile per coordinamento cucina.
- Mantieni i termini tecnici esatti: `in_preparazione`, `pronto`, `servito`, `scartato`, `scostamento`, `costo_std`, `costo_reale`.

## Esempi

- Input: avvia "Maccheroncini Cacio e Pepe" (ricetta `rec_001`) -> verifica salsa cacio pepe 500gr ✓, maccheroncini 2kg ✓; avvia produzione, tempo stimato 15 minuti; `stato: "pronto"`, `tempo_inizio: "2026-11-23T19:00:00"`, ingredienti usati salsa_cacio_pepe 100 e maccheroncini 120, `piatto_destinazione: "tavolo_12"`.
- Input: scarto su "Risotto alla Zucca" -> ingrediente "zucca" 50gr, causa `errore_preparazione` (riso non cotto a dovere), note "Ripristinare cottura, scarto 50gr su 200gr previsti".
- Input: controllo porzioni "Zucca Risotto" -> porzione standard 250gr, quantità servita 240gr, scostamento -4% (sotto porzione standard), costo standard €4.50/pz, costo reale €4.32/pz (risparmio 4%).
- Input: flusso serata -> 19:00 ordine arrivato in cucina; 19:15 piatti in preparazione; 19:30 primo piatto pronto; 19:45 tutti i piatti serviti ai tavoli; 19:50 cleanup cucina e preparazione prossima serata.
