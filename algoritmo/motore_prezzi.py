"""Motore prezzi Pennaapp — stadi 0 (configurazione) e 4 (prezzi) dell'algoritmo.

Regole come dati: il codice conosce solo poche operazioni generiche; settori, canali,
valuta, imposte, arrotondamenti e date di validità arrivano dalla configurazione JSON
del locale. Vedi README.md per gli invarianti.
"""
from __future__ import annotations

import json
from datetime import date
from decimal import ROUND_CEILING, ROUND_FLOOR, ROUND_HALF_UP, Decimal
from pathlib import Path

__all__ = ["ErroreRegole", "carica_config", "regole_valide", "settore_da_codice", "calcola_prezzi"]


class ErroreRegole(ValueError):
    """Dato mancante o regola incoerente: il calcolo si ferma invece di inventare un numero."""


def _d(x) -> Decimal:
    if isinstance(x, Decimal):
        return x
    if isinstance(x, float):
        raise ErroreRegole(f"numero {x!r} in virgola mobile: usare stringhe o Decimal")
    return Decimal(str(x))


# Operazioni consentite. Ogni passo trasforma il valore esatto, senza arrotondare.
def _op_ricarico(x, v, _c):      return x * (1 + v / 100)        # +v% sul valore
def _op_moltiplica(x, v, _c):    return x * v                    # × v
def _op_margine(x, v, _c):                                      # prezzo con margine v% sul prezzo
    if v >= 100:
        raise ErroreRegole("margine pari o oltre il 100%: prezzo impossibile")
    return x / (1 - v / 100)
def _op_percento(x, v, _c):      return x * v / 100              # v% del valore
def _op_togli_percento(x, v, _c): return x * (1 - v / 100)       # valore meno v%
def _op_somma(x, v, _c):         return x + v                    # + importo fisso
def _op_imposta(x, v, c):                                       # aggiunge imposta (aliquota del locale se v manca)
    aliquota = v if v is not None else c.get("imposte", {}).get("aliquota")
    if aliquota is None:
        raise ErroreRegole("passo «imposta» senza aliquota e senza imposte.aliquota nel locale")
    return x * (1 + _d(aliquota) / 100)

OPERAZIONI = {
    "ricarico": _op_ricarico, "moltiplica": _op_moltiplica, "margine": _op_margine,
    "percento": _op_percento, "togli_percento": _op_togli_percento, "somma": _op_somma,
    "imposta": _op_imposta,
}


def carica_config(percorso: str | Path) -> dict:
    """Legge la configurazione di un locale; i numeri diventano Decimal (niente errori di virgola mobile)."""
    testo = Path(percorso).read_text(encoding="utf-8")
    return json.loads(testo, parse_float=Decimal, parse_int=Decimal)


def regole_valide(config: dict, data: date | None = None) -> dict:
    """Versione delle regole valida alla data (stadio 0). Le versioni vecchie restano: i prezzi passati si rifanno uguali."""
    data = data or date.today()
    versioni = sorted(config.get("versioni", []), key=lambda v: v["valida_dal"])
    if not versioni:
        raise ErroreRegole(f"il locale {config.get('tenant')!r} non ha nessuna versione di regole")
    scelta = None
    for v in versioni:
        if date.fromisoformat(v["valida_dal"]) <= data:
            scelta = v
    if scelta is None:
        raise ErroreRegole(f"nessuna regola valida al {data.isoformat()} (la prima vale dal {versioni[0]['valida_dal']})")
    return scelta


def settore_da_codice(versione: dict, codice) -> str:
    """Settore dal codice articolo numerico, usando gli intervalli della configurazione (es. LEGENDA: V 0-999)."""
    n = _d(codice)
    trovati = [s for s, info in versione["settori"].items()
               if "codici" in info and _d(info["codici"][0]) <= n <= _d(info["codici"][1])]
    if len(trovati) != 1:
        raise ErroreRegole(f"codice {codice}: {'nessun settore' if not trovati else 'più settori ' + str(trovati)}")
    return trovati[0]


def _arrotonda(x: Decimal, regola: dict | None, decimali: int) -> Decimal:
    unita = Decimal(1).scaleb(-decimali)                       # 0.01 per EUR, 1 per JPY, 0.001 per KWD
    # Pulizia dei residui di divisione (200 / 0,22 × 1,1 = 1000,000…01): senza, «su» salterebbe a 1010.
    x = x.quantize(Decimal(1).scaleb(-(decimali + 6)), rounding=ROUND_HALF_UP)
    if regola and "finale" in regola:                          # es. finale 0.90 → 12.30 diventa 12.90
        finale = _d(regola["finale"])
        candidato = x.to_integral_value(rounding=ROUND_FLOOR) + finale
        if candidato < x:
            candidato += 1
        return candidato.quantize(unita)
    passo = _d(regola["passo"]) if regola and "passo" in regola else unita
    modo = {"vicino": ROUND_HALF_UP, "su": ROUND_CEILING, "giu": ROUND_FLOOR}[(regola or {}).get("modo", "vicino")]
    return ((x / passo).to_integral_value(rounding=modo) * passo).quantize(unita)


def calcola_prezzi(config: dict, settore: str, costo, data: date | None = None) -> dict:
    """Stadio 4: dal costo unitario ai prezzi di ogni uscita (canale).

    Restituisce {"prezzi": {uscita: Decimal | None}, "regole_dal": data della versione usata, "tenant": ...}.
    None = uscita non applicabile a quel settore (es. prezzo Osteria per un alimentare).
    """
    if costo is None:
        raise ErroreRegole("costo mancante: nessun prezzo viene inventato")
    costo = _d(costo)
    if costo < 0:
        raise ErroreRegole(f"costo negativo ({costo})")
    versione = regole_valide(config, data)
    if settore not in versione["settori"]:
        raise ErroreRegole(f"settore {settore!r} non previsto; previsti: {sorted(versione['settori'])}")
    parametri = versione["settori"][settore].get("param", {})
    decimali = int(config.get("decimali", 2))

    esatti: dict[str, Decimal | None] = {}
    prezzi: dict[str, Decimal | None] = {}
    for uscita in versione["uscite"]:
        nome = uscita["id"]
        if "settori" in uscita and settore not in uscita["settori"]:
            esatti[nome] = prezzi[nome] = None
            continue
        base = uscita.get("base", "costo")
        if base == "costo":
            x = costo
        elif base in esatti:                                   # solo uscite già calcolate: niente cicli
            # base_arrotondata: si parte dal prezzo davvero applicato (es. ricarico sul prezzo in carta)
            x = prezzi[base] if uscita.get("base_arrotondata") else esatti[base]
        else:
            raise ErroreRegole(f"uscita {nome!r}: la base {base!r} non è un'uscita precedente")
        if x is not None:
            for passo in uscita.get("passi", []):
                op = OPERAZIONI.get(passo.get("op"))
                if op is None:
                    raise ErroreRegole(f"uscita {nome!r}: operazione sconosciuta {passo.get('op')!r}")
                if "param" in passo:
                    if passo["param"] not in parametri:
                        raise ErroreRegole(f"settore {settore!r}: manca il parametro {passo['param']!r}")
                    v = _d(parametri[passo["param"]])
                else:
                    v = _d(passo["valore"]) if "valore" in passo else None
                x = op(x, v, config)
        esatti[nome] = x
        dec = int(uscita.get("decimali", decimali))             # es. costo a 4 decimali, prezzi a 2
        prezzi[nome] = None if x is None else _arrotonda(x, uscita.get("arrotonda", config.get("arrotonda")), dec)
    return {"tenant": config.get("tenant"), "regole_dal": versione["valida_dal"], "prezzi": prezzi}


if __name__ == "__main__":                                     # prova veloce: python algoritmo/motore_prezzi.py
    cfg = carica_config(Path(__file__).parent / "config" / "osteria-dal-penna.json")
    for k, v in calcola_prezzi(cfg, "V", "15.50")["prezzi"].items():
        print(f"{k:20} {v}")
