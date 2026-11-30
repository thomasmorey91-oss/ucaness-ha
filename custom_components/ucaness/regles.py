"""Objectifs d'usage et simulateur d'une règle sur l'historique (lot 4, point 7).

Python pur, déterministe. Une règle dit comment Ucan ferait tourner UN appareil (puissance, mode,
plage autorisée) et quel objectif d'usage il doit tenir (« eau chaude avant 18 h » : tant de kWh
fournis avant telle heure). Le simulateur rejoue cette règle heure par heure sur le surplus
réellement injecté par la maison les jours passés, puis dit, jour par jour, si l'objectif aurait
été tenu, avec quelle part de soleil, à quel coût et pour quel gain.

C'est un calcul seul : aucune commande, aucun réglage modifié.

Approximations (rendues dans « limites ») :
- pas horaire : à l'intérieur d'une heure, le surplus est supposé régulier ;
- le surplus est celui qui est parti sur le réseau, après la batterie de la maison : la règle ne
  prend rien à la batterie ;
- un appareil en tout-ou-rien ne démarre que si le surplus de l'heure couvre la part solaire
  demandée de sa puissance ;
- le complément éventuel est pris au réseau, en heures creuses ou au tarif plein selon le mode, et
  il est supposé réalisable avant l'heure limite si la puissance le permet.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, time
from typing import Any, Iterable

from .textes import Nombre, a_plat, codes, t

SURPLUS = "surplus"                          # soleil seul, pas de complément
SURPLUS_PUIS_CREUSES = "surplus_puis_creuses"
CREUSES = "creuses"                          # tout en heures creuses
PROGRAMME = "programme"                      # tout dans la plage autorisée, au prix de l'heure
MODES = (SURPLUS, SURPLUS_PUIS_CREUSES, CREUSES, PROGRAMME)

JOURS_MIN = 7
HEURES_MIN_PAR_JOUR = 20                     # un jour incomplet n'est pas rejoué


@dataclass(frozen=True)
class Regle:
    puissance_w: float
    besoin_kwh: float                        # objectif d'usage : énergie à fournir chaque jour
    heure_limite: time | None = None         # … avant cette heure (None : sur la journée)
    mode: str = SURPLUS_PUIS_CREUSES
    part_solaire: float = 1.0                # part de la puissance à couvrir par le surplus pour démarrer
    modulable: bool = False                  # suit le surplus (borne réglable) ou tout-ou-rien
    debut: time | None = None                # plage autorisée (None : toute la journée)
    fin: time | None = None


@dataclass(frozen=True)
class Tarif:
    prix_hp: float
    prix_hc: float | None = None             # None : contrat sans heures creuses
    prix_injection: float = 0.0
    hc_debut: time | None = None
    hc_fin: time | None = None

    def creuse(self, h: time) -> bool:
        if self.prix_hc is None or self.hc_debut is None or self.hc_fin is None:
            return False
        return _dans(h, self.hc_debut, self.hc_fin)

    @property
    def prix_complement(self) -> float:
        return self.prix_hc if self.prix_hc is not None else self.prix_hp


@dataclass
class Jour:
    jour: date
    solaire_kwh: float = 0.0
    reseau_kwh: float = 0.0
    cout_eur: float = 0.0
    atteint: bool = False


@dataclass
class Resultat:
    jours: list[Jour] = field(default_factory=list)
    hypotheses: list[Any] = field(default_factory=list)
    limites: list[Any] = field(default_factory=list)

    @property
    def jours_atteints(self) -> int:
        return sum(1 for j in self.jours if j.atteint)

    def vers_dict(self, tarif: Tarif) -> dict[str, Any]:
        n = len(self.jours)
        solaire = sum(j.solaire_kwh for j in self.jours)
        reseau = sum(j.reseau_kwh for j in self.jours)
        cout = sum(j.cout_eur for j in self.jours)
        # Référence : la même énergie prise entièrement au réseau, au prix du complément (HC si le contrat en a).
        reference = (solaire + reseau) * tarif.prix_complement
        manque_injection = solaire * tarif.prix_injection          # le surplus n'est plus revendu
        gain = reference - cout - manque_injection
        brut = {"hypotheses": self.hypotheses, "limites": self.limites}
        d = a_plat(brut)
        d["codes"] = codes(brut)
        d.update({
            "jours": n,
            "jours_atteints": self.jours_atteints,
            "taux_atteint": round(self.jours_atteints / n, 2) if n else None,
            "solaire_kwh": round(solaire, 1),
            "reseau_kwh": round(reseau, 1),
            "part_solaire": round(solaire / (solaire + reseau), 2) if solaire + reseau > 0 else None,
            "cout_eur": round(cout, 2),
            "reference_eur": round(reference, 2),
            "gain_eur": round(gain, 2),
            "gain_eur_an": round(gain * 365 / n) if n else None,
            "detail": [{"jour": j.jour.isoformat(), "solaire_kwh": round(j.solaire_kwh, 2),
                        "reseau_kwh": round(j.reseau_kwh, 2), "cout_eur": round(j.cout_eur, 2),
                        "atteint": j.atteint} for j in self.jours],
        })
        return d


def _dans(h: time, debut: time, fin: time) -> bool:
    """h dans [debut, fin[ ; la plage peut passer minuit."""
    return debut <= h < fin if debut <= fin else (h >= debut or h < fin)


def valider(r: Regle) -> list[str]:
    erreurs = []
    if r.puissance_w <= 0:
        erreurs.append("puissance_w")
    if r.besoin_kwh <= 0:
        erreurs.append("besoin_kwh")
    if r.mode not in MODES:
        erreurs.append("mode")
    if not 0 < r.part_solaire <= 1:
        erreurs.append("part_solaire")
    return erreurs


def simuler(regle: Regle, injection_horaire: Iterable[tuple[datetime, float]], tarif: Tarif) -> Resultat:
    """Rejoue la règle sur le surplus injecté, heure par heure (datetime locale de début d'heure, kWh)."""
    par_jour: dict[date, list[tuple[datetime, float]]] = {}
    for debut_h, kwh in injection_horaire:
        if isinstance(kwh, (int, float)):
            par_jour.setdefault(debut_h.date(), []).append((debut_h, max(0.0, float(kwh))))
    res = Resultat()
    kwh_h = regle.puissance_w / 1000
    for jour in sorted(par_jour):
        heures = sorted(par_jour[jour])
        if len(heures) < HEURES_MIN_PAR_JOUR:
            continue
        j = Jour(jour)
        reste = regle.besoin_kwh
        autorisee = (lambda h: True) if regle.debut is None or regle.fin is None else (
            lambda h: _dans(h, regle.debut, regle.fin))
        avant_limite = (lambda h: True) if regle.heure_limite is None else (lambda h: h < regle.heure_limite)
        # 1. Soleil : heures autorisées, avant l'heure limite, surplus suffisant.
        if regle.mode in (SURPLUS, SURPLUS_PUIS_CREUSES, PROGRAMME):
            for debut_h, surplus in heures:
                h = debut_h.time()
                if reste <= 0 or not autorisee(h) or not avant_limite(h):
                    continue
                if regle.modulable:
                    pris = min(surplus, kwh_h, reste)
                    j.solaire_kwh += pris
                    reste -= pris
                elif surplus >= regle.part_solaire * kwh_h:
                    marche = min(kwh_h, reste)
                    solaire = min(surplus, marche)
                    j.solaire_kwh += solaire
                    if marche > solaire:                       # appoint réseau pendant la marche
                        appoint = marche - solaire
                        j.reseau_kwh += appoint
                        j.cout_eur += appoint * (tarif.prix_hc if tarif.creuse(h) else tarif.prix_hp)
                    reste -= marche
        # 2. Complément pour tenir l'objectif.
        if reste > 1e-9 and regle.mode != SURPLUS:
            if regle.mode in (SURPLUS_PUIS_CREUSES, CREUSES) and tarif.prix_hc is not None:
                heures_dispo = sum(1 for d, _ in heures if tarif.creuse(d.time()) and autorisee(d.time()))
                prix = tarif.prix_hc
            else:
                heures_dispo = sum(1 for d, _ in heures if autorisee(d.time()) and avant_limite(d.time()))
                prix = tarif.prix_hp
            complement = min(reste, heures_dispo * kwh_h)
            j.reseau_kwh += complement
            j.cout_eur += complement * prix
            reste -= complement
        j.atteint = reste <= 1e-6
        res.jours.append(j)

    res.hypotheses = [t("rg_hyp_prix", hp=Nombre(tarif.prix_hp, 4),
                        hc=Nombre(tarif.prix_complement, 4), injection=Nombre(tarif.prix_injection, 4)),
                      t("rg_hyp_reference")]
    res.limites = [t("rg_lim_horaire"), t("rg_lim_apres_batterie"), t("rg_lim_passe")]
    if not regle.modulable:
        res.limites.append(t("rg_lim_tout_ou_rien", part=round(regle.part_solaire * 100)))
    if len(res.jours) < JOURS_MIN:
        res.limites.append(t("rg_lim_peu_de_jours", n=len(res.jours), mini=JOURS_MIN))
    return res
