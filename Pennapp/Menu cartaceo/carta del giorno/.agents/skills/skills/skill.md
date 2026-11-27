# Skill: Carta del Giorno - Osteria

## Descrizione
Questa skill genera automaticamente la carta del giorno per un'osteria, mantenendo lo stesso template e formattazione del PDF originale.

## Funzionalità
- Inserimento rapido di piatti, prezzi e descrizioni
- Generazione automatica del PDF con la data del giorno
- Impaginazione che si adatta al quantitativo di testo
- Mantiene il template originale (font, struttura, stile)

## Utilizzo
1. Modifica il file `menu_oggi.txt` con i piatti del giorno
2. Esegui: `python genera_carta.py`
3. Il PDF verrà generato nella stessa cartella con la data corrente

## Struttura del file menu_oggi.txt
```
# Pagina 1 - Proposte
PROPOSTA DEL MACELLAIO:
Costata o Fiorentina di manzo dry aged# 8€/hg
Costine di maiale col loro fondo e patatine fritte# 17€

PROPOSTA DEL PESCATORE:
Assaggi di tartare, Tonno e ricciola su sedano e uva# 19€
Anni 90, Fusilli verdi panna, salmone e zeste di pomodoro# 14€
Filetto di salmone con pure e beurre blanc# 21€

PROPOSTA VEGANA DELLO CHEF:
Polpette di tofu su cavolo stufato e yogurt di soia piccante# 18€
Lasagnetta al Pak choi capperi curry e lemongrass#14€

# Pagina 2 - Antipasti e Tortelli
L'ANTIPASTO GOLOSO:
Polpettine del Penna, Maiale e tanto amore# 5,5€

I NOSTRI TORTELLI:
Tortellini di carne fritti (come stuzzicheria)# 11€
Tortellini di carne conditi burro e salvia (come primo piatto)# 16€
Tortelli cipolla rossa e mascarpone conditi burro e salvia# 16€
```

## Requisiti
- Python 3.x
- Librerie: reportlab, datetime

## Installazione
```bash
pip install reportlab
```