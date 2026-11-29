"""Conseil de configuration d'un chauffe-eau sur le surplus (lot 2) : Python pur, sans Home Assistant.

Ucan pilote tout ballon, quelle que soit sa technologie ou sa marque. Ce module traduit trois
réponses de l'utilisateur (technologie, commande actuelle, puissance de la plaque) en réglages de
routage préremplis et en conseils de matériel et de câblage, avec les points à faire valider.

- Ballon électrique à résistance : un relais commande la bobine du contacteur. Si le ballon est
  déjà sur un contacteur heures creuses, le relais se branche EN PARALLÈLE du signal heures creuses :
  relais ouvert, rien ne change (simulation sans risque) ; relais fermé, le ballon chauffe aussi en
  journée sur le surplus, et la nuit reste le secours. S'il est alimenté en permanence, le relais
  passe en série et Ucan programme un complément en heures creuses quand le soleil n'a pas suffi.
- Ballon thermodynamique : jamais couper l'alimentation (compresseur). Un contact sec sur l'entrée
  photovoltaïque du ballon lui demande de chauffer ; le ballon garde sa propre régulation.
"""
from __future__ import annotations

from dataclasses import dataclass, field

RESISTIF = "resistif"
THERMODYNAMIQUE = "thermodynamique"
INCONNU = "inconnu"
TECHNOLOGIES = (RESISTIF, THERMODYNAMIQUE, INCONNU)

HEURES_CREUSES = "heures_creuses"   # contacteur jour/nuit commandé par le compteur
PERMANENT = "permanent"             # alimenté en continu, régulé par son thermostat
COMMANDES = (HEURES_CREUSES, PERMANENT, INCONNU)

# Besoin quotidien moyen (kWh/j) d'un ballon de 200 à 300 L pour un foyer de 3 à 4 personnes.
BESOIN_KWH_J = {RESISTIF: 6.0, THERMODYNAMIQUE: 2.0}
PUISSANCE_DEFAUT_W = {RESISTIF: 2000.0, THERMODYNAMIQUE: 700.0}
MARCHE_MIN_LENTE_S = 600      # charge lente : la pince de l'UHome lue par le cloud suffit
MARCHE_MIN_RAPIDE_S = 300     # avec un compteur local


@dataclass
class Conseil:
    technologie: str
    titre: str
    type_charge: str | None = None                 # « resistif » ou « pac » (options de routage)
    puissance_w: float | None = None
    marche_min_s: float = MARCHE_MIN_LENTE_S
    part_solaire: float = 1.0
    complement: bool = False                       # Ucan rallume en heures creuses si besoin
    objectif_h: float | None = None                # heures de chauffe visées par jour
    materiel: list[str] = field(default_factory=list)
    cablage: list[str] = field(default_factory=list)
    reglages: list[str] = field(default_factory=list)
    a_valider: list[str] = field(default_factory=list)
    plus_loin: list[str] = field(default_factory=list)
    manquants: list[str] = field(default_factory=list)

    def texte(self) -> str:
        """Conseil en clair (Markdown), affiché dans le formulaire de la charge."""
        blocs = [f"**{self.titre}**"]
        for titre, lignes in (("Matériel", self.materiel), ("Câblage", self.cablage),
                              ("Réglages", self.reglages), ("À faire valider", self.a_valider), ("Pour aller plus loin", self.plus_loin),
                              ("À compléter", self.manquants)):
            if lignes:
                blocs.append(f"{titre} :\n" + "\n".join(f"- {l}" for l in lignes))
        return "\n\n".join(blocs)


def conseiller(technologie: str, commande: str = INCONNU, puissance_w: float | None = None,
               mesure_locale: bool = False) -> Conseil:
    """Réglages et conseils pour un chauffe-eau. Calcul seul, rien n'est commandé."""
    technologie = technologie if technologie in TECHNOLOGIES else INCONNU
    commande = commande if commande in COMMANDES else INCONNU
    marche_min = MARCHE_MIN_RAPIDE_S if mesure_locale else MARCHE_MIN_LENTE_S
    commun_valider = [
        "Câblage par un électricien qualifié, selon la NF C 15-100.",
        "Ucan reste en simulation 7 jours ; aucun relais n'est commandé avant votre accord.",
    ]
    if not mesure_locale:
        commun_reglage = ("Sans compteur au point de raccordement, Ucan s'appuie sur la pince de la batterie "
                          f"(lue toutes les 15 s) : marche et arrêt minimaux de {marche_min // 60} min.")
    else:
        commun_reglage = f"Compteur local présent : marche et arrêt minimaux de {marche_min // 60} min."

    if technologie == INCONNU:
        return Conseil(
            INCONNU, "Identifier le ballon avant de le configurer",
            reglages=["Regardez la plaque signalétique : un fluide frigorigène (R134a, R290, R513A…) ou une "
                      "puissance de pompe à chaleur indique un ballon thermodynamique ; une seule puissance "
                      "de résistance (1 500 à 3 000 W) indique un ballon électrique.",
                      "Revenez ensuite à cette étape avec la technologie."],
            manquants=["technologie du ballon"],
        )

    plus_loin = [
        "Un capteur d'eau chaude (sonde de température du ballon, ou compteur sur la sortie d'eau chaude) : "
        "Ucan apprend en 14 jours les heures où le foyer tire de l'eau chaude et ne chauffe en heures "
        "creuses que ce qui manque pour les besoins à venir, en gardant une réserve de confort.",
    ]

    if technologie == THERMODYNAMIQUE:
        c = Conseil(
            THERMODYNAMIQUE, "Ballon thermodynamique : commande par l'entrée photovoltaïque",
            type_charge="pac", puissance_w=puissance_w or PUISSANCE_DEFAUT_W[THERMODYNAMIQUE],
            marche_min_s=max(marche_min, MARCHE_MIN_LENTE_S),
            materiel=["Un relais à contact sec (sans tension) pilotable par Home Assistant."],
            cablage=["Contact sec du relais sur l'entrée photovoltaïque (PV) du ballon, selon sa notice.",
                     "Ne jamais couper l'alimentation du ballon : le compresseur doit garder sa régulation."],
            reglages=["Activer le mode PV du ballon (menu installateur) et choisir la consigne de température "
                      "en mode solaire.",
                      "Puissance à déclarer : celle de la pompe à chaleur, hors appoint électrique.",
                      commun_reglage],
            plus_loin=plus_loin,
            a_valider=["Borne PV et consigne solaire : vérifier dans la notice du fabricant ; si la borne est "
                       "partagée avec le signal heures creuses, l'électricien choisit le raccordement.",
                       *commun_valider],
        )
        if puissance_w is None:
            c.manquants.append("puissance de la pompe à chaleur (plaque signalétique)")
        return c

    puissance = puissance_w or PUISSANCE_DEFAUT_W[RESISTIF]
    c = Conseil(
        RESISTIF, "Ballon électrique : relais sur la commande du contacteur",
        type_charge="resistif", puissance_w=puissance, marche_min_s=marche_min,
        objectif_h=round(BESOIN_KWH_J[RESISTIF] * 1000 / puissance, 1), plus_loin=plus_loin,
        materiel=["Un relais à contact sec pilotable par Home Assistant, sur la bobine du contacteur.",
                  "Facultatif : une mesure de la puissance du ballon (module avec mesure ou pince). Ucan voit "
                  "alors quand le thermostat a coupé et donne le surplus aux charges suivantes."],
        reglages=[commun_reglage,
                  "Part solaire 100 % : le ballon ne démarre que si le surplus couvre toute sa puissance. "
                  "Une part plus basse le fait démarrer plus tôt, en prenant le reste au réseau."],
        a_valider=["Contacteur dimensionné pour la puissance du ballon : le relais ne porte jamais la puissance "
                   "lui-même.",
                   "Hygiène de l'eau : un ballon électrique doit monter régulièrement à 55-60 °C ; vérifier le "
                   "réglage de son thermostat.",
                   *commun_valider],
    )
    if commande == HEURES_CREUSES:
        c.cablage = ["Relais EN PARALLÈLE du contact heures creuses sur la bobine du contacteur jour/nuit.",
                     "Relais ouvert : le ballon chauffe la nuit comme aujourd'hui (c'est l'état pendant la "
                     "simulation). Relais fermé : il chauffe aussi en journée sur le surplus.",
                     "Le contacteur reste sur « Auto » ; la nuit reste le secours si le soleil n'a pas suffi."]
    else:
        c.complement = True
        c.cablage = ["Relais en série sur la bobine d'un contacteur de puissance qui alimente le ballon.",
                     "Pendant la simulation, laisser le relais fermé : le ballon reste alimenté comme aujourd'hui.",
                     "Ucan rallume le ballon en heures creuses si le surplus de la journée n'a pas donné "
                     f"{c.objectif_h:g} h de chauffe."]
        if commande == INCONNU:
            c.manquants.append("commande actuelle (contacteur heures creuses ou alimentation permanente)")
    if puissance_w is None:
        c.manquants.append("puissance de la résistance (plaque signalétique)")
    return c
