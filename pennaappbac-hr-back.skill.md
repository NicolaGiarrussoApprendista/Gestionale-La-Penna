# Pennaapp HR Back

**ID:** sk__UIDdtw1mx4j  
**Slug:** pennaapp-hr-back-9102b5979990  
**Descrizione:** Gestione delle risorse umane per ristoranti e aziende alimentari

## Panoramica
Sistema di gestione delle risorse umane pensato per ristoranti e aziende del settore alimentare. Gestisce orari, contratti, ferie, turnazioni ottimizzate in base agli incosti stimati e permessi di assenza.

## Funzionalità

### 1. Tabelle Orari di Lavoro
- Orari disponibili in relazione agli incassi stimati
- Stima incassi basata su dati storici ultimi 3 anni
- Variabili di confondimento: tipo festività, partite di calcio, incassi extra
- Aggiornamento automatico previsioni incassi

### 2. Anagrafica Persone
- Dati anagrafici dipendenti
- Mansione assegnata
- Ore di contratto settimanali
- Ore da lavorare pianificate
- 5 potenzialità votate 1-10:
  * Quota datore (competenze tecniche, affidabilità, leadership, etc.)
  * Quota collaboratori (lavoro di squadra, empatia, velocità, etc.)
- Ferie maturate/godute
- Rol (Ruolo operativo: cuoco, cameriere, barman, capo, etc.)
- Costo orario orario
- Bonus mensili/qutidiani

### 3. Archivio Permessi Assenza
- Permessi richiesti e goduti
- Permessi da godere (residui)
- Ferie prestabilite (annuali,istiche, ecc.)
- Congedi straordinari
- Malattia e relative certificazioni
- Permessi retribuiti vs non retribuiti

### 4. Turnazioni Ottimizzate
Due soluzioni di turnazione settimanali:

**Soluzione A - 33% Incidenza Costo Personale**
- Ottimizzazione costo personale al 33% dei ricavi stimati
- Distribuzione turni basata su potenzialità votate
- Copertura minima orari di punta
- Flessibilità per picchi di domanda

**Soluzione B - 36% Incidenza Costo Personale**
- Ottimizzazione costo personale al 36% dei ricavi stimati
- Maggiore copertura oraria
- Inclusione personale aggiuntivo nei momenti critici
- Bilanciamento tra costo e servizio

Entrambe le soluzioni:
- Vengono create settimanalmente
- Richiedono modifica interattiva (drag-and-drop, ajusrt manuale)
- Considerano ferie e permessi pregressi
- Si adattano alle previsioni incassi del periodo

### 5. Previsioni Incassi (Motorino Stima)
- Periodo di riferimento: ultimi 3 anni analizzati
- Giorno per giorno: stesso giorno delle settimane precedenti
- Variabili di confondimento considerate:
  * Festività nazionali/locali
  * Partite di calcio (casa/trasferta impatto)
  * Eventi speciali/community
  * Condizioni meteorologiche
  * Campagne marketing attive
- Output: tabella ore consigliate per giorno per ciascun ruolo

## Workflow Tipico

### Settimana di Pianificazione
1. **Analisi Dati Storici** - Import dati incassi ultimi 3 anni
2. **Stima Incassi Periodo** - Applicazione variabili di confondimento
3. **Aggiornamento Anagrafica** - Verifica ferie/Rol disponibilità
4. **Generazione Turnazioni** - Soluzione 33% e soluzione 36%
5. **Modifica Interattiva** - Regolazioni manuali da parte del manager
6. **Conferma Turni** - Pubblicazione orari definitivo
7. **Esecuzione Settimana** - Rispetto turni e registrazione presenza
8. **Chiusura e Report** - Confronto stima vs reale, apprendimento per prossima settimana

### Aggiornamento Mensile
- Verifica costo orario medio vs budget
- Aggiornamento potenzialità votate basate su performance
- Revisione permessi residui
- Ottimizzazione struttura costo personale

## Note Tecniche
- Tutti i costi in EUR
- Sistema calcola automatico incidenza personale: (costo personale totale / ricavi stimati) × 100
- Target normativi: rispetto orario massimo lavorativo per ruolo
- Integrazione con buste paga esterne consigliata
- Supporto permessi legge 104, congedi parentali, ecc.

## Integrazioni
- Si integra con Menu Manager per esigenze turni per servizio
- Si integra con Food Cost Excel Link per costo ingrediente per piatto
- Si collega con POS per dati incassi reali (feedback loop)
- Compatibile con software buste paga (QuickBooks, Xero, Sage)
- App mobile per check-in/out e richieste ferie

## Esempi

### Struttura Dati Persona
```
- nome: "Mario Rossi"
- mansione: "Cuoco Capo"
- ore_contratto: 40 (settimana)
- ore_da_lavorare: 38 (pianificate per settimana)
- potenzialita:
  * quota_datore: [competenza_tecnica: 9, affidabilità: 8, leadership: 7]
  * quota_collaboratori: [lavoro_team: 8, empatia: 9, velocità: 6]
- ferie_mat: 24 (giorni annui)
- ferie_godute: 12 (anno corrente)
- ferie_residue: 12
- rol: "cuoco_capo"
- costo_orario: 25.00€
- bonus_mensile: 200€
```

### Stima Incassi Giornaliera (es. Lunedì)
```
giorno: "lunedì"
ricavi_storici_media: 850€ (ultimi 3 anni stesso giorno)
variabili:
  festivi: false  # nessun ponte
  partita_calcio: "Juventus-Inter 21:00"  # impatto -15% stimato
  evento_special: false
  meteo: "piovoso"  # impatto -10% stimato
ricavi_stimati: 715€ (850 × 0.85 × 0.90)
ore_consigliate_cucina: 3
ore_consigliate_sala: 2
ore_consigliate_bar: 1
```

### Turnazione Soluzione 33%
```
settimana: "17-23 nov 2026"
incidenza_costo_pers: 32.5% (target < 33%)
turni:
  lunedì:
    - ruolo: "cuoco", nome: "Mario", ore: 8
    - ruolo: "cameriere", nome: "Laura", ore: 6
    - ruolo: "barman", nome: "Paolo", ore: 4
  martedì: ...
  ...
domenica:
    - ruolo: "cuoco", nome: "Mario", ore: 6 (giorno intenso)
    - ruolo: "cameriere", nome: "Laura", ore: 8
    - ruolo: "barman", nome: "Paolo", ore: 4
```

### Archivio Permessi
```
dipendente_id: "emp_001"
tipo_permesso: "ferie"
data_richiesta: "2026-11-01"
data_inizio: "2026-11-04"
data_fine: "2026-11-08"
giorni_totali: 5
stato: "goduto"
note: "vacanza settimanale"
```

## Flussi di Lavoro Avanzati

### Ottimizzazione Costo per Incidenza
```
Input:
 - Ricavi stimati settimana: 5.000€
 - Costo orario medio team: 22€
 - Ore totali disponibili: 200h
Output:
 - Costo personale totale: 4.400€
 - Incidenza: 88% (too high - sistema suggerisce riduzione)
 - Ore consigliate: 160h (per incidenza 33% = 1.650€)
 - Turni da modificare: riduzione 2 ore per due giorni
```

### Feedback Loop Incassi Reali vs Stima
```
1. Fine settimana: confrontare ricavi reali vs stimati
2. Aggiornare modello previsione con errori
3. Adattare variabili confondenti (es. se partite calcio impattavano più del previsto)
4. Generare nuova turnazione settimana successiva con parametri raffinati
```