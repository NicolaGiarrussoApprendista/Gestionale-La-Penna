---
name: controllo-qualita
description: Tiene pulito e ordinato l'ambiente del progetto Pennaapp — decide dove va ogni file, ammette o archivia le skill con criteri misurabili, trova duplicati e contraddizioni con DECISIONI.md. Usala quando nasce un file o una skill nuova, quando due file dicono cose diverse, a fine sessione e nella revisione settimanale.
---

# Controllo qualità dell'ambiente

Un ambiente è pulito quando ogni informazione ha **un solo posto** e nessun file attivo contraddice `DECISIONI.md`.

## Dove va ogni cosa

| Cosa | Posto |
|---|---|
| Stato, decisioni, test, guida | Radice: `STATO.md`, `DECISIONI.md`, `TEST-*.md`, `GUIDA-software-gestionale.md` |
| Skill attive | `.agents/skills/<nome>/SKILL.md` + riga in `.agents/skills/INDICE.md` |
| Schema e migrazioni DB | `schema-*.sql` (radice) e `Pennapp/supabase/migrations/` |
| App e sottoprogetti | `Pennapp/`, `elabora fatture/`, `Pennapp/Recensioni/` |
| Produzione carta e menù | `Pennapp/Menu cartaceo/` |
| Fogli di calcolo di lavoro | `Food cost/` |
| Superato ma da conservare | `_archivio/<cosa>-<data>/` con un `LEGGIMI.md` che dice perché |
| Generati (non si versionano) | `__pycache__/`, `node_modules/`, `dist/`, `~$*` → `.gitignore` |

## Criteri per tenere una skill attiva (tutti obbligatori)

| ID | Criterio | Come si misura |
|---|---|---|
| K1 | **Necessaria ora** | Serve alla fase in corso o alla successiva di `STATO.md`, oppure al metodo di lavoro |
| K2 | **Coerente** | 0 frasi in conflitto con `DECISIONI.md` (script) |
| K3 | **Non ridondante** | Sovrapposizione lessicale < 0,25 con ogni altra skill attiva (script); oltre → fondere |
| K4 | **Verificabile** | Almeno un esempio numerico o un test di `TEST-*.md` |
| K5 | **Ancorata** | Cita solo sistemi presenti nel progetto (Supabase, Make, file locali) (script) |
| K6 | **Leggibile** | ≤ 150 righe (script) |

Una skill che fallisce K1 va in `_archivio/` con la **condizione di riapertura** scritta in `.agents/skills/INDICE.md`. Una che fallisce K2-K6 si corregge prima di essere usata.

## Procedura

1. Esegui la misura: `python .agents/skills/controllo-qualita/misura_skill.py`. Codice di uscita 1 = c'è una skill attiva fuori regola.
2. Per ogni file nuovo in radice (`git status`), decidi il posto con la tabella sopra; se non c'è un posto, chiedi.
3. Cerca contraddizioni fuori da `_archivio/`: `grep -rn` delle regole superate elencate in `CONFLITTI` dentro `misura_skill.py`. Quando `DECISIONI.md` supera una regola nuova, aggiungila lì.
4. Sposta con `git mv` (conserva la storia), mai cancellare senza conferma.
5. Registra cosa hai chiuso nel registro controlli della cartella "controllo qualità e criteri di ammissione per secondbraineredi" (`04-REGISTRO-CONTROLLI.md`).

## Regole

- `_archivio/` non si legge per lavorare: serve solo come memoria. Le skill archiviate non si usano.
- Una correzione a un file attivo che cambia una regola passa prima da `DECISIONI.md`.
- `.env` e chiavi non si spostano, non si stampano, non si copiano.
