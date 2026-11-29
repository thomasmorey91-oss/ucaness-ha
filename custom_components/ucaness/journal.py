"""Journal des décisions commun (lot 0) : chaque consigne, son acquittement et son effet mesuré.

Python pur. Une entrée par décision : site, équipement, mode, motif, consigne, acquittement,
effet mesuré et expiration. Le classement de l'effet suit les critères chiffrés (criteres.py) :
confirmé ≥ 80 % de la puissance attendue, partiel 20 à 80 %, sans effet < 20 %, indéterminé si
la mesure est absente ou périmée.

Le journal ne garde aucun identifiant sensible : l'appelant passe des références masquées
(mise_en_service.masquer) ou des identifiants d'entité.
"""
from __future__ import annotations

from collections import deque
from dataclasses import asdict, dataclass, field
from typing import Any, Iterable

CONFIRME = "confirme"
PARTIEL = "partiel"
SANS_EFFET = "sans_effet"
INDETERMINE = "indetermine"
EFFETS = (CONFIRME, PARTIEL, SANS_EFFET, INDETERMINE)

# Modes de la décision : simulation (rien n'est envoyé) ou réel.
SIMULATION = "simulation"
REEL = "reel"

TAILLE_MAX = 2000


def classer_effet(attendu_w: float | None, observe_w: float | None, mesure_fraiche: bool,
                  confirme_pct: float = 80, partiel_pct: float = 20) -> str:
    """Effet d'une commande d'après la variation de puissance attendue et observée.

    Une variation attendue nulle (arrêt d'un appareil déjà arrêté) ne permet pas de conclure.
    """
    if not mesure_fraiche or attendu_w is None or observe_w is None or attendu_w == 0:
        return INDETERMINE
    part = 100 * observe_w / attendu_w        # même signe : la puissance a bougé dans le bon sens
    if part >= confirme_pct:
        return CONFIRME
    if part >= partiel_pct:
        return PARTIEL
    return SANS_EFFET


@dataclass
class Decision:
    horodatage: float
    site: str
    equipement: str
    mode: str                         # SIMULATION ou REEL
    motif: str                        # explication en clair, affichée au client et à l'installateur
    consigne: dict[str, Any]
    acquittement: bool | None = None  # None : sans objet (simulation) ou pas encore reçu
    effet: str | None = None          # EFFETS, renseigné après la fenêtre de vérification
    expiration: float | None = None
    details: dict[str, Any] = field(default_factory=dict)


class Journal:
    """Journal borné en mémoire, sérialisable (Store de Home Assistant ou fichier)."""

    def __init__(self, entrees: Iterable[Decision] = (), taille_max: int = TAILLE_MAX) -> None:
        self._entrees: deque[Decision] = deque(entrees, maxlen=taille_max)

    def ecrire(self, decision: Decision) -> Decision:
        if decision.mode not in (SIMULATION, REEL):
            raise ValueError(f"Mode inconnu : {decision.mode}")
        self._entrees.append(decision)
        return decision

    def constater(self, decision: Decision, acquittement: bool | None, effet: str) -> None:
        if effet not in EFFETS:
            raise ValueError(f"Effet inconnu : {effet}")
        decision.acquittement = acquittement
        decision.effet = effet

    def lire(self, site: str | None = None, equipement: str | None = None) -> list[Decision]:
        return [d for d in self._entrees
                if (site is None or d.site == site) and (equipement is None or d.equipement == equipement)]

    def vers_dict(self) -> list[dict[str, Any]]:
        return [asdict(d) for d in self._entrees]

    @classmethod
    def depuis_dict(cls, donnees: Iterable[dict[str, Any]] | None, taille_max: int = TAILLE_MAX) -> "Journal":
        champs = Decision.__dataclass_fields__
        return cls((Decision(**{k: v for k, v in d.items() if k in champs}) for d in (donnees or ())), taille_max)
