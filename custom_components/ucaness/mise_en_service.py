"""Mise en service installateur (lot 0 bis) : détection, rattachement, première remontée, rapport.

Python pur, sans Home Assistant ni réseau : le module reçoit les réponses de
/api/v1/device/list et /api/v1/device/status lues par l'app, et rend l'état des chantiers.
L'app (ou l'intégration) fait les appels et la persistance (`vers_dict()` / `depuis_dict()`).

Parcours retenu par Thomas le 29/11/2026 : **Ucan repère seul l'appareil**. L'installateur scanne
le numéro de série dans l'application UCANESS (seul scan du parcours) ; dans Ucan, il ouvre le
chantier et touche « Mettre en service ». Dès qu'un nouvel appareil apparaît dans device/list,
Ucan le rattache au chantier s'il n'y a pas d'ambiguïté, sinon il propose les candidats.

Ce que le module NE fait PAS :
- il n'associe rien au compte : c'est le parcours UCANESS ; Ucan constate son résultat ;
- il n'écrit aucun réglage : l'UHome garde ses paramètres d'usine.

Quatre étapes confirmées l'une après l'autre (un statut chacune) :
    DETECTE           l'appareil est apparu dans device/list du compte installateur
    RATTACHE          il est rattaché au chantier
    EN_LIGNE          device/status répond sans perte de communication
    PREMIERES_MESURES appareil en ligne et mesures de moins de 5 min : mise en service de base close

Hypothèses à qualifier sur l'appareil (docs/api-ucanpower.md § Mise en service) :
- numéro de série : CONFIRMÉ le 29/11/2026, le QR porte le numéro seul (forme « REW… ») ;
- champ de device/list qui porte ce numéro : CONFIRMÉ le 29/11/2026, `device_sn` ;
- champ de device/status qui porte l'heure des mesures : CONFIRMÉ le 29/11/2026, `timestamp`
  (secondes Unix) ;
- en ligne : CONFIRMÉ le 29/11/2026, `is_online` dans device/status. `work_state` suit le codage
  du portail (2 = « PV on grid », fonctionnement normal), pas celui de la documentation : il
  n'est plus utilisé pour décider.
"""
from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any, Iterable
from urllib.parse import parse_qs, urlparse

VERSION_STOCKAGE = 2

# ------------------------------------------------------------------------ étapes et blocages
DETECTE = "detecte"
RATTACHE = "rattache"
EN_LIGNE = "en_ligne"
PREMIERES_MESURES = "premieres_mesures"
ETAPES = (DETECTE, RATTACHE, EN_LIGNE, PREMIERES_MESURES)

TITRES = {
    DETECTE: "Appareil détecté",
    RATTACHE: "Rattaché au chantier",
    EN_LIGNE: "UHome en ligne",
    PREMIERES_MESURES: "Premières mesures reçues",
}

# Blocages : la mise en service attend une action. Aucun ne crée de rattachement en double.
ATTENTE_APPAREIL = "attente_appareil"         # aucun nouvel appareil dans le compte pour l'instant
APPAREIL_A_CHOISIR = "appareil_a_choisir"     # plusieurs nouveaux appareils : choix demandé
NUMERO_INVALIDE = "numero_invalide"           # numéro saisi illisible ou absent du compte
DROITS_INSUFFISANTS = "droits_insuffisants"
DEJA_ASSOCIE = "deja_associe"
HORS_LIGNE = "hors_ligne"                     # rattaché, toujours sans communication
ALARME = "alarme"                             # en ligne, alarme ou défaut signalé
FRAICHEUR_INCONNUE = "fraicheur_inconnue"     # en ligne, horodatage des mesures absent
MESURES_ANCIENNES = "mesures_anciennes"       # en ligne, mesures de plus de 5 min

# Textes destinés à l'installateur : une action, pas de jargon d'API.
ACTIONS = {
    ATTENTE_APPAREIL: (
        "Ajoutez l'UHome dans l'application UCANESS : « + », puis « Ajouter un appareil » "
        "(« Configuration réseau » d'abord si le dongle n'est pas encore sur le Wi-Fi). "
        "Ucan la repère seul ensuite."
    ),
    APPAREIL_A_CHOISIR: "Plusieurs nouveaux appareils sont apparus. Choisissez celui de ce chantier (numéro de série sur l'étiquette).",
    NUMERO_INVALIDE: "Numéro de série introuvable dans votre compte. Vérifiez-le, ou terminez d'abord l'ajout dans l'application UCANESS.",
    DROITS_INSUFFISANTS: "Ce chantier ne vous est pas attribué. Demandez l'accès au responsable du parc.",
    DEJA_ASSOCIE: "Cet appareil est déjà rattaché à un autre chantier.",
    HORS_LIGNE: "L'UHome ne communique pas encore. Vérifiez qu'elle est sous tension et que le dongle capte le Wi-Fi.",
    ALARME: "L'UHome remonte une alarme ou un défaut. Consultez son écran avant de clore le chantier.",
    FRAICHEUR_INCONNUE: "Mesures reçues sans heure de relevé. Confirmation au prochain relevé.",
    MESURES_ANCIENNES: "Les dernières mesures ont plus de 5 minutes. Connexion en cours.",
}

# work_state de /api/v1/device/status : relevé le 29/11/2026 sur une UHome 6K en fonctionnement
# normal, il vaut 2 (« PV on grid » au portail), alors que la documentation de l'API tierce donne
# 2 = défaut. Il ne sert donc plus à décider : l'état en ligne vient de `is_online`, une alarme
# d'un champ `alarm_status` s'il apparaît. work_state reste publié pour information.

# Seuils par défaut (critères chiffrés du plan d'intégration ; réglables, voir criteres.py).
FRAICHEUR_MAX_S = 300           # première mesure : données de moins de 5 min
DELAI_HORS_LIGNE_S = 300        # au-delà, l'action « hors ligne » est affichée
FENETRE_DETECTION_S = 1800      # un appareil apparu jusqu'à 30 min avant « Mettre en service » compte
CIBLE_GESTES = 3                # gestes faits dans Ucan seul (décision du 29/11/2026)
CIBLE_PREMIERE_MESURE_S = 300

# `sn` : le portail range dans device_info.sn le numéro de série (forme « REW… ») que l'application
# UCANESS affiche et fait scanner (constat du 29/11/2026). Le premier champ présent sert de clé.
CHAMPS_IDENTIFIANT = ("device_sn", "sn", "wifi_sn", "dongle_sn", "collector_sn", "dev_sn", "code", "device_id")
CHAMPS_HORODATAGE = ("timestamp", "update_time", "last_update_time", "report_time", "data_time", "time")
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


def lire_numero(texte: str | None) -> str | None:
    """Numéro de série saisi ou lu, ou None s'il est illisible.

    Forme réelle (constatée le 29/11/2026) : le numéro seul (« REW… »). Par tolérance : une URL
    portant sn, id, code ou device_id, ou un texte « SN:…;… ».
    """
    texte = (texte or "").strip()
    if not texte:
        return None
    if "://" in texte:
        url = urlparse(texte)
        params = parse_qs(url.query)
        for cle in ("sn", "id", "code", "device_id"):
            if params.get(cle) and _ID_NU.match(params[cle][0].strip()):
                return params[cle][0].strip()
        dernier = url.path.rstrip("/").rsplit("/", 1)[-1]
        return dernier if _ID_NU.match(dernier) else None
    for morceau in re.split(r"[;,\n]", texte):
        if ":" in morceau or "=" in morceau:
            cle, _, valeur = re.split(r"([:=])", morceau, maxsplit=1)
            if cle.strip().lower() in ("sn", "id", "code", "device_id") and _ID_NU.match(valeur.strip()):
                return valeur.strip()
    return texte if _ID_NU.match(texte) else None


def masquer(identifiant: str | None) -> str:
    """Référence affichable dans un rapport ou un journal : 4 derniers caractères seulement."""
    texte = str(identifiant or "")
    return f"••••{texte[-4:].upper()}" if len(texte) > 4 else "••••"


def identifiant(appareil: dict[str, Any]) -> str | None:
    """Numéro de série de l'appareil (premier champ présent de CHAMPS_IDENTIFIANT)."""
    for champ in CHAMPS_IDENTIFIANT:
        if appareil.get(champ) not in (None, ""):
            return str(appareil[champ])
    return None


def correspond(numero: str, appareil: dict[str, Any]) -> bool:
    cible = normaliser(numero)
    return any(appareil.get(c) not in (None, "") and normaliser(appareil[c]) == cible for c in CHAMPS_IDENTIFIANT)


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
        try:
            float(statut.get(champ))
        except (TypeError, ValueError):
            continue
        if libelle not in libelles:
            libelles.append(libelle)
    return libelles


@dataclass(frozen=True)
class Remontee:
    """Lecture d'un device/status : ce qu'elle permet de confirmer."""
    en_ligne: bool
    valide: bool                  # en ligne et mesures fraîches : première mesure confirmée
    blocage: str | None
    horodatage: float | None
    mesures: tuple[str, ...]


def evaluer_remontee(statut: dict[str, Any] | None, maintenant: float,
                     fraicheur_max_s: float = FRAICHEUR_MAX_S) -> Remontee:
    if not statut:
        return Remontee(False, False, HORS_LIGNE, None, ())
    heure = _horodatage(statut)
    mesures = tuple(mesures_disponibles(statut))
    en_ligne = statut.get("is_online")
    if not isinstance(en_ligne, bool):
        en_ligne = statut.get("work_state") is not None      # repli : un état remonté vaut présence
    if not en_ligne:
        return Remontee(False, False, HORS_LIGNE, heure, mesures)
    if statut.get("alarm_status") not in (None, 0, "0", False, ""):
        return Remontee(True, False, ALARME, heure, mesures)
    if heure is None:
        return Remontee(True, False, FRAICHEUR_INCONNUE, None, mesures)
    if maintenant - heure > fraicheur_max_s:
        return Remontee(True, False, MESURES_ANCIENNES, heure, mesures)
    return Remontee(True, True, None, heure, mesures)


CHAMPS_SENSIBLES = frozenset(CHAMPS_IDENTIFIANT) | {"mac", "ssid", "wifi_ssid", "wifi_name", "ip", "user_id", "email", "token"}


def masquer_identifiants(valeur: Any) -> Any:
    """Copie d'une réponse de l'API où chaque identifiant est masqué (diagnostic partageable)."""
    if isinstance(valeur, dict):
        return {k: (masquer(v) if k.lower() in CHAMPS_SENSIBLES and v not in (None, "")
                    else masquer_identifiants(v)) for k, v in valeur.items()}
    if isinstance(valeur, list):
        return [masquer_identifiants(v) for v in valeur]
    return valeur


def diagnostic_work_state(statut_api: dict[str, Any] | None, statut_portail: dict[str, Any] | None,
                          maintenant: float) -> dict[str, Any]:
    """Compare work_state de l'API tierce et du portail, au même moment, sans rien écrire.

    Sert à trancher l'encodage : la documentation de l'API tierce donne 2 = défaut, le portail
    renvoie 2 avec « PV on grid » (fonctionnement normal).
    """
    statut_api = statut_api or {}
    statut_portail = statut_portail or {}
    lecture = evaluer_remontee(statut_api, maintenant)
    heure = _horodatage(statut_api)
    api, portail = statut_api.get("work_state"), statut_portail.get("work_state")
    if api is None:
        conclusion = "work_state absent de l'API tierce : encodage impossible à vérifier"
    elif str(api) == str(portail):
        conclusion = ("même valeur que le portail : l'API tierce suit probablement l'encodage du portail "
                      f"(libellé portail « {statut_portail.get('work_state_str')} »)")
    else:
        conclusion = "valeur différente du portail : encodages distincts, à comparer sur plusieurs relevés"
    return {
        "work_state_api_tierce": api,
        "work_state_portail": portail,
        "libelle_portail": statut_portail.get("work_state_str"),
        "conclusion": conclusion,
        "lecture_selon_la_documentation": {
            "en_ligne": lecture.en_ligne, "premiere_mesure_valide": lecture.valide, "blocage": lecture.blocage,
        },
        "champ_horodatage": next((c for c in CHAMPS_HORODATAGE if statut_api.get(c) not in (None, "")), None),
        "age_mesures_s": None if heure is None else round(maintenant - heure),
        "mesures_reconnues": list(lecture.mesures),
        "champs_recus": sorted(statut_api),
    }


# ------------------------------------------------------------------------ données
@dataclass
class Site:
    id: str
    nom: str
    installateurs: list[str] = field(default_factory=list)


@dataclass
class Attente:
    """Chantier sur lequel l'installateur a touché « Mettre en service », sans appareil rattaché."""
    site_id: str
    installateur: str
    depuis: float
    blocage: str = ATTENTE_APPAREIL
    candidats: list[str] = field(default_factory=list)   # numéros de série (APPAREIL_A_CHOISIR)
    gestes: int = 1

    @property
    def action(self) -> str | None:
        return ACTIONS.get(self.blocage)


@dataclass
class MiseEnService:
    """Un appareil sur un chantier. Une seule par appareil : c'est la clé du rattachement."""
    numero: str                                    # numéro de série complet, jamais affiché tel quel
    site_id: str
    installateur: str
    etape: str = RATTACHE
    horodatages: dict[str, float] = field(default_factory=dict)   # étape -> heure de confirmation
    blocage: str | None = None
    device_id: str | None = None
    modele: str | None = None
    mesures: list[str] = field(default_factory=list)
    gestes: int = 1
    automatique: bool = True                       # rattaché sans choix de l'installateur
    essais: list[dict[str, Any]] = field(default_factory=list)   # enrichi par les lots suivants

    @property
    def reference(self) -> str:
        return masquer(self.numero)

    @property
    def terminee(self) -> bool:
        return self.etape == PREMIERES_MESURES

    @property
    def delai_premiere_mesure_s(self) -> float | None:
        """Depuis l'apparition dans le compte (le scan UCANESS n'est pas observable par Ucan)."""
        debut, fin = self.horodatages.get(DETECTE), self.horodatages.get(PREMIERES_MESURES)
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
    attente: Attente | None = None
    site_existant: str | None = None               # DEJA_ASSOCIE : seulement si accessible

    @property
    def action(self) -> str | None:
        return ACTIONS.get(self.blocage) if self.blocage else None


# ------------------------------------------------------------------------ registre
class Registre:
    """Chantiers, appareils vus et mises en service, pour un compte installateur.

    Les appels sont idempotents : un double appui, une relance ou une reprise après fermeture
    rendent l'état existant. L'appelant sérialise les appels sur un même registre (verrou).
    """

    def __init__(self, sites: Iterable[Site] = ()) -> None:
        self.sites: dict[str, Site] = {s.id: s for s in sites}
        self.mises_en_service: dict[str, MiseEnService] = {}   # numéro normalisé -> mise en service
        self.attentes: dict[str, Attente] = {}                  # site -> attente
        # numéro normalisé -> première fois vu dans device/list (None : déjà là au premier relevé)
        self.vus: dict[str, float | None] = {}
        self.initialise = False

    # -------------------------------------------------------------- droits
    def _autorise(self, installateur: str, site_id: str | None) -> bool:
        site = self.sites.get(site_id or "")
        return site is not None and installateur in site.installateurs

    def _rattache(self, numero: str) -> MiseEnService | None:
        return self.mises_en_service.get(normaliser(numero))

    # -------------------------------------------------------------- gestes
    def mettre_en_service(self, site_id: str, installateur: str, maintenant: float) -> Resultat:
        """Geste 1, depuis la fiche du chantier. Aucun scan dans Ucan."""
        if not self._autorise(installateur, site_id):
            return Resultat(DROITS_INSUFFISANTS)
        existante = next((m for m in self.mises_en_service.values() if m.site_id == site_id), None)
        if existante is not None:
            return Resultat(existante.blocage, existante)
        attente = self.attentes.get(site_id)
        if attente is None:
            attente = self.attentes[site_id] = Attente(site_id, installateur, maintenant)
        return Resultat(attente.blocage, attente=attente)

    def choisir(self, site_id: str, texte_numero: str | None, installateur: str,
                maintenant: float, appareils: Iterable[dict[str, Any]] = ()) -> Resultat:
        """Geste 2, seulement si le rattachement est ambigu : touche d'un candidat ou saisie du numéro."""
        if not self._autorise(installateur, site_id):
            return Resultat(DROITS_INSUFFISANTS)
        numero = lire_numero(texte_numero)
        if numero is None:
            return Resultat(NUMERO_INVALIDE, attente=self.attentes.get(site_id))
        existante = self._rattache(numero)
        if existante is not None:
            if existante.site_id == site_id:
                return Resultat(existante.blocage, existante)
            accessible = self._autorise(installateur, existante.site_id)
            return Resultat(DEJA_ASSOCIE, existante if accessible else None,
                            site_existant=existante.site_id if accessible else None)
        appareil = next((a for a in appareils if isinstance(a, dict) and correspond(numero, a)), None)
        if appareil is None and normaliser(numero) not in self.vus:
            return Resultat(NUMERO_INVALIDE, attente=self.attentes.get(site_id))
        attente = self.attentes.get(site_id)
        mes = self._creer(identifiant(appareil) if appareil else numero, site_id, installateur, maintenant,
                          appareil, automatique=False, gestes=(attente.gestes if attente else 0) + 1)
        return Resultat(mes.blocage, mes)

    def reprendre(self, installateur: str) -> list[str]:
        """Chantiers à reprendre (identifiants de site) : en attente d'appareil ou non clos."""
        sites = [a.site_id for a in self.attentes.values() if self._autorise(installateur, a.site_id)]
        sites += [m.site_id for m in self.mises_en_service.values()
                  if not m.terminee and self._autorise(installateur, m.site_id)]
        return sorted(set(sites))

    def _creer(self, numero: str, site_id: str, installateur: str, maintenant: float,
               appareil: dict[str, Any] | None, automatique: bool, gestes: int) -> MiseEnService:
        mes = MiseEnService(numero=numero, site_id=site_id, installateur=installateur,
                            gestes=gestes, automatique=automatique)
        vu = self.vus.get(normaliser(numero))
        mes.horodatages[DETECTE] = vu if vu is not None else maintenant
        mes.horodatages[RATTACHE] = maintenant
        if appareil:
            mes.device_id = str(appareil.get("device_id") or "") or None
            mes.modele = appareil.get("inverter_model")
        self.mises_en_service[normaliser(numero)] = mes
        self.attentes.pop(site_id, None)
        return mes

    # -------------------------------------------------------------- observation
    def observer(self, appareils: Iterable[dict[str, Any]], statuts: dict[str, dict[str, Any]],
                 maintenant: float, fraicheur_max_s: float = FRAICHEUR_MAX_S,
                 delai_hors_ligne_s: float = DELAI_HORS_LIGNE_S,
                 fenetre_detection_s: float = FENETRE_DETECTION_S) -> list[str]:
        """Repère les nouveaux appareils, les rattache, puis fait avancer les mises en service.

        `statuts` : device_id -> réponse de /api/v1/device/status. Renvoie les sites qui ont changé.
        Au tout premier relevé, les appareils déjà présents ne sont pas « nouveaux » (ils restent
        rattachables par choix explicite).
        """
        appareils = [a for a in (appareils or ()) if isinstance(a, dict) and identifiant(a)]
        changes: set[str] = set()
        for a in appareils:
            cle = normaliser(identifiant(a))
            if cle not in self.vus:
                self.vus[cle] = maintenant if self.initialise else None
        self.initialise = True

        # 1. Rattachement des nouveaux appareils aux chantiers en attente.
        libres = [a for a in appareils if self._rattache(identifiant(a)) is None]
        for attente in sorted(self.attentes.values(), key=lambda x: x.depuis):
            nouveaux = [a for a in libres
                        if (self.vus[normaliser(identifiant(a))] or -1) >= attente.depuis - fenetre_detection_s]
            avant = (attente.blocage, list(attente.candidats))
            # Ambiguïté : plusieurs nouveaux appareils, ou plusieurs chantiers en attente qui
            # pourraient prétendre au même appareil.
            autres = [x for x in self.attentes.values() if x is not attente and x.installateur == attente.installateur]
            if len(nouveaux) == 1 and not autres:
                a = nouveaux[0]
                self._creer(identifiant(a), attente.site_id, attente.installateur, maintenant, a,
                            automatique=True, gestes=attente.gestes)
                libres.remove(a)
                changes.add(attente.site_id)
                continue
            if nouveaux:
                attente.blocage = APPAREIL_A_CHOISIR
                attente.candidats = [identifiant(a) for a in nouveaux]
            else:
                attente.blocage, attente.candidats = ATTENTE_APPAREIL, []
            if (attente.blocage, attente.candidats) != avant:
                changes.add(attente.site_id)

        # 2. Avancement des mises en service rattachées.
        par_numero = {normaliser(identifiant(a)): a for a in appareils}
        for cle, mes in self.mises_en_service.items():
            if mes.terminee:
                continue
            avant = (mes.etape, mes.blocage, tuple(mes.mesures))
            appareil = par_numero.get(cle)
            if appareil is not None:
                mes.device_id = str(appareil.get("device_id") or mes.device_id or "") or None
                mes.modele = appareil.get("inverter_model") or mes.modele
            remontee = evaluer_remontee(statuts.get(mes.device_id or ""), maintenant, fraicheur_max_s)
            if remontee.mesures:
                mes.mesures = list(remontee.mesures)
            if remontee.en_ligne:
                mes._confirmer(EN_LIGNE, maintenant)
            if remontee.valide:
                mes._confirmer(PREMIERES_MESURES, maintenant)
                mes.blocage = None
            elif remontee.blocage == HORS_LIGNE:
                attente_s = maintenant - mes.horodatages.get(RATTACHE, maintenant)
                mes.blocage = HORS_LIGNE if attente_s >= delai_hors_ligne_s else None   # « connexion en cours »
            else:
                mes.blocage = remontee.blocage
            if (mes.etape, mes.blocage, tuple(mes.mesures)) != avant:
                changes.add(mes.site_id)
        return sorted(changes)

    # -------------------------------------------------------------- persistance
    def vers_dict(self) -> dict[str, Any]:
        return {
            "version": VERSION_STOCKAGE,
            "sites": [asdict(s) for s in self.sites.values()],
            "mises_en_service": [asdict(m) for m in self.mises_en_service.values()],
            "attentes": [asdict(a) for a in self.attentes.values()],
            "vus": dict(self.vus),
            "initialise": self.initialise,
        }

    @classmethod
    def depuis_dict(cls, donnees: dict[str, Any] | None) -> "Registre":
        """Relit un registre enregistré ; migre les versions antérieures sans ressaisie."""
        donnees = migrer(donnees or {})
        registre = cls(Site(**s) for s in donnees.get("sites", []))
        for brut in donnees.get("mises_en_service", []):
            mes = MiseEnService(**{k: v for k, v in brut.items() if k in MiseEnService.__dataclass_fields__})
            registre.mises_en_service[normaliser(mes.numero)] = mes
        for brut in donnees.get("attentes", []):
            attente = Attente(**{k: v for k, v in brut.items() if k in Attente.__dataclass_fields__})
            registre.attentes[attente.site_id] = attente
        registre.vus = dict(donnees.get("vus", {}))
        registre.initialise = bool(donnees.get("initialise", False))
        return registre


def migrer(donnees: dict[str, Any]) -> dict[str, Any]:
    """Migration du stockage.

    Version 1 (parcours par scan dans Ucan, jamais déployé) : clé `dongle`, étapes scan_reconnu
    et associe. Reprise en version 2 : `dongle` devient `numero`, scan_reconnu devient detecte,
    associe devient rattache.
    """
    version = donnees.get("version", VERSION_STOCKAGE)
    if version > VERSION_STOCKAGE:
        raise ValueError(f"Stockage de mise en service en version {version}, plus récente que le module")
    if version == 1:
        renomme = {"scan_reconnu": DETECTE, "associe": RATTACHE}
        mises = []
        for m in donnees.get("mises_en_service", []):
            if not m.get("site_id"):
                continue                      # rattachement jamais confirmé : rien à reprendre
            m = {**m, "numero": m.get("numero") or m.get("dongle")}
            m["etape"] = renomme.get(m.get("etape"), m.get("etape"))
            m["horodatages"] = {renomme.get(k, k): v for k, v in (m.get("horodatages") or {}).items()}
            m.setdefault("automatique", False)
            mises.append(m)
        donnees = {**donnees, "mises_en_service": mises, "attentes": [], "vus": {}, "initialise": False}
    return {**donnees, "version": VERSION_STOCKAGE}


# ------------------------------------------------------------------------ rapport
def rapport(mes: MiseEnService, site: Site | None = None) -> dict[str, Any]:
    """Rapport de mise en service de base. Finalisé seulement à la première remontée confirmée.

    Le numéro de série et l'identifiant de l'appareil n'y figurent que masqués.
    """
    def heure(cle: str) -> str | None:
        t = mes.horodatages.get(cle)
        return None if t is None else datetime.fromtimestamp(t, timezone.utc).isoformat(timespec="seconds")

    restantes = [] if mes.terminee else [TITRES[e] for e in ETAPES[ETAPES.index(mes.etape) + 1:]]
    return {
        "finalise": mes.terminee,
        "site": None if site is None else {"id": site.id, "nom": site.nom},
        "numero_de_serie": mes.reference,
        "appareil": masquer(mes.device_id) if mes.device_id else None,
        "modele": mes.modele,
        "rattachement": "automatique" if mes.automatique else "choisi par l'installateur",
        "etape": mes.etape,
        "etapes": [{"cle": e, "titre": TITRES[e], "confirmee_le": heure(e)} for e in ETAPES],
        "detecte_le": heure(DETECTE),
        "premiere_mesure_le": heure(PREMIERES_MESURES),
        "delai_premiere_mesure_s": mes.delai_premiere_mesure_s,
        "gestes_ucan": mes.gestes,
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
