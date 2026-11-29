"""Suggestions chiffrées (lot 4, principe 7) : une fonction « En attente » devient une proposition.

Python pur. Pour chaque fonction en attente (capacites.py), le gain que le module manquant aurait
apporté est calculé sur les mesures du foyer (30 derniers jours), puis extrapolé à l'année en
fourchette basse–haute. Ucan (conversation, résumé du soir) lit le résultat sans recalculer.

Règles (plan de développement, lot 4.8) :
- pas d'estimation avant 14 jours d'historique ;
- aucune limite de nombre : toute suggestion dont la fourchette BASSE est positive est proposée ;
- une même suggestion n'est répétée que si son gain change nettement (±20 %) ;
- « Ne plus proposer » est respecté ;
- confort et sécurité (sortie de secours) s'expriment en heures d'autonomie, sans euros ;
- prix du module et délai de retour seulement s'ils sont connus.

Fourchette : jours 25 % les plus faibles et 25 % les plus forts de la période, ramenés à l'année.
L'extrapolation ne corrige pas la saison : en hiver la fourchette sous-estime l'été, c'est écrit
dans les hypothèses.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import date
from typing import Any, Iterable, Mapping

JOURS_MINIMUM = 14
JOURS_ANALYSE = 30
VARIATION_NETTE = 0.20

# Besoin électrique quotidien d'un ballon (kWh/j) quand l'utilisateur ne l'a pas indiqué.
BESOIN_BALLON_DEFAUT = {"resistif": 6.0, "thermodynamique": 2.0}
# Type de charge déclaré dans les options (routage) → technologie du ballon.
TECHNOLOGIE_BALLON = {"resistif": "resistif", "pac": "thermodynamique"}


def besoin_ballon(type_charge: str | None) -> tuple[float, float, str]:
    """Besoin quotidien du ballon (bas, haut, libellé) selon le type déclaré.

    Type inconnu : fourchette entre un ballon thermodynamique et un ballon électrique, pour ne
    supposer aucun équipement particulier.
    """
    techno = TECHNOLOGIE_BALLON.get(type_charge or "")
    if techno:
        besoin = BESOIN_BALLON_DEFAUT[techno]
        return besoin, besoin, techno
    return BESOIN_BALLON_DEFAUT["thermodynamique"], BESOIN_BALLON_DEFAUT["resistif"], "type de ballon non déclaré"


@dataclass
class Suggestion:
    fonction: str                       # clé de capacites.FONCTIONS
    module: str                         # ce qu'il faudrait ajouter, en clair
    fonction_debloquee: str
    kwh_an: tuple[float, float] | None = None
    euros_an: tuple[float, float] | None = None
    heures_autonomie: float | None = None
    hypotheses: list[str] = field(default_factory=list)
    periode: dict[str, Any] = field(default_factory=dict)
    prix_module: float | None = None
    retour_ans: tuple[float, float] | None = None

    @property
    def valeur_reference(self) -> float:
        """Grandeur comparée pour décider si le gain a « nettement » changé."""
        if self.euros_an:
            return self.euros_an[0]
        if self.heures_autonomie is not None:
            return self.heures_autonomie
        return self.kwh_an[0] if self.kwh_an else 0.0

    def vers_dict(self) -> dict[str, Any]:
        d = asdict(self)
        for cle in ("kwh_an", "euros_an", "retour_ans"):
            if d[cle] is not None:
                d[cle] = {"bas": round(d[cle][0], 1 if cle != "euros_an" else 0), "haut": round(d[cle][1], 1 if cle != "euros_an" else 0)}
        return d


def _quartiles(valeurs: list[float]) -> tuple[float, float]:
    v = sorted(valeurs)
    n = len(v)
    bas = v[: max(1, n // 4)]
    haut = v[n - max(1, n // 4):]
    return sum(bas) / len(bas), sum(haut) / len(haut)


def _periode(jours: Mapping[date, float]) -> dict[str, Any]:
    cles = sorted(jours)
    return {"debut": cles[0].isoformat(), "fin": cles[-1].isoformat(), "jours": len(cles)}


def chauffe_eau(injection_par_jour: Mapping[date, float], besoin_kwh_j: float | tuple[float, float],
                prix_evite: float, prix_injection: float, technologie: str = "thermodynamique") -> Suggestion | None:
    """Relais de chauffe-eau : injection réaffectable au ballon, plafonnée à son besoin du jour.

    prix_evite : prix de l'électricité que le ballon achète aujourd'hui (heures creuses s'il chauffe
    la nuit). Gain = kWh déplacés × (prix évité − prix de revente).
    """
    if len(injection_par_jour) < JOURS_MINIMUM:
        return None
    besoin_bas, besoin_haut = besoin_kwh_j if isinstance(besoin_kwh_j, tuple) else (besoin_kwh_j, besoin_kwh_j)
    bas_j, _ = _quartiles([min(max(0.0, kwh), besoin_bas) for kwh in injection_par_jour.values()])
    _, haut_j = _quartiles([min(max(0.0, kwh), besoin_haut) for kwh in injection_par_jour.values()])
    ecart = prix_evite - prix_injection
    kwh = (bas_j * 365, haut_j * 365)
    plafond = f"{besoin_bas:g}" if besoin_bas == besoin_haut else f"{besoin_bas:g} à {besoin_haut:g}"
    return Suggestion(
        "chauffe_eau", "un relais sur le chauffe-eau (Shelly ou équivalent)", "Chauffe-eau sur surplus",
        kwh_an=kwh, euros_an=(kwh[0] * ecart, kwh[1] * ecart),
        hypotheses=[
            f"Injection mesurée réaffectée au ballon, plafonnée à {plafond} kWh par jour ({technologie})",
            f"Écart de prix {ecart:.4f} €/kWh (électricité évitée {prix_evite:.4f}, revente {prix_injection:.4f})",
            "Extrapolation à l'année sans correction de saison",
        ],
        periode=_periode(injection_par_jour),
    )


def recharge_vehicule(injection_par_jour: Mapping[date, float], recharge_kwh_j: float, prix_evite: float,
                      prix_injection: float) -> Suggestion | None:
    """Prise ou borne pilotée : énergie de recharge déplaçable vers le surplus."""
    if len(injection_par_jour) < JOURS_MINIMUM or recharge_kwh_j <= 0:
        return None
    deplacable = [min(max(0.0, kwh), recharge_kwh_j) for kwh in injection_par_jour.values()]
    bas_j, haut_j = _quartiles(deplacable)
    ecart = prix_evite - prix_injection
    kwh = (bas_j * 365, haut_j * 365)
    return Suggestion(
        "recharge_ve", "une prise renforcée pilotée ou une borne pilotable", "Recharge du véhicule sur surplus",
        kwh_an=kwh, euros_an=(kwh[0] * ecart, kwh[1] * ecart),
        hypotheses=[f"Recharge de {recharge_kwh_j:g} kWh par jour déplaçable vers le surplus (voiture présente)",
                    f"Écart de prix {ecart:.4f} €/kWh", "Extrapolation à l'année sans correction de saison"],
        periode=_periode(injection_par_jour),
    )


def sortie_secours(capacite_utile_kwh: float, conso_par_jour: Mapping[date, float]) -> Suggestion | None:
    """Sortie de secours raccordée : heures d'autonomie de la maison pendant une coupure. Sans euros."""
    if len(conso_par_jour) < JOURS_MINIMUM or capacite_utile_kwh <= 0:
        return None
    moyenne_kw = sum(conso_par_jour.values()) / len(conso_par_jour) / 24
    if moyenne_kw <= 0:
        return None
    return Suggestion(
        "mode_alerte", "le raccordement de la sortie de secours (LOAD) de l'UHome", "Mode alerte avant une coupure",
        heures_autonomie=round(capacite_utile_kwh / moyenne_kw, 1),
        hypotheses=[f"Batterie pleine, {capacite_utile_kwh:g} kWh utiles",
                    f"Consommation moyenne de la maison {moyenne_kw:.2f} kW, sans solaire",
                    "Circuits secourus à définir avec l'installateur : l'autonomie réelle dépend de ce qui y est raccordé"],
        periode=_periode(conso_par_jour),
    )


def valides(calculees: Iterable[Suggestion | None], refusees: Iterable[str]) -> list[Suggestion]:
    """Suggestions en vigueur : fourchette basse positive (ou autonomie), non refusées."""
    refusees = set(refusees)
    out = []
    for s in calculees:
        if s is None or s.fonction in refusees:
            continue
        if s.euros_an is not None and s.euros_an[0] <= 0:
            continue
        if s.euros_an is None and s.heures_autonomie is None and not (s.kwh_an and s.kwh_an[0] > 0):
            continue
        out.append(s)
    return out


def a_annoncer(en_vigueur: Iterable[Suggestion], deja_annoncees: Mapping[str, float]) -> list[Suggestion]:
    """Parmi les suggestions en vigueur, celles à annoncer : nouvelles, ou dont la valeur de référence
    a changé de plus de 20 % depuis la dernière annonce."""
    out = []
    for s in en_vigueur:
        avant = deja_annoncees.get(s.fonction)
        if avant is not None and avant > 0 and abs(s.valeur_reference - avant) / avant <= VARIATION_NETTE:
            continue
        out.append(s)
    return out
