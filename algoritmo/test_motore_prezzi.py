"""Prove del motore prezzi. Avvio: python -m unittest discover algoritmo -v"""
import copy
import random
import sys
import unittest
from datetime import date
from decimal import ROUND_CEILING, ROUND_HALF_UP, Decimal as D
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from motore_prezzi import ErroreRegole, calcola_prezzi, carica_config, regole_valide, settore_da_codice  # noqa: E402

CONFIG = Path(__file__).parent / "config"
PENNA = carica_config(CONFIG / "osteria-dal-penna.json")
OGGI = date(2026, 12, 2)            # regole D14 (carta ai 50 centesimi per eccesso)
PRIMA_D14 = date(2026, 11, 30)      # regole identiche a public.calcola_prezzi su Supabase


def prezzi(cfg, settore, costo, data=OGGI):
    return calcola_prezzi(cfg, settore, costo, data)["prezzi"]


def in_ogni_versione(cfg, modifica):
    for v in cfg["versioni"]:
        modifica(v)
    return cfg


def r2(x):                           # round(x, 2) di Postgres
    return x.quantize(D("0.01"), rounding=ROUND_HALF_UP)


def sql_calcola_prezzi(c, settore):
    """Trascrizione di public.calcola_prezzi (schema-magazzino.sql)."""
    t, vend = {"V": (5, 50), "A": (5, 75), "B": (5, 75), "C": (5, 20), "P": (0, 25)}[settore]
    v = settore == "V"
    return {"valore_unitario": r2(c), "trasferimento_iva": r2(c * (1 + D(t) / 100)),
            "vendita_botega": r2(c * (1 + D(vend) / 100)),
            "prezzo_osteria": r2(c * 3) if v else None,
            "prezzo_glovo": r2(c * D("2.25")) if v else None,
            "prezzo_enoteca": r2(c * 2) if v else None,
            "ricarico_enoteca": r2((c * 2 - c * 2 * D("0.75")) * (1 - D("0.22"))) if v else None}


def costi_casuali(n=3000):
    rnd = random.Random(20261202)
    return [(D(rnd.randint(0, 10_000_000)) / D(10_000), rnd.choice("VABCP")) for _ in range(n)]


class TestOsteriaDalPenna(unittest.TestCase):
    """Gli stessi numeri già verificati su Supabase (TEST-magazzino.md), poi la decisione D14."""

    def test_T1_vino_regole_del_database(self):
        p = prezzi(PENNA, "V", "15.50", PRIMA_D14)
        self.assertEqual(p, {"valore_unitario": D("15.50"), "trasferimento_iva": D("16.28"), "vendita_botega": D("23.25"),
                             "prezzo_osteria": D("46.50"), "prezzo_glovo": D("34.88"), "prezzo_enoteca": D("31.00"),
                             "ricarico_enoteca": D("6.05")})

    def test_T1_vino_con_D14(self):
        p = prezzi(PENNA, "V", "15.50")
        self.assertEqual((p["prezzo_osteria"], p["prezzo_glovo"], p["prezzo_enoteca"], p["ricarico_enoteca"]),
                         (D("46.50"), D("35.00"), D("31.00"), D("6.05")))       # i multipli di 0,50 restano uguali
        self.assertEqual((p["trasferimento_iva"], p["vendita_botega"]), (D("16.28"), D("23.25")))  # fuori carta: centesimo

    def test_A1_costo_al_grammo_a_4_decimali(self):
        self.assertEqual(prezzi(PENNA, "A", "0.029", PRIMA_D14)["valore_unitario"], D("0.03"))   # difetto del DB fino al 01-12
        self.assertEqual(prezzi(PENNA, "A", "0.029")["valore_unitario"], D("0.0290"))

    def test_1b_ricarico_sul_prezzo_enoteca_esatto(self):
        p = prezzi(PENNA, "V", "15.60")                      # carta 31,20 → 31,50; ricarico sul 31,20 esatto × 0,25 × 0,78
        self.assertEqual((p["prezzo_enoteca"], p["ricarico_enoteca"]), (D("31.50"), D("6.08")))   # non 6,14 (risposta 1b)

    def test_D14_su_3000_costi(self):
        mezzo = lambda x: ((x / D("0.5")).to_integral_value(rounding=ROUND_CEILING) * D("0.5")).quantize(D("0.01"))
        for c, settore in costi_casuali():
            atteso = sql_calcola_prezzi(c, settore)
            atteso["valore_unitario"] = c.quantize(D("0.0001"), rounding=ROUND_HALF_UP)   # A1: costo a 4 decimali
            if settore == "V":
                atteso["prezzo_osteria"] = mezzo(c * 3)
                atteso["prezzo_glovo"] = mezzo(c * D("2.25"))
                atteso["prezzo_enoteca"] = mezzo(c * 2)
                # ricarico_enoteca: come prima, sul prezzo enoteca esatto (1b)
            self.assertEqual(prezzi(PENNA, settore, c), atteso, f"costo {c} settore {settore}")

    def test_T2_alimentare(self):
        p = prezzi(PENNA, "A", "12.00")
        self.assertEqual((p["valore_unitario"], p["trasferimento_iva"], p["vendita_botega"]), (D("12.00"), D("12.60"), D("21.00")))
        for k in ("prezzo_osteria", "prezzo_glovo", "prezzo_enoteca", "ricarico_enoteca"):
            self.assertIsNone(p[k])

    def test_T3_prestazioni(self):
        p = prezzi(PENNA, "P", "100")
        self.assertEqual((p["trasferimento_iva"], p["vendita_botega"]), (D("100.00"), D("125.00")))

    def test_T4_arrotondamento(self):
        self.assertEqual(prezzi(PENNA, "V", "15.50", PRIMA_D14)["prezzo_glovo"], D("34.88"))   # 34,875 al centesimo
        self.assertEqual(prezzi(PENNA, "V", "15.50")["prezzo_glovo"], D("35.00"))              # D14: 0,50 per eccesso

    def test_T11_legenda_diversa_per_altro_locale(self):
        b = copy.deepcopy(PENNA)
        b["tenant"] = "secondo-locale"
        in_ogni_versione(b, lambda v: v["settori"]["V"]["param"].__setitem__("vendita", D("60")))
        self.assertEqual(prezzi(b, "V", "15.50")["vendita_botega"], D("24.80"))
        self.assertEqual(prezzi(PENNA, "V", "15.50")["vendita_botega"], D("23.25"))  # il primo locale non cambia

    def test_settore_dal_codice_legenda(self):
        v = regole_valide(PENNA, OGGI)
        attesi = {0: "V", 999: "V", 1000: "B", 1500: "B", 2500: "A", 3050: "P", 5001: "C"}
        for codice, settore in attesi.items():
            self.assertEqual(settore_da_codice(v, codice), settore)
        with self.assertRaises(ErroreRegole):
            settore_da_codice(v, 4000)                       # buco della LEGENDA: nessun settore, nessuna ipotesi

    def test_identico_alla_funzione_sql_su_3000_costi(self):
        """Regole prima di D14 contro la trascrizione di public.calcola_prezzi, costi casuali a 4 decimali."""
        for c, settore in costi_casuali():
            self.assertEqual(prezzi(PENNA, settore, c, PRIMA_D14), sql_calcola_prezzi(c, settore), f"costo {c} settore {settore}")


class TestTempo(unittest.TestCase):
    """Invariante 5: un prezzo di ieri si rifà identico anche dopo che le regole cambiano."""

    def setUp(self):
        self.cfg = copy.deepcopy(PENNA)
        nuova = copy.deepcopy(self.cfg["versioni"][-1])
        nuova["valida_dal"] = "2027-01-01"
        nuova["uscite"][3]["passi"][0]["valore"] = D("3.2")   # ipotesi: Osteria × 3,2 dal 2027
        self.cfg["versioni"].append(nuova)

    def test_versione_giusta_per_data(self):
        self.assertEqual(prezzi(self.cfg, "V", "15.50", date(2026, 11, 30))["prezzo_glovo"], D("34.88"))
        self.assertEqual(prezzi(self.cfg, "V", "15.50", date(2026, 12, 31))["prezzo_glovo"], D("35.00"))
        self.assertEqual(prezzi(self.cfg, "V", "15.50", date(2027, 1, 1))["prezzo_osteria"], D("50.00"))  # 49,60 → 50,00
        self.assertEqual(calcola_prezzi(self.cfg, "V", "15.50", date(2027, 6, 1))["regole_dal"], "2027-01-01")

    def test_prima_delle_regole_errore(self):
        with self.assertRaises(ErroreRegole):
            prezzi(self.cfg, "V", "15.50", date(2026, 1, 20))         # LEGENDA in uso dal 21-01-2026
        self.assertEqual(calcola_prezzi(self.cfg, "V", "15.50", date(2026, 1, 21))["regole_dal"], "2026-01-21")


class TestNessunNumeroInventato(unittest.TestCase):
    """Invariante 1: dati mancanti o regole sbagliate fermano il calcolo."""

    def test_errori(self):
        casi = [(None, "V"), ("-1", "V"), ("10", "Z")]
        for costo, settore in casi:
            with self.assertRaises(ErroreRegole):
                prezzi(PENNA, settore, costo)
        with self.assertRaises(ErroreRegole):
            prezzi(PENNA, "V", 15.5)                         # float vietato: niente errori di virgola mobile

    def test_regole_incoerenti(self):
        rotte = [lambda v: v["uscite"][0].__setitem__("base", "prezzo_futuro"),
                 lambda v: v["uscite"][1]["passi"][0].__setitem__("op", "indovina"),
                 lambda v: v["settori"]["V"]["param"].pop("vendita")]
        for rompi in rotte:
            cfg = in_ogni_versione(copy.deepcopy(PENNA), rompi)
            with self.assertRaises(ErroreRegole):
                prezzi(cfg, "V", "10")
        cfg = copy.deepcopy(PENNA)
        del cfg["versioni"][-1]["settori"]["V"]["param"]["vendita"]
        with self.assertRaises(ErroreRegole):
            prezzi(cfg, "V", "10")


class TestAltriPaesi(unittest.TestCase):
    """Locali inventati: lo stesso codice regge valute, imposte e arrotondamenti diversi."""

    def test_tokyo_yen_imposte_diverse_e_multipli_di_10(self):
        tk = carica_config(CONFIG / "esempio-tokyo.json")
        p = prezzi(tk, "cibo", "400")                        # 400 / 0,30 = 1333,33 → +10% = 1466,67 → 1470
        self.assertEqual((p["prezzo_sala"], p["prezzo_asporto"]), (D("1470"), D("1440")))
        p = prezzi(tk, "bevande", "200")                     # 200 / 0,22 × 1,10 = 1000 esatti
        self.assertEqual(p["prezzo_sala"], D("1000"))
        self.assertIsNone(p["prezzo_asporto"])

    def test_residui_di_divisione_non_spostano_lo_scatto(self):
        """1/0,75×3 = 3,999…9 e 2/0,75×3 = 8,000…01 in aritmetica a 28 cifre: devono restare 4 e 8."""
        for costo, modo, atteso in (("1", "giu", D("4")), ("2", "su", D("8"))):
            cfg = {"tenant": "prova", "decimali": 0, "versioni": [{"valida_dal": "2026-01-01",
                   "settori": {"x": {}},
                   "uscite": [{"id": "prezzo", "passi": [{"op": "margine", "valore": "25"}, {"op": "moltiplica", "valore": "3"}],
                               "arrotonda": {"passo": "1", "modo": modo}}]}]}
            self.assertEqual(prezzi(cfg, "x", costo)["prezzo"], atteso, f"costo {costo}, modo {modo}")

    def test_new_york_prezzi_finali_95(self):
        ny = carica_config(CONFIG / "esempio-new-york.json")
        self.assertEqual(prezzi(ny, "food", "6.00"), {"menu_price": D("21.95"), "catering_price": D("8.40")})
        self.assertEqual(prezzi(ny, "food", "6.986")["menu_price"], D("24.95"))   # esattamente 24,95 resta 24,95

    def test_valuta_a_tre_decimali(self):
        kw = {"tenant": "esempio-kuwait", "decimali": 3, "versioni": [{"valida_dal": "2026-01-01",
              "settori": {"x": {"param": {"r": D("10")}}},
              "uscite": [{"id": "prezzo", "passi": [{"op": "ricarico", "param": "r"}]}]}]}
        self.assertEqual(prezzi(kw, "x", "1.2345")["prezzo"], D("1.358"))


if __name__ == "__main__":
    unittest.main()
