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

from .textes import rendre, t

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

    def texte(self, lang: str = "fr") -> str:
        """Conseil en clair (Markdown), dans la langue demandée, affiché dans le formulaire de la charge."""
        blocs = [f"**{rendre(self.titre, lang)}**"]
        for cle, lignes in (("b_section_materiel", self.materiel), ("b_section_cablage", self.cablage),
                            ("b_section_reglages", self.reglages), ("b_section_valider", self.a_valider),
                            ("b_section_plus_loin", self.plus_loin), ("b_section_completer", self.manquants)):
            if lignes:
                blocs.append(rendre(t("b_section_titre", titre=t(cle)), lang) + "\n"
                             + "\n".join(f"- {rendre(l, lang)}" for l in lignes))
        return "\n\n".join(blocs)


def conseiller(technologie: str, commande: str = INCONNU, puissance_w: float | None = None,
               mesure_locale: bool = False) -> Conseil:
    """Réglages et conseils pour un chauffe-eau. Calcul seul, rien n'est commandé."""
    technologie = technologie if technologie in TECHNOLOGIES else INCONNU
    commande = commande if commande in COMMANDES else INCONNU
    marche_min = MARCHE_MIN_RAPIDE_S if mesure_locale else MARCHE_MIN_LENTE_S
    commun_valider = [t("b_valider_electricien"), t("b_valider_simulation")]
    commun_reglage = t("b_reg_local" if mesure_locale else "b_reg_pince", min=int(marche_min // 60))

    if technologie == INCONNU:
        return Conseil(
            INCONNU, t("b_titre_inconnu"),
            reglages=[t("b_plaque"), t("b_revenir")],
            manquants=[t("b_manque_technologie")],
        )

    plus_loin = [t("b_plus_loin_capteur")]

    if technologie == THERMODYNAMIQUE:
        c = Conseil(
            THERMODYNAMIQUE, t("b_titre_thermo"),
            type_charge="pac", puissance_w=puissance_w or PUISSANCE_DEFAUT_W[THERMODYNAMIQUE],
            marche_min_s=max(marche_min, MARCHE_MIN_LENTE_S),
            materiel=[t("b_thermo_materiel")],
            cablage=[t("b_thermo_cablage_pv"), t("b_thermo_cablage_alim")],
            reglages=[t("b_thermo_reg_pv"), t("b_thermo_reg_puissance"), commun_reglage],
            plus_loin=plus_loin,
            a_valider=[t("b_thermo_valider_borne"), *commun_valider],
        )
        if puissance_w is None:
            c.manquants.append(t("b_manque_puissance_pac"))
        return c

    puissance = puissance_w or PUISSANCE_DEFAUT_W[RESISTIF]
    c = Conseil(
        RESISTIF, t("b_titre_resistif"),
        type_charge="resistif", puissance_w=puissance, marche_min_s=marche_min,
        objectif_h=round(BESOIN_KWH_J[RESISTIF] * 1000 / puissance, 1), plus_loin=plus_loin,
        materiel=[t("b_res_materiel_relais"), t("b_res_materiel_mesure")],
        reglages=[commun_reglage, t("b_res_reg_part")],
        a_valider=[t("b_res_valider_contacteur"), t("b_res_valider_hygiene"), *commun_valider],
    )
    if commande == HEURES_CREUSES:
        c.cablage = [t("b_hc_parallele"), t("b_hc_ouvert"), t("b_hc_auto")]
    else:
        c.complement = True
        c.cablage = [t("b_perm_serie"), t("b_perm_simulation"), t("b_perm_complement", h=c.objectif_h)]
        if commande == INCONNU:
            c.manquants.append(t("b_manque_commande"))
    if puissance_w is None:
        c.manquants.append(t("b_manque_puissance_resistance"))
    return c
