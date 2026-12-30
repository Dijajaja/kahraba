"""R5 : chaque voix « coupé » pèse selon la fiabilité de son auteur."""
import random
from datetime import datetime, timedelta

from detection import PERIME, FenetreFile, analyser
from modeles import Signalement

SCORE_INITIAL = 0.85  # trois nouveaux utilisateurs atteignent 2,55
BONUS, MALUS = 0.05, 0.15


class FenetreFiabilite(FenetreFile):
    seuil_coupe = 2.5

    def __init__(self):
        super().__init__()
        self.scores = {}
        self.confirmes = set()
        self.en_coupure = set()
        self.derniers = {}

    def ajouter(self, s):
        q = s.quartier
        if q in self.derniers and s.date - self.derniers[q] > PERIME:
            self.en_coupure.discard(q)
        self.derniers[q] = s.date
        super().ajouter(s)
        # un témoin arrivé après la décision n'est pas un signalement isolé
        if q in self.en_coupure and s.etat == "coupé":
            self.confirmes.add(s)
            self.noter(s.utilisateur, BONUS)

    def score(self, utilisateur):
        return self.scores.get(utilisateur, SCORE_INITIAL)

    def noter(self, utilisateur, variation):
        self.scores[utilisateur] = min(1.0, max(0.0, self.score(utilisateur) + variation))

    def compter(self, quartier, maintenant):
        comptes = dict(super().compter(quartier, maintenant))
        comptes.setdefault("revenu", 0)  # R2 reste un nombre de personnes
        comptes["coupé"] = sum(self.score(u) for u, s in self.voix[quartier].items()
                               if s.etat == "coupé")
        return comptes

    def confirmer(self, quartier, etat):
        if etat == "coupé":
            self.en_coupure.add(quartier)
        else:
            self.en_coupure.discard(quartier)
        for utilisateur, s in self.voix[quartier].items():
            if s.etat == etat:
                self.confirmes.add(s)
                self.noter(utilisateur, BONUS)

    def expirer(self, s):
        if s.etat == "coupé" and s not in self.confirmes:
            self.noter(s.utilisateur, -MALUS)  # signalement resté isolé


def simuler_mois(jours, menteurs_par_jour, graine):
    """Une vraie coupure par jour, plus des utilisateurs qui mentent souvent."""
    alea = random.Random(graine)
    honnetes = [f"h{i}" for i in range(90)]
    menteurs = [f"m{i}" for i in range(10)]
    signalements, coupures = [], []
    for j in range(jours):
        jour = datetime(2026, 1, 1) + timedelta(days=j)
        debut = jour + timedelta(hours=alea.uniform(4, 18))
        fin = debut + timedelta(hours=2)
        coupures.append((debut, fin))
        for instant, etat in ((debut, "coupé"), (fin, "revenu")):
            for u in alea.sample(honnetes, alea.randint(3, 8)):
                date = instant + timedelta(minutes=alea.uniform(0, 15))
                signalements.append(Signalement(u, date, "Ksar", etat))
        for _ in range(menteurs_par_jour):
            date = jour + timedelta(minutes=alea.uniform(0, 1440))
            signalements.append(Signalement(alea.choice(menteurs), date, "Ksar", "coupé"))
    return signalements, coupures


def mesurer(fenetre, menteurs_par_jour, jours=300, graine=3):
    signalements, coupures = simuler_mois(jours, menteurs_par_jour, graine)
    alertes = []
    analyser(signalements, fenetre=fenetre, declenchements=alertes)
    detectees = sum(any(d <= a < f for a in alertes) for d, f in coupures)
    fausses = sum(not any(d <= a < f for d, f in coupures) for a in alertes)
    return detectees / jours, fausses


if __name__ == "__main__":
    for n in (5, 10, 20):
        print(f"{n} faux signalements par jour, 300 jours")
        for nom, classe in (("R1 simple", FenetreFile), ("R5 fiabilité", FenetreFiabilite)):
            taux, fausses = mesurer(classe(), n)
            print(f"  {nom:13s}: {taux:.0%} détectées, {fausses} fausses alertes")
