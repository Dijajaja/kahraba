"""Relie les deux parties : message écrit -> classement -> détection."""
from datetime import datetime, timedelta

from detection import etat_des_quartiers
from messages import BayesNaif, charger
from modeles import Signalement


def depuis_message(modele, utilisateur, date, quartier, message):
    """Retourne un Signalement, ou None si le message est hors sujet."""
    etat = modele.classer(message)
    if etat == "hors sujet":
        return None
    return Signalement(utilisateur, date, quartier, etat, message)


if __name__ == "__main__":
    modele = BayesNaif().entrainer(charger("data/messages.csv"))
    debut = datetime(2026, 12, 30, 20, 0)
    recus = ["courant coupé à Ksar", "plus de courant depuis 1h",
             "quelqu'un vend un frigo", "on n'a plus d'électricité"]
    signalements = []
    for minute, message in enumerate(recus):
        s = depuis_message(modele, f"u{minute}", debut + timedelta(minutes=minute),
                           "Ksar", message)
        print(f"{message!r} -> {s.etat if s else 'hors sujet'}")
        if s:
            signalements.append(s)
    print(etat_des_quartiers(signalements))
