---
name: finance-investments
description: Gestisce budgeting, cash flow, P&L, marginalità, ROI e investimenti per ristoranti e aziende alimentari. Usala quando l'utente chiede budget mensile/annuale, scostamenti budget vs reale, previsione di cassa, rendiconto economico, calcolo del deprezzamento o del payback di un investimento.
---

# Finance & Investments

Obiettivo: gestire la finanza aziendale di ristoranti e aziende del settore alimentare, dal budget al cash flow, dai report finanziari al tracciamento degli investimenti.

## Procedura

1. **Esegui il setup iniziale.** Importa i dati storici dei primi mesi/anni; registra i ricavi da POS, eventi speciali e catering e i costi automatici da Inventory (merce), stipendi, affitti e utilities.
2. **Crea e monitora il budget.** Genera il budget mensile/annuale con `mese`, `anno`, `ricavi_obbiettivo`, `costi_fissi_obbiettivo`, `costi_variabili_obbiettivo`, `profitto_obbiettivo`; popola i campi reali opzionali (`ricavi_reali`, `costi_fissi_reali`, `costi_variabili_reali`, `profitto_reale`) e calcola `variance_ricavi`, `variance_costi_fissi`, `variance_costi_variabili`, `variance_profitto` in percentuale.
3. **Analizza gli scostamenti.** Confronta budget pianificato vs reale, identifica le cause e ripianifica budget e spese in base alle tendenze.
4. **Gestisci il cash flow.** Monitora la cassa in entrata (incassi, pagamenti incassi clienti) e in uscita (fornitori, stipendi, costi fissi); produci previsioni a 30/60/90 giorni e attiva alert se il flusso diventa negativo.
5. **Genera i report finanziari.** Produce il P&L per periodo (giornaliero, settimanale, mensile) con `ricavi_totali`, `costo_merce_venta (CMV)`, `lordo_guadagno = ricavi - CMV`, `spese_operativo`, `utile_pre_ritorno = lordo_guadagno - spese_operativo`, `imposte` (opzionale) e `utile_netto = utile_pre_ritorno - imposte`; aggiungi il rendiconto della situazione patrimoniale.
6. **Analizza la marginalità.** Calcola la marginalità per menù, piatti e categorie e il ROI delle campagne marketing, evidenziando le opportunità di risparmio.
7. **Registra gli investimenti.** Acquisci `nome`, `categoria` (`attrezzatura` | `ristrutturazione` | `software` | `automobile` | `altro`), `data_acquisto`, `importo`, `vita_utilizzabile`, `valore_residuo` (opzionale), `categoria_resa` (ROI percentuale annuo, opzionale); calcola `deprezzamento_annuo = importo/anni`, `valore_attuale = importo - deprezzamento_annuo * anni_passati`, `payback_period` in mesi e `totale_guadagnato` fino alla data corrente.
8. **Controlla i costi.** Separa e analizza i costi fissi (affitto, stipendi, utilities), i costi variabili (materie prime, ingredienti, pack) e i costi per menù/stagione.
9. **Integra i moduli collegati.** Importa i costi food da Food Cost Calculator, i ricavi dal POS, le spese fornitori da Inventory & Procurement, i dati menù da Menu Manager e il ROI campagne da Marketing; esegui import/export con QuickBooks e Xero e importa gli estratti conto via Banking API.
10. **Distribuisci i report.** Prepara i report mensili per ownership/partners e aggiorna la pianificazione a seguito dell'analisi variance.

## Regole

- Usa EUR per tutti i valori; supporta valute multiple per clientela internazionale e strutture multi-entity per gruppi di ristoranti/aziende.
- Calcola sempre le variance come percentuali e mantieni distinte le categorie budget `ricavi`, `costi_fissi`, `costi_variabili`, `profitto`.
- Il CMV comprende costo cibo + beverage + wine venduti; `lordo_guadagno = ricavi_totali - CMV`.
- Per ogni investimento indica i mesi di payback, gli anni di vita utili e il valore residuo quando noto.
- Attiva alert automatici quando il budget è sforato di >10% o il cash flow resta <0 per 3 giorni consecutivi.
- Compila i campi opzionali quando i dati sono disponibili: migliorano l'accuratezza di P&L e previsioni.

## Esempi

- Input: budget novembre 2026 — ricavi 25.000€, costi fissi 8.000€ (affitto 3.000€, stipendi 4.000€, utilities 1.000€), costi variabili 10.000€ (food 6.000€, beverage 2.000€, wine 2.000€), profitto 7.000€. Output: a consuntivo ricavi 23.500€ (-5.8%), costi fissi 8.200€ (+2.5%), costi variabili 9.500€ (-5.0%), profitto 5.800€ (-17.1%).
- Input: incassi 2026-11-23 al "Pennaappbac Principal" — tavola 4.200€ (80 coperti), takeaway 800€ (40 ordini), catering 0€. Output: totale_giornaliero 5.000€ → cash flow aggiornato → P&L mensile aggiornato.
- Input: settimana 17-23 nov 2026 — CMV food 3.500€, beverage 1.200€, wine 900€ (totale 5.600€), ricavi 12.500€, spese operative 3.200€ (affitto 2.500€, stipendi 500€, utilities 200€). Output: lordo guadagno 6.900€, utile netto 3.700€ (29.6% margine lordo).
- Input: investimento "Forni Industriali Efficient", attrezzatura, 15.000€, 10 anni, risparmio gas 200€/mese. Output: deprezzamento annuo 1.500€, payback 75 mesi (6 anni e 3 mesi), totale risparmiato 2.400€ (12 mesi × 200€).
