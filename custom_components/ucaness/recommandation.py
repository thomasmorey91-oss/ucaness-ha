"""Recharge recommandée par Ucan (lot 3) : la stratégie qui convient à CET utilisateur, expliquée.

Python pur, déterministe. À partir de ce que l'utilisateur a déclaré (profil de recharge neutre,
véhicule, kilomètres par jour, présence de la voiture, heure de départ) et de ce que la maison a
mesuré (surplus réellement injecté, contrat), Ucan propose une stratégie, la justifie, donne ses
hypothèses, ses alternatives et des conseils d'équipement. Comme un conseiller : il raisonne à
voix haute, il ne décide rien. Rien n'est commandé ; l'utilisateur choisit.

Le texte est rédigé ici (français) pour que la conversation d'Ucan le reprenne tel quel ; chaque
élément porte aussi une clé stable pour d'autres langues.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import time
from typing import Any

from .recharge import AUCUN, BORNE, PRISE, SUIVI, TENSION_V, Profil
from .textes import a_plat, codes, t

# Stratégies proposées
OBSERVER = "observer"                    # rien à piloter : on mesure, on apprend
SURPLUS_SEUL = "surplus_seul"            # le soleil suffit, filet de sécurité avant le départ
SURPLUS_PUIS_CREUSES = "surplus_puis_creuses"
HEURES_CREUSES = "heures_creuses"
SURPLUS_PUIS_PROGRAMME = "surplus_puis_programme"   # contrat sans heures creuses : soleil d'abord, le reste avant le départ
TITRES = {cle: t(f"rc_titre_{cle}") for cle in (OBSERVER, SURPLUS_SEUL, SURPLUS_PUIS_CREUSES, HEURES_CREUSES,
                                                 SURPLUS_PUIS_PROGRAMME)}

# Hypothèses de part de surplus captée (seuil de démarrage) et de présence : validées par Thomas
# le 29/11/2026. À revoir avec les mesures réelles de recharge.
PRESENCES = ("journee", "soir", "variable")   # voiture à la maison en journée (semaine), le soir seulement, variable
PART_PRESENCE = {"journee": 1.0, "soir": 2 / 7, "variable": 0.5}   # part des jours où le surplus de journée est accessible
RENDEMENT = 0.90
CONSO_DEFAUT_KWH_100 = 17.0
CIBLE_QUOTIDIENNE = 80
RESERVE = 20


@dataclass
class Vehicule:
    capacite_kwh: float | None = None
    ac_kw: float | None = None
    phases: int | None = None
    conso_kwh_100km: float | None = None


@dataclass
class Maison:
    surplus_kwh_j: float | None = None        # injection moyenne mesurée (après la batterie de la maison)
    jours_mesures: int = 0
    heures_creuses: tuple[time, time] | None = None
    prix_hp: float | None = None
    prix_hc: float | None = None
    prix_injection: float | None = None
    batterie_maison: bool = False


@dataclass
class Usage:
    km_jour: float | None = None
    presence: str | None = None
    depart: time | None = None


@dataclass
class Recommandation:
    strategie: str
    titre: str
    resume: str
    puissance_max_w: float | None = None
    seuil_demarrage_w: float | None = None
    besoin_kwh_j: float | None = None
    couverture_solaire: float | None = None     # part du besoin couverte par le surplus (estimée)
    cible_pct: int = CIBLE_QUOTIDIENNE
    reserve_pct: int = RESERVE
    depart: str | None = None
    niveau: str = "observation"
    preserver_batterie_maison: bool = True
    gain_euros_an: tuple[float, float] | None = None
    motifs: list[str] = field(default_factory=list)
    conseils: list[dict[str, str]] = field(default_factory=list)
    alternatives: list[dict[str, str]] = field(default_factory=list)
    hypotheses: list[str] = field(default_factory=list)
    manquants: list[str] = field(default_factory=list)

    def vers_dict(self) -> dict[str, Any]:
        brut = asdict(self)
        d = a_plat(brut)
        # Codes des textes (cartes : traduction dans la langue de l'écran).
        d["codes"] = {k: c for k, c in codes({k: brut[k] for k in ("titre", "resume", "motifs", "conseils",
                                                                   "alternatives", "hypotheses", "manquants")}).items()}
        if self.gain_euros_an:
            d["gain_euros_an"] = {"bas": round(self.gain_euros_an[0]), "haut": round(self.gain_euros_an[1])}
        if self.couverture_solaire is not None:
            d["couverture_solaire"] = round(self.couverture_solaire, 2)
        for cle in ("puissance_max_w", "seuil_demarrage_w"):
            if d[cle] is not None:
                d[cle] = round(d[cle])
        if d["besoin_kwh_j"] is not None:
            d["besoin_kwh_j"] = round(d["besoin_kwh_j"], 1)
        return d


def _duree_h(debut: time, fin: time) -> float:
    d = (fin.hour * 60 + fin.minute) - (debut.hour * 60 + debut.minute)
    return (d % 1440) / 60


def _kw(w: float) -> float:
    """Puissance en kW, une décimale (le texte ajoute l'unité)."""
    return round(w / 1000, 1)


def recommander(profil: Profil, vehicule: Vehicule, usage: Usage, maison: Maison) -> Recommandation:
    manquants: list[str] = []
    motifs: list[str] = []
    conseils: list[dict[str, str]] = []
    hypotheses: list[str] = []

    # ------------------------------------------------------------ rien à piloter
    if profil.type in (AUCUN, SUIVI):
        r = Recommandation(OBSERVER, TITRES[OBSERVER], "", niveau="observation")
        if profil.type == AUCUN:
            r.resume = t("rc_resume_aucun")
        else:
            r.resume = t("rc_resume_suivi")
            conseils.append({"cle": "rendre_pilotable", "texte": t("rc_conseil_rendre_pilotable")})
        r.conseils = conseils
        return r

    # ------------------------------------------------------------ puissance réellement disponible
    phases_vehicule = vehicule.phases or 1
    if profil.type == BORNE:
        phases_eff = min(profil.phases, phases_vehicule) if vehicule.phases else profil.phases
        p_max = profil.intensite_max_a * TENSION_V * phases_eff
        p_min = profil.intensite_min_a * TENSION_V * phases_eff if profil.modulable else p_max
        if profil.phases == 3 and vehicule.phases == 1:
            motifs.append(t("rc_motif_mono"))
        if profil.phases == 3 and phases_vehicule == 3 and profil.modulable:
            conseils.append({"cle": "commutation_1p3p", "texte": t("rc_conseil_1p3p", seuil=_kw(p_min),
                                                                   seuil_mono=_kw(profil.intensite_min_a * TENSION_V))})
    else:
        p_max = p_min = profil.puissance_prise_w
        if profil.modulable:
            p_min = 6 * TENSION_V
    if vehicule.ac_kw:
        p_max = min(p_max, vehicule.ac_kw * 1000)
        p_min = min(p_min, p_max)
    else:
        manquants.append(t("rc_manque_puissance_vehicule"))
    plafond = profil.plafond_w()
    if plafond:
        p_max = min(p_max, plafond)
        if profil.puissance_max_w() > plafond:
            motifs.append(t("rc_motif_plafond", plafond=_kw(plafond)))
    elif profil.type in (BORNE, PRISE):
        manquants.append(t("rc_manque_puissance_souscrite"))

    # ------------------------------------------------------------ besoin et soleil
    conso = vehicule.conso_kwh_100km or CONSO_DEFAUT_KWH_100
    if not vehicule.conso_kwh_100km:
        hypotheses.append(t("rc_hyp_conso", conso=CONSO_DEFAUT_KWH_100))
    besoin = None
    if usage.km_jour:
        besoin = usage.km_jour * conso / 100 / RENDEMENT
    else:
        manquants.append(t("rc_manque_km"))
    presence = usage.presence if usage.presence in PRESENCES else "variable"
    if usage.presence not in PRESENCES:
        manquants.append(t("rc_manque_presence"))
    if p_min <= 1500:
        captation = 1.0
    elif p_min <= 3700:
        captation = 0.7
    else:
        captation = 0.4
    hypotheses.append(t("rc_hyp_captation", seuil=_kw(p_min), pct=round(captation * 100)))
    surplus_utile = None
    if maison.surplus_kwh_j is not None and maison.jours_mesures >= 14:
        surplus_utile = maison.surplus_kwh_j * PART_PRESENCE[presence] * captation
        hypotheses.append(t("rc_hyp_surplus", surplus=round(maison.surplus_kwh_j, 1), jours=maison.jours_mesures))
    else:
        manquants.append(t("rc_manque_14j"))
    couverture = None
    if besoin and surplus_utile is not None:
        couverture = min(1.0, surplus_utile / besoin)

    # ------------------------------------------------------------ choix de la stratégie
    creuses = maison.heures_creuses is not None and maison.prix_hc is not None
    if couverture is not None and couverture >= 0.8:
        strategie = SURPLUS_SEUL
        motifs.insert(0, t("rc_motif_couverture", pct=round(couverture * 100)))
    elif couverture is not None and couverture >= 0.2:
        strategie = SURPLUS_PUIS_CREUSES if creuses else SURPLUS_PUIS_PROGRAMME
        motifs.insert(0, t("rc_motif_soleil_creuses" if creuses else "rc_motif_soleil_programme",
                           pct=round(couverture * 100)))
    elif creuses:
        strategie = HEURES_CREUSES
        motifs.insert(0, t("rc_motif_creuses_faible" if couverture is not None else "rc_motif_creuses_attente"))
    else:
        strategie = SURPLUS_PUIS_PROGRAMME
        motifs.insert(0, t("rc_motif_sans_creuses"))

    if creuses and besoin:
        energie_hc = p_max * _duree_h(*maison.heures_creuses) / 1000
        if energie_hc < besoin:
            conseils.append({"cle": "puissance_insuffisante", "texte": t("rc_conseil_puissance", hc=round(energie_hc),
                                                                         besoin=round(besoin))})
    if profil.type == PRISE and profil.type_prise == "classique":
        conseils.append({"cle": "prise_classique", "texte": t("rc_conseil_prise_classique")})
    if profil.type == PRISE and not profil.modulable:
        motifs.append(t("rc_motif_tout_ou_rien", p=_kw(p_max)))
        if profil.reprise_apres_coupure is not True:
            conseils.append({"cle": "reprise", "texte": t("rc_conseil_reprise")})
    if not profil.puissance:
        conseils.append({"cle": "mesure", "texte": t("rc_conseil_mesure")})
    if maison.batterie_maison:
        motifs.append(t("rc_motif_batterie"))

    # ------------------------------------------------------------ gain estimé
    gain = None
    if couverture is not None and besoin and maison.prix_injection is not None:
        prix_evite = maison.prix_hc if creuses else maison.prix_hp
        if prix_evite is not None:
            kwh_an = besoin * couverture * 365
            ecart = prix_evite - maison.prix_injection
            if ecart > 0:
                gain = (kwh_an * ecart * 0.7, kwh_an * ecart)
                hypotheses.append(t("rc_hyp_gain"))

    # ------------------------------------------------------------ alternatives
    alternatives = []
    for alt in (SURPLUS_SEUL, SURPLUS_PUIS_CREUSES, HEURES_CREUSES, SURPLUS_PUIS_PROGRAMME):
        if alt == strategie or (alt in (SURPLUS_PUIS_CREUSES, HEURES_CREUSES) and not creuses):
            continue
        pour, contre = t(f"rc_pour_{alt}"), t(f"rc_contre_{alt}")
        alternatives.append({"strategie": alt, "titre": TITRES[alt], "pour": pour, "contre": contre})

    depart = usage.depart.strftime("%H:%M") if usage.depart else None
    if not depart:
        manquants.append(t("rc_manque_depart"))
    if besoin:
        cle = "rc_resume" + ("_soleil" if couverture is not None else "") + ("_depart" if depart else "")
        valeurs = {"titre": TITRES[strategie], "kwh": round(besoin), "cible": CIBLE_QUOTIDIENNE}
        if couverture is not None:
            valeurs["pct"] = round(couverture * 100)
        if depart:
            valeurs["depart"] = depart
        resume = t(cle, **valeurs)
    else:
        resume = t("rc_resume_simple", titre=TITRES[strategie])
    return Recommandation(
        strategie, TITRES[strategie], resume, puissance_max_w=p_max, seuil_demarrage_w=p_min,
        besoin_kwh_j=besoin, couverture_solaire=couverture, depart=depart,
        preserver_batterie_maison=True, gain_euros_an=gain, motifs=motifs, conseils=conseils,
        alternatives=alternatives, hypotheses=hypotheses, manquants=manquants,
    )
