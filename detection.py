"""État des quartiers à partir des signalements (règles R1 à R4 et R6)."""
import random
from collections import Counter, deque
from datetime import datetime, timedelta

from modeles import Signalement
from outils import chronometrer

FENETRE = timedelta(minutes=15)
PERIME = timedelta(hours=3)
DELAI_UTILISATEUR = timedelta(minutes=10)
SEUIL_COUPE, SEUIL_REVENU = 3, 2


class FenetreNaive:
    """Garde tout et relit tout à chaque fois : environ n² au total."""

    seuil_coupe = SEUIL_COUPE

    def __init__(self):
        self.historique = []

    def ajouter(self, s):
        self.historique.append(s)

    def compter(self, quartier, maintenant):
        dernier_etat = {}  # une seule voix par utilisateur
        for s in self.historique:
            if s.quartier == quartier and maintenant - s.date <= FENETRE:
                dernier_etat[s.utilisateur] = s.etat
        return Counter(dernier_etat.values())

    def confirmer(self, quartier, etat):
        pass


class FenetreFile:
    """Une file par quartier et des compteurs à jour : environ n au total."""

    seuil_coupe = SEUIL_COUPE

    def __init__(self):
        self.files = {}    # quartier -> file des signalements récents
        self.voix = {}     # quartier -> {utilisateur: signalement}
        self.comptes = {}  # quartier -> nombre de voix par état

    def ajouter(self, s):
        file = self.files.setdefault(s.quartier, deque())
        voix = self.voix.setdefault(s.quartier, {})
        comptes = self.comptes.setdefault(s.quartier, Counter())
        if s.utilisateur in voix:  # remplace son ancienne voix
            comptes[voix[s.utilisateur].etat] -= 1
        voix[s.utilisateur] = s
        comptes[s.etat] += 1
        file.append(s)

    def compter(self, quartier, maintenant):
        file, voix = self.files[quartier], self.voix[quartier]
        while file and maintenant - file[0].date > FENETRE:
            ancien = file.popleft()
            if voix.get(ancien.utilisateur) is ancien:
                del voix[ancien.utilisateur]
                self.comptes[quartier][ancien.etat] -= 1
                self.expirer(ancien)
        return self.comptes[quartier]

    def expirer(self, s):
        """Point d'extension pour les classes filles."""

    def confirmer(self, quartier, etat):
        """Appelée quand un changement d'état est décidé."""


def analyser(signalements, maintenant=None, fenetre=None, declenchements=None):
    """Retourne (états des quartiers, coupures terminées)."""
    fenetre = FenetreFile() if fenetre is None else fenetre
    etats, debuts, derniers, envois, coupures = {}, {}, {}, {}, []

    for s in sorted(signalements, key=lambda s: s.date):
        precedent = envois.get(s.utilisateur)
        if precedent and s.date - precedent < DELAI_UTILISATEUR:
            continue  # R4 : trop rapproché
        envois[s.utilisateur] = s.date
        q = s.quartier
        if q in derniers and s.date - derniers[q] > PERIME:
            etats.pop(q, None)  # R3 : information trop ancienne
        derniers[q] = s.date
        fenetre.ajouter(s)
        comptes = fenetre.compter(q, s.date)

        if etats.get(q) != "coupé":
            if comptes["coupé"] >= fenetre.seuil_coupe:  # R1 ou R5
                etats[q], debuts[q] = "coupé", s.date
                fenetre.confirmer(q, "coupé")
                if declenchements is not None:
                    declenchements.append(s.date)
            elif s.etat == "revenu":
                etats[q] = "alimenté"
        elif comptes["revenu"] >= SEUIL_REVENU:  # R2
            etats[q] = "alimenté"
            fenetre.confirmer(q, "revenu")
            coupures.append((q, debuts[q], s.date - debuts[q]))

    if maintenant is None:
        maintenant = max(derniers.values(), default=None)
    resultat = {}
    for q, dernier in derniers.items():
        if maintenant - dernier > PERIME:
            resultat[q] = "inconnu"
        elif etats.get(q) == "coupé":
            resultat[q] = "coupé"
        elif fenetre.compter(q, maintenant)["coupé"]:
            resultat[q] = "coupure possible"  # R6
        else:
            resultat[q] = etats.get(q, "inconnu")
    return resultat, coupures


def etat_des_quartiers(signalements, maintenant=None):
    return analyser(signalements, maintenant)[0]


def simuler(n, graine=1):
    """n signalements au hasard, pour comparer les deux versions."""
    alea = random.Random(graine)
    date = datetime(2026, 12, 30, 8, 0)
    quartiers = ["Ksar", "Arafat", "Sebkha", "Riyad"]
    resultat = []
    for _ in range(n):
        date += timedelta(seconds=alea.randint(1, 60))
        resultat.append(Signalement(f"u{alea.randrange(200)}", date,
                                    alea.choice(quartiers),
                                    alea.choice(["coupé", "revenu"])))
    return resultat


if __name__ == "__main__":
    mesurer = chronometrer(analyser)
    for n in (1000, 5000, 10000):
        donnees = simuler(n)
        for nom, classe in (("naïve", FenetreNaive), ("file", FenetreFile)):
            _, duree = mesurer(donnees, fenetre=classe())
            print(f"{n:6d} signalements, version {nom:5s} : {duree:.3f} s")
