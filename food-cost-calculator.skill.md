# Food Cost Calculator

**ID:** sk_sryiO3TNVDV6  
**Slug:** food-cost-calculator-949b89554953  
**Descrizione:** Calcolo costi food per ricette e piatti

## Panoramica
Calcolo preciso dei costi food per ricette, prodotti semilavorati e piatti finiti. Supporta analisi costi per porzione, per kg e per interi menù.

## Funzionalità

### Calcolo Ricette Semilavorati
- Input: ingredienti con quantità e costo unitario
- Output: costo totale per unità di misura (kg, pezzo, litro)
- Tipologia ingredienti: semilavorato | articolo

### Costo Piatti Finiti
- Combinazione ingredienti con proporzioni definite
- Costo per porzione singola
- Analisi marginalità per singolo piatto

### Analisi Menù
- Costo totale per ciascun piatto del menù
- Report per categoria di piatto
- Identificazione ingredienti con costo più alto

## Struttura Dati

### Formato Ricetta
```yaml
ricetta:
  nome: stringa
  ingrediente: stringa
  tipo: 'semilavorato' | 'articolo'
  quantita: numero
  unita: stringa (kg, g, lt, pz)
  costo_unitario: numero
  costo_totale: numero
```

### Esempio: Salsa Cacio e Pepe
```
- 1L latte: €8.00
- 1L acqua: €1.50
- 350g pecorino romano: €12.00
- 120g burro: €5.00
- 120g farina 00: €2.00
- 1 cucchiaino pepe: €0.50
Totale: €29.00
```

### Esempio: Maccheroncini Cacio e Pepe €/pz
```
- Salsa cacio pepe 100gr: €2.90
- Maccheroncini 120gr: €1.50
Totale: €4.40/pz
```

## Workflow

1. **Import Ingredienti** - Caricare ingredienti con costi unitari
2. **Definire Ricette** - Specificare quantità e tipo per ciascun ingrediente
3. **Calcolare Costi** - Sistema calcola automatico costo totale e per porzione
4. **Analisi Costi** - Report per singolo piatto, categoria, intero menù
5. **Aggiornamento Prezzi** - Costi calcolati alimentano il sistema di pricing

## Note Tecniche
- Tutti i prezzi in EUR
- Sistema distingue automaticamente semilavorato vs articolo
- Se non trova ricetta → segnala come ingrediente articolo da usare in proporzione
- Supporta modifiche ricette con versionamento

## Integrazioni
- Si integra con Menu Manager per aggiornamento costi menù
- Si integra con Inventory per controllo scorte ingredienti
- Output compatibile con Finance per report marginalità