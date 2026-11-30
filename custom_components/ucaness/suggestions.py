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
from datetime import date, timedelta
from typing import Any, Iterable, Mapping

from .textes import Nombre, a_plat, codes, t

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
    return BESOIN_BALLON_DEFAUT["thermodynamique"], BESOIN_BALLON_DEFAUT["resistif"], "inconnu"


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
        brut = asdict(self)
        d = a_plat(brut)
        d["codes"] = codes({k: brut[k] for k in ("module", "fonction_debloquee", "hypotheses")})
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
    techno = t(f"s_techno_{technologie}") if technologie in ("resistif", "thermodynamique", "inconnu") else technologie
    plafond = (t("s_hyp_ballon", max=besoin_bas, technologie=techno) if besoin_bas == besoin_haut
               else t("s_hyp_ballon_fourchette", min=besoin_bas, max=besoin_haut, technologie=techno))
    return Suggestion(
        "chauffe_eau", t("s_module_chauffe_eau"), t("fonction_chauffe_eau"),
        kwh_an=kwh, euros_an=(kwh[0] * ecart, kwh[1] * ecart),
        hypotheses=[
            plafond,
            t("s_hyp_ecart_detail", ecart=Nombre(ecart, 4), evite=Nombre(prix_evite, 4), revente=Nombre(prix_injection, 4)),
            t("s_hyp_extrapolation"),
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
        "recharge_ve", t("s_module_recharge"), t("fonction_recharge_ve"),
        kwh_an=kwh, euros_an=(kwh[0] * ecart, kwh[1] * ecart),
        hypotheses=[t("s_hyp_recharge", kwh=recharge_kwh_j), t("s_hyp_ecart", ecart=Nombre(ecart, 4)),
                    t("s_hyp_extrapolation")],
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
        "mode_alerte", t("s_module_secours"), t("fonction_mode_alerte"),
        heures_autonomie=round(capacite_utile_kwh / moyenne_kw, 1),
        hypotheses=[t("s_hyp_batterie_pleine", kwh=capacite_utile_kwh),
                    t("s_hyp_conso_moyenne", kw=Nombre(moyenne_kw, 2)),
                    t("s_hyp_circuits")],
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


# ---------------------------------------------------------------------- suivi après l'ajout (lot 4.8)
# Après l'ajout réel du module, le gain mesuré sur les 30 jours qui suivent est comparé à
# l'estimation publiée avant l'ajout. Gain mesuré (choix de Thomas, 30/11/2026) : énergie solaire
# réellement prise par le module × (prix évité − prix de revente). Il ne dépend pas de la saison.
JOURS_SUIVI = 30
JOURS_SUIVI_MINIMUM = 20           # jours mesurés exigés dans la fenêtre pour conclure
SUIVI_EN_COURS, SUIVI_TERMINE, SUIVI_INSUFFISANT = "en_cours", "termine", "donnees_insuffisantes"
DANS, EN_DESSOUS, AU_DESSUS, SANS_ESTIMATION = "dans", "en_dessous", "au_dessus", "sans_estimation"


def solaire_absorbe_heure(charge_kwh: float, injection_kwh: float, achat_kwh: float) -> float:
    """Part solaire de l'énergie d'une charge sur une heure (bilan horaire).

    Sans la charge, la maison aurait injecté max(0, charge + injection − achat) ; la charge a pris
    au plus cette énergie. Approximation horaire : à l'intérieur de l'heure, solaire et achat se
    compensent (écrit dans les hypothèses)."""
    charge = max(0.0, charge_kwh)
    return min(charge, max(0.0, charge + max(0.0, injection_kwh) - max(0.0, achat_kwh)))


def fenetre_suivi(ajout: date) -> tuple[date, date]:
    """Jours mesurés : du lendemain de l'ajout au trentième jour inclus."""
    return ajout + timedelta(days=1), ajout + timedelta(days=JOURS_SUIVI)


def comparer(fonction: str, ajout: date, estimation: Mapping[str, Any] | None,
             solaire_par_jour: Mapping[date, float], prix_evite: float | None, prix_injection: float | None,
             aujourd_hui: date, provenance: str = "mesure") -> dict[str, Any]:
    """Estimation publiée avant l'ajout face au gain mesuré après (statut, chiffres, écart).

    estimation : dictionnaire publié (Suggestion.vers_dict) ou None si aucune n'existait (historique
    trop court au moment de l'ajout). provenance : « simule » tant que le module n'est pas commandé
    pour de vrai (routage en simulation)."""
    debut, fin = fenetre_suivi(ajout)
    jours = {j: v for j, v in solaire_par_jour.items() if debut <= j <= fin}
    out: dict[str, Any] = {
        "fonction": fonction, "ajout": ajout.isoformat(), "fin_mesure": fin.isoformat(),
        "jours_ecoules": max(0, min(JOURS_SUIVI, (aujourd_hui - ajout).days)), "jours_mesures": len(jours),
        "jours_suivi": JOURS_SUIVI, "estimation": None, "mesure": None, "position": None, "ecart_pct": None,
        "provenance": provenance, "hypotheses": [], "codes": {"hypotheses": []},
    }
    if estimation and estimation.get("euros_an"):
        out["estimation"] = {"euros_an": dict(estimation["euros_an"]),
                             "kwh_an": dict(estimation["kwh_an"]) if estimation.get("kwh_an") else None,
                             "periode": estimation.get("periode")}
    if aujourd_hui <= fin:
        out["statut"] = SUIVI_EN_COURS
        return out
    if len(jours) < JOURS_SUIVI_MINIMUM or not isinstance(prix_evite, (int, float)) \
            or not isinstance(prix_injection, (int, float)):
        out["statut"] = SUIVI_INSUFFISANT
        return out
    ecart_prix = prix_evite - prix_injection
    kwh = sum(max(0.0, v) for v in jours.values())
    kwh_an = kwh / len(jours) * 365
    euros_an = kwh_an * ecart_prix
    out.update(statut=SUIVI_TERMINE, mesure={"kwh": round(kwh, 1), "kwh_an": round(kwh_an), "euros_an": round(euros_an)})
    out["hypotheses"] = [t("s_hyp_suivi_mesure"), t("s_hyp_ecart", ecart=Nombre(ecart_prix, 4)), t("s_hyp_extrapolation")]
    if out["estimation"] is None:
        out["position"] = SANS_ESTIMATION
    else:
        bas, haut = float(out["estimation"]["euros_an"]["bas"]), float(out["estimation"]["euros_an"]["haut"])
        out["position"] = DANS if bas <= euros_an <= haut else EN_DESSOUS if euros_an < bas else AU_DESSUS
        milieu = (bas + haut) / 2
        out["ecart_pct"] = round((euros_an - milieu) / milieu * 100) if milieu > 0 else None
    brut = out["hypotheses"]
    out["hypotheses"] = a_plat(brut)
    out["codes"] = codes({"hypotheses": brut})
    return out
