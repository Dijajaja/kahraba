"""Décorateur de mesure du temps."""
from functools import wraps
from timeit import default_timer


def chronometrer(fonction):
    """Retourne (résultat, durée en secondes) au lieu du seul résultat."""
    @wraps(fonction)
    def enveloppe(*args, **options):
        debut = default_timer()
        resultat = fonction(*args, **options)
        return resultat, default_timer() - debut
    return enveloppe
