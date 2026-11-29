"""Registre des capacités par site (lot 0) : quelles fonctions Ucan sont disponibles, et pourquoi.

Python pur, sans Home Assistant. Chaque FONCTION déclare ses besoins, chaque MODULE ce qu'il
apporte ; `evaluer()` rapproche les deux en continu. Principes (plan de développement) :

1. toutes les fonctions sont toujours listées : un équipement absent met la fonction « En attente »
   avec ce qui lui manque, il ne la retire pas ;
2. ajouter un module, c'est le brancher : les fonctions qui en dépendent passent « Détectée » ;
3. retirer un module ne casse rien : seules les fonctions qui en dépendent repassent en attente ;
   remplacer un module garde l'historique (rattaché au RÔLE, pas à l'appareil) ; une fonction
   active qui commandait l'ancien module passe « À retester » ;
4. une fonction qui commande un appareil passe par son essai : Détectée, À confirmer, Testée,
   Active (7 jours de simulation avant Active, compté par le moteur de l'essai, pas ici).

Le statut d'essai d'une fonction est fourni par l'appelant (`essais`) ; ce module ne l'invente
jamais et ne déclenche aucune commande.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Iterable, Mapping

# ------------------------------------------------------------------------ apports
MESURE_UHOME = "mesure_uhome"               # télémétrie UHome (cloud)
MESURE_RESEAU = "mesure_reseau"             # compteur au point de raccordement (pince CT, Shelly, TIC, P1)
MESURE_PAR_PHASE = "mesure_par_phase"
RELAIS_CHAUFFE_EAU = "relais_chauffe_eau"
RELAIS_PISCINE = "relais_piscine"
COMMANDE_PAC = "commande_pac"
SONDE_EAU_CHAUDE = "sonde_eau_chaude"
BORNE_MODULABLE = "borne_modulable"
PRISE_PILOTEE = "prise_pilotee"
PASSERELLE_PV = "passerelle_pv"
SORTIE_SECOURS = "sortie_secours"
PREVISION_SOLAIRE = "prevision_solaire"
TARIF = "tarif"

# Libellés à la suite de « en attente » : « Mode alerte · en attente du raccordement… ».
LIBELLES_APPORTS = {
    MESURE_UHOME: "de la télémétrie de l'UHome",
    MESURE_RESEAU: "d'un compteur au point de raccordement",
    MESURE_PAR_PHASE: "d'une mesure par phase",
    RELAIS_CHAUFFE_EAU: "d'un relais sur le chauffe-eau",
    RELAIS_PISCINE: "d'un relais sur la pompe de piscine",
    COMMANDE_PAC: "d'une commande compatible de la pompe à chaleur",
    SONDE_EAU_CHAUDE: "d'un capteur d'eau chaude (sonde de température du ballon ou compteur d'eau chaude)",
    BORNE_MODULABLE: "d'une borne de recharge pilotable",
    PRISE_PILOTEE: "d'une prise renforcée pilotée",
    PASSERELLE_PV: "d'une passerelle solaire (micro-onduleurs)",
    SORTIE_SECOURS: "du raccordement de la sortie de secours",
    PREVISION_SOLAIRE: "d'une prévision de production solaire",
    TARIF: "du contrat d'électricité",
}

# ------------------------------------------------------------------------ statuts
EN_ATTENTE = "en_attente"
DETECTEE = "detectee"
A_CONFIRMER = "a_confirmer"
TESTEE = "testee"
A_RETESTER = "a_retester"
ACTIVE = "active"
STATUTS = (EN_ATTENTE, DETECTEE, A_CONFIRMER, TESTEE, A_RETESTER, ACTIVE)
STATUTS_ESSAI = (DETECTEE, A_CONFIRMER, TESTEE, A_RETESTER, ACTIVE)


@dataclass(frozen=True)
class Fonction:
    cle: str
    titre: str
    besoins: tuple[frozenset[str], ...]   # chaque groupe : au moins un de ses apports
    commande: bool = False                # commande un appareil : passe par son essai
    lot: str = ""


def _b(*groupes: Iterable[str] | str) -> tuple[frozenset[str], ...]:
    return tuple(frozenset([g]) if isinstance(g, str) else frozenset(g) for g in groupes)


# Catalogue : toutes les fonctions développées ou prévues, livrées à tous les sites.
FONCTIONS: tuple[Fonction, ...] = (
    Fonction("suivi", "Suivi de la batterie", _b(MESURE_UHOME), lot="0"),
    Fonction("mise_en_service", "Mise en service par QR code", _b(MESURE_UHOME), lot="0 bis"),
    Fonction("pilotage_nuit", "Recharge de nuit", _b(MESURE_UHOME, TARIF), commande=True, lot="existant"),
    Fonction("surplus", "Mesure du surplus", _b(MESURE_RESEAU), lot="1"),
    Fonction("chauffe_eau", "Chauffe-eau sur surplus", _b(MESURE_RESEAU, RELAIS_CHAUFFE_EAU), commande=True, lot="2"),
    Fonction("eau_chaude_mesuree", "Eau chaude selon vos habitudes", _b(RELAIS_CHAUFFE_EAU, SONDE_EAU_CHAUDE), lot="2"),
    Fonction("piscine", "Piscine sur surplus", _b(MESURE_RESEAU, RELAIS_PISCINE), commande=True, lot="2"),
    Fonction("pac", "Pompe à chaleur sur surplus", _b(MESURE_RESEAU, COMMANDE_PAC), commande=True, lot="2"),
    Fonction("solaire_ac", "Solaire des micro-onduleurs", _b(PASSERELLE_PV), lot="1 bis"),
    Fonction("recharge_ve", "Recharge du véhicule sur surplus", _b(MESURE_RESEAU, (BORNE_MODULABLE, PRISE_PILOTEE)),
             commande=True, lot="3"),
    Fonction("limite_phase", "Recharge limitée par phase", _b(MESURE_PAR_PHASE, BORNE_MODULABLE), commande=True, lot="3"),
    Fonction("mode_alerte", "Mode alerte avant une coupure", _b(MESURE_UHOME, SORTIE_SECOURS), commande=True, lot="feuille de route"),
)
PAR_CLE = {f.cle: f for f in FONCTIONS}


@dataclass(frozen=True)
class Module:
    id: str                         # appareil (entité Home Assistant, numéro de série…)
    role: str                       # rôle stable, porte l'historique (ex. « relais_chauffe_eau »)
    apporte: frozenset[str]
    disponible: bool = True         # raccordé et qui répond


@dataclass
class EtatFonction:
    cle: str
    titre: str
    statut: str
    manquants: list[str] = field(default_factory=list)   # un par groupe ; alternatives jointes par « | »
    modules: list[str] = field(default_factory=list)     # rôles des modules utilisés

    @property
    def message(self) -> str:
        if self.statut != EN_ATTENTE:
            return self.titre
        def libelle(manquant: str) -> str:
            return " ou ".join(LIBELLES_APPORTS.get(a, a) for a in manquant.split("|"))
        return f"{self.titre} · en attente " + ", ".join(libelle(m) for m in self.manquants)

    @property
    def il_manque(self) -> list[str]:
        """Ce qui manque, en clair (« un relais sur le chauffe-eau »…), sans le « d' » de liaison."""
        def nu(texte: str) -> str:
            for prefixe in ("d'un ", "d'une ", "du ", "de la ", "des ", "d'"):
                if texte.startswith(prefixe):
                    article = {"d'un ": "un ", "d'une ": "une ", "du ": "le ", "de la ": "la ", "des ": "les ", "d'": ""}[prefixe]
                    return article + texte[len(prefixe):]
            return texte
        return [" ou ".join(nu(LIBELLES_APPORTS.get(a, a)) for a in m.split("|")) for m in self.manquants]


def evaluer(modules: Iterable[Module], essais: Mapping[str, str] | None = None,
            modules_essayes: Mapping[str, Mapping[str, str]] | None = None) -> list[EtatFonction]:
    """État de chaque fonction du catalogue sur le site.

    essais : fonction -> statut d'essai enregistré (DETECTEE … ACTIVE).
    modules_essayes : fonction -> {rôle: id du module avec lequel l'essai a été fait}. Si le
    module de ce rôle a changé depuis, une fonction de commande Testée ou Active passe À retester.
    """
    essais = essais or {}
    modules_essayes = modules_essayes or {}
    actifs = [m for m in modules if m.disponible]
    resultat: list[EtatFonction] = []
    for f in FONCTIONS:
        manquants, roles = [], []
        for groupe in f.besoins:
            fournisseurs = [m for m in actifs if m.apporte & groupe]
            if not fournisseurs:
                manquants.append(sorted(groupe)[0] if len(groupe) == 1 else "|".join(sorted(groupe)))
            else:
                roles.extend(m.role for m in fournisseurs if m.role not in roles)
        if manquants:
            resultat.append(EtatFonction(f.cle, f.titre, EN_ATTENTE, manquants, roles))
            continue
        if not f.commande:
            resultat.append(EtatFonction(f.cle, f.titre, ACTIVE, [], roles))
            continue
        statut = essais.get(f.cle, DETECTEE)
        if statut not in STATUTS_ESSAI:
            statut = DETECTEE
        if statut in (TESTEE, ACTIVE):
            par_role = {m.role: m.id for m in actifs}
            for role, ancien in (modules_essayes.get(f.cle) or {}).items():
                if par_role.get(role) not in (None, ancien):
                    statut = A_RETESTER
        resultat.append(EtatFonction(f.cle, f.titre, statut, [], roles))
    return resultat


def en_attente(etats: Iterable[EtatFonction]) -> list[EtatFonction]:
    """Fonctions en attente : la base des suggestions chiffrées (lot 4)."""
    return [e for e in etats if e.statut == EN_ATTENTE]


def vers_dict(etats: Iterable[EtatFonction]) -> list[dict[str, Any]]:
    return [{"cle": e.cle, "titre": e.titre, "statut": e.statut, "manquants": e.manquants,
             "modules": e.modules, "message": e.message, "il_manque": e.il_manque,
             "commande": PAR_CLE[e.cle].commande if e.cle in PAR_CLE else False} for e in etats]
