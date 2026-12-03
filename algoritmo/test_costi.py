"""Prove del passo 2: costo articolo dai documenti. Avvio: python -m unittest discover algoritmo -v"""
import copy
import random
import sys
import unittest
from datetime import date
from decimal import Decimal as D
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from costi import costo_articolo, storico_costi  # noqa: E402
from motore_prezzi import ErroreRegole, calcola_prezzi, carica_config  # noqa: E402

PENNA = carica_config(Path(__file__).parent / "config" / "osteria-dal-penna.json")
OGGI = date(2026, 12, 2)
A = PENNA["tenant"]


def riga(doc, data, prezzo, q="6", tipo="fattura", tenant=A, articolo="WINE001", n=1, **extra):
    return {"tenant": tenant, "articolo": articolo, "tipo": tipo, "documento": doc, "riga": n,
            "data": data, "quantita": q, "prezzo": prezzo, **extra}


RIGHE_A = [
    riga("FT-2026-1031", "2026-10-31", "14.00", q="12"),
    riga("FT-2026-1125", "2026-11-25", "15.50"),
    riga("DDT-2026-1128", "2026-11-28", "18.00", tipo="ddt"),       # T8: non deve toccare il costo
    riga("FT-2026-1130", "2026-11-30", "0", q="1"),                 # omaggio: non diventa un costo 0
    riga("FT-2027-0105", "2027-01-05", "16.00"),                    # futura rispetto a OGGI: invisibile
]


class TestFonteDelPrezzo(unittest.TestCase):

    def test_T5_ultima_fattura_vince(self):
        c = costo_articolo(PENNA, "WINE001", RIGHE_A, OGGI)
        self.assertEqual((c["costo"], c["fonti"]), (D("15.5000"), ["FT-2026-1125"]))
        self.assertEqual(calcola_prezzi(PENNA, "V", c["costo"], OGGI)["prezzi"]["prezzo_osteria"], D("46.50"))

    def test_T6_storico_con_fonte(self):
        ev = storico_costi(PENNA, "WINE001", "V", RIGHE_A, OGGI)
        self.assertEqual([(e["data"], e["a"], e["fonte_documento"]) for e in ev],
                         [("2026-10-31", D("14.0000"), "FT-2026-1031"), ("2026-11-25", D("15.5000"), "FT-2026-1125")])
        self.assertEqual(ev[1]["da"], D("14.0000"))
        self.assertEqual(ev[1]["variazione_pct"], D("10.71"))
        self.assertEqual((ev[1]["regole_dal"], ev[1]["prezzi"]["prezzo_osteria"]), ("2026-01-21", D("46.50")))  # LEGENDA dal 21-01

    def test_prima_della_legenda_nessun_prezzo(self):
        ev = storico_costi(PENNA, "WINE001", "V", [riga("FT-2026-0115", "2026-01-15", "13.00")], OGGI)
        self.assertEqual((ev[0]["a"], ev[0]["prezzi"]), (D("13.0000"), None))   # costo sì, prezzi no: niente regole inventate

    def test_fattura_cancellata_torna_alla_precedente(self):
        # come il trigger fatture_prima_di_cancellare del DB: senza la fattura del 25-11 vince quella del 31-10
        senza = [r for r in RIGHE_A if r["documento"] != "FT-2026-1125"]
        self.assertEqual(costo_articolo(PENNA, "WINE001", senza, OGGI)["costo"], D("14.0000"))

    def test_2b_unica_fattura_cancellata_torna_al_costo_manuale(self):
        c = costo_articolo(PENNA, "WINE001", [], OGGI, costo_manuale="13.00")
        self.assertEqual((c["costo"], c["politica"], c["fonti"]), (D("13.0000"), "manuale", []))
        con_fattura = costo_articolo(PENNA, "WINE001", RIGHE_A, OGGI, costo_manuale="13.00")
        self.assertEqual(con_fattura["costo"], D("15.5000"))  # la fattura vince sempre sul costo manuale
        ev = storico_costi(PENNA, "WINE001", "V", RIGHE_A, OGGI, costo_manuale="13.00")
        self.assertEqual((ev[0]["da"], ev[0]["a"]), (D("13.0000"), D("14.0000")))

    def test_data_fattura_cambiata_ricalcola(self):
        # come il trigger fatture_data_cambiata: se la fattura da 14,00 passa a dicembre, diventa l'ultima
        spostata = [dict(r, data="2026-12-01") if r["documento"] == "FT-2026-1031" else r for r in RIGHE_A]
        self.assertEqual(costo_articolo(PENNA, "WINE001", spostata, OGGI)["costo"], D("14.0000"))

    def test_3b_nota_di_credito_non_tocca_il_costo(self):
        righe = RIGHE_A + [riga("NC-2026-1201", "2026-12-01", "12.00", tipo="nota_credito")]
        self.assertEqual(costo_articolo(PENNA, "WINE001", righe, OGGI)["costo"], D("15.5000"))
        self.assertEqual(len(storico_costi(PENNA, "WINE001", "V", righe, OGGI)), 2)   # nessun evento dalla nota

    def test_storico_usa_le_regole_della_data(self):
        righe = RIGHE_A + [riga("FT-2026-1201", "2026-12-01", "16.10"), riga("FT-2026-1202", "2026-12-02", "16.30")]
        ev = storico_costi(PENNA, "WINE001", "V", righe, OGGI)
        self.assertEqual((ev[-2]["regole_dal"], ev[-2]["prezzi"]["prezzo_glovo"]), ("2026-01-21", D("36.23")))  # 36,225 al centesimo
        self.assertEqual((ev[-1]["regole_dal"], ev[-1]["prezzi"]["prezzo_glovo"]), ("2026-12-02", D("37.00")))  # 36,675 → D14

    def test_T7_nessuna_fattura_errore(self):
        with self.assertRaises(ErroreRegole):
            costo_articolo(PENNA, "NUOVO", RIGHE_A, OGGI)
        with self.assertRaises(ErroreRegole):                # solo DDT: il DDT non dà un costo
            costo_articolo(PENNA, "X", [riga("DDT-1", "2026-11-01", "9.00", tipo="ddt", articolo="X")], OGGI)
        with self.assertRaises(ErroreRegole):                # solo omaggi: nessun costo 0
            costo_articolo(PENNA, "Y", [riga("FT-1", "2026-11-01", "0", articolo="Y")], OGGI)

    def test_T8_ddt_non_tocca_i_prezzi(self):
        senza_ddt = [r for r in RIGHE_A if r["tipo"] != "ddt"]
        self.assertEqual(costo_articolo(PENNA, "WINE001", RIGHE_A, OGGI), costo_articolo(PENNA, "WINE001", senza_ddt, OGGI))

    def test_stessa_data_vince_la_registrazione_piu_recente_in_ogni_ordine(self):
        # nomi in ordine opposto alla registrazione: vince l'orario, non l'alfabeto
        righe = [riga("FT-B", "2026-11-20", "15.00", registrato_il="2026-11-20T09:00"),
                 riga("FT-A", "2026-11-20", "15.80", registrato_il="2026-11-20T17:00")]
        for seme in range(20):
            mescolate = righe[:]
            random.Random(seme).shuffle(mescolate)
            self.assertEqual(costo_articolo(PENNA, "WINE001", mescolate, OGGI)["costo"], D("15.8000"))

    def test_documento_doppio(self):
        doppia = RIGHE_A + [copy.deepcopy(RIGHE_A[1])]
        self.assertEqual(costo_articolo(PENNA, "WINE001", doppia, OGGI)["costo"], D("15.5000"))
        diversa = copy.deepcopy(RIGHE_A[1]); diversa["prezzo"] = "99.00"
        with self.assertRaises(ErroreRegole):
            costo_articolo(PENNA, "WINE001", RIGHE_A + [diversa], OGGI)

    def test_nessun_evento_se_il_costo_non_cambia(self):
        righe = [riga("F1", "2026-11-27", "10.00"), riga("F2", "2026-11-28", "10.00"), riga("F3", "2026-11-29", "11.00")]
        self.assertEqual(len(storico_costi(PENNA, "WINE001", "V", righe, OGGI)), 2)

    def test_costo_al_grammo_non_perde_decimali(self):
        c = costo_articolo(PENNA, "PEPE", [riga("F9", "2026-11-27", "0.029", articolo="PEPE", q="500")], OGGI)
        self.assertEqual(c["costo"], D("0.0290"))        # il DB oggi scriverebbe 0,03 (+3,4%)

    def test_prezzo_negativo_errore(self):
        with self.assertRaises(ErroreRegole):
            costo_articolo(PENNA, "WINE001", [riga("NC-1", "2026-11-27", "-5.00")], OGGI)


class TestLocaliSeparati(unittest.TestCase):

    def setUp(self):
        self.B = copy.deepcopy(PENNA)
        self.B["tenant"] = "secondo-locale"
        self.righe_B = [riga("FT-B-1", "2026-11-27", "20.00", tenant="secondo-locale")]

    def test_T9_stesso_codice_prezzi_diversi(self):
        a = costo_articolo(PENNA, "WINE001", RIGHE_A, OGGI)["costo"]
        b = costo_articolo(self.B, "WINE001", self.righe_B, OGGI)["costo"]
        self.assertEqual(calcola_prezzi(PENNA, "V", a, OGGI)["prezzi"]["prezzo_osteria"], D("46.50"))
        self.assertEqual(calcola_prezzi(self.B, "V", b, OGGI)["prezzi"]["prezzo_osteria"], D("60.00"))

    def test_T10_righe_di_un_altro_locale_ignorate(self):
        # risposta 3b: come il DB, le righe del locale B non contano per il locale A
        self.assertEqual(costo_articolo(PENNA, "WINE001", RIGHE_A + self.righe_B, OGGI)["costo"], D("15.5000"))
        with self.assertRaises(ErroreRegole):                # solo righe di B: per A non c'è nessuna fattura
            costo_articolo(PENNA, "WINE001", self.righe_B, OGGI)


class TestAltrePolitiche(unittest.TestCase):

    def cfg(self, **costo):
        c = copy.deepcopy(PENNA)
        c["costo"] = {**c["costo"], **costo}
        return c

    def test_media_ponderata(self):                       # (12 × 14,00 + 6 × 15,50) / 18 = 14,50
        self.assertEqual(costo_articolo(self.cfg(politica="media_ponderata"), "WINE001", RIGHE_A, OGGI)["costo"], D("14.5000"))

    def test_media_ponderata_ultimi_30_giorni(self):     # la fattura del 31-10 è fuori finestra
        c = self.cfg(politica="media_ponderata", finestra_giorni=30)
        self.assertEqual(costo_articolo(c, "WINE001", RIGHE_A, OGGI)["costo"], D("15.5000"))

    def test_fornitore_estero_con_cambio(self):
        r = [riga("INV-77", "2026-11-27", "20.00", valuta="USD", cambio="0.92")]
        self.assertEqual(costo_articolo(PENNA, "WINE001", r, OGGI)["costo"], D("18.4000"))
        senza = [riga("INV-78", "2026-11-27", "20.00", valuta="USD")]
        with self.assertRaises(ErroreRegole):
            costo_articolo(PENNA, "WINE001", senza, OGGI)

    def test_politiche_non_disponibili(self):
        for p in ("fifo", "indovina"):
            with self.assertRaises(ErroreRegole):
                costo_articolo(self.cfg(politica=p), "WINE001", RIGHE_A, OGGI)


if __name__ == "__main__":
    unittest.main()
