"""Mise en service installateur par QR code (lot 0 bis) : machine d'états, rattachement, rapport.

Python pur, sans Home Assistant ni réseau : le module reçoit ce que l'app a lu (QR code scanné,
réponses de /api/v1/device/list et /api/v1/device/status) et rend l'état du chantier. Il est
appelé par l'app installateur ou par l'intégration, qui se chargent des appels et de la
persistance (`Registre.vers_dict()` / `Registre.depuis_dict()`).

Ce que le module NE fait PAS :
- il n'associe rien : l'association du dongle Wi-Fi à l'UHome et au compte est faite par le
  parcours de mise en service UCanPower ; Ucan constate son résultat dans device/list ;
- il n'écrit aucun réglage : l'UHome garde ses paramètres d'usine.

Quatre étapes confirmées l'une après l'autre (un statut chacune) :
    SCAN_RECONNU      le QR code est lu et le chantier connu
    ASSOCIE           l'appareil apparaît dans device/list du compte installateur
    EN_LIGNE          device/status répond et work_state n'indique pas une perte de communication
    PREMIERES_MESURES work_state = 0 et mesures de moins de 5 min : mise en service de base close

Hypothèses à qualifier sur dongle réel (docs/api-ucanpower.md § Mise en service par QR code) :
- contenu du QR code : CONFIRMÉ le 29/11/2026, le numéro de série seul (forme « REW… ») ;
  lire_qr accepte aussi une URL ou des paires clé:valeur, par tolérance ;
- champ de device/list qui porte l'identifiant du dongle (CHAMPS_IDENTIFIANT) ;
- champ de device/status qui porte l'horodatage des mesures (CHAMPS_HORODATAGE).
"""
from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any, Iterable
from urllib.parse import parse_qs, urlparse

VERSION_STOCKAGE = 1

# ------------------------------------------------------------------------ étapes et blocages
SCAN_RECONNU = "scan_reconnu"
ASSOCIE = "associe"
EN_LIGNE = "en_ligne"
PREMIERES_MESURES = "premieres_mesures"
ETAPES = (SCAN_RECONNU, ASSOCIE, EN_LIGNE, PREMIERES_MESURES)

TITRES = {
    SCAN_RECONNU: "Dongle reconnu",
    ASSOCIE: "Associé au compte",
    EN_LIGNE: "UHome en ligne",
    PREMIERES_MESURES: "Premières mesures reçues",
}

# Blocages : la mise en service attend une action. Aucun ne crée de rattachement en double.
QR_ILLISIBLE = "qr_illisible"
DROITS_INSUFFISANTS = "droits_insuffisants"
SITE_A_CHOISIR = "site_a_choisir"
DEJA_ASSOCIE = "deja_associe"
ATTENTE_ASSOCIATION = "attente_association"   # parcours UCanPower pas encore observable
HORS_LIGNE = "hors_ligne"                     # associé, toujours sans communication
ALARME = "alarme"                             # en ligne, work_state 1 (alarme) ou 2 (défaut)
FRAICHEUR_INCONNUE = "fraicheur_inconnue"     # en ligne, horodatage des mesures absent
MESURES_ANCIENNES = "mesures_anciennes"       # en ligne, mesures de plus de 5 min

# Textes destinés à l'installateur : une action, pas de jargon d'API.
ACTIONS = {
    QR_ILLISIBLE: "QR code illisible. Réessayez, ou saisissez le numéro de série imprimé sous le QR code.",
    DROITS_INSUFFISANTS: "Ce chantier ne vous est pas attribué. Demandez l'accès au responsable du parc.",
    SITE_A_CHOISIR: "Choisissez le chantier auquel rattacher ce dongle.",
    DEJA_ASSOCIE: "Ce dongle est déjà rattaché à un autre chantier.",
    ATTENTE_ASSOCIATION: (
        "Terminez l'ajout dans l'application UCANESS : « + », puis « Ajouter un appareil » "
        "(« Configuration réseau » d'abord si le dongle n'est pas encore sur le Wi-Fi). "
        "Le chantier se met à jour seul ensuite."
    ),
    HORS_LIGNE: "L'UHome ne communique pas encore. Vérifiez qu'elle est sous tension et que le dongle capte le Wi-Fi.",
    ALARME: "L'UHome remonte une alarme ou un défaut. Consultez son écran avant de clore le chantier.",
    FRAICHEUR_INCONNUE: "Mesures reçues sans heure de relevé. Confirmation au prochain relevé.",
    MESURES_ANCIENNES: "Les dernières mesures ont plus de 5 minutes. Connexion en cours.",
}

# work_state de /api/v1/device/status, selon la documentation de l'API tierce. ATTENTION : le
# portail code work_state autrement (2 = « PV on grid », fonctionnement normal). Encodage de
# l'API tierce à confirmer sur l'appareil avant l'essai terrain (docs/api-ucanpower.md).
WORK_NORMAL, WORK_ALARME, WORK_DEFAUT, WORK_PERTE_COM = 0, 1, 2, 3

# Seuils par défaut (critères chiffrés du plan d'intégration ; réglables, voir criteres.py).
FRAICHEUR_MAX_S = 300           # première mesure : données de moins de 5 min
DELAI_HORS_LIGNE_S = 300        # au-delà, l'action « hors ligne » est affichée
CIBLE_GESTES = 3
CIBLE_PREMIERE_MESURE_S = 300

# Hypothèses (à qualifier) : champs de device/list pouvant porter l'identifiant du dongle, et de
# device/status pouvant porter l'heure des mesures. Le premier champ présent est retenu.
# `sn` : le portail range dans device_info.sn le numéro de série (forme « REW… ») que l'application
# UCANESS affiche dans sa liste et demande à l'ajout d'un appareil (constat du 29/11/2026).
CHAMPS_IDENTIFIANT = ("sn", "wifi_sn", "dongle_sn", "collector_sn", "dev_sn", "device_sn", "code", "device_id")
CHAMPS_HORODATAGE = ("update_time", "last_update_time", "report_time", "data_time", "timestamp", "time")
# Mesures reconnues dans device/status, avec leur libellé pour le rapport.
MESURES_CONNUES = {
    "grid_power": "Puissance réseau mesurée",
    "load_power": "Consommation de la maison",
    "pv_power": "Production solaire",
    "solar_power": "Production solaire",
    "bat_power": "Puissance batterie",
    "battery_power": "Puissance batterie",
    "soc": "Charge de la batterie",
    "bat_soc": "Charge de la batterie",
}

_ID_NU = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_\-]{5,39}$")


# ------------------------------------------------------------------------ fonctions pures
def normaliser(identifiant: Any) -> str:
    """Forme comparable d'un identifiant : minuscules, sans espaces, sans préfixe « MA- »/« MA_ »."""
    texte = str(identifiant or "").strip().lower().replace(" ", "")
    return texte[3:] if texte[:3] in ("ma-", "ma_") else texte


def lire_qr(texte: str | None) -> str | None:
    """Identifiant du dongle contenu dans le QR code, ou None si illisible.

    Forme réelle (constatée le 29/11/2026) : le numéro de série seul (« REW… »). Par tolérance :
    URL portant un paramètre sn, id, code ou device_id, ou texte « SN:…;… ».
    """
    texte = (texte or "").strip()
    if not texte:
        return None
    if "://" in texte:
        url = urlparse(texte)
        params = parse_qs(url.query)
        for cle in ("sn", "id", "code", "device_id", "dongle"):
            if params.get(cle) and _ID_NU.match(params[cle][0].strip()):
                return params[cle][0].strip()
        dernier = url.path.rstrip("/").rsplit("/", 1)[-1]
        return dernier if _ID_NU.match(dernier) else None
    for morceau in re.split(r"[;,\n]", texte):
        if ":" in morceau or "=" in morceau:
            cle, _, valeur = re.split(r"([:=])", morceau, maxsplit=1)
            if cle.strip().lower() in ("sn", "id", "code", "device_id", "dongle") and _ID_NU.match(valeur.strip()):
                return valeur.strip()
    return texte if _ID_NU.match(texte) else None


def masquer(identifiant: str | None) -> str:
    """Référence affichable dans un rapport ou un journal : 4 derniers caractères seulement."""
    texte = str(identifiant or "")
    return f"••••{texte[-4:].upper()}" if len(texte) > 4 else "••••"


def trouver_appareil(dongle: str, appareils: Iterable[dict[str, Any]]) -> dict[str, Any] | None:
    """L'appareil de device/list dont un champ identifiant correspond au dongle scanné."""
    cible = normaliser(dongle)
    for appareil in appareils or ():
        if not isinstance(appareil, dict):
            continue
        for champ in CHAMPS_IDENTIFIANT:
            if appareil.get(champ) not in (None, "") and normaliser(appareil[champ]) == cible:
                return appareil
    return None


def _horodatage(statut: dict[str, Any]) -> float | None:
    """Heure des mesures en secondes Unix (secondes, millisecondes ou texte ISO), ou None."""
    for champ in CHAMPS_HORODATAGE:
        valeur = statut.get(champ)
        if valeur in (None, ""):
            continue
        if isinstance(valeur, (int, float)) or (isinstance(valeur, str) and valeur.strip().isdigit()):
            nombre = float(valeur)
            return nombre / 1000 if nombre > 1e11 else nombre
        try:
            dt = datetime.fromisoformat(str(valeur).replace("Z", "+00:00"))
        except ValueError:
            continue
        return (dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)).timestamp()
    return None


def mesures_disponibles(statut: dict[str, Any]) -> list[str]:
    """Libellés des mesures présentes et numériques dans device/status (sans doublon)."""
    libelles: list[str] = []
    for champ, libelle in MESURES_CONNUES.items():
        valeur = statut.get(champ)
        try:
            float(valeur)
        except (TypeError, ValueError):
            continue
        if libelle not in libelles:
            libelles.append(libelle)
    return libelles


@dataclass(frozen=True)
class Remontee:
    """Lecture d'un device/status : ce qu'elle permet de confirmer."""
    en_ligne: bool
    valide: bool                  # work_state 0 et mesures fraîches : première mesure confirmée
    blocage: str | None           # HORS_LIGNE, ALARME, FRAICHEUR_INCONNUE, MESURES_ANCIENNES ou None
    horodatage: float | None
    mesures: tuple[str, ...]


def evaluer_remontee(statut: dict[str, Any] | None, maintenant: float,
                     fraicheur_max_s: float = FRAICHEUR_MAX_S) -> Remontee:
    if not statut:
        return Remontee(False, False, HORS_LIGNE, None, ())
    try:
        work_state = int(statut.get("work_state"))
    except (TypeError, ValueError):
        work_state = None
    heure = _horodatage(statut)
    mesures = tuple(mesures_disponibles(statut))
    if work_state == WORK_PERTE_COM or work_state is None:
        return Remontee(False, False, HORS_LIGNE, heure, mesures)
    if work_state in (WORK_ALARME, WORK_DEFAUT):
        return Remontee(True, False, ALARME, heure, mesures)
    if heure is None:
        return Remontee(True, False, FRAICHEUR_INCONNUE, None, mesures)
    if maintenant - heure > fraicheur_max_s:
        return Remontee(True, False, MESURES_ANCIENNES, heure, mesures)
    return Remontee(True, True, None, heure, mesures)


# ------------------------------------------------------------------------ données
@dataclass
class Site:
    id: str
    nom: str
    installateurs: list[str] = field(default_factory=list)


@dataclass
class MiseEnService:
    """Un dongle sur un chantier. Une seule par dongle : c'est la clé du rattachement."""
    dongle: str                                    # identifiant complet, jamais affiché tel quel
    site_id: str | None
    installateur: str
    etape: str = SCAN_RECONNU
    horodatages: dict[str, float] = field(default_factory=dict)   # étape -> heure de confirmation
    blocage: str | None = None
    device_id: str | None = None
    modele: str | None = None
    mesures: list[str] = field(default_factory=list)
    gestes: int = 0
    scans: int = 0
    essais: list[dict[str, Any]] = field(default_factory=list)   # enrichi par les lots suivants

    @property
    def reference(self) -> str:
        return masquer(self.dongle)

    @property
    def terminee(self) -> bool:
        return self.etape == PREMIERES_MESURES

    @property
    def delai_premiere_mesure_s(self) -> float | None:
        debut, fin = self.horodatages.get(SCAN_RECONNU), self.horodatages.get(PREMIERES_MESURES)
        return None if debut is None or fin is None else fin - debut

    @property
    def action(self) -> str | None:
        return ACTIONS.get(self.blocage) if self.blocage else None

    def _confirmer(self, etape: str, quand: float) -> None:
        """Avance jusqu'à `etape` (jamais en arrière) et horodate les étapes franchies."""
        rang = ETAPES.index(etape)
        if rang < ETAPES.index(self.etape):
            return
        for e in ETAPES[: rang + 1]:
            self.horodatages.setdefault(e, quand)
        self.etape = etape


@dataclass(frozen=True)
class Resultat:
    """Réponse rendue à l'écran après un geste."""
    blocage: str | None
    mise_en_service: MiseEnService | None = None
    sites_proposes: tuple[str, ...] = ()           # SITE_A_CHOISIR : identifiants accessibles
    site_existant: str | None = None               # DEJA_ASSOCIE : seulement si accessible

    @property
    def action(self) -> str | None:
        return ACTIONS.get(self.blocage) if self.blocage else None


# ------------------------------------------------------------------------ registre
class Registre:
    """Chantiers, rattachements et mises en service. Une instance pour le compte installateur.

    Les appels sont idempotents : un double scan, une relance ou une reprise après fermeture
    rendent la mise en service existante, à partir de son état réel. L'appelant sérialise les
    appels sur un même registre (verrou), ce qui règle aussi deux actions concurrentes.
    """

    def __init__(self, sites: Iterable[Site] = ()) -> None:
        self.sites: dict[str, Site] = {s.id: s for s in sites}
        self.mises_en_service: dict[str, MiseEnService] = {}   # dongle normalisé -> mise en service

    # -------------------------------------------------------------- droits
    def accessibles(self, installateur: str) -> list[str]:
        return [s.id for s in self.sites.values() if installateur in s.installateurs]

    def _autorise(self, installateur: str, site_id: str | None) -> bool:
        site = self.sites.get(site_id or "")
        return site is not None and installateur in site.installateurs

    # -------------------------------------------------------------- gestes
    def scanner(self, texte_qr: str | None, installateur: str, site_ouvert: str | None,
                maintenant: float) -> Resultat:
        """Geste 1 : le QR code est scanné, depuis une fiche site (site_ouvert) ou l'accueil."""
        dongle = lire_qr(texte_qr)
        if dongle is None:
            return Resultat(QR_ILLISIBLE)
        if site_ouvert is not None and not self._autorise(installateur, site_ouvert):
            return Resultat(DROITS_INSUFFISANTS)

        existante = self.mises_en_service.get(normaliser(dongle))
        if existante is not None:
            if site_ouvert in (None, existante.site_id) or existante.site_id is None:
                if not self._autorise(installateur, existante.site_id) and existante.site_id is not None:
                    return Resultat(DEJA_ASSOCIE)              # rien sur le site d'un autre
                existante.scans += 1
                if existante.site_id is None and site_ouvert is not None:
                    existante.site_id = site_ouvert
                    existante.blocage = None
                return Resultat(existante.blocage, existante)
            accessible = self._autorise(installateur, existante.site_id)
            return Resultat(DEJA_ASSOCIE, existante if accessible else None,
                            site_existant=existante.site_id if accessible else None)

        site_id = site_ouvert
        proposes: tuple[str, ...] = ()
        if site_id is None:
            proposes = tuple(self.accessibles(installateur))
            if not proposes:
                return Resultat(DROITS_INSUFFISANTS)
            site_id = proposes[0] if len(proposes) == 1 else None
        mes = MiseEnService(dongle=dongle, site_id=site_id, installateur=installateur, gestes=1, scans=1)
        mes._confirmer(SCAN_RECONNU, maintenant)
        mes.blocage = SITE_A_CHOISIR if site_id is None else ATTENTE_ASSOCIATION
        self.mises_en_service[normaliser(dongle)] = mes
        return Resultat(mes.blocage, mes, sites_proposes=proposes if site_id is None else ())

    def choisir_site(self, dongle: str, site_id: str, installateur: str) -> Resultat:
        """Geste 2 (seulement si le rattachement est ambigu)."""
        mes = self.mises_en_service.get(normaliser(dongle))
        if mes is None:
            return Resultat(QR_ILLISIBLE)
        if not self._autorise(installateur, site_id):
            return Resultat(DROITS_INSUFFISANTS, mes)
        if mes.site_id not in (None, site_id):
            return Resultat(DEJA_ASSOCIE, mes, site_existant=mes.site_id)
        if mes.site_id is None:
            mes.site_id = site_id
            mes.gestes += 1
            mes.blocage = ATTENTE_ASSOCIATION if mes.etape == SCAN_RECONNU else mes.blocage
        return Resultat(mes.blocage, mes)

    def reprendre(self, installateur: str) -> list[MiseEnService]:
        """Chantiers à reprendre : mises en service non closes sur les sites de l'installateur."""
        return [m for m in self.mises_en_service.values()
                if not m.terminee and (m.site_id is None and m.installateur == installateur
                                       or self._autorise(installateur, m.site_id))]

    # -------------------------------------------------------------- observation
    def observer(self, appareils: Iterable[dict[str, Any]], statuts: dict[str, dict[str, Any]],
                 maintenant: float, fraicheur_max_s: float = FRAICHEUR_MAX_S,
                 delai_hors_ligne_s: float = DELAI_HORS_LIGNE_S) -> list[MiseEnService]:
        """Fait avancer les mises en service à partir de device/list et des device/status lus.

        `statuts` : device_id -> réponse de /api/v1/device/status. Renvoie celles qui ont changé.
        Une mise en service sans site (choix en attente) n'avance pas : rien n'est rattaché
        tant que l'installateur n'a pas choisi.
        """
        appareils = list(appareils or ())
        changees: list[MiseEnService] = []
        for mes in self.mises_en_service.values():
            if mes.site_id is None or mes.terminee:
                continue
            avant = (mes.etape, mes.blocage, tuple(mes.mesures))
            appareil = trouver_appareil(mes.dongle, appareils)
            if appareil is None:
                if mes.etape == SCAN_RECONNU:
                    mes.blocage = ATTENTE_ASSOCIATION
            else:
                mes.device_id = str(appareil.get("device_id") or mes.device_id or "")
                mes.modele = appareil.get("inverter_model") or mes.modele
                mes._confirmer(ASSOCIE, maintenant)
                remontee = evaluer_remontee(statuts.get(mes.device_id), maintenant, fraicheur_max_s)
                if remontee.mesures:
                    mes.mesures = list(remontee.mesures)
                if remontee.en_ligne:
                    mes._confirmer(EN_LIGNE, maintenant)
                if remontee.valide:
                    mes._confirmer(PREMIERES_MESURES, maintenant)
                    mes.blocage = None
                elif remontee.blocage == HORS_LIGNE:
                    attente = maintenant - mes.horodatages.get(ASSOCIE, maintenant)
                    # Pendant les premières minutes, « connexion en cours » suffit.
                    mes.blocage = HORS_LIGNE if attente >= delai_hors_ligne_s else None
                else:
                    mes.blocage = remontee.blocage
            if (mes.etape, mes.blocage, tuple(mes.mesures)) != avant:
                changees.append(mes)
        return changees

    # -------------------------------------------------------------- persistance
    def vers_dict(self) -> dict[str, Any]:
        return {
            "version": VERSION_STOCKAGE,
            "sites": [asdict(s) for s in self.sites.values()],
            "mises_en_service": [asdict(m) for m in self.mises_en_service.values()],
        }

    @classmethod
    def depuis_dict(cls, donnees: dict[str, Any] | None) -> "Registre":
        """Relit un registre enregistré ; migre les versions antérieures sans ressaisie."""
        donnees = migrer(donnees or {})
        registre = cls(Site(**s) for s in donnees.get("sites", []))
        for brut in donnees.get("mises_en_service", []):
            champs = {k: v for k, v in brut.items() if k in MiseEnService.__dataclass_fields__}
            mes = MiseEnService(**champs)
            registre.mises_en_service[normaliser(mes.dongle)] = mes
        return registre


def migrer(donnees: dict[str, Any]) -> dict[str, Any]:
    """Migration du stockage. Version 1 : format initial. Une version future ajoute ses étapes ici."""
    version = donnees.get("version", VERSION_STOCKAGE)
    if version > VERSION_STOCKAGE:
        raise ValueError(f"Stockage de mise en service en version {version}, plus récente que le module")
    return {**donnees, "version": VERSION_STOCKAGE}


# ------------------------------------------------------------------------ rapport
def rapport(mes: MiseEnService, site: Site | None = None) -> dict[str, Any]:
    """Rapport de mise en service de base. Finalisé seulement à la première remontée confirmée.

    L'identifiant du dongle et celui de l'appareil n'y figurent que masqués.
    """
    def heure(cle: str) -> str | None:
        t = mes.horodatages.get(cle)
        return None if t is None else datetime.fromtimestamp(t, timezone.utc).isoformat(timespec="seconds")

    restantes = [] if mes.terminee else [TITRES[e] for e in ETAPES[ETAPES.index(mes.etape) + 1:]]
    return {
        "finalise": mes.terminee,
        "site": None if site is None else {"id": site.id, "nom": site.nom},
        "dongle": mes.reference,
        "appareil": masquer(mes.device_id) if mes.device_id else None,
        "modele": mes.modele,
        "etape": mes.etape,
        "etapes": [{"cle": e, "titre": TITRES[e], "confirmee_le": heure(e)} for e in ETAPES],
        "scan_le": heure(SCAN_RECONNU),
        "premiere_mesure_le": heure(PREMIERES_MESURES),
        "delai_premiere_mesure_s": mes.delai_premiere_mesure_s,
        "gestes": mes.gestes,
        "objectifs": {
            "gestes": mes.gestes <= CIBLE_GESTES,
            "premiere_mesure": (mes.delai_premiere_mesure_s is not None
                                and mes.delai_premiere_mesure_s < CIBLE_PREMIERE_MESURE_S),
        },
        "reglages_saisis": 0,                # le parcours standard n'en demande aucun
        "reglages_usine_conserves": True,    # aucune écriture dans ce lot
        "mesures_disponibles": list(mes.mesures),
        "actions_restantes": ([mes.action] if mes.action else []) + restantes,
        "essais": list(mes.essais),
    }
