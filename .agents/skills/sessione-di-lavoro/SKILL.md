---
name: sessione-di-lavoro
description: Apre e chiude ogni sessione di lavoro sul gestionale Pennaapp con il ritmo dei 30 minuti — legge STATO e DECISIONI, propone la scaletta, registra decisioni e prossimo passo. Usala all'inizio di ogni sessione, quando l'utente scrive "scaletta del giorno", "riprendiamo" o "dove eravamo", e alla fine di ogni sessione.
---

# Sessione di lavoro (30 minuti)

Tu porti le decisioni (3 minuti), l'AI porta il lavoro (20 minuti), tu fai l'ultimo controllo (7 minuti).

## Procedura

1. **Apri**: leggi `STATO.md` (prossimo passo), `DECISIONI.md` (regole valide) e `.agents/skills/INDICE.md` (quale skill serve).
2. **Proponi la scaletta** nel formato fisso, massimo 7 passi:
   ```text
   Obiettivo: <una frase>
   Input: <dati necessari>
   Passi (max 7): 1) … 2) …
   Regole: <da DECISIONI e dalla skill>
   Verifica: <numero o stato atteso>
   Prossimo passo: <cosa fare la prossima volta>
   ```
3. **Chiedi solo le decisioni necessarie**, al massimo 3, a scelta multipla (A/B/C).
4. **Lavora** usando una sola skill alla volta; mostra il diff prima di cambiare file esistenti.
5. **Verifica** con il numero atteso; se non torna, il passo non è finito.
6. **Registra**: ogni scelta nuova va in `DECISIONI.md` con ID (D12, D13…) e data; poi aggiorna `STATO.md` (data, fatto, prossimo passo in una riga).
7. **Chiudi** con la skill `controllo-qualita` se nella sessione sono nati file nuovi.

## Regole

- Una sola fonte di verità: se un file dice altro rispetto a `DECISIONI.md`, vale `DECISIONI.md` e l'altro file va corretto o archiviato.
- Nessun file nuovo in radice senza un posto deciso (vedi `controllo-qualita`).
- Con solo 5 minuti, basta una riga: `Fase 2 | scelta: B | vincolo: …`; il resto si ricostruisce da `STATO.md`.
- Non committare senza richiesta esplicita.
