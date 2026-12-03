"""Costo articolo dai documenti — stadio 3 dell'algoritmo (passo 2).

Ingresso: righe di documento già abbinate a un articolo (l'abbinamento è il passo 3).
Uscita: costo unitario esatto a 4 decimali + storico degli eventi «costo cambiato», con i prezzi
calcolati dal motore alla data di ogni evento.

Riga di documento (dict):
  tenant, articolo, tipo ("fattura" | "ddt" | "nota_credito" | ...), documento, riga, data "AAAA-MM-GG",
  quantita, prezzo (listino unitario), [registrato_il ISO], [valuta, cambio]
"""
from __future__ import annotations

from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal

from motore_prezzi import ErroreRegole, _d, calcola_prezzi, regole_valide

__all__ = ["costo_articolo", "storico_costi"]

POLITICHE = ("ultima_fattura", "media_ponderata")   # FIFO arriva con le scorte (passo 6)


def _politica(config: dict) -> dict:
    p = {"politica": "ultima_fattura", "decimali": 4, "prezzo_zero": "ignora", "finestra_giorni": None}
    p.update(config.get("costo", {}))
    if p["politica"] not in POLITICHE:
        raise ErroreRegole(f"politica di costo {p['politica']!r} non disponibile; disponibili: {POLITICHE}")
    return p


def _ordine(r: dict):
    """Ordine deterministico: data documento, poi registrazione, poi documento e riga (come il DB: data, created_at)."""
    return (r["data"], r.get("registrato_il", ""), str(r["documento"]), int(r.get("riga", 0)))


def _righe_utili(config: dict, articolo: str, righe: list[dict], alla_data: date | None) -> list[dict]:
    tenant = config.get("tenant")
    viste: dict[tuple, dict] = {}
    for r in righe:
        if r.get("articolo") != articolo:
            continue
        if r.get("tenant") != tenant:                        # T10 + risposta 3b: le righe di un altro locale non esistono
            continue                                         # per questo locale (come il DB: filtro sul tenant)
        if r.get("tipo") != "fattura":                       # D03 / T8 / 3b: DDT e note di credito muovono la giacenza, non il costo
            continue
        if alla_data and date.fromisoformat(r["data"]) > alla_data:
            continue                                         # invariante 5: il futuro non cambia il passato
        chiave = (str(r["documento"]), int(r.get("riga", 0)))
        if chiave in viste:                                  # stesso documento importato due volte
            if viste[chiave] != r:
                raise ErroreRegole(f"documento {chiave[0]} riga {chiave[1]} presente due volte con dati diversi")
            continue
        viste[chiave] = r
    return sorted(viste.values(), key=_ordine)


def _prezzo_locale(config: dict, r: dict) -> Decimal:
    prezzo = _d(r["prezzo"])
    if prezzo < 0:
        raise ErroreRegole(f"documento {r['documento']}: prezzo negativo (le note di credito vanno registrate con tipo 'nota_credito': muovono solo le scorte, 3b)")
    valuta = r.get("valuta", config.get("valuta"))
    if valuta != config.get("valuta"):
        if r.get("cambio") is None:
            raise ErroreRegole(f"documento {r['documento']}: prezzo in {valuta} senza cambio verso {config.get('valuta')}")
        prezzo = prezzo * _d(r["cambio"])
    return prezzo


def _costo_da(config: dict, pol: dict, righe: list[dict], alla_data: date) -> tuple[Decimal, list[str]]:
    utili = [r for r in righe if not (pol["prezzo_zero"] == "ignora" and _d(r["prezzo"]) == 0)]
    if not utili:
        raise ErroreRegole("nessuna fattura con prezzo per questo articolo: il costo non viene inventato")
    q = Decimal(1).scaleb(-int(pol["decimali"]))
    if pol["politica"] == "ultima_fattura":
        ultima = utili[-1]
        return _prezzo_locale(config, ultima).quantize(q, rounding=ROUND_HALF_UP), [str(ultima["documento"])]
    # media ponderata sulle quantità, eventualmente solo negli ultimi N giorni
    if pol["finestra_giorni"] is not None:
        inizio = alla_data - timedelta(days=int(pol["finestra_giorni"]))
        utili = [r for r in utili if date.fromisoformat(r["data"]) > inizio]
        if not utili:
            raise ErroreRegole(f"nessuna fattura negli ultimi {pol['finestra_giorni']} giorni")
    tot_q = sum(_d(r["quantita"]) for r in utili)
    if tot_q <= 0:
        raise ErroreRegole("quantità totale nulla o negativa: media impossibile")
    tot_v = sum(_d(r["quantita"]) * _prezzo_locale(config, r) for r in utili)
    return (tot_v / tot_q).quantize(q, rounding=ROUND_HALF_UP), sorted({str(r["documento"]) for r in utili})


def _manuale(pol: dict, costo_manuale) -> Decimal | None:
    if costo_manuale is None:
        return None
    return _d(costo_manuale).quantize(Decimal(1).scaleb(-int(pol["decimali"])), rounding=ROUND_HALF_UP)


def costo_articolo(config: dict, articolo: str, righe: list[dict], alla_data: date | None = None,
                   costo_manuale=None) -> dict:
    """Costo corrente dell'articolo alla data, con la politica del locale (default: ultima fattura, D03).

    costo_manuale: il costo scritto a mano sull'articolo prima di ogni fattura. Risposta 2b: se non resta
    nessuna fattura (es. l'unica è stata cancellata) vale quello, come fa il DB con valore_precedente.
    È un dato, non un numero inventato: senza di esso e senza fatture il calcolo si ferma (T7).
    """
    alla_data = alla_data or date.today()
    pol = _politica(config)
    try:
        costo, fonti = _costo_da(config, pol, _righe_utili(config, articolo, righe, alla_data), alla_data)
        politica = pol["politica"]
    except ErroreRegole as e:
        if costo_manuale is None or "nessuna fattura" not in str(e):
            raise
        costo, fonti, politica = _manuale(pol, costo_manuale), [], "manuale"
    return {"articolo": articolo, "costo": costo, "politica": politica, "fonti": fonti, "alla_data": alla_data.isoformat()}


def storico_costi(config: dict, articolo: str, settore: str, righe: list[dict], alla_data: date | None = None,
                  costo_manuale=None) -> list[dict]:
    """Eventi «costo cambiato» in ordine di tempo: invariante 2, memoria di ogni cambiamento.

    Un evento nasce solo se il costo cambia davvero (niente righe di storico doppie).
    I prezzi sono calcolati con le regole valide alla data dell'evento; prima di ogni regola restano None.
    """
    alla_data = alla_data or date.today()
    pol = _politica(config)
    utili = _righe_utili(config, articolo, righe, alla_data)
    eventi, precedente = [], _manuale(pol, costo_manuale)   # 2b: il primo evento parte dal costo scritto a mano
    for i, r in enumerate(utili):
        giorno = date.fromisoformat(r["data"])
        try:
            costo, fonti = _costo_da(config, pol, utili[: i + 1], giorno)
        except ErroreRegole:
            continue                                         # es. solo righe a prezzo 0 finora: nessun costo, nessun evento
        if costo == precedente:
            continue
        try:
            regole_valide(config, giorno)
            calc = calcola_prezzi(config, settore, costo, giorno)
            prezzi, regole_dal = calc["prezzi"], calc["regole_dal"]
        except ErroreRegole as e:
            if "nessuna regola valida" not in str(e):
                raise
            prezzi, regole_dal = None, None
        variazione = None if not precedente else ((costo - precedente) / precedente * 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        eventi.append({"data": r["data"], "articolo": articolo, "da": precedente, "a": costo, "variazione_pct": variazione,
                       "fonte_documento": str(r["documento"]), "fonti": fonti, "regole_dal": regole_dal, "prezzi": prezzi})
        precedente = costo
    return eventi
