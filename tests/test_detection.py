import unittest
from datetime import datetime, timedelta

from detection import FenetreNaive, analyser, etat_des_quartiers, simuler
from modeles import Signalement

T = datetime(2026, 12, 30, 12, 0)


def s(user, minute, etat="coupé"):
    return Signalement(user, T + timedelta(minutes=minute), "Ksar", etat)


class TestDetection(unittest.TestCase):
    def etat(self, signalements, **options):
        return etat_des_quartiers(signalements, **options)["Ksar"]

    def test_trois_personnes(self):
        self.assertEqual(self.etat([s("a", 0), s("b", 1), s("c", 2)]), "coupé")

    def test_une_seule_personne_insiste(self):
        self.assertEqual(self.etat([s("a", 0), s("a", 11), s("a", 22)]), "coupure possible")

    def test_retour_et_duree(self):
        donnees = [s("a", 0), s("b", 1), s("c", 2), s("a", 60, "revenu"), s("b", 62, "revenu")]
        etats, coupures = analyser(donnees)
        self.assertEqual(etats["Ksar"], "alimenté")
        self.assertEqual(coupures[0][2], timedelta(minutes=60))

    def test_information_ancienne(self):
        self.assertEqual(self.etat([s("a", 0)], maintenant=T + timedelta(hours=4)), "inconnu")

    def test_les_deux_versions_concordent(self):
        for graine in range(20):
            donnees = simuler(300, graine)
            self.assertEqual(analyser(donnees), analyser(donnees, fenetre=FenetreNaive()))


if __name__ == "__main__":
    unittest.main()
