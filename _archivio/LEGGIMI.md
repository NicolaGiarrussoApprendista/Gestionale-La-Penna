# Archivio

Materiale superato ma conservato. **Non si usa per lavorare**: vale ciò che è in radice e in `.agents/skills/`.

| Cartella / file | Cos'era | Perché è qui (2026-12-02, D12) |
|---|---|---|
| `skill-originali-2026-11-23/` | Le 15 skill complete (`*.skill.md`), master overview e manifest | Misurate con `misura_skill.py`: 12 su 15 violano coerenza, ancoraggio o lunghezza; nessuna serve alla Fase 2 così com'è. Motivo e condizione di riapertura per ciascuna in `.agents/skills/INDICE.md` |
| `skill-sintesi-2026-11-25/` | Le stesse 15 riformulate sotto 150 righe | Seconda copia delle stesse regole, incluse quelle superate (×6, bolla più recente). `food-cost-calculator` è stata promossa e corretta in `.agents/skills/` |
| `STATO-vecchio-template.md` | Template iniziale di STATO | Sostituito da `STATO.md` in radice |

Per riaprire una skill: copiarla in `.agents/skills/<nome>/SKILL.md`, correggerla finché `misura_skill.py` dà 0 violazioni, aggiungerla a `INDICE.md`.
