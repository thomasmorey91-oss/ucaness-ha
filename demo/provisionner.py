"""Mise en service automatique du Home Assistant de démonstration.

Lancé une fois après le premier démarrage (voir README) :
  1. création du compte administrateur (fin de l'accueil de Home Assistant) ;
  2. intégration Ucan branchée sur le simulateur (clé fictive, écriture autorisée) ;
  3. intégrations Workday (jours ouvrés français) et météo (met.no, weather.maison) ;
  4. compte « ucanpower » (utilisateur, sans droits d'administration) ;
  5. valeurs de départ du pilotage et du tarif ;
  6. historique de consommation importé depuis les mesures rejouées (7 jours), pour que le
     calcul de nuit dispose tout de suite de sa moyenne pondérée.

Variables d'environnement :
  HA_URL                 adresse de Home Assistant (défaut http://homeassistant:8123)
  DEMO_ADMIN_NOM         identifiant de l'administrateur (défaut admin)
  DEMO_ADMIN_MDP         son mot de passe (obligatoire)
  DEMO_INVITE_NOM        identifiant du compte invité (défaut ucanpower)
  DEMO_INVITE_MDP        son mot de passe (obligatoire)
  DEMO_INVITE_LANGUE     langue de son interface : zh-Hans (défaut), en ou fr
  SIMU_MESURES           fichier de mesures rejouées (facultatif, pour l'historique)

Rejouable : une étape déjà faite est sautée.
"""

from __future__ import annotations

import asyncio
import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import aiohttp

sys.path.insert(0, str(Path(__file__).resolve().parent))
from simulateur import donnees  # noqa: E402

HA = os.environ.get("HA_URL", "http://homeassistant:8123").rstrip("/")
CLIENT_ID = f"{HA}/"
TZ = ZoneInfo("Europe/Paris")


def env(nom: str, defaut: str | None = None) -> str:
    valeur = os.environ.get(nom, defaut)
    if not valeur:
        sys.exit(f"Variable {nom} manquante")
    return valeur


class Ha:
    def __init__(self, session: aiohttp.ClientSession) -> None:
        self.s = session
        self.jeton = ""
        self._ws: aiohttp.ClientWebSocketResponse | None = None
        self.n = 0

    @property
    def entetes(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self.jeton}"}

    async def attendre(self) -> None:
        for _ in range(120):
            try:
                async with self.s.get(f"{HA}/manifest.json") as r:
                    if r.status == 200:
                        return
            except aiohttp.ClientError:
                pass
            await asyncio.sleep(5)
        sys.exit("Home Assistant ne répond pas")

    async def jeton_par_code(self, code: str) -> None:
        async with self.s.post(f"{HA}/auth/token", data={
            "grant_type": "authorization_code", "code": code, "client_id": CLIENT_ID,
        }) as r:
            r.raise_for_status()
            self.jeton = (await r.json())["access_token"]

    async def connexion(self, nom: str, mdp: str) -> None:
        """Connexion par le flux d'identification (après l'accueil)."""
        async with self.s.post(f"{HA}/auth/login_flow", json={
            "client_id": CLIENT_ID, "handler": ["homeassistant", None], "redirect_uri": f"{HA}/?auth_callback=1",
        }) as r:
            flux = await r.json()
        async with self.s.post(f"{HA}/auth/login_flow/{flux['flow_id']}", json={
            "client_id": CLIENT_ID, "username": nom, "password": mdp,
        }) as r:
            res = await r.json()
        if res.get("type") != "create_entry":
            sys.exit(f"Connexion refusée pour {nom} : {res.get('errors')}")
        await self.jeton_par_code(res["result"])

    async def accueil(self, nom: str, mdp: str) -> None:
        async with self.s.get(f"{HA}/api/onboarding") as r:
            # Accueil terminé (après redémarrage) : la vue n'existe plus (404).
            etapes = {e["step"]: e["done"] for e in await r.json()} if r.status == 200 else {
                "user": True, "core_config": True, "analytics": True, "integration": True}
        if etapes.get("user"):
            print("Accueil déjà fait : connexion de l'administrateur")
            await self.connexion(nom, mdp)
        else:
            async with self.s.post(f"{HA}/api/onboarding/users", json={
                "client_id": CLIENT_ID, "name": nom.capitalize(), "username": nom,
                "password": mdp, "language": "fr",
            }) as r:
                r.raise_for_status()
                await self.jeton_par_code((await r.json())["auth_code"])
            print("Administrateur créé")
        for etape, corps in (("core_config", {}), ("analytics", {}),
                             ("integration", {"client_id": CLIENT_ID, "redirect_uri": f"{HA}/?auth_callback=1"})):
            if not etapes.get(etape):
                async with self.s.post(f"{HA}/api/onboarding/{etape}", json=corps, headers=self.entetes) as r:
                    if r.status not in (200, 403):
                        print(f"Accueil, étape {etape} : HTTP {r.status}")

    # ------------------------------------------------------------------ REST

    async def rest(self, methode: str, chemin: str, corps: dict | None = None):
        async with self.s.request(methode, f"{HA}{chemin}", json=corps, headers=self.entetes) as r:
            if r.status >= 400:
                raise RuntimeError(f"{methode} {chemin} : HTTP {r.status} {await r.text()}")
            return await r.json() if r.content_type == "application/json" else None

    async def entrees(self, domaine: str) -> list[dict]:
        return [e for e in await self.rest("GET", "/api/config/config_entries/entry") if e["domain"] == domaine]

    async def flux(self, domaine: str, etapes: list[dict]) -> dict:
        res = await self.rest("POST", "/api/config/config_entries/flow", {"handler": domaine})
        for donnees_etape in etapes:
            if res.get("type") != "form":
                break
            # Seuls les champs que le formulaire demande : un champ retiré d'une version de Home
            # Assistant à l'autre (ex. « name » de Workday en 2026.11) ne bloque pas la mise en service.
            champs = {c.get("name") for c in res.get("data_schema") or []}
            if champs:
                donnees_etape = {k: v for k, v in donnees_etape.items() if k in champs}
            res = await self.rest("POST", f"/api/config/config_entries/flow/{res['flow_id']}", donnees_etape)
        return res

    async def options(self, entry_id: str, etapes: list[dict]) -> dict:
        res = await self.rest("POST", "/api/config/config_entries/options/flow", {"handler": entry_id})
        for donnees_etape in etapes:
            if res.get("type") != "form":
                break
            res = await self.rest("POST", f"/api/config/config_entries/options/flow/{res['flow_id']}", donnees_etape)
        return res

    async def action(self, domaine: str, service: str, data: dict | None = None) -> None:
        await self.rest("POST", f"/api/services/{domaine}/{service}", data or {})

    # ------------------------------------------------------------------ websocket

    async def ws_ouvrir(self) -> None:
        self._ws = await self.s.ws_connect(f"{HA.replace('http', 'ws', 1)}/api/websocket")
        await self._ws.receive_json()
        await self._ws.send_json({"type": "auth", "access_token": self.jeton})
        rep = await self._ws.receive_json()
        if rep.get("type") != "auth_ok":
            sys.exit("Websocket refusé")

    async def ws(self, message: dict) -> dict:
        self.n += 1
        await self._ws.send_json({"id": self.n, **message})
        while True:
            rep = await self._ws.receive_json()
            if rep.get("id") == self.n and rep.get("type") == "result":
                if not rep.get("success"):
                    raise RuntimeError(f"{message['type']} : {rep.get('error')}")
                return rep.get("result")


async def integration_ucan(ha: Ha) -> None:
    if not await ha.entrees("ucaness"):
        res = await ha.flux("ucaness", [{"email": "demo@exemple.fr", "password": "demo", "device_code": "demo-uhome"}])
        if res.get("type") != "create_entry":
            sys.exit(f"Intégration Ucan non créée : {res}")
        print("Intégration Ucan créée")
    entree = (await ha.entrees("ucaness"))[0]
    res = await ha.options(entree["entry_id"], [{
        "scan_interval": 60, "app_key": "demo", "app_secret": "demo", "write_enabled": True,
        "configurer_mesure": False, "configurer_routage": False, "configurer_recharge": False,
        "configurer_boucles": True, "configurer_vehicule": False,
    }, {"demonstration": True}])  # électricité partagée : plateformes fictives
    print("Options Ucan :", res.get("type"))


async def integration_workday(ha: Ha) -> None:
    if await ha.entrees("workday"):
        return
    res = await ha.flux("workday", [
        {"name": "Workday Sensor", "country": "FR"},
        {"excludes": ["sat", "sun", "holiday"], "days_offset": 0,
         "workdays": ["mon", "tue", "wed", "thu", "fri"], "add_holidays": [], "remove_holidays": [],
         "language": "fr"},
    ])
    print("Workday :", res.get("type"), "" if res.get("type") == "create_entry" else res)


# Accès par le proxy (Caddy, et nginx devant lui sur un serveur partagé) : réglage http attendu.
HTTP_PROXY = {"use_x_forwarded_for": True, "trusted_proxies": ["172.30.0.0/24"],
              "ip_ban_enabled": True, "login_attempts_threshold": 5}


def _http_ok(conf: dict | None) -> bool:
    return bool(conf) and all(conf.get(k) == v for k, v in HTTP_PROXY.items())


async def demarrage_complet(ha: Ha) -> None:
    """Attendre que Home Assistant ait fini de démarrer (état « RUNNING ») : le réglage http ne
    peut être changé qu'à ce moment, et l'installateur vient parfois de le redémarrer."""
    for _ in range(120):
        try:
            if ha._ws is None or ha._ws.closed:
                await ha.ws_ouvrir()
            if (await ha.ws({"type": "get_config"})).get("state") == "RUNNING":
                return
        except Exception:
            ha._ws = None
        await asyncio.sleep(5)
    sys.exit("Home Assistant ne finit pas de démarrer")


async def config_http(ha: Ha) -> None:
    """Depuis Home Assistant 2026.11, le réglage http est stocké : la section http de
    configuration.yaml n'est reprise qu'une fois, comme essai annulé au bout de 5 minutes s'il
    n'est pas confirmé. Sans lui, toute requête passée par le proxy est refusée (HTTP 400).
    On installe le réglage si besoin (Home Assistant redémarre), puis on le confirme."""
    try:
        etat = await ha.ws({"type": "http/config"})
    except RuntimeError:
        return                                   # avant 2026.11 : configuration.yaml suffit
    await demarrage_complet(ha)
    etat = await ha.ws({"type": "http/config"})
    stable, attente = etat.get("stable"), etat.get("pending")
    if _http_ok(stable) and not attente:
        print("Accès par le proxy : déjà réglé")
        return
    if not (_http_ok(attente) and not attente.get("error") and etat.get("active_config_type") == "pending"):
        base = {k: v for k, v in (stable or etat.get("default") or {}).items()
                if k not in ("created_at", "error", "error_message")}
        rep = await ha.ws({"type": "http/config/configure", "config": {**base, **HTTP_PROXY}})
        if rep.get("restart"):
            print("Accès par le proxy : réglage installé, redémarrage de Home Assistant")
            await ha._ws.close()
            await asyncio.sleep(20)
            await ha.attendre()
            await demarrage_complet(ha)
    await ha.ws({"type": "http/config/promote"})
    print("Accès par le proxy : réglage confirmé")


async def nom_workday(ha: Ha) -> None:
    """Le pilotage lit binary_sensor.workday_sensor. Depuis Home Assistant 2026.11, l'entité prend
    le nom de l'entrée (« Workday Sensor FR ») : on lui redonne l'identifiant attendu."""
    registre = await ha.ws({"type": "config/entity_registry/list"})
    workday = [e for e in registre if e.get("platform") == "workday" and e["entity_id"].startswith("binary_sensor.")]
    if not workday or any(e["entity_id"] == "binary_sensor.workday_sensor" for e in workday):
        return
    await ha.ws({"type": "config/entity_registry/update", "entity_id": workday[0]["entity_id"],
                 "new_entity_id": "binary_sensor.workday_sensor"})
    print(f"Workday : {workday[0]['entity_id']} renommé en binary_sensor.workday_sensor")


async def meteo(ha: Ha) -> None:
    """Météo (met.no) au lieu de la démonstration, renommée weather.maison pour les animations du ciel."""
    if not await ha.entrees("met"):
        # Avant 2026.11 : name, latitude, longitude ; depuis : location {latitude, longitude}.
        # Le formulaire ne reçoit que les champs qu'il demande (Ha.flux).
        res = await ha.flux("met", [{"name": "Maison", "latitude": 45.764, "longitude": 4.8357, "elevation": 170,
                                     "location": {"latitude": 45.764, "longitude": 4.8357}}])
        print("Météo :", res.get("type"), "" if res.get("type") == "create_entry" else res)
        await asyncio.sleep(5)
    meteo_ = None
    for _ in range(12):  # l'entité n'apparaît qu'après la première prévision reçue
        registre = await ha.ws({"type": "config/entity_registry/list"})
        meteo_ = next((e for e in registre if e["platform"] == "met" and e["entity_id"].startswith("weather.")), None)
        if meteo_:
            break
        await asyncio.sleep(5)
    if not meteo_:
        print("Météo : aucune prévision reçue (accès à api.met.no ?) ; weather.maison absente")
    if meteo_ and meteo_["entity_id"] != "weather.maison":
        await ha.ws({"type": "config/entity_registry/update", "entity_id": meteo_["entity_id"],
                     "new_entity_id": "weather.maison"})
        print(f"{meteo_['entity_id']} renommée weather.maison")


async def compte_invite(ha: Ha, nom: str, mdp: str) -> None:
    utilisateurs = await ha.ws({"type": "config/auth/list"})
    if any(nom in [c.get("username") for c in u.get("credentials", []) if isinstance(c, dict)]
           or u.get("name", "").lower() == nom for u in utilisateurs):
        print(f"Compte {nom} déjà présent")
        return
    u = await ha.ws({"type": "config/auth/create", "name": "UCanPower", "group_ids": ["system-users"],
                     "local_only": False})
    await ha.ws({"type": "config/auth_provider/homeassistant/create", "user_id": u["user"]["id"],
                 "username": nom, "password": mdp})
    print(f"Compte {nom} créé (utilisateur, sans administration)")


async def langue_invite(nom: str, mdp: str, langue: str) -> None:
    """Langue de l'interface du compte invité (cartes Ucan et Home Assistant)."""
    async with aiohttp.ClientSession() as session:
        invite = Ha(session)
        await invite.connexion(nom, mdp)
        await invite.ws_ouvrir()
        await invite.ws({"type": "frontend/set_user_data", "key": "language", "value": {
            "language": langue, "number_format": "language", "time_format": "language",
            "date_format": "language", "first_weekday": "language", "time_zone": "local"}})
        # Tableau ouvert par défaut : celui de la même langue.
        tableau = {"en": "ucan-demo-en", "zh-Hans": "ucan-demo-zh"}.get(langue, "ucan-demo")
        await invite.ws({"type": "frontend/set_user_data", "key": "core", "value": {"default_panel": tableau}})
        await invite._ws.close()
    print(f"Compte {nom} : interface en {langue}, ouverture sur {tableau}")


async def figeur(ha: Ha) -> None:
    """Jeton du figeur (états des appareils figés) et 7 jours d'historique de ces appareils."""
    dossier = Path(os.environ.get("DEMO_DONNEES", "/data"))
    fige = dossier / "fige.json"
    if not fige.exists():
        return
    jeton = dossier / "jeton"
    if not jeton.exists():
        cle = await ha.ws({"type": "auth/long_lived_access_token", "client_name": "Figeur de la démonstration",
                           "lifespan": 3650})
        jeton.write_text(cle)
        jeton.chmod(0o600)
        print("Jeton du figeur créé")
    stats = json.loads(fige.read_text(encoding="utf-8")).get("stats", {})
    for eid, s in stats.items():
        lignes = [{"start": datetime.fromtimestamp(l["start"], TZ).isoformat(), "mean": l["mean"],
                   "min": l["min"], "max": l["max"]} for l in s["lignes"]]
        await ha.ws({"type": "recorder/import_statistics", "metadata": {
            "statistic_id": eid, "source": "recorder", "name": None, "unit_of_measurement": s.get("unite"),
            "has_mean": True, "mean_type": 1, "has_sum": False, "unit_class": "power" if s.get("unite") == "W" else None,
        }, "stats": lignes})
    print(f"Appareils figés : {len(stats)} historiques importés")


async def historique(ha: Ha) -> None:
    """7 jours de puissance moyenne horaire de la maison et des MPPT, tirés des mesures rejouées."""
    chemin = os.environ.get("SIMU_MESURES", "")
    series = donnees.charger(Path(chemin)) if chemin and Path(chemin).exists() else donnees.fictives(TZ)
    fin = datetime.now(TZ).replace(minute=0, second=0, microsecond=0)
    debut = fin - timedelta(days=7)
    for entite, indice, nom in (("sensor.uhome_puissance_maison", 0, "Puissance maison"),
                                ("sensor.uhome_puissance_mppt_1", 1, "Puissance MPPT 1"),
                                ("sensor.uhome_puissance_mppt_2", 2, "Puissance MPPT 2")):
        stats = []
        t = debut
        while t < fin:
            valeurs = [series.puissances(t + timedelta(minutes=m))[indice] for m in range(0, 60, 5)]
            stats.append({"start": t.isoformat(), "mean": sum(valeurs) / len(valeurs),
                          "min": min(valeurs), "max": max(valeurs)})
            t += timedelta(hours=1)
        await ha.ws({"type": "recorder/import_statistics", "metadata": {
            "statistic_id": entite, "source": "recorder", "name": nom, "unit_of_measurement": "W",
            "has_mean": True, "mean_type": 1, "has_sum": False, "unit_class": "power",
        }, "stats": stats})
    print("Historique de 7 jours importé")


async def main() -> None:
    admin, admin_mdp = env("DEMO_ADMIN_NOM", "admin"), env("DEMO_ADMIN_MDP")
    invite, invite_mdp = env("DEMO_INVITE_NOM", "ucanpower"), env("DEMO_INVITE_MDP")
    async with aiohttp.ClientSession() as session:
        ha = Ha(session)
        await ha.attendre()
        await ha.accueil(admin, admin_mdp)
        await integration_ucan(ha)
        await integration_workday(ha)
        await ha.ws_ouvrir()
        await config_http(ha)
        await nom_workday(ha)
        await compte_invite(ha, invite, invite_mdp)
        await meteo(ha)
        await asyncio.sleep(5)
        await ha.action("script", "demo_valeurs_de_depart")
        await historique(ha)
        await figeur(ha)
        await ha._ws.close()
    await langue_invite(invite, invite_mdp, os.environ.get("DEMO_INVITE_LANGUE", "zh-Hans"))
    print("Démonstration prête.")


if __name__ == "__main__":
    asyncio.run(main())
