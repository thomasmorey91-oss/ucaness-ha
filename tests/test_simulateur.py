"""Tests du simulateur d'UHome de la démonstration (demo/simulateur).

Le vrai client de l'intégration (api.py) et le décodeur (parser.py) sont branchés sur le
simulateur : connexion, lecture, écriture des plages et du mode, relecture.
"""
import importlib.util
import pathlib
import sys
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import aiohttp
import pytest
from aiohttp.test_utils import TestServer

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "custom_components" / "ucaness"
sys.path.insert(0, str(ROOT / "demo"))

from simulateur import donnees  # noqa: E402
from simulateur.simulateur import Batterie, Config, creer_app  # noqa: E402

TZ = ZoneInfo("Europe/Paris")


def _load(name):
    spec = importlib.util.spec_from_file_location(f"ucaness_sim_{name}", PKG / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


api = _load("api")
parser = _load("parser")


def _series(maison=1000.0, pv=0.0):
    n = 288
    debut = datetime(2026, 11, 2, tzinfo=TZ)
    return donnees.Series(debut, 300, [maison] * n * 7, [pv] * n * 7, [pv] * n * 7)


def _batterie(tmp_path):
    cfg = Config(etat=str(tmp_path / "etat.json"), recharge_plancher=False)
    return Batterie(cfg, _series())


def test_autoconsommation_decharge_vers_la_maison(tmp_path):
    b = _batterie(tmp_path)
    soc0 = b.soc
    b.avancer(datetime(2026, 11, 30, 20, 0, tzinfo=TZ), 3600)
    assert b.soc < soc0
    assert b.dernier["reseau"] == pytest.approx(0, abs=1)  # la batterie couvre la maison
    assert b.etat.jour_wh["batt_discharge"] == pytest.approx(b.dernier["maison"], rel=1e-6)


def test_plage_de_charge_en_arbitrage_charge_depuis_le_reseau(tmp_path):
    b = _batterie(tmp_path)
    b.appliquer([{"set_id": 1, "set_data": 1}, {"set_id": 44, "set_data": 100}, {"set_id": 45, "set_data": 545}])
    soc0 = b.soc
    b.avancer(datetime(2026, 11, 30, 2, 0, tzinfo=TZ), 3600)
    assert b.soc > soc0
    assert b.dernier["reseau"] > 3000  # maison + charge
    # Hors plage, même en arbitrage : la batterie alimente la maison (constat UHome 6K).
    soc1 = b.soc
    b.avancer(datetime(2026, 11, 30, 6, 30, tzinfo=TZ), 600)
    assert b.soc < soc1


def test_plage_qui_passe_minuit(tmp_path):
    b = _batterie(tmp_path)
    b.appliquer([{"set_id": 44, "set_data": 2300}, {"set_id": 45, "set_data": 200}])
    assert b.dans_plage_charge(datetime(2026, 11, 30, 23, 30, tzinfo=TZ))
    assert b.dans_plage_charge(datetime(2026, 12, 1, 1, 0, tzinfo=TZ))
    assert not b.dans_plage_charge(datetime(2026, 12, 1, 3, 0, tzinfo=TZ))


def test_plancher_respecte(tmp_path):
    b = _batterie(tmp_path)
    for _ in range(48):
        b.avancer(datetime(2026, 11, 30, 20, 0, tzinfo=TZ), 3600)
    assert b.soc == pytest.approx(10.0, abs=0.01)


def test_mode_backup_refuse(tmp_path):
    b = _batterie(tmp_path)
    with pytest.raises(ValueError):
        b.appliquer([{"set_id": 1, "set_data": 2}])


def test_reinitialiser_garde_les_compteurs(tmp_path):
    b = _batterie(tmp_path)
    b.avancer(datetime(2026, 11, 30, 20, 0, tzinfo=TZ), 3600)
    total = b.etat.totaux_wh["load"]
    b.appliquer([{"set_id": 1, "set_data": 1}])
    b.etat.defaut = "batterie"
    b.reinitialiser()
    assert b.etat.reglages["work_mode"] == 0 and b.etat.defaut == "aucun"
    assert b.soc == pytest.approx(50.0)
    assert b.etat.totaux_wh["load"] == total


def test_etat_persiste(tmp_path):
    b = _batterie(tmp_path)
    b.appliquer([{"set_id": 44, "set_data": 130}])
    b.sauver()
    b2 = _batterie(tmp_path)
    assert b2.etat.reglages["charge_time1_start"] == 130


def test_prevision_du_jour_et_du_lendemain(tmp_path):
    cfg = Config(etat=str(tmp_path / "e.json"))
    b = Batterie(cfg, donnees.fictives(TZ, jours=7))
    lignes = b.prevision()["detailedHourly"]
    assert len(lignes) == 48
    assert all(l["pv_estimate10"] <= l["pv_estimate"] <= l["pv_estimate90"] for l in lignes)
    assert sum(l["pv_estimate"] for l in lignes) > 0


def test_series_alignees_sur_le_jour_de_la_semaine():
    s = _series()
    s.maison_w = [float(i // 288) for i in range(288 * 7)]  # valeur = numéro du jour
    lundi = datetime(2026, 11, 30, 12, 0, tzinfo=TZ)  # 2/11 (début) est aussi un lundi
    assert s.puissances(lundi)[0] == pytest.approx(0)
    assert s.puissances(lundi + timedelta(days=3))[0] == pytest.approx(3)


async def test_client_de_l_integration_sur_le_simulateur(tmp_path):
    b = _batterie(tmp_path)
    b.avancer(datetime.now(TZ), 10)
    server = TestServer(creer_app(b))
    await server.start_server()
    try:
        async with aiohttp.ClientSession() as session:
            client = api.UcanessClient(
                session, "demo@exemple.fr", api.hash_password("demo"),
                base_url=str(server.make_url("")), app_key="cle", app_secret="secret",
            )
            detail = await client.get_detail(b.cfg.code)
            valeurs = parser.extract({"detail": detail, "now": detail["status"]["timestamp"]})
            assert valeurs["soc"] == pytest.approx(50.0, abs=0.5)
            assert valeurs["work_mode"] == "Match Load Mode"
            assert parser.is_online({"detail": detail}) is True

            items = {1: 1, **api.windows_to_settings([("01:27", "05:45")])}
            envoyes = await client.update_settings(b.cfg.code, items)
            # Plages de décharge déjà vides : pas renvoyées.
            assert {i["set_id"] for i in envoyes} == {1, 44, 45}
            assert b.etat.reglages["charge_time1_start"] == 127
            assert b.etat.reglages["charge_time1_end"] == 545
            assert (await client.get_detail(b.cfg.code))["status"]["work_mode_str"] == "Peak Fill Mode"
            # Deuxième envoi identique : rien à envoyer.
            assert await client.update_settings(b.cfg.code, items) == []
    finally:
        await server.close()


async def test_adresse_de_demonstration_par_l_environnement(monkeypatch):
    monkeypatch.setenv(api.ENV_BASE_URL, "http://simulateur:8099/")
    async with aiohttp.ClientSession() as session:
        client = api.UcanessClient(session, "a", "b")
        assert client._base_url == "http://simulateur:8099"
    monkeypatch.delenv(api.ENV_BASE_URL)
    async with aiohttp.ClientSession() as session:
        assert api.UcanessClient(session, "a", "b")._base_url == api.BASE_URL


def test_export_moyennes_ponderees_par_la_duree():
    spec = importlib.util.spec_from_file_location("exporter", ROOT / "demo" / "exporter_mesures.py")
    ex = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ex)
    debut = datetime(2026, 11, 30, tzinfo=TZ)
    t0 = debut.timestamp()
    # 1000 W jusqu'à 2 min 30 dans le premier pas, puis 2000 W ; état d'avant le début compté.
    points = [(t0 - 600, 1000.0), (t0 + 150, 2000.0)]
    m = ex.moyennes(points, debut, 3)
    assert m == [1500.0, 2000.0, 2000.0]
