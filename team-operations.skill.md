# Team & Operations

**ID:** sk_p6dS5HkaQddC  
**Slug:** team-operations-093944a40525  
**Descrizione:** Squadra e gestione operativa per aziende alimentari

## Panoramica
Gestione workforce, processi operativi, metriche performance e coordinamento team per ristoranti e aziende del settore alimentare.

## Funzionalità

### Gestione Workforce
- Orari team (apertura/chiusura ristorante)
- Pasti e turni cuochi, camerieri, barman
- Gestione assenze e sostituzioni
- Tracciamento ore lavorate vs ore programmate

### Performance Team
- Metriche produttività per ruolo (cuochi: piatti/ora, camerieri: tavoli/ora)
- Report performance per turno, giorno, settimana
- Identificazione top performer e aree miglioramento
- Bonus e incentivi basati su metriche performance

### Coordinamento Sala & Cucina
- Stati ordini: nuovo, in_cucina, pronto, servito, pagato
- Tempo medio cada fase (ordine → in cucina → pronto → servito)
- Alert ritardi o colli di bottiglia
- Comunicazione modifiche ordini speciali

### Formazione & Sviluppo
- Piani formazione per nuovo personale
- Certificazioni igiene alimentare, corsi wine/beverage
- Programma mentorship junior-senior
- Tracciamento competenze per ciascun membro team

### Gestione Turni
- Creazione turni settimanali/mensili
- Rispetto normative lavoro orarie massime
- Preferenze dipendenti gestite nel sistema
- Copertura turni garantita (nessun turno scoperto)

### Igiene & Compliance
- Checklist igiene giornaliera, settimanale, mensile
- Temperature conservazione alimenti (monitoraggio in tempo reale)
- Registrazione pulizia attrezzature e aree lavoro
- Audit normativo e preparazione ispezioni

## Struttura Dati

### Formato Turno Settimanale
```yaml
turno_settimanale:
  settimana: date (es. "17-23 novembre 2026")
  giorni: []
    - giorno: stringa (lun, mar, mer, gio, ven, sab, dom)
    - apertura: timestamp (es. "10:00")
    - chiusura: timestamp (es. "23:00")
    - team: []
      - ruolo: stringa (cuoco, cameriere, barman, direttore)
      - nome: stringa
      - dipendente_id: stringa
      - ore_previste: numero (es. 8)
      - ore_effettive: numero (opzionale)
      - stato: 'presento' | 'assente' | 'sostituito'
```

### Esempio Turno Lunedì
```
- giorno: "lun"
- apertura: "10:00"
- chiusura: "23:00"
- team:
  - ruolo: "cuoco_capo"
    - nome: "Mario Rossi"
    - dipendente_id: "emp_001"
    - ore_previste: 10
    - stato: "presento"
  - ruolo: "cameriere"
    - nome: "Laura Verdi"
    - dipendente_id: "emp_015"
    - ore_previste: 8
    - stato: "presento"
  - ruolo: "barman"
    - nome: "Paolo Bianchi"
    - dipendente_id: "emp_023"
    - ore_previste: 6
    - stato: "assenza_con_sostituzione"
```

### Formato Metriche Performance
```yaml
metriche_performance:
  periodo: stringa (giornaliera, settimanale, mensile)
  per_ruolo: []
    - ruolo: stringa (cuoco, cameriere, barman)
    - piatti_prodotti_orario: numero (cuochi)
    - tavoli_serviti_orario: numero (camerieri)
    - incassi_per_orario: numero (barman)
    - tempo_medio_preparazione: numero (minuti)
    - errori_ordine: numero
    - soddisfazione_cliente: numero (1-5 stelle)
  sintesi:
    produttivita_totale: numero
    efficienza: numero (percentuale)
    scostamento_ore: numero (percentuale)
```

### Esempio Metriche Settimana
```
periodo: "settimanale" (17-23 nov 2026)

per_ruolo:
  - ruolo: "cuoco"
    piatti_prodotti_orario: 25  # in media per ora
    tempo_medio_preparazione: 12  # minuti per piatto
    errori_ordine: 3  # errori su 500 piatti = 0.6%
    soddisfazione_cliente: 4.5  # su 5 stelle

  - ruolo: "cameriere"
    tavoli_serviti_orario: 4  # in media per ora
    errori_ordine: 2
    soddisfazione_cliente: 4.2  # su 5 stelle

  - ruolo: "barman"
    incassi_per_orario: 150€  # in media per ora
    errori_ordine: 1
    soddisfazione_cliente: 4.8  # su 5 stelle

sintesi:
  produttivita_totale: 75 piatti/ora (tutti i cuochi)
  efficienza: 85%  # rispetto target prestabilito
  scostamento_ore: -2.5%  # ore effettive vs previste -2.5%
```

### Formato Checklist Igiene
```yaml
checklist_igiene:
  data: date
  tipo: 'giornaliera' | 'settimanale' | 'mensile'
  aree: []
    - area: stringa (cucina, sala, bagni, magazzino)
    - check: []
      - descrizione: stringa
      - responsabile: stringa
      - completato: boolean
      - ora_completamento: timestamp (opzionale)
      - nota: stringa (opzionale, difetti riscontrati)
```

### Esempio Checklist Giornaliera Cucina
```
data: "2026-11-23"
tipo: "giornaliera"
aree:
  - area: "cucina"
    check:
      - descrizione: "Pulizia top e piani lavoro"
        responsabile: "Mario Rossi"
        completato: true
        ora_completamento: "09:30"
      - descrizione: "Verifica temperature frigoriferi"
        responsabile: "Mario Rossi"
        completato: true
        ora_completamento: "09:45"
        nota: "Temp cella positiva: 4°C (OK), cella negativa: -18°C (OK)"
      - descrizione: "Pulizia piastre e forni"
        responsabile: "Luigi Verdi"
        completato: false
        nota: "Da completare inizio servizio"
  - area: "sala"
    check:
      - descrizione: "Pulizia tavoli e sedie"
        responsabile: "Laura Verdi"
        completato: true
      - descrizione: "Pulizia vetrine"
        responsabile: "Laura Verdi"
        completato: true
  - area: "bagni"
    check:
      - descrizione: "Pulizia e rifornimenti"
        responsabile: "Paolo Bianchi"
        completato: true
      - descrizione: "Verifica ventilazione"
        responsabile: "Paolo Bianchi"
        completato: true
```

## Workflow

1. **Creazione Turni** - Settimana/mese precedente, considerare preferenze
2. **Gestione Presenze** - Check-in/out, registrazione ore, gestione assenze
3. **Monitoraggio Performance** - Dati raccolti da POS, sistema, check manuali
4. **Formazione Continua** - Programmi basati su lacune identificate metriche
5. **Audit Igiene** - Checklist completate, correzioni se necessarie
6. **Report Settimanale** - Performance team, KPI, aree miglioramento
7. **Ottimizzazione** - Regolazione turni, risorse, formazione basata sui dati

## Note Tecniche
- Tutti gli orari in formato 24 ore (HH:MM) o timestamp completi
- Sistema calcola automatico scostamento ore previste vs effettive
- Metriche performance si basano su dati POS integrati e osservazioni dirette
- Normative lavoro variano per regione/nazione - sistema configurabile
- Checklist igiene configurabili per tipo di attività e normative locali
- Supporto multi-location per gruppi di ristoranti

## Integrazioni
- Si integra con POS system per dati vendite e tempi servizio
- Si integra con Menu Manager per disponibilità piatti per turno
- Si integra con Inventory & Procurement per scorte che impattano servizio
- Si integra con Finance per report costi personale
- Compatibile con software schedule (When I Work, Deputy)
- App mobile per check-in/out e comunicazioni team

## Esempi

### Settimana Turni Ristorante
```
Settimana: 17-23 novembre 2026

Lunedì:
  - Cuoco Capo: Mario (10:00-20:00)
  - Cameriera: Laura (12:00-20:00) 
  - Barman: Paolo (18:00-22:00)

Martedì:
  - Cuoco: Luigi (11:00-21:00)
  - Chiusura anticipata 20:00 per serata privata

Mercoledì - Chiuso

Giovedì:
  - Tutto team regolare 10:00-23:00 (serata universitaria)

Venerdì:
  - Turno rinforzato: cuochi +1, camerieri +2
  - Aspettativa ricavi più alti

Sabato:
  - Turno pieno tutto team
  - Evento serata a tema

Domenica:
  - Team ridotto: solo cucina e 2 camerieri
  - Chiusura 21:00 (calo naturale visitatori)
```

### Registrazione Performance Cuoco
```
Ruolo: "cuoco"
Settimana: 17-23 nov 2026
Piatts prodotti totali: 350 (in 80 ore di servizio)
Media oraria: 4.37 piatti/ora
Tempo medio per piatto: 13.8 min
Errori riscontrati: 5 (su 350 = 1.4%)
Soddisfazione clienti media: 4.3/5 stelle
Feedback: "Buona costanza, qualche sera lento inizio servizio"
```

### Checklist Igiene Settimanale
```
Settimana: 17-23 nov 2026
Area: "Magazzino"
- Pulizia scaffali: completata da: "Giulia", nota: "Riorganizzato per categoria"
- Verifica date scadenza tutti articoli: completata, 3 articoli prossimi scadenza (entro 7 giorni)
- Pulizia pavimento: completata
- Stato: TUTTO OK - nessuna criticità riscontrata
```