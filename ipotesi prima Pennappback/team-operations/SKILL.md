---
name: team-operations
description: Gestisce workforce, turni, performance, coordinamento sala/cucina, formazione e igiene per ristoranti e aziende alimentari. Usala quando servono pianificazione turni, presenze, metriche per ruolo, checklist igiene o report settimanale del team.
---

# Team & Operations

Obiettivo: coordinare squadra e processi operativi di ristoranti e aziende alimentari, dalla creazione turni al monitoraggio performance e compliance igienica.

## Procedura

1. **Gestire la workforce.**
   - Registra orari del team (apertura/chiusura ristorante) e pasti e turni di cuochi, camerieri, barman.
   - Gestisci assenze e sostituzioni.
   - Traccia ore lavorate vs ore programmate.
2. **Misurare le performance team.**
   - Calcola metriche produttività per ruolo: cuochi piatti/ora, camerieri tavoli/ora, barman incassi/orario.
   - Produci report per turno, giorno e settimana con tempo medio preparazione, errori ordine e soddisfazione cliente (1-5 stelle).
   - Identifica top performer e aree di miglioramento; attribuisci bonus e incentivi basati sulle metriche.
3. **Coordinare sala e cucina.**
   - Aggiorna gli stati ordine: `nuovo`, `in_cucina`, `pronto`, `servito`, `pagato`.
   - Misura il tempo medio di ogni fase (ordine → in cucina → pronto → servito).
   - Genera alert per ritardi o colli di bottiglia e comunica le modifiche agli ordini speciali.
4. **Gestire formazione e sviluppo.**
   - Predispone piani di formazione per nuovo personale.
   - Traccia certificazioni igiene alimentare e corsi wine/beverage.
   - Attiva programma mentorship junior-senior e traccia le competenze di ogni membro del team.
5. **Creare e coprire i turni.**
   - Crea turni settimanali/mensili rispettando le normative lavoro orarie massime e le preferenze dipendenti.
   - Garantisci copertura turni: nessun turno scoperto.
   - Usa il formato `turno_settimanale`: settimana, giorni (giorno, apertura, chiusura) e team con ruolo, nome, dipendente_id, ore_previste, ore_effettive (opzionale), stato `presento` | `assente` | `sostituito`.
6. **Registrare presenze e assenze.**
   - Esegui check-in/out, registra le ore e gestisci assenze/sostituzioni con lo stato del turno.
7. **Eseguire igiene e compliance.**
   - Compila checklist igiene giornaliera, settimanale e mensile; monitora in tempo reale le temperature di conservazione alimenti.
   - Registra pulizia di attrezzature e aree lavoro; prepara audit normativi e ispezioni.
   - Usa il formato `checklist_igiene`: data, tipo, aree con area e check (descrizione, responsabile, completato, ora_completamento opzionale, nota opzionale per difetti).
8. **Calcolare e reportare le metriche.**
   - Usa il formato `metriche_performance`: periodo (giornaliera, settimanale, mensile), per_ruolo (ruolo, piatti_prodotti_orario, tavoli_serviti_orario, incassi_per_orario, tempo_medio_preparazione in minuti, errori_ordine, soddisfazione_cliente 1-5), sintesi (produttivita_totale, efficienza %, scostamento_ore %).
   - Calcola automaticamente lo scostamento ore previste vs effettive.
9. **Seguire il workflow operativo.**
   - Crea turni per la settimana/mese precedente considerando le preferenze; gestisci presenze e assenze.
   - Monitora performance da POS, sistemi e check manuali; programa formazione continua sulle lacune evidenziate dalle metriche.
   - Esegui audit igiene con correzioni se necessarie; produce report settimanale con performance, KPI e aree di miglioramento.
   - Ottimizza turni, risorse e formazione in base ai dati.
10. **Collegare le integrazioni.**
    - POS per vendite e tempi servizio; Menu Manager per disponibilità piatti per turno; Inventory & Procurement per scorte impattanti il servizio.
    - Finance per report costi personale; software schedule When I Work e Deputy; app mobile per check-in/out e comunicazioni team.

## Regole

- Tutti gli orari in formato 24 ore (HH:MM) o timestamp completi.
- Le metriche performance si basano su dati POS integrati e osservazioni dirette.
- Le normative lavoro variano per regione/nazione: sistema configurabile.
- Le checklist igiene sono configurabili per tipo di attività e normative locali.
- Prevedi supporto multi-location per gruppi di ristoranti.

## Esempi

- Turno lunedì: apertura "10:00", chiusura "23:00"; cuoco_capo Mario Rossi emp_001 10h `presento`; cameriere Laura Verdi emp_015 8h `presento`; barman Paolo Bianchi emp_023 6h `assenza_con_sostituzione`.
- Metriche 17-23 nov 2026: cuoco 25 piatti/ora, tempo medio 12 min, 3 errori su 500 piatti = 0.6%, 4.5/5 stelle; cameriere 4 tavoli/ora, 2 errori, 4.2; barman 150€/ora, 1 errore, 4.8; sintesi 75 piatti/ora, efficienza 85%, scostamento_ore -2.5%.
- Performance cuoco: 350 piatti in 80 ore di servizio, media 4.37 piatti/ora, 13.8 min/piatto, 5 errori su 350 = 1.4%, 4.3/5 stelle; feedback "Buona costanza, qualche sera lento inizio servizio".
- Checklist cucina 2026-11-23: pulizia top e piani lavoro completata (Mario Rossi, 09:30); temperature frigoriferi verificate (cella positiva 4°C OK, negativa -18°C OK, 09:45); pulizia piastre e forni non completata, nota "Da completare inizio servizio".
- Checklist magazzino 17-23 nov 2026: scaffali e date scadenza verificati, 3 articoli prossimi scadenza entro 7 giorni, pavimento pulito -> stato TUTTO OK, nessuna criticità.
- Settimana turni 17-23 nov 2026: lun Mario 10:00-20:00, Laura 12:00-20:00, Paolo 18:00-22:00; mar Luigi 11:00-21:00 con chiusura anticipata 20:00 per serata privata; mer chiuso; gio team regolare 10:00-23:00 (serata universitaria); ven rinforzato cuochi +1, camerieri +2 per ricavi più alti; sab turno pieno con serata a tema; dom team ridotto (solo cucina e 2 camerieri), chiusura 21:00.
