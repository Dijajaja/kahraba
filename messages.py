"""Classement des messages : coupé, revenu ou hors sujet (Bayes naïf)."""
import csv
import math
import re
import unicodedata
from collections import Counter, defaultdict

# Mots sans information sur l'état du courant (dont les noms de quartiers)
MOTS_VIDES = set("""a au aux ce d de des du en est et ici il l la le les n nous on qui s sont un une y ya
chez nos notre dans vers ksar arafat riyad sebkha toujounine teyarett tevragh zeina dar naim el mina
quartier""".split())
NEGATIONS = {"pas", "plus", "aucun", "jamais", "toujours_pas"}


def nettoyer(message):
    """Découpe un message en mots sans accents, en marquant les négations."""
    texte = unicodedata.normalize("NFKD", message.lower())
    texte = "".join(c for c in texte if not unicodedata.combining(c))
    mots = re.findall(r"[a-z]+", texte)
    # les 4 premières lettres rapprochent "coupé", "coupure" et "couper"
    jetons = [m[:4] for m in mots if m not in MOTS_VIDES]
    # "pas revenu" doit être différent de "revenu"
    for precedent, mot in zip(mots, mots[1:]):
        if precedent in NEGATIONS:
            jetons.append(f"{precedent}_{mot[:4]}")
    return jetons


def charger(chemin):
    with open(chemin, encoding="utf-8", newline="") as fichier:
        return [(ligne["message"], ligne["etiquette"]) for ligne in csv.DictReader(fichier)]


class BayesNaif:
    def entrainer(self, exemples):
        self.messages = Counter()
        self.mots = defaultdict(Counter)
        for message, etiquette in exemples:
            self.messages[etiquette] += 1
            self.mots[etiquette].update(nettoyer(message))
        self.vocabulaire = {m for compte in self.mots.values() for m in compte}
        return self

    def score(self, jetons, etiquette):
        """log P(classe) + somme des log P(mot | classe), lissage de Laplace."""
        total = sum(self.mots[etiquette].values()) + len(self.vocabulaire)
        resultat = math.log(self.messages[etiquette] / sum(self.messages.values()))
        for jeton in jetons:
            if jeton in self.vocabulaire:
                resultat += math.log((self.mots[etiquette][jeton] + 1) / total)
        return resultat

    def classer(self, message):
        jetons = nettoyer(message)
        if not any(j in self.vocabulaire for j in jetons):
            return "hors sujet"
        return max(self.messages, key=lambda e: self.score(jetons, e))


def evaluer(exemples):
    """Chaque message est classé par un modèle qui ne l'a jamais vu."""
    erreurs = []
    for i, (message, attendu) in enumerate(exemples):
        modele = BayesNaif().entrainer(exemples[:i] + exemples[i + 1:])
        obtenu = modele.classer(message)
        if obtenu != attendu:
            erreurs.append((message, attendu, obtenu))
    return 1 - len(erreurs) / len(exemples), erreurs


if __name__ == "__main__":
    donnees = charger("data/messages.csv")
    exactitude, erreurs = evaluer(donnees)
    print(f"{len(donnees)} messages, exactitude : {exactitude:.0%}")
    for message, attendu, obtenu in erreurs:
        print(f"  {message!r} : attendu {attendu}, obtenu {obtenu}")
"""Classement des messages : coupé, revenu ou hors sujet (Bayes naïf)."""
import csv
import math
import os
import re
import unicodedata
from collections import Counter, defaultdict

# Mots sans information sur l'état du courant (dont les noms de quartiers)
MOTS_VIDES = set("""a au aux ce d de des du en est et ici il l la le les n nous on qui s sont un une y ya
chez nos notre dans vers ksar arafat riyad sebkha toujounine teyarett tevragh zeina dar naim el mina
quartier""".split())
NEGATIONS = {"pas", "plus", "aucun", "jamais", "toujours_pas"}


def nettoyer(message):
    """Découpe un message en mots sans accents, en marquant les négations."""
    texte = unicodedata.normalize("NFKD", message.lower())
    texte = "".join(c for c in texte if not unicodedata.combining(c))
    mots = re.findall(r"[a-z]+", texte)
    # les 4 premières lettres rapprochent "coupé", "coupure" et "couper"
    jetons = [m[:4] for m in mots if m not in MOTS_VIDES]
    # "pas revenu" doit être différent de "revenu"
    for precedent, mot in zip(mots, mots[1:]):
        if precedent in NEGATIONS:
            jetons.append(f"{precedent}_{mot[:4]}")
    return jetons


def charger(chemin):
    with open(chemin, encoding="utf-8", newline="") as fichier:
        return [(ligne["message"], ligne["etiquette"]) for ligne in csv.DictReader(fichier)]


class BayesNaif:
    def entrainer(self, exemples):
        self.messages = Counter()
        self.mots = defaultdict(Counter)
        for message, etiquette in exemples:
            self.messages[etiquette] += 1
            self.mots[etiquette].update(nettoyer(message))
        self.vocabulaire = {m for compte in self.mots.values() for m in compte}
        return self

    def score(self, jetons, etiquette):
        """log P(classe) + somme des log P(mot | classe), lissage de Laplace."""
        total = sum(self.mots[etiquette].values()) + len(self.vocabulaire)
        resultat = math.log(self.messages[etiquette] / sum(self.messages.values()))
        for jeton in jetons:
            if jeton in self.vocabulaire:
                resultat += math.log((self.mots[etiquette][jeton] + 1) / total)
        return resultat

    def classer(self, message):
        jetons = nettoyer(message)
        if not any(j in self.vocabulaire for j in jetons):
            return "hors sujet"
        return max(self.messages, key=lambda e: self.score(jetons, e))


def evaluer(exemples):
    """Chaque message est classé par un modèle qui ne l'a jamais vu."""
    erreurs = []
    for i, (message, attendu) in enumerate(exemples):
        modele = BayesNaif().entrainer(exemples[:i] + exemples[i + 1:])
        obtenu = modele.classer(message)
        if obtenu != attendu:
            erreurs.append((message, attendu, obtenu))
    return 1 - len(erreurs) / len(exemples), erreurs


if __name__ == "__main__":
    donnees = charger("data/messages.csv")
    exactitude, erreurs = evaluer(donnees)
    print(f"{len(donnees)} messages, exactitude : {exactitude:.0%}")
    for message, attendu, obtenu in erreurs:
        print(f"  {message!r} : attendu {attendu}, obtenu {obtenu}")

    # test final : des messages jamais utilisés pour régler le code
    chemin = "data/messages_test.csv"
    test = charger(chemin) if os.path.exists(chemin) else []
    if test:
        modele = BayesNaif().entrainer(donnees)
        bons = sum(modele.classer(m) == e for m, e in test)
        print(f"Test final sur {len(test)} messages : {bons / len(test):.0%}")
    else:
        print("Test final : ajoutez des messages dans data/messages_test.csv")
