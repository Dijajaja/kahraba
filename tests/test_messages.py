import unittest
from datetime import datetime

from messages import BayesNaif, charger, nettoyer
from modeles import Signalement, SignalementInvalide


class TestMessages(unittest.TestCase):
    def setUp(self):
        self.modele = BayesNaif().entrainer(charger("data/messages.csv"))

    def test_negation_marquee(self):
        self.assertIn("pas_reve", nettoyer("Pas revenu !"))

    def test_classes(self):
        self.assertEqual(self.modele.classer("coupure à Ksar"), "coupé")
        self.assertEqual(self.modele.classer("le courant est revenu"), "revenu")
        self.assertEqual(self.modele.classer("je vends un frigo"), "hors sujet")

    def test_message_vide(self):
        self.assertEqual(self.modele.classer(""), "hors sujet")

    def test_etat_invalide(self):
        with self.assertRaises(SignalementInvalide):
            Signalement("u1", datetime(2026, 12, 29), "Ksar", "peut-être")


if __name__ == "__main__":
    unittest.main()
