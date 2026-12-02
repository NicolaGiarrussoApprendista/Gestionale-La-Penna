---
name: pennaappbac-hr-back
description: Gestisce le risorse umane di ristoranti e aziende alimentari: orari, anagrafica, permessi, previsioni incassi e turnazioni ai target 33%/36%. Usala quando si pianificano turni, ferie, costo personale o incidenza sui ricavi.
---

# Pennaapp HR Back

Obiettivo: pianificare il personale in base agli incassi stimati, registrare persone e assenze e generare turnazioni ottimizzate a incidenza di costo controllata.

## Procedura

1. **Costruire le tabelle orari di lavoro.**
   - Definisci gli orari disponibili in relazione agli incassi stimati.
   - Stima gli incassi basandoti sui dati storici degli ultimi 3 anni.
   - Applica le variabili di confondimento: tipo festività, partite di calcio, incassi extra.
   - Aggiorna automaticamente le previsioni incassi.
2. **Alimentare l'anagrafica persone.**
   - Registra dati anagrafici, mansione assegnata, ore di contratto settimanali e ore da lavorare pianificate.
   - Vota 5 potenzialità su scala 1-10: quota datore (competenze tecniche, affidabilità, leadership, ecc.) e quota collaboratori (lavoro di squadra, empatia, velocità, ecc.).
   - Registra ferie maturate/godute, Rol (ruolo operativo: cuoco, cameriere, barman, capo, ecc.), costo orario e bonus mensili/quotidiani.
3. **Tenere l'archivio permessi assenza.**
   - Inserisci permessi richiesti, goduti e da godere (residui).
   - Traccia ferie prestabilite (annuali, statistiche, ecc.), congedi straordinari, malattia e relative certificazioni.
   - Distinqui permessi retribuiti vs non retribuiti; supporta legge 104 e congedi parentali.
4. **Eseguire le previsioni incassi (Motorino Stima).**
   - Analizza gli ultimi 3 anni giorno per giorno, confrontando lo stesso giorno delle settimane precedenti.
   - Applica: festività nazionali/locali, partite di calcio con impatto casa/trasferta, eventi speciali/community, condizioni meteorologiche, campagne marketing attive.
   - Restituisci la tabella delle ore consigliate per giorno e per ciascun ruolo (cucina, sala, bar).
5. **Generare le turnazioni ottimizzate (entrambe ogni settimana).**
   - Soluzione A: ottimizza il costo personale al 33% dei ricavi stimati, distribuisci i turni in base alle potenzialità votate, garantisci copertura minima degli orari di punta e flessibilità per picchi di domanda.
   - Soluzione B: ottimizza il costo personale al 36% dei ricavi stimati, aumenta la copertura oraria, includi personale aggiuntivo nei momenti critici e bilancia costo e servizio.
   - Per entrambe: considera ferie e permessi pregressi, adatta i turni alle previsioni incassi del periodo e consenti modifica interattiva con drag-and-drop e aggiustamento manuale.
6. **Seguire il workflow della settimana di pianificazione.**
   - Importa i dati incassi ultimi 3 anni; applica le variabili di confondimento e stima il periodo.
   - Verifica anagrafica, ferie e disponibilità Rol; genera la soluzione 33% e la soluzione 36%.
   - Applica le regolazioni manuali del manager, conferma e pubblica gli orari definitivi.
   - Esegui la settimana registrando le presenze; in chiusura confronta stima vs reale e usa lo scarto come apprendimento per la settimana successiva.
7. **Eseguire l'aggiornamento mensile.**
   - Verifica il costo orario medio vs budget e aggiorna le potenzialità votate in base alle performance.
   - Revisiona i permessi residui e ottimizza la struttura del costo personale.
8. **Ottimizzare il costo per incidenza quando supera il target.**
   - Calcola l'incidenza, confrontala con 33%/36% e riduci le ore consigliate.
   - Modifica i turni conseguenti (es. riduzione di 2 ore per due giorni).
9. **Chiudere il feedback loop incassi reali vs stima.**
   - A fine settimana confronta ricavi reali e stimati e aggiorna il modello previsione con gli errori.
   - Adatta le variabili confondenti (es. partite di calcio con impatto maggiore del previsto) e genera la turnazione della settimana successiva con parametri raffinati.
10. **Collegare le integrazioni.**
    - Menu Manager per esigenze turni per servizio; Food Cost Excel Link per costo ingrediente per piatto.
    - POS per dati incassi reali (feedback loop); software buste paga QuickBooks, Xero, Sage; app mobile per check-in/out e richieste ferie.

## Regole

- Tutti i costi in EUR.
- Calcola automaticamente l'incidenza personale: (costo personale totale / ricavi stimati) × 100.
- Rispetta i target normativi di orario massimo lavorativo per ruolo.
- Usa la scala 1-10 per le 5 potenzialità, mantenendo separati quota datore e quota collaboratori.
- Considera sempre ferie, permessi pregressi e congedi prima di assegnare turni.
- Integrazione con buste paga esterne consigliata.

## Esempi

- Persona: nome "Mario Rossi"; mansione "Cuoco Capo"; ore_contratto 40 (settimana); ore_da_lavorare 38; potenzialita quota_datore [competenza_tecnica 9, affidabilità 8, leadership 7], quota_collaboratori [lavoro_team 8, empatia 9, velocità 6]; ferie_mat 24, ferie_godute 12, ferie_residue 12; rol "cuoco_capo"; costo_orario 25.00€; bonus_mensile 200€.
- Stima lunedì: ricavi_storici_media 850€ (ultimi 3 anni); festivi false; partita_calcio "Juventus-Inter 21:00" (-15% stimato); meteo "piovoso" (-10% stimato) -> ricavi_stimati 715€ (850 × 0.85 × 0.90); ore_consigliate cucina 3, sala 2, bar 1.
- Turnazione soluzione 33%, 17-23 nov 2026: incidenza_costo_pers 32.5% (target < 33%); lunedì cuoco Mario 8h, cameriere Laura 6h, barman Paolo 4h; domenica intensa Mario 6h, Laura 8h, Paolo 4h.
- Permesso: dipendente_id "emp_001", tipo "ferie", data_richiesta 2026-11-01, 2026-11-04/08, giorni_totali 5, stato "goduto", note "vacanza settimanale".
- Incidenza alta: ricavi stimati 5.000€, costo orario medio team 22€, 200h disponibili -> costo personale 4.400€, incidenza 88% (sistema suggerisce riduzione); ore consigliate 160h (per incidenza 33% = 1.650€), riduci 2 ore per due giorni.
