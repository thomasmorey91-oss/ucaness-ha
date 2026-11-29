"""Profil de recharge du véhicule (lot 3), neutre et personnalisable par utilisateur.

Python pur, sans Home Assistant. Aucune marque n'est supposée : le profil décrit ce que
l'installation SAIT FAIRE, à partir des réponses de l'utilisateur et de ce que ses entités
exposent. Le questionnaire des options (config_flow.py) pose seulement les questions utiles au
profil choisi et propose les entités repérées ; l'utilisateur confirme ou corrige.

Profils :
- AUCUN : pas de recharge à la maison (les fonctions de recharge restent « En attente ») ;
- SUIVI : borne ou prise mesurée mais non pilotable (on observe, on ne commande pas) ;
- PRISE : prise (renforcée, classique ou autre) ou circuit commandé en tout-ou-rien, par n'importe
  quel interrupteur (module connecté, contacteur, prise intelligente) ; puissance fixe, sauf si
  l'intégration du VÉHICULE permet de régler l'intensité de charge (modulation côté voiture) ;
- BORNE : borne pilotable, intensité réglable par pas d'1 A entre un minimum et un maximum.

Rien ici ne commande la borne : le profil sert aux stratégies de recharge (simulation d'abord).
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Iterable, Mapping

AUCUN = "aucun"
SUIVI = "suivi"
PRISE = "prise"
BORNE = "borne"
TYPES = (AUCUN, SUIVI, PRISE, BORNE)

TENSION_V = 230.0
# Bornes de saisie (norme IEC 61851 : 6 A minimum en mode 3 ; 32 A pour 7,4 kW mono ou 22 kW tri).
INTENSITE_MIN_A, INTENSITE_MAX_A = 6, 32
# Puissance de référence d'une prise selon le cordon, si l'utilisateur ne la connaît pas (W).
TYPES_PRISE = ("renforcee", "classique", "autre")
PRISE_DEFAUT_W = {"renforcee": 3200, "classique": 1800, "autre": 2300}
MARCHE_MIN_PRISE_S, ARRET_MIN_PRISE_S, BASCULES_PRISE_H = 900, 600, 4


@dataclass
class Profil:
    type: str = AUCUN
    phases: int = 1
    # entités Home Assistant (identifiants), toutes facultatives selon le type
    commande: str | None = None          # switch : marche/arrêt de la prise ou de la borne
    intensite: str | None = None         # number en A : consigne d'intensité (borne)
    puissance: str | None = None         # sensor en W ou kW : puissance de recharge mesurée
    energie: str | None = None           # sensor en kWh : énergie de recharge (facultatif)
    intensite_min_a: int = INTENSITE_MIN_A
    intensite_max_a: int = 16
    type_prise: str = "renforcee"
    puissance_prise_w: float = PRISE_DEFAUT_W["renforcee"]
    intensite_vehicule: str | None = None    # number en A de l'intégration du véhicule (prise modulée)
    puissance_souscrite_kva: float | None = None
    plafond_soutirage_w: float | None = None
    reprise_apres_coupure: bool | None = None   # la voiture reprend-elle seule après une remise sous tension ?
    branche: str | None = None                  # entité « véhicule branché » : borne ou véhicule (facultatif)
    priorite: int = 2                           # rang face aux charges du routage (1 = la plus prioritaire)
    # habitudes déclarées (servent à la recommandation ; l'apprentissage les affinera)
    km_jour: float | None = None
    presence: str | None = None                  # journee, soir, variable
    depart: str | None = None                    # « HH:MM »
    notes: list[str] = field(default_factory=list)

    # ------------------------------------------------------------------ capacités
    @property
    def pilotable(self) -> bool:
        return (self.type == PRISE and bool(self.commande)) or (self.type == BORNE and bool(self.intensite or self.commande))

    @property
    def modulable(self) -> bool:
        return (self.type == BORNE and bool(self.intensite)) or (self.type == PRISE and bool(self.intensite_vehicule))

    def puissance_min_w(self) -> float:
        if self.type == PRISE:
            return self.puissance_prise_w
        return self.intensite_min_a * TENSION_V * self.phases

    def puissance_max_w(self) -> float:
        if self.type == PRISE:
            return self.puissance_prise_w
        return self.intensite_max_a * TENSION_V * self.phases

    def plafond_w(self) -> float | None:
        """Plafond de soutirage : saisi, sinon 90 % de la puissance souscrite (cos φ ≈ 1), sinon inconnu."""
        if self.plafond_soutirage_w:
            return self.plafond_soutirage_w
        if self.puissance_souscrite_kva:
            return self.puissance_souscrite_kva * 1000 * 0.9
        return None

    def vers_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def depuis_dict(cls, d: Mapping[str, Any] | None) -> "Profil":
        champs = cls.__dataclass_fields__
        p = cls(**{k: v for k, v in (d or {}).items() if k in champs})
        if p.type not in TYPES:
            p.type = AUCUN
        return p


def valider(p: Profil) -> dict[str, str]:
    """Erreurs par champ (clé de traduction). Vide : profil cohérent."""
    erreurs: dict[str, str] = {}
    if p.phases not in (1, 3):
        erreurs["phases"] = "phases_invalides"
    if p.type == PRISE and not p.commande:
        erreurs["commande"] = "commande_requise"
    if p.type == BORNE:
        if not (p.intensite or p.commande):
            erreurs["intensite"] = "commande_ou_intensite_requise"
        if not INTENSITE_MIN_A <= p.intensite_min_a <= p.intensite_max_a <= INTENSITE_MAX_A:
            erreurs["intensite_max_a"] = "intensites_invalides"
    if p.type == SUIVI and not p.puissance:
        erreurs["puissance"] = "mesure_requise"
    if p.type == PRISE and not 500 <= p.puissance_prise_w <= 3700:
        erreurs["puissance_prise_w"] = "puissance_prise_invalide"
    if p.type == PRISE and p.type_prise not in TYPES_PRISE:
        erreurs["type_prise"] = "type_prise_invalide"
    return erreurs


def remarques(p: Profil) -> list[str]:
    """Limites à signaler à l'utilisateur (sans bloquer)."""
    out = []
    if p.type in (PRISE, BORNE) and not p.puissance:
        out.append("sans_mesure")             # l'effet des ordres ne pourra pas être vérifié
    if p.type == PRISE and p.type_prise == "classique" and p.puissance_prise_w > 2300:
        out.append("prise_classique_puissance")   # une prise classique ne supporte pas une charge longue au-delà de 8–10 A
    if p.type == PRISE and p.reprise_apres_coupure is not True:
        out.append("reprise_a_verifier")      # certains véhicules ne reprennent pas après une coupure
    if p.type == BORNE and not p.intensite:
        out.append("borne_tout_ou_rien")      # pilotable en marche/arrêt seulement
    if p.type in (PRISE, BORNE) and p.plafond_w() is None:
        out.append("plafond_inconnu")
    if p.type == BORNE and p.puissance_souscrite_kva and p.puissance_max_w() > p.puissance_souscrite_kva * 1000:
        out.append("borne_depasse_abonnement")
    return out


# ---------------------------------------------------------------------- repérage des équipements
@dataclass(frozen=True)
class Entite:
    entity_id: str
    appareil: str | None              # identifiant d'appareil (regroupe les entités d'un même équipement)
    domaine: str                      # switch, number, sensor…
    unite: str | None = None
    device_class: str | None = None
    mini: float | None = None
    maxi: float | None = None
    nom: str = ""


@dataclass
class Candidat:
    appareil: str
    type: str                          # BORNE ou PRISE
    intensite: str | None = None
    commande: str | None = None
    puissance: str | None = None
    energie: str | None = None
    intensite_max_a: int | None = None
    phases: int | None = None
    branche: str | None = None
    nom: str = ""


MOTS_ETAT = ("status", "statut", "etat", "état", "state")
MOTS_BRANCHE = ("plug", "branch", "cable", "câble", "connect")

# État « véhicule branché » lu sur une entité de borne ou de véhicule, sans supposer de marque.
# Les formulations « non branché » sont testées d'abord (« disconnected » contient « connected »).
TEXTES_DEBRANCHE = ("disconnected", "not connected", "unplugged", "no car", "no vehicle", "not plugged",
                    "débranché", "debranche", "non connecté", "non connecte", "déconnecté", "deconnecte",
                    "ready", "available", "disponible", "idle", "standby", "en attente de véhicule")
TEXTES_BRANCHE = ("connected", "plugged", "charging", "paused", "waiting", "scheduled", "locked", "finished",
                  "complete", "branché", "branche", "connecté", "connecte", "en charge", "en pause", "terminé")


def etat_branche(domaine: str, etat: str | None) -> bool | None:
    """Véhicule branché (True), débranché (False) ou inconnu (None), d'après l'état d'une entité."""
    if etat is None:
        return None
    texte = str(etat).strip().lower()
    if texte in ("", "unknown", "unavailable", "none"):
        return None
    if domaine in ("binary_sensor", "input_boolean", "switch"):
        return {"on": True, "off": False}.get(texte)
    if any(m in texte for m in TEXTES_DEBRANCHE):
        return False
    if any(m in texte for m in TEXTES_BRANCHE):
        return True
    return None


def _entite_branche(liste: list["Entite"]) -> str | None:
    """Entité d'état de branchement d'un appareil : capteur « prise » (plug), sinon capteur d'état."""
    for e in liste:
        if e.domaine == "binary_sensor" and (e.device_class == "plug"
                                             or any(m in f"{e.entity_id} {e.nom}".lower() for m in MOTS_BRANCHE)):
            return e.entity_id
    for e in liste:
        if e.domaine in ("sensor", "select") and e.device_class in (None, "enum") and not e.unite \
                and any(m in f"{e.entity_id} {e.nom}".lower() for m in MOTS_ETAT):
            return e.entity_id
    return None


def reperer_branche(entites: Iterable["Entite"]) -> list[str]:
    """Entités « véhicule branché » probables, toutes intégrations confondues (borne ou véhicule)."""
    return [e.entity_id for e in entites if e.domaine == "binary_sensor" and (
        e.device_class == "plug" or any(m in f"{e.entity_id} {e.nom}".lower() for m in MOTS_BRANCHE))]


MOTS_RECHARGE = ("charg", "borne", "wallbox", "evse", "ev ", "ev_", "recharge", "voiture", "vehic", "car ", "ocpp")


def reperer(entites: Iterable[Entite]) -> list[Candidat]:
    """Équipements de recharge probables, regroupés par appareil, sans supposer de marque.

    Borne : un réglage (number) en ampères dans une plage compatible 6–32 A. Prise : un
    interrupteur avec une mesure de puissance sur le même appareil, dont le nom évoque la recharge.
    """
    par_appareil: dict[str, list[Entite]] = {}
    for e in entites:
        if e.appareil:
            par_appareil.setdefault(e.appareil, []).append(e)
    out: list[Candidat] = []
    for appareil, liste in par_appareil.items():
        nom = next((e.nom for e in liste if e.nom), appareil)
        texte = " ".join(f"{e.entity_id} {e.nom}".lower() for e in liste)
        amperes = [e for e in liste if e.domaine == "number" and (e.unite or "").upper() == "A"
                   and (e.maxi or 0) >= INTENSITE_MIN_A and (e.mini is None or e.mini <= INTENSITE_MIN_A + 2)]
        switchs = [e for e in liste if e.domaine == "switch"]
        puissances = [e for e in liste if e.domaine == "sensor" and e.device_class == "power"]
        energies = [e for e in liste if e.domaine == "sensor" and e.device_class == "energy"]
        if amperes:
            cible = amperes[0]
            out.append(Candidat(
                appareil, BORNE, intensite=cible.entity_id,
                commande=switchs[0].entity_id if switchs else None,
                puissance=puissances[0].entity_id if puissances else None,
                energie=energies[0].entity_id if energies else None,
                intensite_max_a=int(min(cible.maxi or 16, INTENSITE_MAX_A)), branche=_entite_branche(liste), nom=nom,
            ))
        elif switchs and puissances and any(m in texte for m in MOTS_RECHARGE):
            out.append(Candidat(appareil, PRISE, commande=switchs[0].entity_id,
                                puissance=puissances[0].entity_id,
                                energie=energies[0].entity_id if energies else None,
                                branche=_entite_branche(liste), nom=nom))
    return sorted(out, key=lambda c: (c.type != BORNE, c.nom))


def depuis_candidat(c: Candidat, base: Profil | None = None) -> Profil:
    """Profil prérempli à partir d'un équipement repéré ; les réponses déjà données sont gardées."""
    p = Profil.depuis_dict((base or Profil()).vers_dict())
    p.type = c.type
    p.commande = c.commande or p.commande
    p.intensite = c.intensite if c.type == BORNE else None
    p.puissance = c.puissance or p.puissance
    p.energie = c.energie or p.energie
    p.branche = c.branche or p.branche
    if c.intensite_max_a:
        p.intensite_max_a = c.intensite_max_a
    return p
