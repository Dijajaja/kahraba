import unittest
from datetime import datetime, timedelta

from detection import analyser
from fiabilite import SCORE_INITIAL, FenetreFiabilite
from modeles import Signalement

T = datetime(2026, 12, 30, 12, 0)


def s(user, minute):
    return Signalement(user, T + timedelta(minutes=minute), "Ksar", "coupé")


class TestFiabilite(unittest.TestCase):
    def test_trois_nouveaux_suffisent(self):
        etats = analyser([s("a", 0), s("b", 1), s("c", 2)],
                         fenetre=FenetreFiabilite())[0]
        self.assertEqual(etats["Ksar"], "coupé")

    def test_signalement_isole_penalise(self):
        fenetre = FenetreFiabilite()
        fenetre.ajouter(s("menteur", 0))
        fenetre.compter("Ksar", T + timedelta(minutes=20))
        self.assertLess(fenetre.score("menteur"), SCORE_INITIAL)


if __name__ == "__main__":
    unittest.main()
