"""Format commun aux filières NLPCV et SI."""
from dataclasses import dataclass
from datetime import datetime

ETATS = ("coupé", "revenu")


class SignalementInvalide(ValueError):
    """Signalement qui ne respecte pas le format commun."""


@dataclass(frozen=True)
class Signalement:
    utilisateur: str
    date: datetime
    quartier: str
    etat: str
    message: str = ""

    def __post_init__(self):
        if self.etat not in ETATS:
            raise SignalementInvalide(f"état inconnu : {self.etat!r}")
        if not self.utilisateur or not self.quartier:
            raise SignalementInvalide("utilisateur et quartier obligatoires")
