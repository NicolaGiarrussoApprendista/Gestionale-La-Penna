"""Misura oggettiva delle skill: righe, conflitti con DECISIONI.md, sistemi esterni
non presenti nel progetto, sovrapposizione lessicale tra skill.

Uso (dalla radice del progetto):
    python .agents/skills/controllo-qualita/misura_skill.py                       # skill attive
    python .agents/skills/controllo-qualita/misura_skill.py "_archivio/skill-originali-2026-11-23/*.skill.md"

Esce con codice 1 se una skill attiva viola K2 (conflitti), K5 (sistemi assenti) o K6 (> 150 righe).
"""
import glob
import itertools
import re
import sys
from pathlib import Path

ATTIVE = ".agents/skills/*/SKILL.md"
MAX_RIGHE = 150
SOGLIA_SOVRAPPOSIZIONE = 0.25  # Jaccard oltre cui due skill vanno fuse

STOP = set(
    "della delle dello degli nella nelle sono come ogni anche oppure senza sempre quando dalla dalle "
    "sulla sulle questo questa quello quella essere viene usare usala tutti tutte altro altri prima "
    "dopo molto with from that this have will your their pennaapp pennaappbac skill".split()
)
# Frasi che contraddicono DECISIONI.md (D03 ultima fattura, D07 formule LEGENDA).
# Le righe che citano la regola per negarla ("non", "mai", "sostituisce") non contano.
CONFLITTI = {
    "x6 generico (D07)": r"[×x]\s?6\b",
    "bolla/DDT fissa il prezzo (D03)": r"(bolla|ddt)[^.\n]{0,60}(prezzo corrente|ultimo prezzo|aggiorna[^.\n]{0,20}prezz)",
    "12 -> 72 superato": r"72[.,]00",
}
NEGAZIONE = re.compile(r"\b(non|mai|sostituisce|contraddic|superat)", re.I)
ASSENTI = r"\b(Kafka|QuickBooks|Xero|Sage|Mailchimp|SendGrid|Deputy|When I Work|Typeform|blockchain|Facebook Ads)\b"


def parole(testo):
    return {w for w in re.findall(r"[a-zàèéìòù_]{5,}", testo.lower()) if w not in STOP}


def conta_conflitti(testo):
    esito = {}
    for nome, pattern in CONFLITTI.items():
        esito[nome] = sum(
            1 for riga in testo.splitlines() if re.search(pattern, riga, re.I) and not NEGAZIONE.search(riga)
        )
    return esito


def main():
    pattern = sys.argv[1] if len(sys.argv) > 1 else ATTIVE
    file = sorted(Path(p) for p in glob.glob(pattern))
    if not file:
        print(f"Nessun file per {pattern}")
        return 1
    dati = {}
    for f in file:
        t = f.read_text(encoding="utf-8")
        nome = f.parent.name if f.name == "SKILL.md" else f.name
        dati[nome] = dict(
            righe=t.count("\n") + 1,
            conflitti=conta_conflitti(t),
            assenti=sorted({m.group(0) for m in re.finditer(ASSENTI, t, re.I)}),
            parole=parole(t),
        )

    print(f"{'skill':44} righe  conflitti  sistemi-assenti")
    violazioni = 0
    for nome, d in dati.items():
        c = sum(d["conflitti"].values())
        ko = c > 0 or d["assenti"] or d["righe"] > MAX_RIGHE
        violazioni += bool(ko)
        print(f"{nome:44} {d['righe']:5}  {c:9}  {', '.join(d['assenti']) or '-'}{'   <-- KO' if ko else ''}")

    print(f"\nSovrapposizioni >= {SOGLIA_SOVRAPPOSIZIONE} (candidate alla fusione):")
    trovate = False
    for a, b in itertools.combinations(dati, 2):
        A, B = dati[a]["parole"], dati[b]["parole"]
        j = len(A & B) / len(A | B)
        if j >= SOGLIA_SOVRAPPOSIZIONE:
            trovate = True
            print(f"  {j:.2f}  {a}  <->  {b}")
    if not trovate:
        print("  nessuna")
    print(f"\nSkill con violazioni: {violazioni} su {len(dati)}")
    return 1 if (violazioni and pattern == ATTIVE) else 0


if __name__ == "__main__":
    sys.exit(main())
