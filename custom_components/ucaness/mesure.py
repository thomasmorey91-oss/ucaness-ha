"""Mesure au point de raccordement (lot 1) : puissance réseau, surplus, fraîcheur, contrôles.

Python pur, sans Home Assistant. Le compteur au point de raccordement est la référence du
pilotage : sans mesure fraîche, aucune décision sur le surplus.

Convention : puissance réseau POSITIVE = soutirage (achat), NÉGATIVE = injection. Le surplus est
la puissance injectée, donc max(0, −réseau).

Sources, dans l'ordre de préférence (interchangeables sans reconfigurer) :
1. compteur local choisi par l'utilisateur (Shelly EM / Pro 3EM, prise TIC, port P1…), une
   entité par phase ou une entité totale ; fraîcheur 30 s ; toutes les charges ;
2. pince de mesure de l'UHome lue par l'API tierce (`grid_power` de /api/v1/device/status, lue
   toutes les 15 s) ; fraîcheur 60 s ; **charges lentes seulement** (marche et arrêt minimaux
   d'au moins 10 min, ex. chauffe-eau thermodynamique) : `pilotable_lent` ;
3. estimation du portail ; fraîcheur 5 min ; suivi seulement, jamais de décision.

Rien ici ne commande un appareil : les contrôles de sens et d'unité sont passifs (comparaison
avec la mesure de l'UHome), sauf l'essai guidé où c'est l'utilisateur qui allume la charge.
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from typing import Iterable

LOCALE = "locale"
CLOUD_MESURE = "cloud_mesure"    # puissance réseau MESURÉE par la pince de l'UHome, API tierce
CLOUD = "cloud"                  # puissance réseau ESTIMÉE par le portail (maison + batterie − solaire)

# Fraîcheur (critères chiffrés, réglables : criteres.py).
FRAICHEUR_LOCALE_S = 30
FRAICHEUR_CLOUD_S = 300
FRAICHEUR_CLOUD_MESURE_S = 60   # mesure de la pince UHome lue toutes les 15 s (choix B du 29/11/2026)

UNITES_W = {"w": 1.0, "kw": 1000.0, "mw": 1_000_000.0}

# Anomalies (une réparation chacune, côté Home Assistant).
PERIMEE = "mesure_perimee"
UNITE = "unite_inconnue"
INVERSEE = "sens_inverse"
ECHELLE = "echelle_douteuse"       # entité en kW déclarée en W (ou l'inverse)
ABSENTE = "mesure_absente"

# Résultats de l'essai de sens.
SENS_OK = "ok"
SENS_INVERSE = "inverse"
SENS_ECHELLE = "echelle"
SENS_INDETERMINE = "indetermine"


def en_watts(valeur: object, unite: str | None) -> float | None:
    """Valeur convertie en W, ou None si la valeur ou l'unité est inutilisable."""
    try:
        nombre = float(valeur)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return None
    facteur = UNITES_W.get((unite or "").strip().lower())
    return None if facteur is None else nombre * facteur


@dataclass(frozen=True)
class Lecture:
    """Une entité de mesure lue à un instant : valeur brute, unité, heure de mise à jour."""
    source: str                      # identifiant de l'entité ou « uhome »
    valeur: object
    unite: str | None
    mise_a_jour: float               # secondes Unix de la dernière mise à jour
    nature: str = LOCALE             # LOCALE ou CLOUD


@dataclass(frozen=True)
class Mesure:
    """Puissance réseau consolidée (W, soutirage positif) et ce qu'on peut en faire."""
    reseau_w: float | None
    surplus_w: float | None
    nature: str | None               # LOCALE, CLOUD_MESURE, CLOUD ou None
    age_s: float | None
    fraiche: bool                    # assez récente pour décider (sur le surplus si LOCALE)
    phases: dict[str, float] = field(default_factory=dict)
    anomalies: tuple[str, ...] = ()
    sources: tuple[str, ...] = ()

    @property
    def pilotable(self) -> bool:
        """Décisions fondées sur le surplus autorisées : mesure locale fraîche et sans anomalie bloquante."""
        return self.fraiche and self.nature == LOCALE and not set(self.anomalies) & {UNITE, INVERSEE, ECHELLE}

    @property
    def pilotable_lent(self) -> bool:
        """Décisions sur le surplus autorisées pour une charge lente : mesure locale, ou pince UHome fraîche."""
        return (self.fraiche and self.nature in (LOCALE, CLOUD_MESURE)
                and not set(self.anomalies) & {UNITE, INVERSEE, ECHELLE})


def consolider(locales: Iterable[Lecture], cloud: Lecture | None, maintenant: float, sens: int = 1,
               fraicheur_locale_s: float = FRAICHEUR_LOCALE_S, fraicheur_cloud_s: float = FRAICHEUR_CLOUD_S,
               anomalies_connues: Iterable[str] = (), cloud_mesure: Lecture | None = None,
               fraicheur_cloud_mesure_s: float = FRAICHEUR_CLOUD_MESURE_S,
               anomalies_uhome: Iterable[str] = ()) -> Mesure:
    """Puissance réseau à partir des entités locales (somme des phases) ou, à défaut, de l'UHome.

    sens : +1 si l'entité locale compte le soutirage en positif, −1 si elle est inversée (réglage
    de l'utilisateur ou correction proposée après détection).
    Une phase illisible rend toute la mesure locale inutilisable (on ne somme pas des phases
    partielles). Une mesure locale périmée bascule sur l'UHome, signalée.
    anomalies_uhome : anomalies propres à la pince de l'UHome (sens contrôlé contre l'estimation),
    appliquées seulement quand c'est elle qui sert.
    """
    locales = list(locales)
    anomalies = list(dict.fromkeys(anomalies_connues))
    if locales:
        phases: dict[str, float] = {}
        ages = []
        for lecture in locales:
            w = en_watts(lecture.valeur, lecture.unite)
            if w is None:
                if lecture.unite and (lecture.unite.strip().lower() not in UNITES_W):
                    anomalies.append(UNITE)
                phases = {}
                break
            phases[lecture.source] = sens * w
            ages.append(maintenant - lecture.mise_a_jour)
        if phases and len(phases) == len(locales):
            age = max(ages)
            fraiche = age <= fraicheur_locale_s
            if fraiche:
                total = sum(phases.values())
                return Mesure(total, max(0.0, -total), LOCALE, age, True, phases,
                              tuple(dict.fromkeys(anomalies)), tuple(phases))
            anomalies.append(PERIMEE)
        elif UNITE not in anomalies:
            anomalies.append(PERIMEE)
    if cloud_mesure is not None:
        w = en_watts(cloud_mesure.valeur, cloud_mesure.unite)
        if w is not None and maintenant - cloud_mesure.mise_a_jour <= fraicheur_cloud_mesure_s:
            return Mesure(w, max(0.0, -w), CLOUD_MESURE, maintenant - cloud_mesure.mise_a_jour, True, {},
                          tuple(dict.fromkeys([*anomalies, *anomalies_uhome])), (cloud_mesure.source,))
    if cloud is not None:
        w = en_watts(cloud.valeur, cloud.unite)
        if w is not None:
            age = maintenant - cloud.mise_a_jour
            fraiche = age <= fraicheur_cloud_s
            if not fraiche:
                anomalies.append(PERIMEE)
            return Mesure(w, max(0.0, -w), CLOUD, age, fraiche, {}, tuple(dict.fromkeys(anomalies)), (cloud.source,))
    if not locales:
        anomalies.append(ABSENTE)
    return Mesure(None, None, None, None, False, {}, tuple(dict.fromkeys(anomalies)), ())


class Lisseur:
    """Moyenne glissante du surplus sur une fenêtre (30 s par défaut), pour éviter les à-coups."""

    def __init__(self, fenetre_s: float = 30.0) -> None:
        self.fenetre_s = fenetre_s
        self._points: deque[tuple[float, float]] = deque()

    def ajouter(self, instant: float, valeur: float | None) -> float | None:
        if valeur is None:
            self._points.clear()              # mesure perdue : on repart de zéro, sans valeur ancienne
            return None
        self._points.append((instant, valeur))
        while self._points and instant - self._points[0][0] > self.fenetre_s:
            self._points.popleft()
        return sum(v for _, v in self._points) / len(self._points)


def comparer_sens(locales_w: Iterable[float], uhome_w: Iterable[float], seuil_w: float = 300.0,
                  minimum: int = 10) -> str | None:
    """Contrôle passif : le compteur local et la mesure réseau de l'UHome vont-ils dans le même sens ?

    Paires relevées au même moment. On ne retient que les instants où les deux dépassent `seuil_w`
    en valeur absolue (signe sans ambiguïté). Renvoie INVERSEE si les signes sont opposés sur plus
    de 80 % des paires retenues, ECHELLE si l'un vaut environ mille fois l'autre, None sinon ou s'il
    y a moins de `minimum` paires.
    """
    paires = [(a, b) for a, b in zip(locales_w, uhome_w)
              if a is not None and b is not None and a != 0 and abs(b) >= seuil_w]
    if len(paires) < minimum:
        return None
    rapports = sorted(abs(a) / abs(b) for a, b in paires)
    mediane = rapports[len(rapports) // 2]
    if mediane < 0.01 or mediane > 100:
        return ECHELLE
    nettes = [(a, b) for a, b in paires if abs(a) >= seuil_w]
    if len(nettes) < minimum:
        return None
    opposes = sum(1 for a, b in nettes if (a > 0) != (b > 0))
    if opposes / len(nettes) > 0.8:
        return INVERSEE
    return None


def essai_de_sens(avant_w: float, apres_w: float, charge_w: float, tolerance: float = 0.4) -> str:
    """Essai guidé : l'utilisateur allume une charge connue (charge_w) ; le soutirage doit monter d'autant.

    tolerance : part de la charge admise en écart (les autres appareils bougent aussi).
    """
    if charge_w <= 0:
        return SENS_INDETERMINE
    delta = apres_w - avant_w
    if abs(delta - charge_w) <= tolerance * charge_w:
        return SENS_OK
    if abs(delta + charge_w) <= tolerance * charge_w:
        return SENS_INVERSE
    if abs(delta * 1000 - charge_w) <= tolerance * charge_w or abs(delta / 1000 - charge_w) <= tolerance * charge_w:
        return SENS_ECHELLE
    return SENS_INDETERMINE


# Repérage des compteurs candidats parmi les entités de Home Assistant (aucun appel réseau).
PLATEFORMES_COMPTEUR = {
    "shelly": 3, "teleinfo": 3, "linky": 3, "lixee": 3, "zlinky": 3, "dsmr": 3, "p1_monitor": 3,
    "homewizard": 3, "tasmota": 2, "esphome": 2, "mqtt": 1, "zha": 1,
}
MOTS_RESEAU = ("grid", "reseau", "réseau", "net", "compteur", "linky", "tic", "p1", "import", "em0", "total")
MOTS_EXCLUS = ("uhome", "ucaness", "solar", "solaire", "pv", "battery", "batterie", "voltage", "tension")


@dataclass(frozen=True)
class Entite:
    entity_id: str
    plateforme: str | None
    device_class: str | None
    unite: str | None
    nom: str = ""


def proposer_compteurs(entites: Iterable[Entite]) -> list[str]:
    """Entités de puissance susceptibles d'être le compteur réseau, de la plus probable à la moins.

    Seule une proposition : l'utilisateur confirme. Les entités de l'UHome et de production sont
    écartées (elles ne mesurent pas le point de raccordement).
    """
    notes: list[tuple[int, str]] = []
    for e in entites:
        if e.device_class != "power" or (e.unite or "").lower() not in UNITES_W:
            continue
        texte = f"{e.entity_id} {e.nom}".lower()
        if any(m in texte for m in MOTS_EXCLUS):
            continue
        note = PLATEFORMES_COMPTEUR.get((e.plateforme or "").lower(), 0) * 10
        note += sum(3 for m in MOTS_RESEAU if m in texte)
        if note > 0:
            notes.append((note, e.entity_id))
    return [eid for _, eid in sorted(notes, key=lambda x: (-x[0], x[1]))]
