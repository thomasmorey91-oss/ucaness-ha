"""Surveillance de la production solaire (feuille de route, section 1) : Python pur, lecture seule.

Deux contrôles sur les deux entrées de panneaux de l'onduleur (MPPT 1 et 2) :

- **Champ arrêté** (immédiat) : en journée, un champ donne plus de 500 W et l'autre moins de 20 W
  pendant 30 min. Disjoncteur ou câble à vérifier. Le défaut tombe dès que le champ arrêté produit à
  nouveau. Seulement si les deux champs sont utilisés (chacun a produit au moins 1 kWh un des 14
  derniers jours) : une installation à un seul champ ne déclenche jamais.
- **Écart entre les deux champs** (chaque soir) : sur les jours ensoleillés, rapport champ 1 ÷
  champ 2 de l'énergie produite de 10 h à 15 h, comparé à sa médiane des 14 jours ensoleillés
  précédents. Écart de plus de 20 % dans le même sens, 3 jours ensoleillés sur les 5 derniers :
  ombre nouvelle ou salissure. Les deux champs voient le même ciel : le rapport ne dépend presque
  pas de la météo ; la médiane glissante suit la saison (orientations différentes).

Jour ensoleillé : énergie des deux champs de 10 h à 15 h d'au moins 60 % du meilleur jour des 30
derniers, et chaque champ au moins 0,2 kWh.

Le troisième contrôle de la spécification (rendement par ciel clair face à la prévision) viendra
ensuite : il demande l'historique de la couverture nuageuse et de la prévision du jour.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta
from statistics import median
from typing import Any, Callable, Mapping

from .textes import a_plat, codes, t

PRODUIT_W = 500.0
ARRETE_W = 20.0
DUREE_ARRET_S = 1800.0
KWH_CHAMP_UTILISE = 1.0
JOURS_UTILISATION = 14

ENSOLEILLE_PART = 0.6
ENSOLEILLE_MIN_KWH = 0.2
JOURS_REFERENCE = 14
ECART_MAX = 0.20
FENETRE_JOURS = 5
JOURS_CONFIRMES = 3
JOURS_MAX_REFERENCE = 30

APPRENTISSAGE, NORMAL, DEFAUT, INCONNU = "apprentissage", "normal", "defaut", "inconnu"


@dataclass
class Defaut:
    controle: str                     # « champ_arrete » ou « ecart_champs »
    champ: int                        # 1 ou 2 : le champ qui produit moins
    depuis: Any                       # heure Unix (champ arrêté) ou date ISO (écart)
    message: Any = None               # Texte
    details: dict[str, Any] = field(default_factory=dict)

    def vers_dict(self) -> dict[str, Any]:
        return {"controle": self.controle, "champ": self.champ, "depuis": self.depuis,
                "message": a_plat(self.message), "message_code": codes(self.message), **self.details}


def deux_champs_utilises(jours: Mapping[date, tuple[float, float]]) -> bool:
    """Chaque champ a produit au moins 1 kWh un des 14 derniers jours (énergie journalière par champ)."""
    if not jours:
        return False
    recents = sorted(jours)[-JOURS_UTILISATION:]
    return (any(jours[j][0] >= KWH_CHAMP_UTILISE for j in recents)
            and any(jours[j][1] >= KWH_CHAMP_UTILISE for j in recents))


class ChampArrete:
    """Contrôle immédiat, nourri à chaque lecture de l'onduleur."""

    def __init__(self) -> None:
        self.debut: float | None = None
        self.champ: int | None = None
        self.defaut: Defaut | None = None

    def observer(self, p1: float | None, p2: float | None, maintenant: float, deux_champs: bool,
                 heure: Callable[[float], str] = lambda _ts: "") -> Defaut | None:
        """heure : heure locale « HH:MM » d'un instant Unix (pour le message)."""
        if not deux_champs or p1 is None or p2 is None:
            self.debut = self.champ = None
            if not deux_champs:
                self.defaut = None
            return self.defaut
        haut, bas = max(p1, p2), min(p1, p2)
        arrete = 1 if p1 <= p2 else 2
        if haut > PRODUIT_W and bas < ARRETE_W:
            if self.debut is None or self.champ != arrete:
                self.debut, self.champ = maintenant, arrete
                if self.defaut and self.defaut.champ != arrete:
                    self.defaut = None
            if self.defaut is None and maintenant - self.debut >= DUREE_ARRET_S:
                self.defaut = Defaut(
                    "champ_arrete", arrete, self.debut,
                    t("pv_champ_arrete", champ=t("pv_nom_champ", n=arrete), heure=heure(self.debut), kw=round(haut / 1000, 1)),
                    {"puissance_autre_w": round(haut)})
        else:
            self.debut = self.champ = None
            if self.defaut and (p1 if self.defaut.champ == 1 else p2) >= ARRETE_W:
                self.defaut = None             # le champ produit de nouveau
        return self.defaut


def ensoleilles(jours: Mapping[date, tuple[float, float]]) -> list[date]:
    """Jours ensoleillés (énergies de 10 h à 15 h par champ), en ordre chronologique."""
    out = []
    for j in sorted(jours):
        e1, e2 = jours[j]
        passe = [sum(jours[k]) for k in jours if j - timedelta(days=JOURS_MAX_REFERENCE) < k <= j]
        if e1 >= ENSOLEILLE_MIN_KWH and e2 >= ENSOLEILLE_MIN_KWH and e1 + e2 >= ENSOLEILLE_PART * max(passe):
            out.append(j)
    return out


def ecart_champs(jours: Mapping[date, tuple[float, float]]) -> dict[str, Any]:
    """Contrôle du soir. Renvoie {statut, jours_ensoleilles, ..., defaut} (defaut : Defaut ou None)."""
    soleil = ensoleilles(jours)
    ratio = {j: jours[j][0] / jours[j][1] for j in soleil}
    ecarts: dict[date, float] = {}
    for i, j in enumerate(soleil):
        if i >= JOURS_REFERENCE:
            ref = median(ratio[k] for k in soleil[i - JOURS_REFERENCE:i])
            ecarts[j] = ratio[j] / ref - 1
    out: dict[str, Any] = {"jours_ensoleilles": len(soleil), "jours_reference": JOURS_REFERENCE,
                           "defaut": None, "ecarts_pct": {j.isoformat(): round(e * 100) for j, e in ecarts.items()}}
    if len(ecarts) < FENETRE_JOURS:
        out["statut"] = APPRENTISSAGE
        return out
    fenetre = sorted(ecarts)[-FENETRE_JOURS:]
    for signe in (-1, 1):
        hors = [j for j in fenetre if signe * ecarts[j] > ECART_MAX]
        if len(hors) >= JOURS_CONFIRMES:
            champ = 1 if signe < 0 else 2
            mediane = median(ecarts[j] for j in hors)
            # Baisse du champ le plus faible face à l'autre, en %.
            baisse = -mediane if champ == 1 else 1 - 1 / (1 + mediane)
            pct = round(baisse * 100)
            out["statut"] = DEFAUT
            out["defaut"] = Defaut("ecart_champs", champ, hors[0].isoformat(),
                                   t("pv_ecart", champ=t("pv_nom_champ", n=champ), pct=pct, jours=len(hors)),
                                   {"baisse_pct": pct, "jours_hors_norme": len(hors)})
            return out
    out["statut"] = NORMAL
    return out


# ---------------------------------------------------------------------- rendement par ciel clair
CIEL_CLAIR_MAX_PCT = 20.0            # couverture nuageuse moyenne de 10 h à 15 h
PREVISION_MIN_KWH = 2.0
BAISSE_RENDEMENT = 0.15
JOURS_CLAIRS_REFERENCE = 14
JOURS_CLAIRS_FENETRE = 3
JOURS_CLAIRS_CONFIRMES = 2


def rendement_ciel_clair(jours: Mapping[date, tuple[float, float, float]],
                         production_moyenne_kwh: float | None = None) -> dict[str, Any]:
    """Contrôle du soir : production ÷ prévision du jour, par ciel clair, face à sa médiane des 14 jours
    clairs précédents. Baisse de plus de 15 %, 2 jours clairs sur les 3 derniers : salissure ou ombre.

    jours : {date: (production kWh, prévision du jour kWh, couverture nuageuse % de 10 h à 15 h)}.
    production_moyenne_kwh : production moyenne par jour (30 derniers jours), pour chiffrer la perte."""
    clairs = [j for j in sorted(jours)
              if jours[j][2] < CIEL_CLAIR_MAX_PCT and jours[j][1] >= PREVISION_MIN_KWH and jours[j][0] > 0]
    ratio = {j: jours[j][0] / jours[j][1] for j in clairs}
    ecarts: dict[date, float] = {}
    for i, j in enumerate(clairs):
        if i >= JOURS_CLAIRS_REFERENCE:
            ref = median(ratio[k] for k in clairs[i - JOURS_CLAIRS_REFERENCE:i])
            ecarts[j] = ratio[j] / ref - 1
    out: dict[str, Any] = {"jours_clairs": len(clairs), "jours_reference": JOURS_CLAIRS_REFERENCE, "defaut": None,
                           "ecarts_pct": {j.isoformat(): round(e * 100) for j, e in ecarts.items()}}
    if len(ecarts) < JOURS_CLAIRS_FENETRE:
        out["statut"] = APPRENTISSAGE
        return out
    fenetre = sorted(ecarts)[-JOURS_CLAIRS_FENETRE:]
    bas = [j for j in fenetre if ecarts[j] < -BAISSE_RENDEMENT]
    if len(bas) < JOURS_CLAIRS_CONFIRMES:
        out["statut"] = NORMAL
        return out
    baisse = -median(ecarts[j] for j in bas)
    pct = round(baisse * 100)
    details: dict[str, Any] = {"baisse_pct": pct, "jours_hors_norme": len(bas)}
    if production_moyenne_kwh:
        # Production qu'on aurait eue sans la baisse, moins la production réelle, sur 30 jours.
        details["perte_kwh_mois"] = round(production_moyenne_kwh * 30 * baisse / (1 - baisse))
        message = t("pv_rendement_perte", pct=pct, kwh=details["perte_kwh_mois"])
    else:
        message = t("pv_rendement", pct=pct)
    out["statut"] = DEFAUT
    out["defaut"] = Defaut("rendement_ciel_clair", 0, bas[0].isoformat(), message, details)
    return out
