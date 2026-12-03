# Algoritmo Pennaapp — dal documento al prezzo, per qualunque locale

Obiettivo: un solo algoritmo che funzioni per l'Osteria dal Penna **e** per qualunque altro locale nel mondo,
senza riscrivere codice. Si costruisce **un passo per volta**; ogni cambiamento è scritto in [REGISTRO.md](REGISTRO.md).

## Idea guida

Il codice fa sempre le stesse operazioni. Tutto ciò che cambia da un locale all'altro, o da un paese all'altro, è **configurazione**:

| Cosa cambia nel mondo | Dove vive | Esempio Osteria dal Penna | Esempio altrove |
|---|---|---|---|
| Valuta e decimali | `valuta`, `decimali` | EUR, 2 | JPY, 0 · KWD, 3 |
| Imposte | `imposte` | prezzi già con IVA | USA: imposta fuori dal prezzo |
| Categorie di articoli | `settori` | V, A, B, C, P della LEGENDA | qualsiasi elenco |
| Canali di vendita | `uscite` | Osteria, Enoteca, Glovo | asporto, catering, ingrosso |
| Regole di prezzo | `passi` di ogni uscita | ricarico %, × 3 | margine target, prezzo fisso |
| Arrotondamento | `arrotonda` | al centesimo | a 10 yen, finali ,90 |
| Regole nel tempo | `versioni` con `valida_dal` | LEGENDA 2026 | nuova LEGENDA dal 2027 |

## La catena completa (8 stadi)

```text
0 Configurazione → 1 Documento → 2 Abbinamento → 3 Costo → 4 Prezzi → 5 Ricette → 6 Menù → 7 Vendite e scorte → 8 Controllo
```

| # | Stadio | Ingresso → uscita | Regola generale | Passo |
|---|---|---|---|---|
| 0 | Configurazione | locale → regole valide a una data | tutto ciò che varia è dato, con data di validità | 1 ✔ |
| 1 | Documento | fattura, DDT, foto → righe normalizzate | un documento entra una volta sola (impronta del file) | 3 |
| 2 | Abbinamento | riga → articolo e unità | mai indovinare: se non c'è certezza, va in coda «da verificare» | 3 |
| 3 | Costo | righe → costo unitario | politica scelta dal locale: ultima fattura (D03), media ponderata, FIFO (con le scorte) | 2 ✔ |
| 4 | Prezzi | costo → prezzo per ogni canale | motore a regole (questo passo) | 1 ✔ |
| 5 | Ricette | ingredienti → costo porzione | conversione unità, semilavorati annidati, blocco dei cicli | 4 |
| 6 | Menù | costo porzione → prezzo piatto | food cost % target o margine, con soglia d'allarme | 5 |
| 7 | Vendite e scorte | vendite → scarico | giacenza = somma dei movimenti, mai un numero scritto a mano | 6 |
| 8 | Controllo | eventi → allarmi | costo cambiato oltre soglia, food cost alto, giacenza negativa | 7 |

## Sette invarianti (valgono in ogni passo)

1. **Nessun numero inventato**: un dato mancante blocca il calcolo con un errore chiaro, non diventa 0 (test T7).
2. **Memoria di ogni cambiamento**: ogni variazione è un evento con data, fonte e autore; niente si sovrascrive senza storico (T6).
3. **Quello che cambia nel mondo è configurazione**, non codice.
4. **Locali separati**: ogni dato e ogni regola appartengono a un `tenant_id` (D01, D08).
5. **Riproducibile**: con la stessa data, le stesse regole e lo stesso costo si ottiene sempre lo stesso prezzo, anche anni dopo.
6. **Aritmetica decimale esatta, arrotondamento una volta sola alla fine** (come `calcola_prezzi` su Supabase).
7. **Originali intoccabili**: fatture ed Excel di partenza non vengono modificati (T14).

## File

| File | Cosa contiene |
|---|---|
| `motore_prezzi.py` | Stadi 0 e 4: sceglie le regole valide e calcola i prezzi. Solo libreria standard Python |
| `costi.py` | Stadio 3: costo dell'articolo dalle fatture e storico «costo cambiato» |
| `config/osteria-dal-penna.json` | LEGENDA reale (D07) e arrotondamento D14 scritti come configurazione, più la politica di costo |
| `config/esempio-*.json` | Locali **inventati** che servono solo a dimostrare che l'algoritmo regge altri paesi |
| `test_motore_prezzi.py`, `test_costi.py` | Prove numeriche: `python -m unittest discover algoritmo` |
| `REGISTRO.md` | Diario dei passi: cosa è cambiato, perché, come è stato verificato |

Il codice Python è il **modello di riferimento**: definisce i numeri giusti. La funzione SQL su Supabase deve dare gli stessi numeri; quando le regole diventano tabelle, i test di qui diventano i test del database.

## Confronto con il database (2026-12-03)

Sul database il costo e i prezzi non li calcola più una funzione sola. Li calcolano dei trigger, introdotti dalla migrazione `gestionale_20261127`: il flusso è descritto in testa a `../schema-magazzino.sql`. Su questi casi il modello e il database danno lo stesso risultato:

| Caso | Modello | Database |
|---|---|---|
| Ultima fattura vince, omaggi a 0 ignorati, note di credito ignorate | `costo_articolo` | `prezzo_da_ultima_fattura` + `fatture_righe_prezzo` |
| Fattura cancellata: torna la precedente | si ricalcola dalle righe rimaste | `fatture_prima_di_cancellare` |
| Data di una fattura cambiata | si ricalcola dalle righe | `fatture_data_cambiata` |
| Storico solo se il costo cambia | `storico_costi` | `articoli_storico` |

Le tre divergenze trovate il 2026-12-03 sono state decise dall'utente (D19):

1. **Prezzi nello storico → 1a, regole alla data della fattura.** È il comportamento del modello. Il database lo adotta dal 2026-12-03 (migrazione `storico_prezzi_alla_data_fattura`, applicata e verificata). I prezzi correnti dell'articolo restano invece calcolati con le regole di oggi.
2. **Unica fattura cancellata → 2b, torna il costo di prima.** Il modello ora accetta `costo_manuale`, cioè il costo scritto a mano sull'articolo: vale solo se non c'è nessuna fattura, come il `valore_precedente` del database. Senza fatture e senza costo manuale il calcolo resta fermo (T7).
3. **Articolo di un altro locale → 3b, righe ignorate.** Il modello non si ferma più a ogni riga estranea: la scarta, come il filtro sul locale del database. Se per il locale non resta nessuna fattura, l'errore è lo stesso del database («nessuna fattura»).

Limite noto: il database non conosce ancora la data di inizio della LEGENDA (21-01-2026). Per le fatture precedenti il modello lascia i prezzi vuoti, mentre il database li calcola. Arriva con il passo 8.
