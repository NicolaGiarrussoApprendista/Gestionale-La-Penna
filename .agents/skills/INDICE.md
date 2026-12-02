# Indice delle skill

Aggiornato il: 2026-12-02 · Decisione: D12 in `DECISIONI.md` · Criteri K1-K6: `controllo-qualita/SKILL.md`

## Attive (5)

| Skill | Quando | K1 perché serve ora |
|---|---|---|
| [sessione-di-lavoro](sessione-di-lavoro/SKILL.md) | Inizio e fine di ogni sessione | Metodo: tiene vivi STATO e DECISIONI |
| [controllo-qualita](controllo-qualita/SKILL.md) | File o skill nuovi, contraddizioni, revisione settimanale | Metodo: mantiene l'ordine |
| [create-skill](create-skill/SKILL.md) | Serve una skill nuova | Metodo: ogni skill nasce già conforme |
| [magazzino-prezzi](magazzino-prezzi/SKILL.md) | Articoli, fatture, prezzi, giacenze, test T1-T14 | Fase 2 in corso |
| [food-cost-calculator](food-cost-calculator/SKILL.md) | Costo ricette e porzioni | Fase 3, la successiva |

Fuori da questa cartella, ma in uso reale: `Pennapp/Menu cartaceo/carta del giorno/.agents/skills/skills/skill.md` (generatore della carta del giorno). Resta accanto al suo script.

## Archiviate (15 originali) — misura del 2026-12-02

Copie in `_archivio/skill-originali-2026-11-23/` (complete) e `_archivio/skill-sintesi-2026-11-25/` (sintesi).
Colonne: righe della versione completa · conflitti con DECISIONI (K2) · sistemi assenti dal progetto (K5).

| Skill | Righe | K2 | K5 | Criterio che fallisce | Si riapre quando |
|---|---:|---:|---|---|---|
| inventory-procurement | 144 | 5 | — | K2 (×6, bolla, 72 €) | **Fusa** in `magazzino-prezzi` |
| pennaappbac-food-cost-excel | 309 | 4 | QuickBooks, Sage, blockchain | K2, K5, K6 | **Fusa** in `magazzino-prezzi` (export Excel = T13) |
| pennaappbac-restaurant-suite | 85 | 2 | — | K2, K3 (riassume le altre; sovrapposizione 0,27 con inventory) | Mai: il ruolo di indice è di questo file |
| menu-manager | 112 | 0 | — | K1 | Inizio Fase 4 (menù e prezzi) |
| pennaappbac-menu-seasonal | 274 | 0 | — | K1, K6 | Fase 4, fusa con menu-manager |
| pennaappbac-daily-menus | 274 | 0 | — | K1, K6 | Fase 4; il processo reale oggi è la skill carta del giorno |
| pennaappbac-event-menus | 418 | 0 | Typeform | K1, K5, K6 | Dopo Fase 4 (idea I17) |
| production-processes | 149 | 0 | — | K1 (serve il POS, D04) | Nome e API del POS decisi (Fase 5) |
| team-operations | 267 | 0 | Deputy, When I Work | K1, K5, K6 | Fase 6, fusa con hr-back |
| pennaappbac-hr-back | 187 | 0 | QuickBooks, Sage, Xero | K1, K5, K6 | Fase 6 e decisione D09 (33% o 36%) |
| finance-investments | 204 | 0 | QuickBooks, Xero | K1, K5, K6 | Fase 6 |
| marketing-sales | 167 | 1 | Mailchimp, SendGrid, Facebook Ads | K1, K2, K5, K6 | Fase 6, con clienti in DB |
| pennaappbac-food-beverage-pairing | 359 | 0 | — | K1, K6 | Fase 7 e decisione D09 (token) |
| pennaappbac-wineback | 281 | 2 | Kafka | K1, K2, K5, K6 | Fase 7 (MVP: carta in sola lettura) |

Totale: 5 skill su 15 in conflitto con DECISIONI, 7 su 15 citano sistemi che il progetto non ha, 10 su 15 oltre le 150 righe; 12 su 15 falliscono almeno uno tra K2, K5, K6. Le 3 senza violazioni tecniche (food-cost-calculator, menu-manager, production-processes) sono state valutate su K1: la prima resta attiva, le altre due aspettano la loro fase.
Rifare la misura: `python .agents/skills/controllo-qualita/misura_skill.py "_archivio/skill-originali-2026-11-23/*.skill.md"`.
