---
name: create-skill
description: Crea una nuova skill (file SKILL.md) nella cartella delle skill del progetto, di solito ".agents/skills". Usala quando l'utente chiede di creare, scrivere, generare o aggiungere una skill, o di trasformare un workflow ricorrente in una skill.
---

# Create Skill

Crea una nuova skill come file `SKILL.md` dentro la cartella delle skill del progetto.

## Procedura

1. **Raccogli i requisiti.** Se non sono già chiari dalla richiesta, chiedi in modo breve:
   - cosa deve fare la skill e per quale tipo di task;
   - quando deve attivarsi (frasi, file, contesti tipici);
   - input attesi, output desiderati, vincoli o convenzioni da rispettare.
   Non fare più di un giro di domande: per il resto scegli default sensati.

2. **Individua la cartella delle skill.** Nella radice del progetto cerca, in ordine:
   `.agents/skills`, `.claude/skills`, `skills`. Usa la prima esistente.
   Se nessuna esiste, crea `.agents/skills` (default).

3. **Scegli il nome.** Slug in kebab-case, minuscolo, breve e descrittivo
   (es. `create-migration`, `review-pr`). Se `<cartella>/<nome>/` esiste già,
   non sovrascrivere: mostra il contenuto esistente e chiedi se aggiornarlo o scegliere un altro nome.

4. **Crea il file** `<cartella>/<nome>/SKILL.md` con questa struttura:

   ```markdown
   ---
   name: <nome-in-kebab-case>
   description: <cosa fa + quando usarla, una o due frasi con parole chiave di attivazione>
   ---

   # <Titolo>

   <Breve introduzione: obiettivo della skill.>

   ## Procedura

   1. <Passo concreto e azionabile>
   2. ...

   ## Regole

   - <Vincoli, convenzioni, cose da evitare>

   ## Esempi

   <Input -> output atteso, se utile>
   ```

5. **Verifica e riepiloga.** Rileggi il file creato, controlla che il frontmatter sia valido
   e comunica all'utente il percorso e una sintesi di cosa fa la skill.

6. **Passa il controllo di ammissione.** Esegui `python .agents/skills/controllo-qualita/misura_skill.py`
   e verifica i criteri K1-K6 di `.agents/skills/controllo-qualita/SKILL.md`. Se la skill passa,
   aggiungi una riga a `.agents/skills/INDICE.md`; se no, correggila prima di usarla.

## Linee guida di scrittura

- La `description` è ciò che decide l'attivazione: deve dire sia *cosa fa* sia *quando usarla*,
  includendo i termini che l'utente userebbe davvero.
- Scrivi istruzioni imperative e specifiche, non spiegazioni generiche. Il modello sa già le basi:
  includi solo ciò che è specifico del progetto o del workflow.
- Mantieni `SKILL.md` sotto circa 150 righe. Se serve materiale lungo (template, riferimenti,
  script), mettilo in file separati nella stessa cartella e citali dal `SKILL.md`.
- Scrivi nella stessa lingua usata dall'utente.
- Una skill = un compito. Se ne emergono due distinte, creane due.
