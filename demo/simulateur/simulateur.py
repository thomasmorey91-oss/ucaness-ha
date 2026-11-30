"""Simulateur d'UHome pour la démonstration d'Ucan.

Imite les chemins du portail et de l'API tierce que l'intégration appelle, avec un modèle de
batterie qui réagit au mode et aux plages de charge écrits par Ucan. Les puissances de la maison
et du solaire sont rejouées depuis des mesures exportées (ou un profil fictif).

Aucune connexion vers l'extérieur : le simulateur ne parle qu'à Home Assistant, sur le réseau
interne de la démonstration. Il ne connaît aucun identifiant réel.

Chemins de pilotage de la démonstration (réseau interne seulement) :
    GET  /demo/etat          état du modèle (JSON)
    GET  /demo/prevision     prévision solaire horaire d'aujourd'hui et de demain
    POST /demo/reinitialiser SOC, réglages et défauts remis à l'état de départ
    POST /demo/defaut        {"type": "batterie" | "temperature" | "liaison" | "champ" | "aucun"}

Lancement : python -m simulateur (variables SIMU_* : voir Config).
"""

from __future__ import annotations

import asyncio
import hashlib
import hmac
import json
import logging
import os
import random
import secrets
import time
from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from aiohttp import web

from . import donnees, figeur

_LOGGER = logging.getLogger("simulateur")

MODES = {0: "Match Load Mode", 1: "Peak Fill Mode"}
FENETRES_CHARGE = ((44, 45), (48, 49), (52, 53))
FENETRES_DECHARGE = ((46, 47), (50, 51), (54, 55))
CLES = {1: "work_mode"}
for _n, (_d, _f) in enumerate(FENETRES_CHARGE, start=1):
    CLES[_d], CLES[_f] = f"charge_time{_n}_start", f"charge_time{_n}_end"
for _n, (_d, _f) in enumerate(FENETRES_DECHARGE, start=1):
    CLES[_d], CLES[_f] = f"discharge_time{_n}_star", f"discharge_time{_n}_end"


@dataclass
class Config:
    """Réglages du simulateur (variables d'environnement SIMU_*)."""

    port: int = 8099
    fuseau: str = "Europe/Paris"
    mesures: str = ""               # fichier JSON de mesures ; vide : profil fictif
    etat: str = "/data/etat.json"   # état persistant (SOC, compteurs, réglages)
    capacite_wh: float = 15360.0    # 3 modules de 5,12 kWh
    plancher_pct: float = 10.0      # 100 − DOD
    rendement: float = 0.95         # un sens
    charge_max_w: float = 5100.0    # 100 A
    charge_reseau_w: float = 3550.0 # observé en plage de charge
    decharge_max_w: float = 3600.0  # 60 % de 6 kW
    soc_depart_pct: float = 50.0
    recharge_plancher: bool = True  # recharge automatique au plancher observée sur l'UHome 6K
    taux_5019: float = 0.0          # part des écritures qui répondent 5019 (appliquées quand même)
    app_secret: str = ""            # vide : signature non vérifiée
    modele: str = "mr"
    code: str = "demo-uhome"

    @classmethod
    def depuis_env(cls) -> "Config":
        cfg = cls()
        for nom, valeur in vars(cls()).items():
            brut = os.environ.get(f"SIMU_{nom.upper()}")
            if brut is None:
                continue
            if isinstance(valeur, bool):
                setattr(cfg, nom, brut.strip().lower() in ("1", "true", "oui", "on"))
            elif isinstance(valeur, (int, float)):
                setattr(cfg, nom, type(valeur)(brut))
            else:
                setattr(cfg, nom, brut)
        return cfg


@dataclass
class Etat:
    stock_wh: float = 8000.0
    reglages: dict[str, int] = field(default_factory=lambda: {
        "work_mode": 0, "bat_grid_dod": 900, "bat_charge_current": 1000, "grid_power": 600,
        "bat_discharge_power": 600, "battery_return_difference": 100,
    })
    totaux_wh: dict[str, float] = field(default_factory=lambda: {
        "solar": 5_000_000.0, "load": 11_000_000.0, "grid": 6_000_000.0,
        "grid_dsgcharge": 500_000.0, "batt_charge": 2_600_000.0, "batt_discharge": 2_500_000.0,
    })
    jour_wh: dict[str, float] = field(default_factory=dict)
    mois_wh: dict[str, float] = field(default_factory=dict)
    jour: str = ""
    mois: str = ""
    defaut: str = "aucun"
    recharge_plancher_active: bool = False
    evenements: list[dict[str, Any]] = field(default_factory=list)


class Batterie:
    """Modèle simple de l'UHome : autoconsommation, arbitrage horaire et plages de charge."""

    def __init__(self, cfg: Config, series: donnees.Series) -> None:
        self.cfg = cfg
        self.tz = ZoneInfo(cfg.fuseau)
        self.series = series
        self.etat = self._charger()
        self.dernier: dict[str, float] = {}
        self.horodatage = time.time()

    # ------------------------------------------------------------ persistance

    def _charger(self) -> Etat:
        chemin = Path(self.cfg.etat)
        if chemin.exists():
            try:
                return Etat(**json.loads(chemin.read_text(encoding="utf-8")))
            except (ValueError, TypeError) as err:
                _LOGGER.warning("État illisible (%s) : départ à neuf", err)
        return self._neuf()

    def _neuf(self) -> Etat:
        return Etat(stock_wh=self.cfg.capacite_wh * self.cfg.soc_depart_pct / 100)

    def sauver(self) -> None:
        chemin = Path(self.cfg.etat)
        chemin.parent.mkdir(parents=True, exist_ok=True)
        tmp = chemin.with_suffix(".tmp")
        tmp.write_text(json.dumps(asdict(self.etat)), encoding="utf-8")
        tmp.replace(chemin)

    def reinitialiser(self) -> None:
        """SOC, réglages et défauts d'origine ; les compteurs totaux continuent (pas de retour en arrière)."""
        neuf = self._neuf()
        neuf.totaux_wh = self.etat.totaux_wh
        neuf.jour_wh, neuf.mois_wh = self.etat.jour_wh, self.etat.mois_wh
        neuf.jour, neuf.mois = self.etat.jour, self.etat.mois
        self.etat = neuf
        self.evenement("Démonstration remise à zéro")
        self.sauver()

    # ------------------------------------------------------------ grandeurs

    @property
    def soc(self) -> float:
        return max(0.0, min(100.0, self.etat.stock_wh / self.cfg.capacite_wh * 100))

    def _plancher_wh(self) -> float:
        return self.cfg.capacite_wh * self.cfg.plancher_pct / 100

    def dans_plage_charge(self, quand: datetime) -> bool:
        r = self.etat.reglages
        hhmm = quand.hour * 100 + quand.minute
        for n in (1, 2, 3):
            d, f = int(r.get(f"charge_time{n}_start", 0)), int(r.get(f"charge_time{n}_end", 0))
            if d == f:
                continue
            if (d <= hhmm < f) if d < f else (hhmm >= d or hhmm < f):
                return True
        return False

    def evenement(self, texte: str, code: int = 0) -> None:
        self.etat.evenements.insert(0, {
            "event_time": int(time.time()), "event_name": texte, "event_code": code,
            "device_id": self.cfg.code,
        })
        del self.etat.evenements[50:]

    # ------------------------------------------------------------ pas de temps

    def avancer(self, quand: datetime, dt_s: float) -> None:
        cfg, e = self.cfg, self.etat
        maison, p1, p2 = self.series.puissances(quand)
        maison *= random.uniform(0.97, 1.03)
        if e.defaut == "champ":
            p2 = min(p2, 5.0)
        solaire = p1 + p2
        mode = int(e.reglages.get("work_mode", 0))
        plancher = self._plancher_wh()
        place = max(0.0, cfg.capacite_wh - e.stock_wh)
        dispo = max(0.0, e.stock_wh - plancher)
        h = max(dt_s, 1e-6) / 3600

        charge_reseau = 0.0
        if mode == 1 and self.dans_plage_charge(quand) and place > 1:
            # Arbitrage horaire, dans une plage de charge : charge depuis le réseau (et le solaire).
            charge_reseau = min(cfg.charge_reseau_w, place / h / cfg.rendement)
        elif cfg.recharge_plancher:
            # Constat UHome 6K : au plancher, recharge automatique de quelques % puis décharge.
            soc = self.soc
            if soc <= cfg.plancher_pct + 1:
                e.recharge_plancher_active = True
            elif soc >= cfg.plancher_pct + 4:
                e.recharge_plancher_active = False
            if e.recharge_plancher_active:
                charge_reseau = min(2600.0, place / h / cfg.rendement)

        net = solaire - maison
        if charge_reseau > 0:
            p_bat = min(cfg.charge_max_w, charge_reseau + max(0.0, net))
        elif net >= 0:
            p_bat = min(net, cfg.charge_max_w, place / h / cfg.rendement)
        else:
            p_bat = -min(-net, cfg.decharge_max_w, dispo * cfg.rendement / h)
        reseau = maison + p_bat - solaire  # > 0 : soutirage
        if p_bat >= 0:
            e.stock_wh += p_bat * h * cfg.rendement
        else:
            e.stock_wh += p_bat * h / cfg.rendement
        e.stock_wh = max(0.0, min(cfg.capacite_wh, e.stock_wh))

        self._compter(quand, {
            "solar": solaire * h, "load": maison * h,
            "grid": max(0.0, reseau) * h, "grid_dsgcharge": max(0.0, -reseau) * h,
            "batt_charge": max(0.0, p_bat) * h, "batt_discharge": max(0.0, -p_bat) * h,
        })
        self.dernier = {"maison": maison, "pv1": p1, "pv2": p2, "solaire": solaire,
                        "batterie": p_bat, "reseau": reseau}
        if e.defaut != "liaison":
            self.horodatage = time.time()

    def _compter(self, quand: datetime, ajout: dict[str, float]) -> None:
        e = self.etat
        jour, mois = quand.strftime("%Y-%m-%d"), quand.strftime("%Y-%m")
        if e.jour != jour:
            e.jour, e.jour_wh = jour, {}
        if e.mois != mois:
            e.mois, e.mois_wh = mois, {}
        for k, v in ajout.items():
            e.totaux_wh[k] = e.totaux_wh.get(k, 0.0) + v
            e.jour_wh[k] = e.jour_wh.get(k, 0.0) + v
            e.mois_wh[k] = e.mois_wh.get(k, 0.0) + v

    # ------------------------------------------------------------ réponses

    def statut(self) -> dict[str, Any]:
        d, e, cfg = self.dernier, self.etat, self.cfg
        mode = int(e.reglages.get("work_mode", 0))
        st: dict[str, Any] = {
            "device_id": cfg.code, "service_id": "status",
            "soc": round(self.soc * 10), "load_power": round(d.get("maison", 0)),
            "battery_power": round(d.get("batterie", 0)), "inv_power": round(-d.get("reseau", 0)),
            "battery_volt": 530, "battery_current": round(d.get("batterie", 0) / 53 * 10),
            "load_volt": 2350, "grid_volt": 2360, "grid_hz": 5000, "solar_volt": 3400,
            "work_state": 2, "bat_status": 1, "inverter_model": cfg.modele,
            "timestamp": int(self.horodatage), "work_mode_str": MODES.get(mode, "Match Load Mode"),
            "work_state_str": "PV on grid" if d.get("solaire", 0) > 20 else "Grid",
        }
        if d.get("solaire", 0) > 0:  # la nuit, le portail n'envoie pas la puissance solaire
            st["solar_power"] = round(d["solaire"])
        for cle, nom in (("solar", "solar"), ("load", "load"), ("grid", "grid"),
                         ("grid_dsgcharge", "grid_dsgcharge"), ("batt_charge", "batt_charge"),
                         ("batt_discharge", "batt_discharge")):
            st[f"usage_{nom}_today"] = round(e.jour_wh.get(cle, 0))
            st[f"usage_{nom}_month"] = round(e.mois_wh.get(cle, 0))
            st[f"usage_{nom}_total"] = round(e.totaux_wh.get(cle, 0))
        return st

    def detail(self) -> dict[str, Any]:
        d, e = self.dernier, self.etat
        froid = e.defaut == "temperature"
        return {
            "device_info": {
                "firmware": "V2.37.00", "timezone_name": self.cfg.fuseau, "pcs_model": "6K",
                "dev_sn": "S0000DEMO", "ems_model": "wifi", "code": self.cfg.code, "sn": "DEMO",
                "tz": 3600, "device_name": "UHome 6K",
            },
            "status": self.statut(),
            "pcs_info": {
                "info_type": "pcs_info",
                "pv": {"PV1_power": round(d.get("pv1", 0)), "PV2_power": round(d.get("pv2", 0)),
                       "PV1_voltage": 3400, "PV2_voltage": 3300},
                "battery": [{
                    "soc": round(self.soc * 10), "soh": 980, "cell_modnum": 3,
                    "max_cell_temp": -15 if froid else 240, "min_cell_temp": -30 if froid else 200,
                    "max_cell_voltage": 3340, "min_cell_voltage": 3328, "alarm_code": 0,
                }],
                "inv": {"inv_temp": 390, "env_temp": 180, "bat_temp": -20 if froid else 220,
                        "pv_temp": 300, "other_inv": {"gfci_curr": 8}},
                "battery_sum": {"alarm_code": 12 if e.defaut == "batterie" else 0,
                                "fault_code": 3 if e.defaut == "batterie" else 0},
            },
            "is_online": e.defaut != "liaison",
        }

    def config_pcs(self) -> dict[str, Any]:
        # Comme le cloud : les réglages nuls sont omis.
        pcs = {k: v for k, v in self.etat.reglages.items() if v}
        return {"timezone": 3600, "inverter_model": self.cfg.modele, "pcs": {self.cfg.modele: pcs}}

    def appliquer(self, pcs: list[dict[str, Any]]) -> None:
        for item in pcs:
            set_id, valeur = int(item["set_id"]), int(item["set_data"])
            cle = CLES.get(set_id)
            if cle is None:
                raise ValueError(f"set_id {set_id} non simulé")
            if set_id == 1 and valeur not in MODES:
                raise ValueError(f"mode {valeur} refusé par le simulateur")
            self.etat.reglages[cle] = valeur
        self.evenement("Réglages modifiés : " + ", ".join(f"{i['set_id']}={i['set_data']}" for i in pcs))

    def prevision(self) -> dict[str, Any]:
        """Prévision « Solcast » : production rejouée × erreur du jour, avec P10 et P90."""
        maintenant = datetime.now(self.tz)
        lignes = []
        for decalage in (0, 1):
            jour = maintenant + timedelta(days=decalage)
            rnd = random.Random(jour.strftime("%Y%m%d"))
            erreur = rnd.uniform(0.8, 1.2)
            base = jour.replace(hour=0, minute=0, second=0, microsecond=0)
            for h, kwh in enumerate(self.series.solaire_horaire(jour)):
                est = kwh * erreur
                lignes.append({
                    "period_start": (base + timedelta(hours=h)).isoformat(),
                    "pv_estimate": round(est, 3),
                    "pv_estimate10": round(est * 0.6, 3),
                    "pv_estimate90": round(min(est * 1.25, est + 1.0), 3),
                })
        return {"detailedHourly": lignes, "maj": maintenant.replace(minute=0, second=0, microsecond=0).isoformat()}


# ---------------------------------------------------------------------------- serveur

def _ok(data: Any = None, **extra: Any) -> web.Response:
    corps = {"error_code": 2000, "msg": "success", **extra}
    if data is not None:
        corps["data"] = data
    return web.json_response(corps)


def _erreur(code: int, msg: str) -> web.Response:
    return web.json_response({"error_code": code, "msg": msg})


def creer_app(batterie: Batterie) -> web.Application:
    cfg = batterie.cfg
    jetons: set[str] = set()
    device_v1 = f"MA-{cfg.code}"

    async def corps(request: web.Request) -> dict[str, Any]:
        try:
            brut = await request.json()
        except ValueError:
            brut = {}
        return brut if isinstance(brut, dict) else {}

    def autorise(request: web.Request) -> bool:
        jeton = request.headers.get("Authorization", "").removeprefix("Bearer ").strip()
        return jeton in jetons

    def signe(request: web.Request) -> bool:
        if not cfg.app_secret:
            return True
        ts, cle = request.headers.get("timestamp", ""), request.headers.get("app_key", "")
        attendu = hmac.new(cfg.app_secret.encode(), f"url={request.path}&app_key={cle}&timestamp={ts}".encode(),
                           hashlib.sha256).hexdigest()
        return hmac.compare_digest(attendu, request.headers.get("signature", ""))

    async def signin(request: web.Request) -> web.Response:
        b = await corps(request)
        if not b.get("sign") or not b.get("password"):
            return _erreur(5032, "Identifiant ou mot de passe incorrect")
        jeton = secrets.token_hex(16)
        jetons.add(jeton)
        return web.json_response({"error_code": 2000, "msg": "success", "token": jeton})

    def portail(fonction):
        async def gestion(request: web.Request) -> web.Response:
            if not autorise(request):
                return _erreur(4018, "Session expirée")
            return await fonction(request)
        return gestion

    def api(fonction):
        async def gestion(request: web.Request) -> web.Response:
            if not autorise(request):
                return _erreur(4018, "Session expirée")
            if not signe(request):
                return _erreur(4003, "Signature invalide")
            return await fonction(request)
        return gestion

    async def detail(request):  # /device/detail/load
        return _ok(batterie.detail())

    async def config(request):  # /device/config et /api/v1/device/config
        return _ok(batterie.config_pcs())

    async def statut(request):  # /device/status
        return _ok(batterie.statut())

    async def evenements(request):  # /oss/event/info
        ev = batterie.etat.evenements
        return _ok({"total_count": len(ev), "list": ev[:20]})

    async def usage(request):  # /report/usage2 : bilan non simulé
        return _ok({})

    async def liste_v1(request):
        return _ok(list=[{"device_id": device_v1, "inverter_model": cfg.modele, "device_name": "Démonstration"}])

    async def statut_v1(request):
        st = batterie.statut()
        if batterie.etat.defaut == "liaison":
            return _ok({"device_id": device_v1, "timestamp": st["timestamp"]})
        return _ok({
            "device_id": device_v1, "work_state": 2, "bat_status": 1, "alarm_status": 0,
            "grid_power": round(batterie.dernier.get("reseau", 0)),
            "load_power": st["load_power"], "solar_power": st.get("solar_power"),
            "timestamp": int(time.time()),
        })

    async def ecrire(request):
        b = await corps(request)
        try:
            batterie.appliquer(b.get("pcs") or [])
        except (ValueError, KeyError, TypeError) as err:
            return _erreur(4000, str(err))
        batterie.sauver()
        if cfg.taux_5019 and random.random() < cfg.taux_5019:
            return _erreur(5019, "Device operation timeout")
        return _ok()

    # --- pilotage de la démonstration
    async def demo_etat(request):
        return web.json_response({
            "soc": round(batterie.soc, 1), "stock_wh": round(batterie.etat.stock_wh),
            "reglages": batterie.etat.reglages, "defaut": batterie.etat.defaut,
            "puissances_w": {k: round(v) for k, v in batterie.dernier.items()},
            "jours_rejoues": batterie.series.jours,
        })

    async def demo_prevision(request):
        return web.json_response(batterie.prevision())

    async def demo_reinit(request):
        batterie.reinitialiser()
        return web.json_response({"ok": True})

    async def demo_defaut(request):
        b = await corps(request)
        type_ = str(b.get("type") or "aucun")
        if type_ not in ("aucun", "batterie", "temperature", "liaison", "champ"):
            return web.json_response({"ok": False, "erreur": "type inconnu"}, status=400)
        batterie.etat.defaut = type_
        batterie.evenement(f"Défaut simulé : {type_}", 0 if type_ == "aucun" else 900)
        batterie.sauver()
        return web.json_response({"ok": True, "defaut": type_})

    app = web.Application()
    app.add_routes([
        web.post("/user/signin", signin),
        web.post("/device/detail/load", portail(detail)),
        web.post("/device/config", portail(config)),
        web.post("/device/status", portail(statut)),
        web.post("/oss/event/info", portail(evenements)),
        web.post("/report/usage2", portail(usage)),
        web.post("/api/v1/device/list", api(liste_v1)),
        web.post("/api/v1/device/config", api(config)),
        web.post("/api/v1/device/status", api(statut_v1)),
        web.post("/api/v1/device/settings/update", api(ecrire)),
        web.get("/demo/etat", demo_etat),
        web.get("/demo/prevision", demo_prevision),
        web.post("/demo/reinitialiser", demo_reinit),
        web.post("/demo/defaut", demo_defaut),
    ])
    return app


async def boucle(batterie: Batterie, pas_s: float = 10.0) -> None:
    precedent = time.monotonic()
    sauvegarde = precedent
    while True:
        await asyncio.sleep(pas_s)
        maintenant = time.monotonic()
        batterie.avancer(datetime.now(batterie.tz), maintenant - precedent)
        precedent = maintenant
        if maintenant - sauvegarde > 60:
            batterie.sauver()
            sauvegarde = maintenant


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    cfg = Config.depuis_env()
    tz = ZoneInfo(cfg.fuseau)
    if cfg.mesures and Path(cfg.mesures).exists():
        series = donnees.charger(Path(cfg.mesures))
    else:
        if cfg.mesures:
            _LOGGER.warning("Mesures %s absentes : profil fictif", cfg.mesures)
        series = donnees.fictives(tz)
    batterie = Batterie(cfg, series)
    batterie.avancer(datetime.now(tz), 0.0)
    _LOGGER.info("Simulateur UHome : %s jours rejoués, SOC %.0f %%", series.jours, batterie.soc)
    app = creer_app(batterie)

    async def demarrage(app: web.Application) -> None:
        app["boucle"] = asyncio.create_task(boucle(batterie))
        app["figeur"] = asyncio.create_task(figeur.boucle(str(Path(cfg.etat).parent)))

    async def arret(app: web.Application) -> None:
        app["boucle"].cancel()
        app["figeur"].cancel()
        batterie.sauver()

    app.on_startup.append(demarrage)
    app.on_cleanup.append(arret)
    web.run_app(app, port=cfg.port)


if __name__ == "__main__":
    main()
