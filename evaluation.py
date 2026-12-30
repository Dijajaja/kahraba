"""Mesure la détection sur des coupures simulées, dont on connaît la vérité."""
import random
from datetime import datetime, timedelta

from detection import analyser
from modeles import Signalement

PART_FAUX = 0.20  # 20 % des signalements sont faux


def simuler_coupure(alea, temoins_min, temoins_max):
    """Une coupure d'une à trois heures dans un quartier."""
    debut = datetime(2026, 12, 30, 12, 0)
    fin = debut + timedelta(minutes=alea.randint(60, 180))
    signalements = []

    def ajouter(instant, etat):
        utilisateur = f"u{alea.randrange(10**6)}"
        signalements.append(Signalement(utilisateur, instant, "Ksar", etat))

    for moment, vrai, faux in ((debut, "coupé", "revenu"), (fin, "revenu", "coupé")):
        for _ in range(alea.randint(temoins_min, temoins_max)):
            etat = faux if alea.random() < PART_FAUX else vrai
            ajouter(moment + timedelta(minutes=alea.uniform(0, 15)), etat)
    return debut, fin, signalements


def evaluer(temoins_min, temoins_max, essais=100, graine=1):
    alea = random.Random(graine)
    detectees, retards = 0, []
    for _ in range(essais):
        debut, fin, signalements = simuler_coupure(alea, temoins_min, temoins_max)
        coupures = analyser(signalements)[1]
        # coupures terminées, plus celle encore ouverte à la fin
        debuts = [c[1] for c in coupures]
        if not debuts:
            for i in range(1, len(signalements) + 1):
                partiel = sorted(signalements, key=lambda s: s.date)[:i]
                if analyser(partiel)[0]["Ksar"] == "coupé":
                    debuts = [partiel[-1].date]
                    break
        justes = [d for d in debuts if debut <= d < fin]
        if justes:
            detectees += 1
            retards.append((justes[0] - debut).total_seconds() / 60)
    retard = sum(retards) / len(retards) if retards else 0
    return detectees / essais, retard


def fausses_alertes(faux_par_jour, essais=1000, graine=2):
    """Part des journées SANS coupure où le quartier passe quand même en « coupé »."""
    alea = random.Random(graine)
    jour = datetime(2026, 12, 30)
    alertes = 0
    for _ in range(essais):
        signalements = [
            Signalement(f"u{i}", jour + timedelta(minutes=alea.uniform(0, 1440)),
                        "Ksar", "coupé")
            for i in range(faux_par_jour)]
        # R1 se déclenche si 3 signalements tiennent dans 15 minutes
        dates = sorted(s.date for s in signalements)
        if any(c - a <= timedelta(minutes=15) for a, c in zip(dates, dates[2:])):
            alertes += 1
    return alertes / essais


if __name__ == "__main__":
    for mini, maxi in ((2, 4), (3, 6), (5, 8)):
        taux, retard = evaluer(mini, maxi)
        print(f"{mini} à {maxi} témoins : {taux:.0%} détectées, "
              f"retard moyen {retard:.1f} min")
    print("Fausses alertes (journées sans coupure) :")
    for n in (5, 10, 20):
        print(f"  {n:2d} faux signalements par jour : {fausses_alertes(n):.1%}")
