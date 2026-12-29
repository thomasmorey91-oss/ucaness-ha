"""Tests de bout en bout dans un vrai Home Assistant (banc pytest-homeassistant-custom-component).

Le client UCANESS est remplacé par un faux qui renvoie les jeux de données de test :
aucun appel réseau, aucune écriture possible.
"""
import json
from datetime import timedelta
import pathlib
from unittest.mock import patch

import pytest
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_EMAIL, CONF_PASSWORD
from homeassistant.data_entry_flow import FlowResultType

from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import entity_registry as er, issue_registry as ir
from homeassistant.util import dt as dt_util

from custom_components.ucaness.api import (
    CONFIG_KEYS,
    SETTINGS_UPDATE_PATH,
    UcanessApiError,
    UcanessAuthError,
    UcanessClient,
    UcanessError,
    UcanessWriteRefused,
    validate_settings,
)
from custom_components.ucaness import capacites as cap
from custom_components.ucaness.const import CONF_DEVICE_CODE, DOMAIN

FIX = pathlib.Path(__file__).parent / "fixtures"


def fx(name):
    return json.loads((FIX / f"{name}.json").read_text())


def _client(hass, entry):
    """Client de l'API de l'entrée chargée."""
    return entry.runtime_data.client


class FakeClient:
    instances = []

    def __init__(self, session, email, password_md5, *a, **kw):
        self.email = email
        self.app_key = kw.get("app_key")
        self.writes = []
        self.apply_writes = True
        self.store_mode = True      # le cloud garde-t-il le mode dans la configuration ?
        self.mode_str = "Match Load Mode"
        self.settings = {"bat_grid_dod": 900, "charge_time1_start": 100, "charge_time1_end": 300}
        FakeClient.instances.append(self)

    async def login(self):
        if self.email == "bad@example.org":
            raise UcanessAuthError("refusé")

    async def get_detail(self, code, tz=3600):
        await self.login()
        detail = fx("detail_load")
        detail["status"]["work_mode_str"] = self.mode_str
        return detail

    async def get_config(self, code):
        return fx("device_config")

    async def get_events(self, code, page=1, page_size=20):
        return fx("events")

    async def resolve_device_v1(self, code):
        if not self.app_key:
            raise UcanessWriteRefused("Clé d'application absente")
        return f"MA_{code}", "mr"

    async def list_devices_v1(self):
        return [{"device_id": "MA_testcode01", "inverter_model": "mr", "sn": "REWTEST0001"}]

    pince_w = 420              # puissance réseau mesurée par la pince de l'UHome (API tierce)

    @property
    def has_app_key(self):
        return bool(self.app_key)

    async def get_status_v1(self, device_id):
        import time as _t
        statut = {"work_state": 2, "is_online": True, "timestamp": int(_t.time()), "load_power": 1500,
                  "solar_power": 1800, "device_id": device_id}
        if self.pince_w is not None:
            statut["grid_power"] = self.pince_w
        return statut

    async def get_config_v1(self, code):
        # Comme le vrai cloud : les valeurs nulles sont omises.
        return {"inverter_model": "mr", "pcs": {"mr": {k: v for k, v in self.settings.items() if v != 0}}}

    async def update_settings(self, code, items):
        validate_settings(items)
        self.writes.append(dict(items))
        if self.apply_writes:
            for set_id, value in items.items():
                if set_id == 1:
                    self.mode_str = "Peak Shift Mode" if int(value) == 1 else "Match Load Mode"
                    if not self.store_mode:
                        continue
                self.settings[CONFIG_KEYS[set_id][0]] = int(value)
        return [{"set_id": k, "set_data": v} for k, v in items.items()]


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    yield


@pytest.fixture
def fake_client():
    with patch("custom_components.ucaness.config_flow.UcanessClient", FakeClient), patch(
        "custom_components.ucaness.UcanessClient", FakeClient
    ):
        yield


async def _create_entry(hass, email="user@example.org"):
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    assert result["type"] is FlowResultType.FORM
    return await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {CONF_EMAIL: email, CONF_PASSWORD: "secret", CONF_DEVICE_CODE: "testcode01"},
    )


async def test_config_flow_stores_hash_not_password(hass, fake_client):
    result = await _create_entry(hass)
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Maison Test"
    data = result["data"]
    assert "password" not in data
    assert len(data["password_md5"]) == 32
    assert data["dev_sn"] == "S0000TEST"


async def test_config_flow_bad_credentials(hass, fake_client):
    result = await _create_entry(hass, email="bad@example.org")
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "invalid_auth"}


async def test_entities_created_with_values(hass, fake_client):
    # Home Assistant en français : noms et identifiants identiques à ceux d'avant les traductions (0.4.2).
    hass.config.language = "fr"
    await _create_entry(hass)
    await hass.async_block_till_done()

    # Les entités lues par le pilotage portent d'emblée l'identifiant attendu (rien à renommer).
    soc = hass.states.get("sensor.uhome_soc")
    assert soc is not None and float(soc.state) == pytest.approx(41.0)
    assert soc.attributes["unit_of_measurement"] == "%"

    solar_total = hass.states.get("sensor.uhome_production_solaire_totale")
    assert float(solar_total.state) == pytest.approx(5000.0)
    assert solar_total.attributes["state_class"] == "total_increasing"
    assert solar_total.attributes["device_class"] == "energy"

    dod = hass.states.get("sensor.maison_test_reglage_dod_raccorde_au_reseau")
    assert float(dod.state) == pytest.approx(90.0)

    fault = hass.states.get("binary_sensor.uhome_defaut_batterie")
    assert fault.state == "off"
    temp = hass.states.get("binary_sensor.uhome_temperature_hors_plage")
    assert temp.state == "off"


async def test_identifiants_attendus_par_le_pilotage(hass, fake_client):
    """Installation neuve : toutes les entités que lit le pilotage existent sous le bon identifiant."""
    from custom_components.ucaness.const import ENTITES_PILOTAGE, OBJECT_IDS

    await _create_entry(hass)
    await hass.async_block_till_done()
    assert [e for e in ENTITES_PILOTAGE if hass.states.get(e) is None] == []
    registre = er.async_get(hass)
    ids = {e.entity_id.split(".", 1)[1] for e in registre.entities.values() if e.platform == DOMAIN}
    assert set(OBJECT_IDS.values()) <= ids


async def test_identifiant_existant_conserve(hass, fake_client):
    """Une entité déjà enregistrée (installation existante, entité renommée) garde son identifiant."""
    registre = er.async_get(hass)
    registre.async_get_or_create("sensor", DOMAIN, "testcode01_soc", suggested_object_id="ma_batterie_soc")
    await _create_entry(hass)
    await hass.async_block_till_done()
    assert hass.states.get("sensor.ma_batterie_soc") is not None
    assert hass.states.get("sensor.uhome_soc") is None


# ------------------------------------------------------------------ assistant d'installation
def _issues(hass):
    return sorted(i.translation_key for i in ir.async_get(hass).issues.values() if i.domain == DOMAIN)


async def _relire(hass):
    """Nouvelle lecture de l'onduleur : l'assistant réévalue l'installation."""
    entry = hass.config_entries.async_entries(DOMAIN)[0]
    await entry.runtime_data.async_refresh()
    await hass.async_block_till_done()


async def test_assistant_installation_pas_a_pas(hass, fake_client):
    """Batterie connectée, rien d'autre : une seule réparation à la fois, dans l'ordre du parcours."""
    await _create_entry(hass)
    await hass.async_block_till_done()
    etat = hass.states.get("sensor.ucaness_installation")
    assert etat.state == "a_configurer"
    assert etat.attributes["etape_suivante"]["cle"] == "packages"
    # « solaire » : l'onduleur a déjà mesuré une production, la question n'est pas posée.
    assert etat.attributes["etapes_faites"] == ["connexion", "entites", "solaire"]
    assert _issues(hass) == ["etape_packages"]

    # Packages installés, capacité à 0 : étape « batterie ».
    hass.states.async_set("input_boolean.jarvis_mode_simulation", "on")
    hass.states.async_set("input_number.jarvis_batterie_capacite", "0")
    await _relire(hass)
    assert _issues(hass) == ["etape_batterie"]

    hass.states.async_set("input_number.jarvis_batterie_capacite", "10.24")
    hass.states.async_set("input_select.jarvis_type_tarif", "Heures pleines / heures creuses")
    hass.states.async_set("input_number.jarvis_prix_hp", "0.25")
    hass.states.async_set("input_number.jarvis_prix_hc", "0.18")
    await _relire(hass)
    assert _issues(hass) == ["etape_jours_ouvres"]

    hass.states.async_set("binary_sensor.workday_sensor", "on")
    await _relire(hass)
    assert _issues(hass) == ["etape_prevision_solaire"]
    assert hass.states.get("sensor.ucaness_installation").state == "a_configurer"

    # Capteur Solcast présent mais sans prévision heure par heure : l'étape reste à faire.
    hass.states.async_set("sensor.solcast_pv_forecast_prevision_demain", "12")
    await _relire(hass)
    assert _issues(hass) == ["etape_prevision_solaire"]
    hass.states.async_set("sensor.solcast_pv_forecast_prevision_demain", "12", {"detailedHourly": [{"pv_estimate": 1.0}]})
    await _relire(hass)

    # Tout l'obligatoire est fait : simulation, et seule l'étape facultative reste proposée.
    etat = hass.states.get("sensor.ucaness_installation")
    assert etat.state == "en_simulation"
    assert _issues(hass) == ["etape_notifications"]

    async def notifier(call):
        return None

    hass.services.async_register("notify", "mobile_app_essai", notifier)
    hass.states.async_set("input_text.jarvis_service_notification", "mobile_app_essai")
    await _relire(hass)
    etat = hass.states.get("sensor.ucaness_installation")
    assert _issues(hass) == []
    assert etat.attributes["progression"] == 100 and etat.attributes["etape_suivante"] is None


async def test_assistant_installation_en_service_ne_modifie_rien(hass, cloud, fast_readback):
    """Installation déjà en service : état « en_service », aucune réparation, aucune écriture."""
    for entite, valeur in (
        ("input_boolean.jarvis_mode_simulation", "off"), ("input_number.jarvis_batterie_capacite", "10.24"),
        ("input_select.jarvis_type_tarif", "Base"), ("input_number.jarvis_prix_hp", "0.25"),
        ("binary_sensor.workday_sensor", "on"), ("input_text.jarvis_service_notification", "mobile_app_essai"),
    ):
        hass.states.async_set(entite, valeur)
    hass.states.async_set("sensor.solcast_pv_forecast_prevision_aujourdhui", "8", {"detailedHourly": [{"pv_estimate": 1.0}]})

    async def notifier(call):
        return None

    hass.services.async_register("notify", "mobile_app_essai", notifier)
    avant = {e: hass.states.get(e).state for e in hass.states.async_entity_ids() if e.startswith("input_")}
    await _entry_with_options(hass, app_key="k", app_secret="s", write_enabled=True)
    await _relire(hass)
    assert hass.states.get("sensor.ucaness_installation").state == "en_service"
    assert _issues(hass) == []
    assert {e: hass.states.get(e).state for e in avant} == avant
    assert cloud.updates == []          # rien n'est parti vers l'onduleur

    # Écriture retirée alors que la simulation est éteinte : à vérifier.
    entry = hass.config_entries.async_entries(DOMAIN)[0]
    hass.config_entries.async_update_entry(entry, options={**entry.options, "write_enabled": False})
    await hass.async_block_till_done()
    await _relire(hass)
    assert hass.states.get("sensor.ucaness_installation").state == "a_verifier"


async def test_assistant_installation_reparations_retirees_au_dechargement(hass, fake_client):
    await _create_entry(hass)
    await hass.async_block_till_done()
    assert _issues(hass) == ["etape_packages"]
    entry = hass.config_entries.async_entries(DOMAIN)[0]
    assert await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()
    assert _issues(hass) == []


# ------------------------------------------------------------------ pilotage

@pytest.fixture
def fast_readback():
    with patch("custom_components.ucaness.services.READBACK_DELAY_S", 0):
        yield


async def _entry_with_options(hass, **options):
    result = await _create_entry(hass)
    await hass.async_block_till_done()
    entry = hass.config_entries.async_get_entry(result["result"].entry_id)
    if options:
        hass.config_entries.async_update_entry(entry, options={"scan_interval": 60, **options})
        await hass.async_block_till_done()
    return entry


async def test_write_refused_when_option_disabled(hass, fake_client, fast_readback):
    await _entry_with_options(hass, app_key="k", app_secret="s", write_enabled=False)
    with pytest.raises(ServiceValidationError):
        await hass.services.async_call(DOMAIN, "definir_mode", {"mode": "arbitrage_horaire"}, blocking=True)
    assert all(c.writes == [] for c in FakeClient.instances)


async def test_textes_traduits_en_anglais(hass, fake_client, fast_readback):
    """Home Assistant en anglais : noms d'entités, états et messages d'erreur en anglais."""
    hass.config.language = "en"
    await _entry_with_options(hass, app_key="k", app_secret="s", write_enabled=False)
    assert hass.states.get("sensor.uhome_soc").attributes["friendly_name"].endswith("Battery charge (SOC)")
    assert hass.states.get("sensor.maison_test_on_grid_dod_setting") is not None     # identifiant tiré du nom anglais
    with pytest.raises(ServiceValidationError, match="Writing to the inverter is disabled") as erreur:
        await hass.services.async_call(DOMAIN, "definir_mode", {"mode": "arbitrage_horaire"}, blocking=True)
    assert erreur.value.translation_key == "ecriture_desactivee"
    from custom_components.ucaness import reglages
    entry = hass.config_entries.async_entries(DOMAIN)[0]
    with pytest.raises(ServiceValidationError, match="outside the range 0 to 40") as erreur:
        await reglages.async_definir(hass, entry, {"capacite": 99})
    assert erreur.value.translation_placeholders["reglage"] == "Battery: capacity"


async def test_textes_traduits_en_chinois(hass, fake_client, fast_readback):
    """Home Assistant en chinois simplifié : noms en chinois, identifiants tirés de l'anglais."""
    hass.config.language = "zh-Hans"
    await _entry_with_options(hass, app_key="k", app_secret="s", write_enabled=False)
    assert hass.states.get("sensor.uhome_soc").attributes["friendly_name"].endswith("电池电量（SOC）")
    assert hass.states.get("sensor.maison_test_on_grid_dod_setting") is not None
    assert hass.states.get("select.ucaness_type_tarif") is not None


async def test_textes_traduits_en_allemand(hass, fake_client, fast_readback):
    """Home Assistant en allemand : noms en allemand, identifiants tirés de l'allemand (langue à identifiants natifs)."""
    hass.config.language = "de"
    await _entry_with_options(hass, app_key="k", app_secret="s", write_enabled=False)
    assert hass.states.get("sensor.uhome_soc").attributes["friendly_name"].endswith("Batterieladestand (SOC)")
    assert hass.states.get("sensor.maison_test_einstellung_dod_am_netz") is not None
    from custom_components.ucaness import reglages
    entry = hass.config_entries.async_entries(DOMAIN)[0]
    with pytest.raises(ServiceValidationError) as erreur:
        await reglages.async_definir(hass, entry, {"capacite": 99})
    assert erreur.value.translation_placeholders["reglage"] == "Batterie: Kapazität"


@pytest.mark.parametrize(("langue", "nom_soc", "id_dod", "nom_capacite"), [
    ("it", "Carica batteria (SOC)", "sensor.maison_test_impostazione_dod_in_rete", "Batteria: capacità"),
    ("es", "Carga de la batería (SOC)", "sensor.maison_test_ajuste_dod_conectado_a_red", "Batería: capacidad"),
    ("pt", "Carga da bateria (SOC)", "sensor.maison_test_definicao_dod_ligado_a_rede", "Bateria: capacidade"),
])
async def test_textes_traduits_it_es_pt(hass, fake_client, fast_readback, langue, nom_soc, id_dod, nom_capacite):
    """Italien, espagnol, portugais : noms traduits, identifiants tirés du nom dans la langue."""
    hass.config.language = langue
    await _entry_with_options(hass, app_key="k", app_secret="s", write_enabled=False)
    assert hass.states.get("sensor.uhome_soc").attributes["friendly_name"].endswith(nom_soc)
    assert hass.states.get(id_dod) is not None
    from custom_components.ucaness import reglages
    entry = hass.config_entries.async_entries(DOMAIN)[0]
    with pytest.raises(ServiceValidationError) as erreur:
        await reglages.async_definir(hass, entry, {"capacite": 99})
    assert erreur.value.translation_placeholders["reglage"] == nom_capacite


async def test_backup_mode_is_not_offered(hass, fake_client, fast_readback):
    await _entry_with_options(hass, app_key="k", app_secret="s", write_enabled=True)
    with pytest.raises(Exception):
        await hass.services.async_call(DOMAIN, "definir_mode", {"mode": "backup"}, blocking=True)


async def test_tester_api_is_read_only(hass, fake_client, fast_readback):
    await _entry_with_options(hass, app_key="k", app_secret="s")
    resp = await hass.services.async_call(DOMAIN, "tester_api", {}, blocking=True, return_response=True)
    assert resp["device_id"] == "MA_testcode01"
    assert resp["inverter_model"] == "mr"
    assert resp["ecriture_autorisee"] is False
    assert resp["modele_confirme_pour_ecriture"] is True
    assert resp["reglages_bruts"]["bat_grid_dod"] == 900
    assert resp["work_mode"] == 0            # absent de la configuration : mode affiché par l'onduleur
    assert resp["mode_affiche"] == "Match Load Mode"
    etat = resp["etat_api_tierce"]
    assert etat["work_state_api_tierce"] == 2
    assert etat["fiche_liste"]["sn"] == "••••0001" and "REWTEST" not in str(etat)
    assert etat["statut_brut"]["device_id"].startswith("••••")
    assert all(c.writes == [] for c in FakeClient.instances)


async def test_windows_then_mode_written_and_confirmed(hass, fake_client, fast_readback):
    await _entry_with_options(hass, app_key="k", app_secret="s", write_enabled=True)
    client = FakeClient.instances[-1]
    resp = await hass.services.async_call(
        DOMAIN, "definir_plages_charge",
        {"plages": [{"debut": "2300", "fin": "2359"}, {"debut": "0000", "fin": "0130"}]},
        blocking=True, return_response=True,
    )
    assert resp["confirme"] is True
    assert client.writes[-1][44] == 2300 and client.writes[-1][49] == 130
    assert client.writes[-1][46] == 0  # décharge vidée
    resp = await hass.services.async_call(DOMAIN, "definir_mode", {"mode": "arbitrage_horaire"}, blocking=True, return_response=True)
    assert resp["confirme"] is True
    assert client.writes[-1] == {1: 1}


async def test_unconfirmed_write_raises(hass, fake_client, fast_readback):
    await _entry_with_options(hass, app_key="k", app_secret="s", write_enabled=True)
    client = FakeClient.instances[-1]
    client.apply_writes = False  # l'onduleur ne reflète pas la consigne
    with pytest.raises(HomeAssistantError):
        await hass.services.async_call(DOMAIN, "definir_mode", {"mode": "arbitrage_horaire"}, blocking=True)


async def test_options_keep_secret_when_left_empty(hass, fake_client):
    entry = await _entry_with_options(hass)
    flow = await hass.config_entries.options.async_init(entry.entry_id)
    await hass.config_entries.options.async_configure(
        flow["flow_id"], {"scan_interval": 60, "app_key": "k", "app_secret": "s", "write_enabled": False}
    )
    await hass.async_block_till_done()
    assert entry.options["app_secret"] == "s"
    flow = await hass.config_entries.options.async_init(entry.entry_id)
    await hass.config_entries.options.async_configure(
        flow["flow_id"], {"scan_interval": 60, "app_key": "k", "app_secret": "", "write_enabled": True}
    )
    await hass.async_block_till_done()
    assert entry.options["app_secret"] == "s"
    assert entry.options["write_enabled"] is True


async def test_vehicule_choisi_dans_le_catalogue_puis_plan_a_blanc(hass, fake_client):
    entry = await _entry_with_options(hass)
    hass.config_entries.async_update_entry(entry, options={**entry.options, "reglages": {
        "type_tarif": "Heures pleines / heures creuses", "prix_hp": 0.30, "prix_hc": 0.17,
        "hc_debut": "23:00:00", "hc_fin": "06:00:00", "hc_jours_non_ouvres": False, "prix_injection": 0.04}})
    await hass.async_block_till_done()
    flow = await hass.config_entries.options.async_init(entry.entry_id)
    flow = await hass.config_entries.options.async_configure(
        flow["flow_id"], {"scan_interval": 60, "app_key": "", "app_secret": "", "write_enabled": False, "configurer_vehicule": True}
    )
    assert flow["step_id"] == "vehicule_marque"
    flow = await hass.config_entries.options.async_configure(flow["flow_id"], {"marque": "Renault"})
    assert flow["step_id"] == "vehicule_modele"
    choix = flow["data_schema"].schema["modele"].config["options"][0]["value"]
    flow = await hass.config_entries.options.async_configure(flow["flow_id"], {"modele": choix})
    assert flow["step_id"] == "vehicule_details"
    flow = await hass.config_entries.options.async_configure(flow["flow_id"], {
        "nom": "Voiture", "gabarit": "citadine", "couleur": [200, 30, 30], "capacite_kwh": 52, "ac_kw": 11,
        "phases": "3", "conso_kwh_100km": 16, "soc_cible": 80, "puissance_borne_kw": 7.4})
    await hass.async_block_till_done()
    cfg = entry.options["vehicule"]
    assert cfg["marque"] == "Renault" and cfg["couleur"] == "#c81e1e" and cfg["phases"] == 3
    assert entry.options["scan_interval"] == 60
    etat = hass.states.get("sensor.ucaness_vehicule")
    assert etat is not None and etat.attributes["capacite_kwh"] == 52

    # Les options générales modifiées ensuite gardent le véhicule.
    flow = await hass.config_entries.options.async_init(entry.entry_id)
    await hass.config_entries.options.async_configure(
        flow["flow_id"], {"scan_interval": 90, "app_key": "", "app_secret": "", "write_enabled": False})
    await hass.async_block_till_done()
    assert entry.options["vehicule"]["nom"] == "Voiture"

    # Image : seules les adresses servies par Home Assistant passent.
    await hass.services.async_call(DOMAIN, "definir_image_vehicule", {"image": "/api/image/serve/abc/original"}, blocking=True)
    assert entry.options["vehicule"]["image"] == "/api/image/serve/abc/original"
    with pytest.raises(ServiceValidationError):
        await hass.services.async_call(DOMAIN, "definir_image_vehicule", {"image": "https://exemple.invalid/x.png"}, blocking=True)

    # Plan sans état de charge connu : refusé ; avec : calcul seul, aucune écriture.
    with pytest.raises(ServiceValidationError):
        await hass.services.async_call(DOMAIN, "planifier_recharge_vehicule", {}, blocking=True, return_response=True)
    ecritures = list(FakeClient.instances[-1].writes)
    plan = await hass.services.async_call(DOMAIN, "planifier_recharge_vehicule",
                                          {"soc_actuel": 40, "depart": (dt_util.now() + timedelta(hours=30)).isoformat()}, blocking=True, return_response=True)
    assert plan["a_blanc"] is True and plan["puissance_kw"] == 7.4 and plan["source_soc"] == "saisi"
    assert plan["energie_kwh"] == pytest.approx(52 * 0.4 / 0.9, abs=0.01)
    assert plan["complet"] and plan["plages"]
    with pytest.raises(ServiceValidationError):
        await hass.services.async_call(DOMAIN, "planifier_recharge_vehicule",
                                       {"soc_actuel": 40, "depart": (dt_util.now() + timedelta(days=9)).isoformat()}, blocking=True, return_response=True)
    assert FakeClient.instances[-1].writes == ecritures

    # Retrait du véhicule.
    flow = await hass.config_entries.options.async_init(entry.entry_id)
    flow = await hass.config_entries.options.async_configure(
        flow["flow_id"], {"scan_interval": 90, "app_key": "", "app_secret": "", "write_enabled": False, "configurer_vehicule": True})
    await hass.config_entries.options.async_configure(flow["flow_id"], {"marque": "retirer"})
    await hass.async_block_till_done()
    assert "vehicule" not in entry.options


async def test_vehicule_meilleures_ventes_du_pays_en_tete(hass, fake_client):
    hass.config.country = "FR"
    entry = await _entry_with_options(hass)
    init = {"scan_interval": 60, "app_key": "", "app_secret": "", "write_enabled": False, "configurer_vehicule": True}
    flow = await hass.config_entries.options.async_init(entry.entry_id)
    flow = await hass.config_entries.options.async_configure(flow["flow_id"], init)
    options = flow["data_schema"].schema["marque"].config["options"]
    assert options[0] == {"value": "top:0", "label": "★ Tesla Model Y"} and len([o for o in options if o["value"].startswith("top:")]) == 10
    assert "Avere-France" in flow["description_placeholders"]["source"]
    # Modèle du catalogue : seules ses versions sont proposées.
    flow = await hass.config_entries.options.async_configure(flow["flow_id"], {"marque": "top:0"})
    assert flow["step_id"] == "vehicule_modele"
    assert all(o["label"].startswith("Model Y") for o in flow["data_schema"].schema["modele"].config["options"])
    hass.config_entries.options.async_abort(flow["flow_id"])
    # Modèle récent absent du catalogue : on passe directement aux caractéristiques, nom et silhouette proposés.
    flow = await hass.config_entries.options.async_init(entry.entry_id)
    flow = await hass.config_entries.options.async_configure(flow["flow_id"], init)
    twingo = next(o["value"] for o in flow["data_schema"].schema["marque"].config["options"] if "Twingo" in o["label"])
    flow = await hass.config_entries.options.async_configure(flow["flow_id"], {"marque": twingo})
    assert flow["step_id"] == "vehicule_details"
    defauts = {str(k): k.default() for k in flow["data_schema"].schema if hasattr(k, "default") and callable(k.default)}
    assert defauts["nom"] == "Renault Twingo E-Tech" and defauts["gabarit"] == "citadine"


async def test_mode_confirmed_by_inverter_state_when_cloud_does_not_store_it(hass, fake_client, fast_readback):
    await _entry_with_options(hass, app_key="k", app_secret="s", write_enabled=True)
    client = FakeClient.instances[-1]
    client.store_mode = False   # comme le 18/11/2026 : le mode n'apparaît pas dans la configuration
    resp = await hass.services.async_call(DOMAIN, "definir_mode", {"mode": "arbitrage_horaire"}, blocking=True, return_response=True)
    assert resp["confirme"] is True
    resp = await hass.services.async_call(DOMAIN, "definir_mode", {"mode": "autoconsommation"}, blocking=True, return_response=True)
    assert resp["confirme"] is True
    assert client.writes[-1] == {1: 0}


async def test_zero_windows_absent_from_cloud_are_confirmed(hass, fake_client, fast_readback):
    await _entry_with_options(hass, app_key="k", app_secret="s", write_enabled=True)
    resp = await hass.services.async_call(DOMAIN, "definir_plages_charge", {"plages": []}, blocking=True, return_response=True)
    assert resp["confirme"] is True
    client = FakeClient.instances[-1]
    assert client.writes[-1][44] == 0 and client.writes[-1][45] == 0


# --- Vrai client derrière un faux nuage (au niveau de UcanessClient._request) ---------------------
class FakeCloud:
    """Répond aux chemins du portail et de l'API tierce ; applique les réglages reçus.

    Le vrai UcanessClient est utilisé (envoi différentiel, plafond d'écritures, verrous) :
    seule la requête HTTP est remplacée. Données inventées.
    """

    def __init__(self):
        self.settings = {"charge_time1_start": 100, "charge_time1_end": 300}
        self.updates = []

    async def request(self, client, path, payload, auth, signed=False):
        ok = {"error_code": 2000, "msg": "ok"}
        if path == "/user/signin":
            return {**ok, "token": "jeton-test"}
        if path == "/device/detail/load":
            detail = fx("detail_load")
            detail["status"]["work_mode_str"] = "Peak Fill Mode" if self.settings.get("work_mode") else "Match Load Mode"
            return {**ok, "data": detail}
        if path == "/device/config":
            return {**ok, "data": fx("device_config")}
        if path == "/oss/event/info":
            return {**ok, "data": fx("events")}
        if path == "/api/v1/device/list":
            return {**ok, "list": [{"device_id": "MA_testcode01", "inverter_model": "mr"}]}
        if path == "/api/v1/device/status":
            # Pince de l'UHome (lue toutes les 15 s, choix B) : lecture seule.
            return {**ok, "data": {"work_state": 2, "is_online": True, "timestamp": 0, "grid_power": 420}}
        if path == "/api/v1/device/config":
            pcs = {k: v for k, v in self.settings.items() if v != 0}
            return {**ok, "data": {"inverter_model": "mr", "pcs": {"mr": pcs}}}
        if path == SETTINGS_UPDATE_PATH:
            self.updates.append(payload["pcs"])
            for item in payload["pcs"]:
                self.settings[CONFIG_KEYS[item["set_id"]][0]] = item["set_data"]
            return ok
        raise AssertionError(f"chemin inattendu {path}")


@pytest.fixture
def cloud():
    fake = FakeCloud()

    async def _request(self, path, payload, auth, signed=False):
        return await fake.request(self, path, payload, auth, signed)

    with patch.object(UcanessClient, "_request", _request):
        yield fake


async def test_write_budget_survives_reload(hass, cloud, fast_readback):
    """Le plafond d'écritures par heure n'est pas remis à zéro par un rechargement (changement d'options)."""
    with patch("custom_components.ucaness.api.MAX_WRITES_PER_HOUR", 2), patch(
        "custom_components.ucaness.api.MIN_WRITE_INTERVAL_S", 0
    ):
        entry = await _entry_with_options(hass, app_key="k", app_secret="s", write_enabled=True)
        client_avant = _client(hass, entry)
        await hass.services.async_call(DOMAIN, "definir_mode", {"mode": "arbitrage_horaire"}, blocking=True)
        await hass.services.async_call(DOMAIN, "definir_mode", {"mode": "autoconsommation"}, blocking=True)
        assert len(cloud.updates) == 2

        # Changement d'options : l'intégration se recharge avec un nouveau client.
        hass.config_entries.async_update_entry(entry, options={**entry.options, "scan_interval": 120})
        await hass.async_block_till_done()
        assert _client(hass, entry) is not client_avant

        with pytest.raises(ServiceValidationError, match="écritures en une heure"):
            await hass.services.async_call(DOMAIN, "definir_mode", {"mode": "arbitrage_horaire"}, blocking=True)
        assert len(cloud.updates) == 2   # rien n'est parti vers l'onduleur


async def test_diagnostics_masquent_secrets_et_identifiants(hass, cloud):
    from custom_components.ucaness.api import hash_password
    from custom_components.ucaness.diagnostics import async_get_config_entry_diagnostics

    entry = await _entry_with_options(hass, app_key="cle-app-test-123", app_secret="secret-app-test-456", write_enabled=True)
    assert _client(hass, entry).has_token          # le jeton existe bien côté client
    diag = await async_get_config_entry_diagnostics(hass, entry)
    texte = json.dumps(diag, ensure_ascii=False)

    for secret in ("user@example.org", hash_password("secret"), "cle-app-test-123", "secret-app-test-456", "jeton-test"):
        assert secret not in texte, secret
    for identifiant in ("testcode01", "S0000TEST", "REWTEST", "Maison Test"):
        assert identifiant not in texte, identifiant
    # Ce qui sert au diagnostic reste lisible.
    assert diag["donnees"]["valeurs"]["soc"] == pytest.approx(41.0)
    assert diag["entree"]["options"]["scan_interval"] == 60
    assert diag["client"] == {"session_ouverte": True, "cle_application_presente": True,
                              "origine_cle_application": "personnelle", "ecriture_autorisee": True}


# --- Tarif dynamique : actions de calcul (rien n'est envoyé) -------------------------------------
def _prix_jour(debut, valeurs):
    import datetime as dt
    return [{"debut": (debut + dt.timedelta(hours=h)).isoformat(), "prix": p} for h, p in enumerate(valeurs)]


async def test_optimiser_charge_calcule_sans_ecrire(hass, fake_client, fast_readback):
    import datetime as dt
    from homeassistant.util import dt as dt_util

    deja = len(FakeClient.instances)
    await _entry_with_options(hass, app_key="k", app_secret="s", write_enabled=True)
    debut = dt_util.now().replace(minute=0, second=0, microsecond=0)
    prix = _prix_jour(debut, [0.08] * 4 + [0.30] * 20)
    solaire = [{"debut": (debut + dt.timedelta(hours=h)).isoformat(), "kwh": 0.0} for h in range(24)]
    resp = await hass.services.async_call(
        DOMAIN, "optimiser_charge",
        {"prix": prix, "conso": [0.8] * 24, "solaire": solaire, "capacite_kwh": 10, "plancher_pct": 10,
         "soc_pct": 10, "puissance_charge_kw": 3},
        blocking=True, return_response=True,
    )
    assert resp["valide"] is True
    assert 1 <= resp["nombre_plages"] <= 3
    assert resp["prochaine_plage"] is not None or resp["charge_en_cours"] is True
    assert resp["gain_estime_eur"] > 0
    assert all(c.writes == [] for c in FakeClient.instances[deja:])


async def test_optimiser_charge_repli_sur_sans_prevision(hass, fake_client, fast_readback):
    from homeassistant.util import dt as dt_util

    await _entry_with_options(hass, app_key="k", app_secret="s")
    resp = await hass.services.async_call(
        DOMAIN, "optimiser_charge",
        {"prix": _prix_jour(dt_util.now(), [0.1] * 24), "conso": [0.5] * 24, "solaire": [],
         "capacite_kwh": 10, "plancher_pct": 10, "soc_pct": 50, "puissance_charge_kw": 3},
        blocking=True, return_response=True,
    )
    assert resp["valide"] is False and resp["plages"] == []
    assert "repli sûr" in resp["justification"]


async def test_plages_depuis_plan_emhass(hass, fake_client):
    import datetime as dt
    from homeassistant.util import dt as dt_util

    await _entry_with_options(hass, app_key="k", app_secret="s")
    t0 = dt_util.now().replace(minute=0, second=0, microsecond=0) + dt.timedelta(hours=1)
    plan = [{"date": (t0 + dt.timedelta(minutes=30 * i)).isoformat(), "p_batt": -3000 if i < 4 else 800,
             "p_grid": 3200 if i < 4 else 0} for i in range(20)]
    resp = await hass.services.async_call(DOMAIN, "plages_depuis_plan", {"plan": plan}, blocking=True, return_response=True)
    assert resp["valide"] is True
    assert resp["charge_reseau_kwh"] == 6.0
    assert len(resp["plages"]) in (1, 2)


def test_services_yaml_selecteurs_valides():
    """Home Assistant refuse tout services.yaml dont un sélecteur est invalide (descriptions perdues)."""
    import yaml
    from homeassistant.helpers import selector

    d = yaml.safe_load((pathlib.Path(__file__).parents[1] / "custom_components" / "ucaness" / "services.yaml").read_text())
    for service, conf in d.items():
        for champ, f in (conf.get("fields") or {}).items():
            selector.validate_selector(f["selector"])


# ------------------------------------------------------------------ réglages dans l'intégration
PAQUETS = pathlib.Path(__file__).parents[1] / "pilotage" / "packages"


async def _entrees_du_pilotage(hass):
    """Les vraies entrées des packages batterie et tarif (celles que lit le pilotage)."""
    from homeassistant.setup import async_setup_component
    from homeassistant.util.yaml import load_yaml

    bat, tarif = (load_yaml(str(PAQUETS / n)) for n in ("jarvis_batterie.yaml", "jarvis_tarif.yaml"))
    for domaine in ("input_number", "input_select", "input_boolean", "input_datetime"):
        assert await async_setup_component(hass, domaine, {domaine: {**bat.get(domaine, {}), **tarif.get(domaine, {})}})
    # Sans valeur restaurée, une liste de choix prend sa première option (« Détection automatique »).
    await hass.async_block_till_done()


async def test_reglages_crees_et_vides_au_depart(hass, fake_client):
    from custom_components.ucaness.reglages import REGLAGES

    await _create_entry(hass)
    await hass.async_block_till_done()
    for r in REGLAGES:
        etat = hass.states.get(f"{r.type}.ucaness_{r.cle}")
        assert etat is not None, r.cle
        assert etat.state == "unknown", r.cle       # jamais renseigné : pas de valeur inventée


async def test_reglage_enregistre_sans_recharger_l_integration(hass, fake_client):
    entry = await _entry_with_options(hass)
    coordinateur = entry.runtime_data
    await hass.services.async_call("number", "set_value", {"entity_id": "number.ucaness_capacite", "value": 10.24}, blocking=True)
    await hass.services.async_call("select", "select_option", {"entity_id": "select.ucaness_type_tarif", "option": "base"}, blocking=True)
    await hass.services.async_call("time", "set_value", {"entity_id": "time.ucaness_hc_debut", "time": "23:00:00"}, blocking=True)
    await hass.services.async_call("switch", "turn_on", {"entity_id": "switch.ucaness_hc_jours_non_ouvres"}, blocking=True)
    await hass.async_block_till_done()
    assert entry.options["reglages"] == {"capacite": 10.24, "type_tarif": "Base", "hc_debut": "23:00:00", "hc_jours_non_ouvres": True}
    assert float(hass.states.get("number.ucaness_capacite").state) == pytest.approx(10.24)
    assert hass.states.get("select.ucaness_type_tarif").state == "base"      # clé traduite ; l'entrée garde « Base »
    assert hass.states.get("time.ucaness_hc_debut").state == "23:00:00"
    assert hass.states.get("switch.ucaness_hc_jours_non_ouvres").state == "on"
    assert entry.runtime_data is coordinateur            # pas de rechargement, pas de nouvelle connexion


async def test_reglage_hors_bornes_refuse(hass, fake_client):
    from custom_components.ucaness import reglages

    entry = await _entry_with_options(hass)
    with pytest.raises(ServiceValidationError):
        await reglages.async_definir(hass, entry, {"capacite": 400})
    with pytest.raises(ServiceValidationError):
        await reglages.async_definir(hass, entry, {"type_tarif": "Tempo"})
    with pytest.raises(ServiceValidationError):
        await reglages.async_definir(hass, entry, {"inconnu": 1})
    assert "reglages" not in entry.options


async def test_reglage_et_entree_du_package_une_seule_valeur(hass, fake_client):
    """Tant que le pilotage lit ses entrées, l'entrée est la référence : écrire le réglage la met à
    jour, la modifier met à jour le réglage."""
    await _entrees_du_pilotage(hass)
    entry = await _entry_with_options(hass)
    await hass.services.async_call("number", "set_value", {"entity_id": "number.ucaness_capacite", "value": 10.24}, blocking=True)
    await hass.services.async_call("time", "set_value", {"entity_id": "time.ucaness_hc_fin", "time": "06:00:00"}, blocking=True)
    await hass.services.async_call("select", "select_option", {"entity_id": "select.ucaness_type_tarif", "option": "base"}, blocking=True)
    await hass.services.async_call("switch", "turn_on", {"entity_id": "switch.ucaness_hc_jours_non_ouvres"}, blocking=True)
    await hass.async_block_till_done()
    assert float(hass.states.get("input_number.jarvis_batterie_capacite").state) == pytest.approx(10.24)
    assert hass.states.get("input_datetime.jarvis_hc_fin").state == "06:00:00"
    assert hass.states.get("input_select.jarvis_type_tarif").state == "Base"
    assert hass.states.get("input_boolean.jarvis_hc_jours_non_ouvres").state == "on"

    # Modification dans Paramètres > Entrées : le réglage de l'intégration suit.
    await hass.services.async_call("input_number", "set_value", {"entity_id": "input_number.jarvis_batterie_capacite", "value": 15}, blocking=True)
    await hass.async_block_till_done()
    assert float(hass.states.get("number.ucaness_capacite").state) == pytest.approx(15)
    assert entry.runtime_data is not None


async def test_options_conservent_les_reglages(hass, fake_client):
    from custom_components.ucaness import reglages

    entry = await _entry_with_options(hass)
    await reglages.async_definir(hass, entry, {"capacite": 10.24})
    result = await hass.config_entries.options.async_init(entry.entry_id)
    await hass.config_entries.options.async_configure(result["flow_id"], {"scan_interval": 90, "write_enabled": False})
    await hass.async_block_till_done()
    assert entry.options["scan_interval"] == 90
    assert entry.options["reglages"] == {"capacite": 10.24}


async def test_diagnostics_masquent_les_reglages(hass, cloud):
    from custom_components.ucaness import reglages
    from custom_components.ucaness.diagnostics import async_get_config_entry_diagnostics

    entry = await _entry_with_options(hass)
    await reglages.async_definir(hass, entry, {"prix_hp": 0.31234, "capacite": 10.24})
    texte = json.dumps(await async_get_config_entry_diagnostics(hass, entry), default=str)
    assert "0.31234" not in texte and "10.24" not in texte


# ------------------------------------------------------------------ écrans de questions
async def _flux(hass, cle):
    from custom_components.ucaness.repairs import async_create_fix_flow

    entry = hass.config_entries.async_entries(DOMAIN)[0]
    issue = next(i for i in ir.async_get(hass).issues.values() if i.domain == DOMAIN and i.translation_key == f"etape_{cle}")
    assert issue.is_fixable
    flux = await async_create_fix_flow(hass, issue.issue_id, issue.data)
    flux.hass = hass
    return flux, entry


async def test_question_batterie(hass, fake_client):
    """Capacité proposée d'après le nombre de modules lu, confirmée par l'utilisateur, recopiée
    dans l'entrée du pilotage ; l'assistant passe à l'étape suivante."""
    await _entrees_du_pilotage(hass)
    await _create_entry(hass)
    await _relire(hass)
    assert _issues(hass) == ["etape_batterie"]
    flux, entry = await _flux(hass, "batterie")
    ecran = await flux.async_step_init()
    assert ecran["type"] is FlowResultType.FORM
    modules = entry.runtime_data.data["values"]["battery_modules"]
    assert ecran["description_placeholders"]["modules"] == str(int(modules))
    assert ecran["description_placeholders"]["proposition"] == f"{round(modules * 5.12, 2):g}"

    refus = await flux.async_step_init({"capacite": 0, "plancher": 20, "puissance_charge": 3})
    assert refus["errors"] == {"capacite": "capacite_nulle"}
    fin = await flux.async_step_init({"capacite": 10.24, "plancher": 15, "puissance_charge": 3.3})
    assert fin["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    assert float(hass.states.get("input_number.jarvis_batterie_capacite").state) == pytest.approx(10.24)
    assert float(hass.states.get("input_number.jarvis_batterie_plancher").state) == pytest.approx(15)
    assert float(hass.states.get("number.ucaness_puissance_charge").state) == pytest.approx(3.3)
    assert _issues(hass) == ["etape_contrat"]


@pytest.mark.parametrize(("reponses", "ecran_attendu", "gain"), [
    ({"type_tarif": "Heures pleines / heures creuses", "prix_hp": 0.30, "prix_hc": 0.18}, "bilan", "9,1"),            # 0,95² × 0,30 − 0,18
    ({"type_tarif": "Heures pleines / heures creuses", "prix_hp": 0.22, "prix_hc": 0.21}, "bilan_non_rentable", "1,1"),   # 0,95² × 0,22 − 0,21
    ({"type_tarif": "Base", "prix_hp": 0.25}, "bilan_base", "0,0"),
])
async def test_question_contrat(hass, fake_client, reponses, ecran_attendu, gain):
    hass.config.language = "fr"     # gain affiché avec une virgule
    await _entrees_du_pilotage(hass)
    await _create_entry(hass)
    await hass.services.async_call("number", "set_value", {"entity_id": "number.ucaness_capacite", "value": 10.24}, blocking=True)
    await _relire(hass)
    assert _issues(hass) == ["etape_contrat"]
    flux, entry = await _flux(hass, "contrat")
    assert (await flux.async_step_init())["type"] is FlowResultType.FORM
    bilan = await flux.async_step_init({**reponses, "hc_debut": "23:00:00", "hc_fin": "06:00:00", "hc_jours_non_ouvres": True})
    assert bilan["step_id"] == ecran_attendu
    assert bilan["description_placeholders"]["gain"] == gain
    # Rien n'est enregistré avant la validation du bilan.
    assert float(hass.states.get("input_number.jarvis_prix_hp").state) == 0
    fin = await getattr(flux, f"async_step_{ecran_attendu}")({})
    assert fin["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    assert float(hass.states.get("input_number.jarvis_prix_hp").state) == pytest.approx(reponses["prix_hp"])
    assert hass.states.get("input_select.jarvis_type_tarif").state == reponses["type_tarif"]
    assert hass.states.get("input_datetime.jarvis_hc_debut").state == "23:00:00"
    assert hass.states.get("input_boolean.jarvis_hc_jours_non_ouvres").state == "on"
    assert _issues(hass) == ["etape_jours_ouvres"]


async def test_question_contrat_prix_manquant(hass, fake_client):
    await _entrees_du_pilotage(hass)
    await _create_entry(hass)
    await hass.services.async_call("number", "set_value", {"entity_id": "number.ucaness_capacite", "value": 10.24}, blocking=True)
    await _relire(hass)
    flux, _ = await _flux(hass, "contrat")
    refus = await flux.async_step_init({"type_tarif": "Heures pleines / heures creuses", "prix_hp": 0.30})
    assert refus["errors"] == {"prix_hc": "prix_nul"}
    refus = await flux.async_step_init({"type_tarif": "Base", "prix_hp": 0})
    assert refus["errors"] == {"prix_hp": "prix_nul"}


# ------------------------------------------------------------------ évaluer des offres
async def test_evaluer_offres_calcul_seul(hass, cloud):
    import datetime as dt
    from homeassistant.util import dt as dt_util

    await _entry_with_options(hass, app_key="k", app_secret="s", write_enabled=True)
    debut = dt_util.now().replace(hour=0, minute=0, second=0, microsecond=0) - dt.timedelta(days=40)
    heures = [debut + dt.timedelta(hours=h) for h in range(24 * 40)]
    soutirage = [{"debut": h.isoformat(), "kwh": 2.0 if (h.hour >= 23 or h.hour < 6) else 0.2} for h in heures]
    aujourdhui = dt_util.now().date().isoformat()
    unique = {"nom": "Prix unique", "fournisseur": "Fournisseur A", "formule": "base",
              "abonnement_eur_an": {"6": 150, "9": 190}, "prix_kwh": {"base": 0.25},
              "source": "https://exemple.invalid/a", "date_prix": aujourdhui}
    nuit = {"nom": "Nuit", "fournisseur": "Fournisseur B", "formule": "hphc",
            "abonnement_eur_an": {"6": 160}, "prix_kwh": {"hp": 0.30, "hc": 0.20},
            "plages_hc": [{"debut": "2230", "fin": "0630"}], "source": "https://exemple.invalid/b", "date_prix": aujourdhui}
    tempo = {"nom": "Couleurs", "formule": "tempo", "abonnement_eur_an": {"6": 160}, "prix_kwh": {"bleu": 0.2}}
    resp = await hass.services.async_call(DOMAIN, "evaluer_offres", {
        "offres": [unique, nuit, tempo], "contrat_actuel": unique, "soutirage": soutirage, "puissance_kva": 6,
        "puissances_max_kva": [2.5] * 40,       # pointe de 2,5 kVA : 3 kVA suffiraient
    }, blocking=True, return_response=True)
    assert [l["nom"] for l in resp["classement"]] == ["Nuit", "Prix unique"]
    assert resp["classement"][0]["ecart_avec_contrat_actuel_eur_an"] < 0
    assert resp["classement"][0]["fiabilite"] == "indicatif"
    assert resp["offres_ecartees"][0]["nom"] == "Couleurs"
    assert resp["puissance"]["conseil"] == "baisser" and resp["puissance"]["sur"] is False
    assert cloud.updates == []          # rien n'est parti vers l'onduleur

    # Tempo complet, avec la couleur de deux jours mesurés.
    tempo_complet = {"nom": "Tempo", "formule": "tempo", "abonnement_eur_an": {"6": 160},
                     "prix_kwh": {"bleu_hp": 0.16, "bleu_hc": 0.13, "blanc_hp": 0.19, "blanc_hc": 0.15,
                                  "rouge_hp": 0.70, "rouge_hc": 0.16},
                     "jours_tempo": {"bleu": 300, "blanc": 43, "rouge": 22},
                     "source": "https://exemple.invalid/t", "date_prix": aujourdhui}
    j1, j2 = (debut + dt.timedelta(days=3)).date().isoformat(), (debut + dt.timedelta(days=4)).date().isoformat()
    resp = await hass.services.async_call(DOMAIN, "evaluer_offres", {
        "offres": [unique, tempo_complet], "soutirage": soutirage, "puissance_kva": 6,
        "couleurs_tempo": {j1: "Rouge", j2: "blanc"},
    }, blocking=True, return_response=True)
    noms = {l["nom"]: l for l in resp["classement"]}
    assert set(noms) == {"Prix unique", "Tempo"} and resp["offres_ecartees"] == []
    assert any("Aucun jour bleu mesuré" in r for r in noms["Tempo"]["remarques"])
    with pytest.raises(vol.Invalid):
        await hass.services.async_call(DOMAIN, "evaluer_offres", {
            "offres": [tempo_complet], "soutirage": soutirage, "puissance_kva": 6, "couleurs_tempo": {j1: "vert"},
        }, blocking=True, return_response=True)


# ------------------------------------------------------------------ batterie sans panneaux
async def _detail_sans_solaire(self, code, tz=3600):
    """Réponse du portail d'un onduleur qui n'a jamais rien produit (batterie sans panneaux)."""
    detail = fx("detail_load")
    for cle in ("solar_power", "usage_solar_today", "usage_solar_month", "usage_solar_total"):
        detail["status"][cle] = 0
    return detail


async def test_production_mesuree_la_question_des_panneaux_n_est_pas_posee(hass, fake_client):
    """L'onduleur a déjà mesuré une production : l'assistant sait qu'il y a des panneaux."""
    await _entrees_du_pilotage(hass)
    await _create_entry(hass)
    await hass.services.async_call("number", "set_value", {"entity_id": "number.ucaness_capacite", "value": 10.24}, blocking=True)
    await _relire(hass)
    assert "solaire" in hass.states.get("sensor.ucaness_installation").attributes["etapes_faites"]
    assert _issues(hass) == ["etape_contrat"]
    assert hass.states.get("switch.ucaness_solaire").state == "unknown"       # constaté, pas déclaré


async def test_batterie_sans_panneaux(hass, fake_client):
    """Aucune production mesurée : la question est posée ; sans panneaux, la prévision solaire
    n'est plus demandée et l'installation peut passer en simulation."""
    with patch.object(FakeClient, "get_detail", _detail_sans_solaire):
        await _entrees_du_pilotage(hass)
        await _create_entry(hass)
        await hass.services.async_call("number", "set_value", {"entity_id": "number.ucaness_capacite", "value": 10.24}, blocking=True)
        await _relire(hass)
        assert _issues(hass) == ["etape_solaire"]
        flux, entry = await _flux(hass, "solaire")
        assert (await flux.async_step_init())["type"] is FlowResultType.FORM
        fin = await flux.async_step_init({"solaire": False})
        assert fin["type"] is FlowResultType.CREATE_ENTRY
        await hass.async_block_till_done()
        assert entry.options["reglages"]["solaire"] is False
        assert hass.states.get("switch.ucaness_solaire").state == "off"
        # Le pilotage est prévenu : il calculera la recharge de nuit sans prévision solaire.
        assert hass.states.get("input_select.jarvis_solaire").state == "Sans panneaux"
        assert _issues(hass) == ["etape_contrat"]

        hass.states.async_set("input_boolean.jarvis_mode_simulation", "on")
        for entite, valeur in (("number.ucaness_prix_hp", 0.30), ("number.ucaness_prix_hc", 0.18)):
            await hass.services.async_call("number", "set_value", {"entity_id": entite, "value": valeur}, blocking=True)
        hass.states.async_set("binary_sensor.workday_sensor", "on")
        await _relire(hass)
        etat = hass.states.get("sensor.ucaness_installation")
        assert etat.state == "en_simulation"
        assert "prevision_solaire" in etat.attributes["etapes_faites"]
        assert _issues(hass) == ["etape_notifications"]


async def test_reglage_solaire_suit_le_choix_du_pilotage(hass, fake_client):
    """« Batterie : panneaux solaires » du package : un choix net fait foi ; en détection
    automatique, c'est la valeur enregistrée (ou la production mesurée) qui compte."""
    await _entrees_du_pilotage(hass)
    await _create_entry(hass)
    await hass.async_block_till_done()
    assert hass.states.get("input_select.jarvis_solaire").state == "Détection automatique"
    assert hass.states.get("switch.ucaness_solaire").state == "unknown"
    await hass.services.async_call("input_select", "select_option", {"entity_id": "input_select.jarvis_solaire", "option": "Sans panneaux"}, blocking=True)
    await hass.async_block_till_done()
    assert hass.states.get("switch.ucaness_solaire").state == "off"
    await hass.services.async_call("switch", "turn_on", {"entity_id": "switch.ucaness_solaire"}, blocking=True)
    await hass.async_block_till_done()
    assert hass.states.get("input_select.jarvis_solaire").state == "Avec panneaux"
    assert hass.states.get("switch.ucaness_solaire").state == "on"


# ------------------------------------------------------------------ clé d'application livrée
@pytest.fixture
def cle_livree(monkeypatch):
    """Clé livrée avec l'intégration (valeurs INVENTÉES)."""
    from custom_components.ucaness import cle_application

    monkeypatch.setattr(cle_application, "CLE_LIVREE", "cle-livree-essai")
    monkeypatch.setattr(cle_application, "SECRET_LIVRE", "secret-livre-essai")


@pytest.mark.parametrize(("options", "attendu"), [
    ({}, ("cle-livree-essai", "secret-livre-essai", "livree")),
    ({"app_key": "perso", "app_secret": "s-perso"}, ("perso", "s-perso", "personnelle")),
    ({"app_key": "perso", "app_secret": ""}, ("cle-livree-essai", "secret-livre-essai", "livree")),   # clé incomplète
    ({"app_key": "", "app_secret": "s-perso"}, ("cle-livree-essai", "secret-livre-essai", "livree")),  # champ de clé vidé
    ({"app_key": "  ", "app_secret": " "}, ("cle-livree-essai", "secret-livre-essai", "livree")),
])
def test_cle_effective(cle_livree, options, attendu):
    from custom_components.ucaness.cle_application import cle_effective

    assert cle_effective(options) == attendu


def test_cle_effective_sans_cle_livree(monkeypatch):
    """Dépôt sans clé livrée : seule une clé personnelle complète sert."""
    from custom_components.ucaness import cle_application
    from custom_components.ucaness.cle_application import cle_effective

    monkeypatch.setattr(cle_application, "CLE_LIVREE", "")
    monkeypatch.setattr(cle_application, "SECRET_LIVRE", "")

    assert cle_effective({}) == ("", "", None)
    assert cle_effective({"app_key": "perso", "app_secret": "s"}) == ("perso", "s", "personnelle")


async def test_cle_livree_transmise_au_client(hass, fake_client, cle_livree):
    """Aucune clé saisie : le client reçoit la clé livrée et l'écriture fonctionne."""
    FakeClient.instances.clear()
    await _entry_with_options(hass, write_enabled=True)
    assert FakeClient.instances[-1].app_key == "cle-livree-essai"
    resp = await hass.services.async_call(DOMAIN, "tester_api", {}, blocking=True, return_response=True)
    assert resp["inverter_model"] == "mr"


async def test_cle_personnelle_passe_avant_la_cle_livree(hass, fake_client, cle_livree):
    FakeClient.instances.clear()
    await _entry_with_options(hass, app_key="perso", app_secret="s-perso", write_enabled=True)
    assert FakeClient.instances[-1].app_key == "perso"


async def test_assistant_en_service_avec_la_cle_livree(hass, cloud, fast_readback, cle_livree):
    """Mode réel, écriture autorisée, aucune clé saisie : l'installation est « en service »."""
    for entite, valeur in (
        ("input_boolean.jarvis_mode_simulation", "off"), ("input_number.jarvis_batterie_capacite", "10.24"),
        ("input_select.jarvis_type_tarif", "Base"), ("input_number.jarvis_prix_hp", "0.25"),
        ("binary_sensor.workday_sensor", "on"),
    ):
        hass.states.async_set(entite, valeur)
    hass.states.async_set("sensor.solcast_pv_forecast_prevision_aujourdhui", "8", {"detailedHourly": [{"pv_estimate": 1.0}]})
    await _entry_with_options(hass, write_enabled=True)
    await _relire(hass)
    assert hass.states.get("sensor.ucaness_installation").state == "en_service"


async def test_diagnostics_origine_de_la_cle_sans_la_cle(hass, cloud, cle_livree):
    from custom_components.ucaness.diagnostics import async_get_config_entry_diagnostics

    entry = await _entry_with_options(hass, write_enabled=True)
    diag = await async_get_config_entry_diagnostics(hass, entry)
    assert diag["client"]["origine_cle_application"] == "livree"
    texte = json.dumps(diag, default=str)
    assert "cle-livree-essai" not in texte and "secret-livre-essai" not in texte


def test_fichier_de_cle_livree_coherent():
    """Le fichier livré contient la clé ET le secret, ou ni l'un ni l'autre (jamais à moitié)."""
    from custom_components.ucaness import cle_application as c

    assert isinstance(c.CLE_LIVREE, str) and isinstance(c.SECRET_LIVRE, str)
    assert bool(c.CLE_LIVREE.strip()) == bool(c.SECRET_LIVRE.strip())


# ------------------------------------------------------------------ simulateur « et si »
async def test_simuler_contrat_et_puissance(hass, cloud):
    import datetime as dt
    from unittest.mock import MagicMock
    from homeassistant.util import dt as dt_util

    await _entry_with_options(hass, app_key="k", app_secret="s", write_enabled=True)
    for e, v in (("input_number.jarvis_prix_hp", "0.30638"), ("input_number.jarvis_prix_hc", "0.1729"),
                 ("input_select.jarvis_type_tarif", "Heures pleines / heures creuses"),
                 ("input_datetime.jarvis_hc_debut", "23:00:00"), ("input_datetime.jarvis_hc_fin", "06:00:00"),
                 ("input_boolean.jarvis_hc_jours_non_ouvres", "on"), ("input_boolean.jarvis_mode_simulation", "off")):
        hass.states.async_set(e, v)
    fin = dt_util.now().replace(minute=0, second=0, microsecond=0)
    heures = [fin - dt.timedelta(hours=h) for h in range(1, 24 * 30 + 1)]

    def stats(_hass, debut, fin_, ids, period, units, types):
        (eid,) = ids
        if "change" in types:
            return {eid: [{"start": h.timestamp(), "change": 1.0 if 7 <= h.hour < 22 else 0.4} for h in heures]}
        return {eid: [{"start": h.timestamp(), "max": 3500.0 if h.hour == 19 else 800.0} for h in heures]}

    instance = MagicMock()
    instance.async_add_executor_job = hass.async_add_executor_job
    with patch("homeassistant.components.recorder.get_instance", return_value=instance), \
         patch("homeassistant.components.recorder.statistics.statistics_during_period", side_effect=stats):
        r = await hass.services.async_call(DOMAIN, "simuler", {
            "question": "contrat", "puissance_actuelle_kva": 10, "abonnement_actuel_eur_an": 267}, blocking=True, return_response=True)
        p = await hass.services.async_call(DOMAIN, "simuler", {
            "question": "puissance", "puissance_actuelle_kva": 12}, blocking=True, return_response=True)
    noms = [l["nom"] for l in r["classement"]]
    assert "Tempo (tarif réglementé) (12 kVA)" in noms and "Heures creuses (tarif réglementé) (9 kVA)" in noms
    assert r["contrat_actuel"]["nom"] == "Contrat actuel" and r["contrat_actuel"]["jours_mesures"] == 30
    assert r["puissance_kva"] == 10 and r["question"] == "contrat"
    assert p["question"] == "puissance" and p["pointe_mesuree_kva"] == 3.5 and p["conseil"] == "baisser"
    assert p["puissance_recommandee_kva"] == 6 and p["sur"] is False
    assert cloud.updates == []


async def test_simuler_selon_le_pays(hass, cloud):
    """Portugal : offres réglementées de l'ERSE ; Espagne : pas d'offre de référence, la raison est dite."""
    import datetime as dt
    from unittest.mock import MagicMock
    from homeassistant.util import dt as dt_util

    await _entry_with_options(hass, app_key="k", app_secret="s", write_enabled=True)
    fin = dt_util.now().replace(minute=0, second=0, microsecond=0)
    heures = [fin - dt.timedelta(hours=h) for h in range(1, 24 * 30 + 1)]

    def stats(_hass, debut, fin_, ids, period, units, types):
        (eid,) = ids
        if "change" in types:
            return {eid: [{"start": h.timestamp(), "change": 0.5} for h in heures]}
        return {eid: [{"start": h.timestamp(), "max": 3200.0} for h in heures]}

    instance = MagicMock()
    instance.async_add_executor_job = hass.async_add_executor_job
    with patch("homeassistant.components.recorder.get_instance", return_value=instance), \
         patch("homeassistant.components.recorder.statistics.statistics_during_period", side_effect=stats):
        hass.config.country = "PT"
        pt = await hass.services.async_call(DOMAIN, "simuler", {"question": "contrat"}, blocking=True, return_response=True)
        p = await hass.services.async_call(DOMAIN, "simuler", {"question": "puissance", "puissance_actuelle_kva": 6.9},
                                           blocking=True, return_response=True)
        hass.config.country = "ES"
        es = await hass.services.async_call(DOMAIN, "simuler", {"question": "contrat"}, blocking=True, return_response=True)
        es_offres = await hass.services.async_call(DOMAIN, "simuler", {"question": "contrat", "offres": [
            {"nom": "Tres periodos", "formule": "plages", "structure": "es_2.0td", "abonnement_eur_an": {"4.6": 160},
             "prix_kwh": {"punta": 0.26, "llano": 0.18, "valle": 0.14}, "taxes_comprises": False}]},
            blocking=True, return_response=True)
    assert pt["pays"] == "PT" and pt["puissance_kva"] == 6.9
    assert {l["nom"] for l in pt["classement"]} == {
        "Simples (tarifa regulada)", "Bi-horária, ciclo diário (tarifa regulada)", "Tri-horária, ciclo diário (tarifa regulada)"}
    assert all(any("hors TVA" in r for r in l["remarques"]) for l in pt["classement"])
    assert p["pays"] == "PT" and p["puissance_recommandee_kva"] == 4.6
    assert es["pays"] == "ES" and es["classement"] == [] and "es_2.0td" in es["limites"][0]
    assert es_offres["classement"][0]["nom"] == "Tres periodos" and es_offres["classement"][0]["formule"] == "plages"


# ------------------------------------------------------------------ compteur au point de raccordement (lot 1)

async def test_options_compteur_reseau_enregistre_sans_toucher_au_reste(hass, fake_client):
    hass.states.async_set("sensor.shellyproem50_puissance", "250", {"device_class": "power", "unit_of_measurement": "W"})
    entry = await _entry_with_options(hass, app_key="k", app_secret="s")
    flow = await hass.config_entries.options.async_init(entry.entry_id)
    flow = await hass.config_entries.options.async_configure(flow["flow_id"], {
        "scan_interval": 60, "app_key": "k", "app_secret": "", "write_enabled": False, "configurer_mesure": True})
    assert flow["step_id"] == "mesure_reseau"
    flow = await hass.config_entries.options.async_configure(
        flow["flow_id"], {"entites": ["sensor.shellyproem50_puissance"], "sens": "inverse"})
    assert flow["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    assert entry.options["mesure_reseau"] == {"entites": ["sensor.shellyproem50_puissance"], "sens": -1}
    assert entry.options["app_key"] == "k"


async def test_options_compteur_quatre_entites_refusees(hass, fake_client):
    entry = await _entry_with_options(hass)
    flow = await hass.config_entries.options.async_init(entry.entry_id)
    flow = await hass.config_entries.options.async_configure(flow["flow_id"], {
        "scan_interval": 60, "app_key": "", "app_secret": "", "write_enabled": False, "configurer_mesure": True})
    for i in range(4):
        hass.states.async_set(f"sensor.p{i}", "1", {"device_class": "power", "unit_of_measurement": "W"})
    flow = await hass.config_entries.options.async_configure(
        flow["flow_id"], {"entites": [f"sensor.p{i}" for i in range(4)], "sens": "normal"})
    assert flow["errors"] == {"entites": "trois_phases_au_plus"}


async def test_mesure_locale_triphasee_et_surplus(hass, fake_client):
    for nom, valeur in (("l1", "400"), ("l2", "-1.9"), ("l3", "-300")):
        hass.states.async_set(f"sensor.{nom}", valeur, {"device_class": "power", "unit_of_measurement": "kW" if nom == "l2" else "W"})
    await _entry_with_options(hass, mesure_reseau={"entites": ["sensor.l1", "sensor.l2", "sensor.l3"], "sens": 1})
    reseau = hass.states.get("sensor.ucaness_reseau_mesure")
    assert float(reseau.state) == -1800
    assert reseau.attributes["source"] == "locale" and reseau.attributes["pilotable"] is True
    assert reseau.attributes["phases_w"] == {"sensor.l1": 400, "sensor.l2": -1900, "sensor.l3": -300}
    assert float(hass.states.get("sensor.ucaness_surplus").state) == 1800
    hass.states.async_set("sensor.l2", "0", {"device_class": "power", "unit_of_measurement": "kW"})
    await hass.async_block_till_done()
    assert float(hass.states.get("sensor.ucaness_reseau_mesure").state) == 100


async def test_sans_compteur_repli_sur_l_uhome_sans_pilotage(hass, fake_client):
    await _entry_with_options(hass, scan_interval=60)
    reseau = hass.states.get("sensor.ucaness_reseau_mesure")
    assert reseau.attributes["source"] in ("cloud", "cloud_mesure", None)
    assert reseau.attributes["pilotable"] is False
    issues = [i for (d, i) in ir.async_get(hass).issues if d == DOMAIN and i.startswith("mesure_")]
    assert issues == []                                  # pas de compteur choisi : rien à signaler


async def test_compteur_perime_signale_apres_cinq_minutes(hass, fake_client, freezer):
    from pytest_homeassistant_custom_component.common import async_fire_time_changed
    hass.states.async_set("sensor.em", "500", {"device_class": "power", "unit_of_measurement": "W"})
    entry = await _entry_with_options(hass, mesure_reseau={"entites": ["sensor.em"], "sens": 1})
    issue_id = f"mesure_mesure_perimee_{entry.entry_id}"
    for _ in range(4):                                   # 4 × 60 s : périmée mais pas encore signalée
        freezer.tick(timedelta(seconds=60))
        async_fire_time_changed(hass)
        await hass.async_block_till_done()
    assert hass.states.get("sensor.ucaness_reseau_mesure").attributes["pilotable"] is False
    assert ir.async_get(hass).async_get_issue(DOMAIN, issue_id) is None
    for _ in range(4):
        freezer.tick(timedelta(seconds=60))
        async_fire_time_changed(hass)
        await hass.async_block_till_done()
    assert ir.async_get(hass).async_get_issue(DOMAIN, issue_id) is not None
    hass.states.async_set("sensor.em", "520", {"device_class": "power", "unit_of_measurement": "W"})
    await hass.async_block_till_done()
    assert ir.async_get(hass).async_get_issue(DOMAIN, issue_id) is None
    assert hass.states.get("sensor.ucaness_reseau_mesure").attributes["pilotable"] is True


async def test_unite_inconnue_signalee(hass, fake_client):
    hass.states.async_set("sensor.linky_papp", "1200", {"device_class": "power", "unit_of_measurement": "VA"})
    entry = await _entry_with_options(hass, mesure_reseau={"entites": ["sensor.linky_papp"], "sens": 1})
    assert ir.async_get(hass).async_get_issue(DOMAIN, f"mesure_unite_inconnue_{entry.entry_id}") is not None


# ------------------------------------------------------------------ routage du surplus, simulation (lot 2)

CE_OPTIONS = {"charges": [{"id": "switch.chauffe_eau", "nom": "Chauffe-eau", "type": "resistif", "priorite": 1,
                           "puissance_w": 2000, "mode": "surplus", "part_solaire": 1.0, "plage": None}]}


async def test_options_charge_sur_le_surplus(hass, fake_client):
    hass.states.async_set("switch.chauffe_eau", "off")
    entry = await _entry_with_options(hass)
    flow = await hass.config_entries.options.async_init(entry.entry_id)
    flow = await hass.config_entries.options.async_configure(flow["flow_id"], {
        "scan_interval": 60, "app_key": "", "app_secret": "", "write_enabled": False, "configurer_routage": True})
    assert flow["step_id"] == "routage_usage"
    flow = await hass.config_entries.options.async_configure(flow["flow_id"], {"usage": "piscine"})
    assert flow["step_id"] == "routage_charge"
    flow = await hass.config_entries.options.async_configure(flow["flow_id"], {
        "entite": "switch.chauffe_eau", "nom": "Chauffe-eau", "type": "resistif", "puissance_w": 2000,
        "priorite": 1, "mode": "surplus", "part_solaire": 100, "plage_debut": "10:00:00", "plage_fin": "17:00:00"})
    assert flow["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    [charge] = entry.options["routage"]["charges"]
    assert charge["plage"] == ["10:00", "17:00"] and charge["part_solaire"] == 1.0 and charge["priorite"] == 1


async def test_options_chauffe_eau_questionnaire_et_conseil(hass, fake_client):
    hass.states.async_set("switch.ballon", "off")
    hass.states.async_set("sensor.ballon_temp", "50", {"device_class": "temperature", "unit_of_measurement": "°C"})
    entry = await _entry_with_options(hass)
    flow = await hass.config_entries.options.async_init(entry.entry_id)
    flow = await hass.config_entries.options.async_configure(flow["flow_id"], {
        "scan_interval": 60, "app_key": "", "app_secret": "", "write_enabled": False, "configurer_routage": True})
    flow = await hass.config_entries.options.async_configure(flow["flow_id"], {"usage": "chauffe_eau"})
    assert flow["step_id"] == "routage_ballon"
    flow = await hass.config_entries.options.async_configure(flow["flow_id"], {
        "technologie": "resistif", "commande": "permanent", "puissance_w": 2400, "volume_l": 200,
        "consigne_c": 55, "sonde": "sensor.ballon_temp"})
    assert flow["step_id"] == "routage_charge"
    assert "Electric water heater" in flow["description_placeholders"]["conseil"]   # langue du système : anglais
    flow = await hass.config_entries.options.async_configure(flow["flow_id"], {
        "entite": "switch.ballon", "usage": "chauffe_eau", "type": "resistif", "puissance_w": 2400,
        "priorite": 1, "mode": "surplus", "part_solaire": 100})
    assert flow["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    [charge] = entry.options["routage"]["charges"]
    assert charge["technologie"] == "resistif" and charge["sonde"] == "sensor.ballon_temp"
    assert charge["volume_l"] == 200 and charge["marche_min_s"] == 600 and charge["objectif_s"] == 2.5 * 3600


async def test_routage_simule_decide_journalise_et_ne_commande_rien(hass, fake_client):
    from homeassistant.core import callback as _cb
    appels = []
    hass.states.async_set("switch.chauffe_eau", "off")
    hass.states.async_set("sensor.em", "-2600", {"device_class": "power", "unit_of_measurement": "W"})

    @_cb
    def _espion(event):
        if event.data.get("domain") in ("switch", "homeassistant", "input_boolean"):
            appels.append(event.data)
    hass.bus.async_listen("call_service", _espion)
    await _entry_with_options(hass, mesure_reseau={"entites": ["sensor.em"], "sens": 1}, routage=CE_OPTIONS)
    etat = hass.states.get("sensor.ucaness_routage")
    assert etat.state == "1"
    [ce] = etat.attributes["charges"]
    assert ce["en_marche_simule"] is True and "priorité 1" in ce["motif"]
    assert etat.attributes["mode"] == "simulation" and etat.attributes["journal"][-1]["etat"] == "on"
    assert hass.states.get("switch.chauffe_eau").state == "off"           # rien n'a été commandé
    assert appels == []


async def test_routage_simule_repli_si_compteur_absent(hass, fake_client):
    hass.states.async_set("switch.chauffe_eau", "off")
    await _entry_with_options(hass, routage=CE_OPTIONS)                     # pas de compteur local
    [ce] = hass.states.get("sensor.ucaness_routage").attributes["charges"]
    assert ce["en_marche_simule"] is False and ce["contrainte"] == "mesure"


async def test_routage_sans_charge_indisponible(hass, fake_client):
    await _entry_with_options(hass, scan_interval=60)
    assert hass.states.get("sensor.ucaness_routage").state == "unavailable"


async def test_routage_simule_suit_le_soleil_dans_le_temps(hass, fake_client, freezer):
    from pytest_homeassistant_custom_component.common import async_fire_time_changed
    hass.states.async_set("switch.chauffe_eau", "off")
    hass.states.async_set("sensor.em", "-2600", {"device_class": "power", "unit_of_measurement": "W"})
    await _entry_with_options(hass, mesure_reseau={"entites": ["sensor.em"], "sens": 1}, routage=CE_OPTIONS)
    assert hass.states.get("sensor.ucaness_routage").state == "1"
    for _ in range(14):                                  # nuage : soutirage, 7 min par pas de 30 s
        freezer.tick(timedelta(seconds=30))
        hass.states.async_set("sensor.em", "1500", {"device_class": "power", "unit_of_measurement": "W"})
        async_fire_time_changed(hass)
        await hass.async_block_till_done()
    etat = hass.states.get("sensor.ucaness_routage")
    assert etat.state == "0" and etat.attributes["journal"][-1]["etat"] == "off"
    assert hass.states.get("switch.chauffe_eau").state == "off"



async def test_pince_uhome_suffit_aux_charges_lentes_seulement(hass, fake_client):
    """Choix B du 29/11/2026 : sans compteur local, la pince de l'UHome (API, 15 s) pilote les
    charges lentes (chauffe-eau thermodynamique) et pas les autres. Simulation : rien n'est commandé."""
    FakeClient.pince_w = -2600
    try:
        hass.states.async_set("switch.cet", "off")
        hass.states.async_set("switch.ce", "off")
        options = {"charges": [
            {"id": "switch.cet", "nom": "Magna Aqua", "type": "pac", "priorite": 1, "puissance_w": 700,
             "mode": "surplus", "part_solaire": 1.0, "plage": None},
            {"id": "switch.ce", "nom": "Résistance", "type": "resistif", "priorite": 2, "puissance_w": 1500,
             "mode": "surplus", "part_solaire": 1.0, "plage": None},
        ]}
        await _entry_with_options(hass, app_key="k", app_secret="s", routage=options)
        await hass.async_block_till_done()
        hass.data  # noqa: B018
        entry = hass.config_entries.async_entries(DOMAIN)[0]
        entry.runtime_data.routage.decider("essai")
        await hass.async_block_till_done()
        reseau = hass.states.get("sensor.ucaness_reseau_mesure")
        assert reseau.attributes["source"] == "cloud_mesure" and float(reseau.state) == -2600
        assert reseau.attributes["pilotable"] is False and reseau.attributes["pilotable_charges_lentes"] is True
        charges = {c["id"]: c for c in hass.states.get("sensor.ucaness_routage").attributes["charges"]}
        assert charges["switch.cet"]["en_marche_simule"] is True
        assert charges["switch.ce"]["en_marche_simule"] is False and charges["switch.ce"]["contrainte"] == "mesure"
        assert hass.states.get("switch.cet").state == "off"           # simulation : rien n'est commandé
    finally:
        FakeClient.pince_w = 420



async def test_pince_uhome_valeur_omise_vaut_zero(hass, fake_client):
    """Le cloud omet grid_power quand il vaut 0 : la pince reste lue (0 W), pas ignorée."""
    FakeClient.pince_w = None
    try:
        await _entry_with_options(hass, app_key="k", app_secret="s")
        await hass.async_block_till_done()
        reseau = hass.states.get("sensor.ucaness_reseau_mesure")
        assert reseau.attributes["source"] == "cloud_mesure" and float(reseau.state) == 0
    finally:
        FakeClient.pince_w = 420


# ------------------------------------------------------------------ fonctions et suggestions (lots 0 et 4)

async def test_fonctions_en_attente_puis_detectee(hass, fake_client):
    hass.states.async_set("sensor.em", "-500", {"device_class": "power", "unit_of_measurement": "W"})
    entry = await _entry_with_options(hass, mesure_reseau={"entites": ["sensor.em"], "sens": 1})
    fonctions = {f["cle"]: f for f in hass.states.get("sensor.ucaness_fonctions").attributes["fonctions"]}
    assert fonctions["chauffe_eau"]["statut"] == "en_attente"
    assert fonctions["chauffe_eau"]["message"] == "Chauffe-eau sur surplus · en attente d'un relais sur le chauffe-eau"
    assert fonctions["mode_alerte"]["statut"] == "en_attente" and fonctions["suivi"]["statut"] == "active"
    hass.states.async_set("switch.cet", "off")
    hass.config_entries.async_update_entry(entry, options={**entry.options, "routage": {"charges": [
        {"id": "switch.cet", "nom": "Magna Aqua", "usage": "chauffe_eau", "type": "pac", "priorite": 1,
         "puissance_w": 700, "mode": "surplus", "part_solaire": 1.0, "plage": None}]}})
    await hass.async_block_till_done()
    fonctions = {f["cle"]: f for f in hass.states.get("sensor.ucaness_fonctions").attributes["fonctions"]}
    assert fonctions["chauffe_eau"]["statut"] == "detectee"


async def test_suggestions_chiffrees_et_ne_plus_proposer(hass, fake_client):
    from datetime import date as _d
    entry = await _entry_with_options(hass, reglages={
        "type_tarif": "Heures pleines / heures creuses", "prix_hp": 0.25, "prix_hc": 0.18, "prix_injection": 0.04,
        "capacite": 15.36, "plancher": 13})
    jours = {_d(2026, 11, 1) + timedelta(days=i): 4.0 for i in range(20)}
    maison = {_d(2026, 11, 1) + timedelta(days=i): 16.8 for i in range(20)}

    async def faux_par_jour(entite, type_, n):
        return jours if "injection" in entite else maison
    fonctions = entry.runtime_data.fonctions
    fonctions._par_jour = faux_par_jour
    await fonctions.analyser()
    await hass.async_block_till_done()
    etat = hass.states.get("sensor.ucan_suggestions")
    sugg = {s["fonction"]: s for s in etat.attributes["suggestions"]}
    assert set(sugg) == {"chauffe_eau", "mode_alerte"} and etat.state == "2"
    assert sugg["chauffe_eau"]["euros_an"]["bas"] == round(2.0 * 365 * 0.14) and sugg["chauffe_eau"]["a_annoncer"]
    assert sugg["mode_alerte"]["euros_an"] is None and sugg["mode_alerte"]["heures_autonomie"] > 0
    await fonctions.analyser()                                  # même gain : plus à annoncer
    sugg = {s["fonction"]: s for s in hass.states.get("sensor.ucan_suggestions").attributes["suggestions"]}
    assert not sugg["chauffe_eau"]["a_annoncer"]
    await hass.services.async_call(DOMAIN, "ne_plus_proposer", {"fonction": "chauffe_eau"}, blocking=True)
    etat = hass.states.get("sensor.ucan_suggestions")
    assert [s["fonction"] for s in etat.attributes["suggestions"]] == ["mode_alerte"]
    assert etat.attributes["ne_plus_proposer"] == ["chauffe_eau"]
    await hass.services.async_call(DOMAIN, "ne_plus_proposer", {"fonction": "chauffe_eau", "retablir": True}, blocking=True)
    assert hass.states.get("sensor.ucan_suggestions").state == "2"
    with pytest.raises(ServiceValidationError):
        await hass.services.async_call(DOMAIN, "ne_plus_proposer", {"fonction": "inconnue"}, blocking=True)


async def test_suivi_apres_ajout_du_relais_du_ballon(hass, fake_client):
    """Le ballon est suggéré, puis son relais est déclaré : un suivi s'ouvre avec l'estimation d'avant,
    et le cumul solaire de la charge est comparé à l'estimation 30 jours plus tard."""
    from datetime import date as _d
    from homeassistant.util import dt as dt_util
    reglages = {"type_tarif": "Heures pleines / heures creuses", "prix_hp": 0.25, "prix_hc": 0.18,
                "prix_injection": 0.04, "capacite": 15.36, "plancher": 13}
    entry = await _entry_with_options(hass, reglages=reglages)
    jours = {_d(2026, 11, 1) + timedelta(days=i): 4.0 for i in range(20)}

    async def avant(entite, type_, n):
        return jours if "injection" in entite else {j: 16.8 for j in jours}
    entry.runtime_data.fonctions._par_jour = avant
    await entry.runtime_data.fonctions.analyser()
    assert hass.states.get("sensor.ucan_suggestions").attributes["suivis"] == []
    hass.states.async_set("switch.cet", "off")
    hass.config_entries.async_update_entry(entry, options={**entry.options, "routage": {"charges": [
        {"id": "switch.cet", "nom": "Magna Aqua", "usage": "chauffe_eau", "type": "pac", "priorite": 1,
         "puissance_w": 700, "mode": "surplus", "part_solaire": 1.0, "plage": None}]}})
    await hass.async_block_till_done()
    cumul = hass.states.get("sensor.ucan_solaire_absorbe_cet")
    assert cumul is not None and cumul.attributes["unit_of_measurement"] == "kWh"
    assert cumul.attributes["state_class"] == "total_increasing" and cumul.attributes["provenance"] == "simule"
    fonctions = entry.runtime_data.fonctions
    fonctions._par_jour = avant
    await fonctions.analyser()
    await hass.async_block_till_done()
    [suivi] = hass.states.get("sensor.ucan_suggestions").attributes["suivis"]
    assert suivi["fonction"] == "chauffe_eau" and suivi["statut"] == "en_cours"
    assert suivi["estimation"]["euros_an"]["bas"] == round(2.0 * 365 * 0.14) and suivi["provenance"] == "simule"
    # Trente et un jours plus tard : 1 kWh/j pris au surplus.
    ajout = dt_util.now().date() - timedelta(days=31)
    fonctions.suivis["chauffe_eau"]["ajout"] = ajout.isoformat()
    vus = []

    async def apres(entite, type_, n):
        vus.append(entite)
        if entite == "sensor.ucan_solaire_absorbe_cet":
            return {ajout + timedelta(days=i + 1): 1.0 for i in range(30)}
        return await avant(entite, type_, n)
    fonctions._par_jour = apres
    await fonctions.analyser()
    await hass.async_block_till_done()
    [suivi] = hass.states.get("sensor.ucan_suggestions").attributes["suivis"]
    assert "sensor.ucan_solaire_absorbe_cet" in vus
    assert suivi["statut"] == "termine" and suivi["mesure"]["euros_an"] == round(365 * 0.14)
    assert suivi["position"] == "en_dessous"
    assert fonctions.suivis["chauffe_eau"]["resultat"]["statut"] == "termine"


async def test_surveillance_solaire_ecart_entre_les_champs(hass, fake_client):
    """Moyennes horaires des MPPT : 16 jours normaux puis le champ 1 en baisse 3 jours sur 5."""
    from datetime import datetime as _dt
    from homeassistant.util import dt as dt_util
    hass.config.language = "fr"
    entry = await _entry_with_options(hass)
    etat = hass.states.get("binary_sensor.ucan_defaut_solaire")
    assert etat is not None and etat.state == "off" and etat.attributes["deux_champs"] is None
    surv = entry.runtime_data.surveillance_pv
    ratios = [1.5] * 16 + [1.1, 1.5, 1.1, 1.1, 1.5]

    async def faux(jours, entites=None):
        if entites and "sensor.uhome_puissance_mppt_1" not in entites:
            return {}                                   # pas d'historique des nuages : contrôle en apprentissage
        out = {"sensor.uhome_puissance_mppt_1": [], "sensor.uhome_puissance_mppt_2": []}
        for i, r in enumerate(ratios):
            for h in range(8, 18):
                debut = dt_util.as_local(_dt(2026, 6, 1 + i, h, tzinfo=dt_util.get_default_time_zone()))
                e2 = 2000 / (1 + r)
                out["sensor.uhome_puissance_mppt_1"].append((debut, 2000 - e2))
                out["sensor.uhome_puissance_mppt_2"].append((debut, e2))
        return out
    surv._horaires = faux
    await surv.analyser()
    await hass.async_block_till_done()
    etat = hass.states.get("binary_sensor.ucan_defaut_solaire")
    assert etat.state == "on" and etat.attributes["deux_champs"] is True
    [defaut] = etat.attributes["defauts"]
    assert defaut["controle"] == "ecart_champs" and defaut["champ"] == 1 and defaut["baisse_pct"] == 27
    assert defaut["message"].startswith("Les panneaux du champ 1 produisent 27 % de moins")
    assert etat.attributes["ecart_champs"]["statut"] == "defaut"


async def test_surveillance_solaire_champ_arrete(hass, fake_client):
    entry = await _entry_with_options(hass)
    surv = entry.runtime_data.surveillance_pv
    coordinator = entry.runtime_data
    surv.deux_champs = True
    coordinator.data["values"].update({"pv1_power": 1400, "pv2_power": 0})
    with patch("custom_components.ucaness.surveillance_pv_ha.time.time", return_value=1_800_000_000):
        surv._sur_lecture()
    with patch("custom_components.ucaness.surveillance_pv_ha.time.time", return_value=1_800_001_900):
        surv._sur_lecture()
    await hass.async_block_till_done()
    etat = hass.states.get("binary_sensor.ucan_defaut_solaire")
    assert etat.state == "on" and etat.attributes["defauts"][0]["controle"] == "champ_arrete"
    assert etat.attributes["defauts"][0]["champ"] == 2
    coordinator.data["values"].update({"pv1_power": 1400, "pv2_power": 600})
    surv._sur_lecture()
    await hass.async_block_till_done()
    assert hass.states.get("binary_sensor.ucan_defaut_solaire").state == "off"


async def test_surveillance_solaire_ciel_clair(hass, fake_client):
    """Copies nuages et prévision, puis 14 jours clairs normaux et une baisse de 20 % 2 jours sur 3."""
    from datetime import datetime as _dt
    from homeassistant.util import dt as dt_util
    hass.config.language = "fr"
    hass.states.async_set("weather.maison", "sunny", {"temperature": 11})
    hass.states.async_set("weather.met_no_maison", "sunny", {"cloud_coverage": 12.5})
    hass.states.async_set("sensor.solcast_pv_forecast_prevision_aujourdhui", "18.4")
    entry = await _entry_with_options(hass)
    entry.runtime_data.async_update_listeners()
    await hass.async_block_till_done()
    nuages = hass.states.get("sensor.ucan_couverture_nuageuse")
    assert float(nuages.state) == 12.5 and nuages.attributes["source"] == "weather.met_no_maison"
    assert float(hass.states.get("sensor.ucan_prevision_solaire_du_jour").state) == 18.4
    surv = entry.runtime_data.surveillance_pv
    ratios = [0.9] * 14 + [0.72, 0.9, 0.72]

    async def faux(jours, entites=None):
        out = {k: [] for k in ("sensor.uhome_puissance_mppt_1", "sensor.uhome_puissance_mppt_2",
                               "sensor.ucan_couverture_nuageuse", "sensor.ucan_prevision_solaire_du_jour")}
        tz = dt_util.get_default_time_zone()
        for i, r in enumerate(ratios):
            for h in range(6, 18):
                debut = _dt(2026, 6, 1 + i, h, tzinfo=tz)
                if 8 <= h < 18:                     # 10 h × 2 kW × r = 20 kWh × r, sur deux champs égaux
                    out["sensor.uhome_puissance_mppt_1"].append((debut, 1000 * r))
                    out["sensor.uhome_puissance_mppt_2"].append((debut, 1000 * r))
                out["sensor.ucan_couverture_nuageuse"].append((debut, 5.0))
                out["sensor.ucan_prevision_solaire_du_jour"].append((debut, 20.0))
        garder = entites or ("sensor.uhome_puissance_mppt_1", "sensor.uhome_puissance_mppt_2")
        return {k: v for k, v in out.items() if k in garder}
    surv._horaires = faux
    await surv.analyser()
    await hass.async_block_till_done()
    etat = hass.states.get("binary_sensor.ucan_defaut_solaire")
    assert etat.state == "on" and etat.attributes["meteo"] == "weather.met_no_maison"
    [defaut] = etat.attributes["defauts"]
    assert defaut["controle"] == "rendement_ciel_clair" and defaut["baisse_pct"] == 20
    assert defaut["message"].startswith("Par ciel clair, les panneaux donnent 20 % de moins")
    assert etat.attributes["ciel_clair"]["jours_clairs"] == 17


async def test_boucles_plateformes_et_recherche(hass, fake_client, aioclient_mock):
    """Plateforme branchée par les options, commune par geo.api.gouv.fr, fusion avec la démonstration."""
    entry = await _entry_with_options(hass)
    flow = await hass.config_entries.options.async_init(entry.entry_id)
    flow = await hass.config_entries.options.async_configure(flow["flow_id"], {
        "scan_interval": 60, "app_key": "", "app_secret": "", "write_enabled": False, "configurer_boucles": True})
    assert flow["step_id"] == "boucles"
    erreur = await hass.config_entries.options.async_configure(flow["flow_id"], {"nom": "P1", "url": "http://p1"})
    assert erreur["errors"] == {"url": "adresse_invalide"}
    await hass.config_entries.options.async_configure(flow["flow_id"], {
        "nom": "P1", "url": "https://p1.example/", "cle": "secret", "demonstration": True})
    await hass.async_block_till_done()
    assert entry.options["boucles"] == {"plateformes": [{"nom": "P1", "url": "https://p1.example", "cle": "secret"}],
                                        "demonstration": True}
    aioclient_mock.get("https://geo.api.gouv.fr/communes", json=[
        {"nom": "Commune A", "code": "00001", "centre": {"type": "Point", "coordinates": [3.78, 43.55]}}])
    aioclient_mock.get("https://p1.example/ucan/v1/operations", json={"plateforme": "P1", "mis_a_jour": "2026-12-01",
        "operations": [{"id": "op-1", "nom": "Boucle du stade", "commune": {"nom": "Commune A", "code_insee": "00001"},
                        "position": {"lat": 43.56, "lon": 3.78}, "etat": "en_service", "recrute_particuliers": "oui",
                        "recrutement_verifie_le": dt_util.now().date().isoformat(),
                        "adhesion_url": "https://p1.example/rejoindre", "pmo": {"nom": "Association A"},
                        "mis_a_jour": "2026-12-01"},
                       {"id": "casse", "nom": "Sans lien"}]})
    r = await hass.services.async_call(DOMAIN, "chercher_boucles", {"commune": "Commune A", "recrute_seulement": True},
                                       blocking=True, return_response=True)
    assert r["commune"] == {"nom": "Commune A", "code_insee": "00001", "centre": [43.55, 3.78]}
    assert r["demonstration"] is True
    noms = [o["nom"] for o in r["operations"]]
    assert noms[0] == "Boucle du stade" and "Toit de l'école (exemple)" in noms
    assert "Hangar agricole (exemple)" not in noms                  # recrutement inconnu : hors du filtre
    p1 = next(p for p in r["plateformes"] if p["nom"] == "P1")
    assert p1 == {"nom": "P1", "statut": "ok", "ecartees": 1, "mis_a_jour": "2026-12-01"}
    appel = next(c for c in aioclient_mock.mock_calls if "p1.example" in str(c[1]))
    assert appel[3]["Authorization"] == "Bearer secret"
    # Plateforme muette sur une autre commune : statut « erreur », la démonstration reste.
    aioclient_mock.clear_requests()
    aioclient_mock.get("https://geo.api.gouv.fr/communes/00002", json={"nom": "Commune B", "code": "00002"})
    aioclient_mock.get("https://p1.example/ucan/v1/operations", status=500)
    r = await hass.services.async_call(DOMAIN, "chercher_boucles", {"commune": "00002"}, blocking=True,
                                       return_response=True)
    assert next(p for p in r["plateformes"] if p["nom"] == "P1")["statut"] == "erreur"


async def test_suggestions_aucune_avant_14_jours(hass, fake_client):
    from datetime import date as _d
    entry = await _entry_with_options(hass, reglages={"prix_hp": 0.25, "prix_hc": 0.18, "prix_injection": 0.04,
                                                       "type_tarif": "Heures pleines / heures creuses"})
    fonctions = entry.runtime_data.fonctions

    async def peu(entite, type_, n):
        return {_d(2026, 11, 1) + timedelta(days=i): 4.0 for i in range(10)}
    fonctions._par_jour = peu
    await fonctions.analyser()
    etat = hass.states.get("sensor.ucan_suggestions")
    assert etat.state == "0" and etat.attributes["jours_historique"] == 10


# ------------------------------------------------------------------ profil de recharge neutre (lot 3)

async def _options_recharge(hass, entry, **cases):
    flow = await hass.config_entries.options.async_init(entry.entry_id)
    return await hass.config_entries.options.async_configure(flow["flow_id"], {
        "scan_interval": 60, "app_key": "", "app_secret": "", "write_enabled": False, **cases})


async def test_recharge_borne_reperee_sans_marque_puis_fonction_detectee(hass, fake_client):
    from homeassistant.helpers import device_registry as dr
    entry = await _entry_with_options(hass)
    appareil = dr.async_get(hass).async_get_or_create(config_entry_id=entry.entry_id, identifiers={("test", "borne")}, name="Borne essai")
    registre = er.async_get(hass)
    for dom, uid, attrs in (("number", "courant", {"unit_of_measurement": "A", "min": 6, "max": 32}),
                            ("switch", "pause", {}),
                            ("sensor", "puissance", {"unit_of_measurement": "W", "device_class": "power"})):
        e = registre.async_get_or_create(dom, "test", uid, device_id=appareil.id, suggested_object_id=f"borne_{uid}")
        hass.states.async_set(e.entity_id, "0", attrs)
    flow = await _options_recharge(hass, entry, configurer_recharge=True)
    assert flow["step_id"] == "recharge_equipement"
    choix = flow["data_schema"].schema["equipement"].config["options"][0]["value"]
    assert choix.startswith("repere_")
    flow = await hass.config_entries.options.async_configure(flow["flow_id"], {"equipement": choix, "phases": "1", "puissance_souscrite_kva": 12})
    assert flow["step_id"] == "recharge_borne"
    flow = await hass.config_entries.options.async_configure(flow["flow_id"], {
        "intensite": "number.borne_courant", "commande": "switch.borne_pause", "puissance": "sensor.borne_puissance",
        "intensite_min_a": 6, "intensite_max_a": 32})
    assert flow["step_id"] == "recharge_usage"
    flow = await hass.config_entries.options.async_configure(flow["flow_id"], {"km_jour": 40, "presence": "soir", "depart": "07:30:00"})
    assert flow["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    profil = entry.options["recharge"]
    assert profil["type"] == "borne" and profil["intensite"] == "number.borne_courant" and profil["puissance_souscrite_kva"] == 12
    assert (profil["km_jour"], profil["presence"], profil["depart"]) == (40, "soir", "07:30")


async def test_recharge_prise_quelconque_et_erreur_sans_commande(hass, fake_client):
    entry = await _entry_with_options(hass)
    hass.states.async_set("switch.prise_garage", "off")
    flow = await _options_recharge(hass, entry, configurer_recharge=True)
    flow = await hass.config_entries.options.async_configure(flow["flow_id"], {"equipement": "prise", "phases": "1"})
    assert flow["step_id"] == "recharge_prise"
    flow = await hass.config_entries.options.async_configure(flow["flow_id"], {
        "type_prise": "renforcee", "puissance_prise_w": 3200, "reprise": "inconnu"})
    assert flow["errors"] == {"commande": "commande_requise"}
    flow = await hass.config_entries.options.async_configure(flow["flow_id"], {
        "commande": "switch.prise_garage", "type_prise": "classique", "puissance_prise_w": 3200, "reprise": "oui"})
    flow = await hass.config_entries.options.async_configure(flow["flow_id"], {})
    assert flow["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    p = entry.options["recharge"]
    assert p["type"] == "prise" and p["type_prise"] == "classique" and p["puissance_prise_w"] == 1800   # défaut du type
    assert p["reprise_apres_coupure"] is True


async def test_recharge_aucune_et_etapes_enchainees(hass, fake_client):
    entry = await _entry_with_options(hass)
    hass.states.async_set("sensor.em", "0", {"device_class": "power", "unit_of_measurement": "W"})
    flow = await _options_recharge(hass, entry, configurer_mesure=True, configurer_recharge=True)
    assert flow["step_id"] == "mesure_reseau"
    flow = await hass.config_entries.options.async_configure(flow["flow_id"], {"entites": ["sensor.em"], "sens": "normal"})
    assert flow["step_id"] == "recharge_equipement"
    flow = await hass.config_entries.options.async_configure(flow["flow_id"], {"equipement": "aucun", "phases": "1"})
    assert flow["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    assert entry.options["recharge"]["type"] == "aucun" and entry.options["mesure_reseau"]["entites"] == ["sensor.em"]


async def test_profil_borne_debloque_la_recharge_sur_surplus(hass, fake_client):
    hass.states.async_set("sensor.em", "0", {"device_class": "power", "unit_of_measurement": "W"})
    hass.states.async_set("number.borne_courant", "16", {"unit_of_measurement": "A", "min": 6, "max": 32})
    await _entry_with_options(hass, mesure_reseau={"entites": ["sensor.em"], "sens": 1},
                              recharge={"type": "borne", "intensite": "number.borne_courant", "phases": 1})
    fonctions = {f["cle"]: f for f in hass.states.get("sensor.ucaness_fonctions").attributes["fonctions"]}
    assert fonctions["recharge_ve"]["statut"] == "detectee"
    assert fonctions["limite_phase"]["statut"] == "en_attente"     # mesure par phase absente



async def test_recharge_recommandee_expliquee_sans_rien_commander(hass, fake_client):
    from datetime import date as _d
    hass.states.async_set("number.borne_courant", "16", {"unit_of_measurement": "A", "min": 6, "max": 32})
    entry = await _entry_with_options(
        hass,
        recharge={"type": "borne", "intensite": "number.borne_courant", "phases": 1, "intensite_max_a": 32,
                  "puissance_souscrite_kva": 9, "km_jour": 40, "presence": "journee", "depart": "07:30"},
        vehicule={"nom": "Voiture essai", "capacite_kwh": 50, "ac_kw": 7.4, "phases": 1, "conso_kwh_100km": 16},
        reglages={"type_tarif": "Heures pleines / heures creuses", "prix_hp": 0.25, "prix_hc": 0.18,
                  "prix_injection": 0.04, "hc_debut": "23:00:00", "hc_fin": "07:00:00"})
    fonctions = entry.runtime_data.fonctions

    async def faux(entite, type_, n):
        return {_d(2026, 11, 1) + timedelta(days=i): 3.0 for i in range(20)}
    fonctions._par_jour = faux
    r = await hass.services.async_call(DOMAIN, "recommander_recharge", {}, blocking=True, return_response=True)
    assert r["strategie"] == "surplus_puis_creuses" and r["besoin_kwh_j"] == round(40 * 16 / 100 / 0.9, 1)
    assert r["puissance_max_w"] == 7360 and r["seuil_demarrage_w"] == 1380
    assert r["motifs"] and r["alternatives"] and r["depart"] == "07:30"
    etat = hass.states.get("sensor.ucan_recharge_recommandee")
    assert etat.state == "surplus_puis_creuses" and etat.attributes["titre"]


async def test_recharge_simulee_suit_la_strategie_et_ne_commande_rien(hass, fake_client):
    from homeassistant.core import callback as _cb
    appels = []
    hass.states.async_set("number.borne_courant", "16", {"unit_of_measurement": "A", "min": 6, "max": 32})
    hass.states.async_set("sensor.em", "-3000", {"device_class": "power", "unit_of_measurement": "W"})

    @_cb
    def _espion(event):
        if event.data.get("domain") in ("number", "switch", "homeassistant"):
            appels.append(event.data)
    hass.bus.async_listen("call_service", _espion)
    entry = await _entry_with_options(
        hass, mesure_reseau={"entites": ["sensor.em"], "sens": 1},
        recharge={"type": "borne", "intensite": "number.borne_courant", "phases": 1, "intensite_max_a": 32,
                  "puissance_souscrite_kva": 9, "km_jour": 40, "presence": "journee", "depart": "07:30"},
        vehicule={"nom": "Voiture essai", "capacite_kwh": 50, "ac_kw": 7.4, "phases": 1, "conso_kwh_100km": 16})
    sim = entry.runtime_data.recharge_sim
    from custom_components.ucaness import recommandation as _r
    entry.runtime_data.fonctions.recommandation = _r.Recommandation(_r.SURPLUS_SEUL, "t", "r")
    sim.decider("essai")
    await hass.async_block_till_done()
    etat = hass.states.get("sensor.ucan_recharge_simulee")
    assert etat.state == str(13 * 230)                                    # 3 000 W de surplus → 13 A
    assert etat.attributes["intensite_a"] == 13 and etat.attributes["mode"] == "simulation"
    assert etat.attributes["journal"][-1]["puissance_w"] == 13 * 230
    assert hass.states.get("number.borne_courant").state == "16" and appels == []


async def test_recharge_simulee_indisponible_sans_equipement(hass, fake_client):
    await _entry_with_options(hass, scan_interval=60)
    assert hass.states.get("sensor.ucan_recharge_simulee").state == "unavailable"


async def test_recharge_simulee_lit_l_entite_branche(hass, fake_client):
    hass.states.async_set("number.borne_courant", "16", {"unit_of_measurement": "A", "min": 6, "max": 32})
    hass.states.async_set("sensor.borne_statut", "Ready")
    hass.states.async_set("sensor.em", "-3000", {"device_class": "power", "unit_of_measurement": "W"})
    entry = await _entry_with_options(
        hass, mesure_reseau={"entites": ["sensor.em"], "sens": 1},
        recharge={"type": "borne", "intensite": "number.borne_courant", "phases": 1, "intensite_max_a": 32,
                  "branche": "sensor.borne_statut"})
    from custom_components.ucaness import recommandation as _r
    entry.runtime_data.fonctions.recommandation = _r.Recommandation(_r.SURPLUS_SEUL, "t", "r")
    sim = entry.runtime_data.recharge_sim
    sim.decider("essai")
    await hass.async_block_till_done()
    etat = hass.states.get("sensor.ucan_recharge_simulee")
    assert etat.state == "0" and etat.attributes["branche"] is False and etat.attributes["source_branche"] == "entite"
    hass.states.async_set("sensor.borne_statut", "Connected: waiting for car demand")
    sim.decider("essai")
    await hass.async_block_till_done()
    etat = hass.states.get("sensor.ucan_recharge_simulee")
    assert etat.attributes["branche"] is True and etat.state == str(13 * 230)


async def test_reperage_recharge_exclut_les_entites_d_ucan(hass, fake_client):
    from homeassistant.helpers import device_registry as dr
    from custom_components.ucaness import recharge_ha
    entry = await _entry_with_options(hass)
    appareil = dr.async_get(hass).async_get_or_create(config_entry_id=entry.entry_id, identifiers={(DOMAIN, "faux")}, name="UHome charge")
    registre = er.async_get(hass)
    for dom, uid, attrs in (("switch", "charge_auto", {}),
                            ("sensor", "puissance_charge", {"unit_of_measurement": "W", "device_class": "power"})):
        e = registre.async_get_or_create(dom, DOMAIN, uid, device_id=appareil.id, suggested_object_id=f"uhome_{uid}")
        hass.states.async_set(e.entity_id, "0", attrs)
    assert recharge_ha.reperer(hass) == []


async def test_arbitrage_chauffe_eau_puis_vehicule_en_simulation(hass, fake_client):
    """3 000 W de surplus : le chauffe-eau (priorité 1, 2 000 W) se sert d'abord, le véhicule
    (priorité 2) n'a plus que 1 000 W, sous ses 6 A ; sans le chauffe-eau, il aurait eu 13 A."""
    hass.states.async_set("switch.chauffe_eau", "off")
    hass.states.async_set("number.borne_courant", "16", {"unit_of_measurement": "A", "min": 6, "max": 32})
    hass.states.async_set("sensor.em", "-3000", {"device_class": "power", "unit_of_measurement": "W"})
    entry = await _entry_with_options(
        hass, mesure_reseau={"entites": ["sensor.em"], "sens": 1}, routage=CE_OPTIONS,
        recharge={"type": "borne", "intensite": "number.borne_courant", "phases": 1, "intensite_max_a": 32, "priorite": 2})
    from custom_components.ucaness import recommandation as _r
    entry.runtime_data.fonctions.recommandation = _r.Recommandation(_r.SURPLUS_SEUL, "t", "r")
    rt, sim = entry.runtime_data.routage, entry.runtime_data.recharge_sim
    rt.decider("essai")
    sim.decider("essai")
    assert rt.etats["switch.chauffe_eau"].allumee
    assert not sim.decision.en_charge and "1000" in sim.decision.motif
    # La simulation ne gonfle plus le surplus : le chauffe-eau simulé compte dans la mesure du site.
    rt.decider("essai")
    assert rt.etats["switch.chauffe_eau"].allumee and rt.reseau_simule(-3000) == -1000


async def test_arbitrage_vehicule_prioritaire(hass, fake_client):
    hass.states.async_set("switch.chauffe_eau", "off")
    hass.states.async_set("number.borne_courant", "16", {"unit_of_measurement": "A", "min": 6, "max": 32})
    hass.states.async_set("sensor.em", "-3000", {"device_class": "power", "unit_of_measurement": "W"})
    ce = {"charges": [{**CE_OPTIONS["charges"][0], "priorite": 2}]}
    entry = await _entry_with_options(
        hass, mesure_reseau={"entites": ["sensor.em"], "sens": 1}, routage=ce,
        recharge={"type": "borne", "intensite": "number.borne_courant", "phases": 1, "intensite_max_a": 32, "priorite": 1})
    from custom_components.ucaness import recommandation as _r
    entry.runtime_data.fonctions.recommandation = _r.Recommandation(_r.SURPLUS_SEUL, "t", "r")
    rt, sim = entry.runtime_data.routage, entry.runtime_data.recharge_sim
    for c in rt.charges:
        rt.etats.pop(c.id, None)
    sim.decider("essai")                       # le véhicule prend 13 A (2 990 W)
    rt.decider("essai")                        # il ne reste que 10 W : chauffe-eau à l'arrêt
    assert sim.decision.intensite_a == 13 and not rt.etats["switch.chauffe_eau"].allumee


async def test_service_deroger_simulation(hass, fake_client):
    from homeassistant.exceptions import ServiceValidationError
    hass.states.async_set("switch.chauffe_eau", "off")
    hass.states.async_set("sensor.em", "500", {"device_class": "power", "unit_of_measurement": "W"})
    await _entry_with_options(hass, mesure_reseau={"entites": ["sensor.em"], "sens": 1}, routage=CE_OPTIONS)
    await hass.services.async_call(DOMAIN, "deroger", {"charge": "switch.chauffe_eau", "etat": "marche", "heures": 2}, blocking=True)
    await hass.async_block_till_done()
    [ce] = hass.states.get("sensor.ucaness_routage").attributes["charges"]
    assert ce["en_marche_simule"] and ce["derogation"] == "marche" and ce["derogation_fin"]
    assert ce["prochaine_action"].startswith("Fin de la dérogation")
    assert hass.states.get("switch.chauffe_eau").state == "off"           # rien n'a été commandé
    await hass.services.async_call(DOMAIN, "deroger", {"charge": "switch.chauffe_eau", "etat": "lever"}, blocking=True)
    await hass.async_block_till_done()
    [ce] = hass.states.get("sensor.ucaness_routage").attributes["charges"]
    assert ce["derogation"] is None
    with pytest.raises(ServiceValidationError):
        await hass.services.async_call(DOMAIN, "deroger", {"charge": "switch.inconnu", "etat": "marche"}, blocking=True)
    with pytest.raises(ServiceValidationError):
        await hass.services.async_call(DOMAIN, "deroger", {"charge": "recharge_vehicule", "etat": "marche"}, blocking=True)



async def test_conseil_du_ballon_dans_la_langue_du_systeme(hass, fake_client):
    hass.config.language = "fr"
    hass.states.async_set("switch.ballon", "off")
    entry = await _entry_with_options(hass)
    flow = await hass.config_entries.options.async_init(entry.entry_id)
    flow = await hass.config_entries.options.async_configure(flow["flow_id"], {
        "scan_interval": 60, "app_key": "", "app_secret": "", "write_enabled": False, "configurer_routage": True})
    flow = await hass.config_entries.options.async_configure(flow["flow_id"], {"usage": "chauffe_eau"})
    flow = await hass.config_entries.options.async_configure(flow["flow_id"], {
        "technologie": "thermodynamique", "commande": "heures_creuses", "puissance_w": 700})
    assert "Ballon thermodynamique" in flow["description_placeholders"]["conseil"]
    assert "**Câblage** :" in flow["description_placeholders"]["conseil"]


async def test_motifs_publies_avec_leur_code(hass, fake_client):
    hass.states.async_set("switch.chauffe_eau", "off")
    hass.states.async_set("sensor.em", "-2600", {"device_class": "power", "unit_of_measurement": "W"})
    await _entry_with_options(hass, mesure_reseau={"entites": ["sensor.em"], "sens": 1}, routage=CE_OPTIONS)
    [ce] = hass.states.get("sensor.ucaness_routage").attributes["charges"]
    assert ce["motif_code"]["cle"] == "r_surplus_ok" and ce["motif"].startswith("Surplus disponible")
    assert type(ce["motif"]) is str and ce["prochaine_action_code"] == {"cle": "p_surplus", "params": {}}


async def test_provenance_des_chiffres(hass, fake_client):
    hass.states.async_set("switch.chauffe_eau", "off")
    await _entry_with_options(hass, routage=CE_OPTIONS)
    etats = {e.entity_id: e.attributes for e in hass.states.async_all("sensor")}
    reseau = [a for a in etats.values() if a.get("provenance_detail_code", {}).get("cle") == "prov_detail_grid_power"]
    assert len(reseau) == 1 and reseau[0]["provenance"] == "estime" and type(reseau[0]["provenance_detail"]) is str
    mesures = [a for a in etats.values() if a.get("provenance") == "mesure"]
    assert len(mesures) > 10
    assert etats["sensor.ucaness_routage"]["provenance"] == "simule"
    assert etats["sensor.ucan_recharge_recommandee"]["provenance"] == "estime"


async def test_couplage_ac_passerelle_choisie_dans_les_options(hass, fake_client):
    """Lot 1 bis : passerelle Envoy FICTIVE déjà dans Home Assistant, choisie et testée dans les
    options ; production totale sans double comptage ; module passerelle reconnu. Lecture seule."""
    hass.states.async_set("sensor.envoy_test_current_power_production", "900",
                          {"device_class": "power", "unit_of_measurement": "W"})
    entry = await _entry_with_options(hass)
    flow = await hass.config_entries.options.async_init(entry.entry_id)
    flow = await hass.config_entries.options.async_configure(
        flow["flow_id"], {"scan_interval": 60, "write_enabled": False, "configurer_passerelle": True})
    assert flow["step_id"] == "passerelle_pv"
    # Passerelle muette : refusée, sauf si l'on choisit de la garder.
    hass.states.async_set("sensor.envoy_muette_power", "unavailable", {"device_class": "power", "unit_of_measurement": "W"})
    refus = await hass.config_entries.options.async_configure(
        flow["flow_id"], {"passerelle": "sensor.envoy_muette_power", "topologie": "auto"})
    assert refus["errors"] == {"passerelle": "passerelle_muette"}
    fin = await hass.config_entries.options.async_configure(
        flow["flow_id"], {"passerelle": "sensor.envoy_test_current_power_production", "topologie": "auto"})
    assert fin["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    assert entry.options["couplage_ac"] == {"passerelle": "sensor.envoy_test_current_power_production", "topologie": "auto"}

    # L'onduleur FICTIF produit (2 172 W sur ses MPPT) : site mixte, les deux branches s'additionnent.
    solaire = hass.states.get("sensor.ucan_solaire_total")
    assert solaire.attributes["topologie"] == "mixte"
    assert float(solaire.state) == 2172 + 900
    assert solaire.attributes["passerelle_connectee"] is True
    assert hass.states.get("sensor.ucan_couplage_ac").state == "indetermine"     # pas encore de fenêtre
    roles = {m.role: m.disponible for m in entry.runtime_data.fonctions.modules()}
    assert roles["passerelle_pv"] is True


async def test_couplage_ac_site_ac_avec_mppt_a_zero(hass, fake_client):
    """Site AC déclaré : seule la passerelle compte, les MPPT sont ignorés (aucun double comptage)."""
    hass.states.async_set("sensor.dtu_power", "1.5", {"device_class": "power", "unit_of_measurement": "kW"})
    await _entry_with_options(hass, couplage_ac={"passerelle": "sensor.dtu_power", "topologie": "ac"})
    solaire = hass.states.get("sensor.ucan_solaire_total")
    assert float(solaire.state) == 1500 and solaire.attributes["topologie"] == "ac"
    assert hass.states.get("sensor.ucan_couplage_ac").state != "unavailable"


async def test_sans_passerelle_le_controle_ac_est_indisponible(hass, fake_client):
    await _entry_with_options(hass, scan_interval=60)
    assert hass.states.get("sensor.ucan_couplage_ac").state == "unavailable"
    assert hass.states.get("sensor.ucan_solaire_total").attributes["topologie"] == "dc"


async def test_couplage_ac_lit_l_onduleur_et_non_ses_entites(hass, fake_client):
    """Constat du 01/12/2026 sur le Green : entités renommées (« sensor.uhome_6k_… ») et MPPT
    inconnus la nuit. La production se lit dans les valeurs de l'onduleur : jamais indisponible
    pour ces raisons."""
    entry = await _entry_with_options(hass, scan_interval=60)
    registre = er.async_get(hass)
    for ancien in ("sensor.uhome_production_solaire_totale", "sensor.uhome_puissance_solaire"):
        if registre.async_get(ancien):
            registre.async_update_entity(ancien, new_entity_id=ancien.replace("uhome_", "uhome_6k_"))
    hass.states.async_set("sensor.uhome_puissance_mppt_1", "unknown")
    await hass.async_block_till_done()
    entry.runtime_data.couplage._tick()
    await hass.async_block_till_done()
    solaire = hass.states.get("sensor.ucan_solaire_total")
    assert solaire.state == "2172" and solaire.attributes["topologie"] == "dc"


async def test_sortie_de_secours_raccordee_detectee(hass, fake_client):
    """03/12/2026 : la fonction « Mode alerte avant une coupure » restait « En attente du raccordement
    de la sortie de secours » même raccordée, aucun module ne l'apportant. Le réglage du package
    jarvis_secours (« Sortie de secours raccordée ») apporte désormais ce module. Lecture seule."""
    entry = await _entry_with_options(hass, scan_interval=60)
    fonctions = entry.runtime_data.fonctions

    def mode_alerte():
        return next(f for f in fonctions.etats() if f.cle == "mode_alerte")

    # Sans le réglage, puis réglage éteint : en attente du raccordement.
    assert "sortie_secours" not in {m.role for m in fonctions.modules()}
    hass.states.async_set("input_boolean.jarvis_secours_cablee", "off")
    assert "sortie_secours" not in {m.role for m in fonctions.modules()}
    assert mode_alerte().statut == cap.EN_ATTENTE

    # Réglage allumé : module reconnu, la fonction n'est plus en attente.
    hass.states.async_set("input_boolean.jarvis_secours_cablee", "on")
    assert "sortie_secours" in {m.role for m in fonctions.modules()}
    assert mode_alerte().statut != cap.EN_ATTENTE


async def test_mode_alerte_actif_quand_le_package_de_secours_tourne(hass, fake_client):
    """03/12/2026 : le mode alerte est assuré par le package jarvis_secours.yaml. Sortie de secours
    raccordée : la fonction est « Détectée », puis « Active » quand les automatisations de coupure et
    de risque sont actives et que les alertes Jarvis sont autorisées. Lecture seule."""
    entry = await _entry_with_options(hass, scan_interval=60)
    fonctions = entry.runtime_data.fonctions

    def statut():
        return next(f for f in fonctions.etats() if f.cle == "mode_alerte").statut

    hass.states.async_set("input_boolean.jarvis_secours_cablee", "on")
    assert statut() == cap.DETECTEE                     # package absent
    ids = ("jarvis_secours_debut_coupure", "jarvis_secours_suivi_coupure", "jarvis_secours_fin_coupure", "jarvis_secours_risque")
    for i, ident in enumerate(ids):
        hass.states.async_set(f"automation.secours_{i}", "on", {"id": ident})
    assert statut() == cap.DETECTEE                     # alertes Jarvis non autorisées
    hass.states.async_set("input_boolean.jarvis_alertes_actives", "on")
    assert statut() == cap.ACTIVE
    hass.states.async_set("automation.secours_3", "off", {"id": "jarvis_secours_risque"})
    assert statut() == cap.DETECTEE                     # une automatisation coupée
    hass.states.async_set("automation.secours_3", "on", {"id": "jarvis_secours_risque"})
    hass.states.async_set("input_boolean.jarvis_secours_cablee", "off")
    assert statut() == cap.EN_ATTENTE                   # sortie de secours non déclarée


# ------------------------------------------------------------------ installation du pilotage : l'utilisateur copie les fichiers
def _fichiers(dossier):
    return {str(f.relative_to(dossier)): f.read_bytes() for f in dossier.rglob("*") if f.is_file()}


async def test_question_pilotage_guide_sans_rien_ecrire(hass, fake_client, tmp_path):
    """Étape « Pilotage installé » : ligne et liens affichés, configuration vérifiée, redémarrage
    demandé. L'intégration ne crée ni ne modifie aucun fichier (revue HACS du 29/12/2026)."""
    from pytest_homeassistant_custom_component.common import async_mock_service

    from custom_components.ucaness import repairs

    hass.config.config_dir = str(tmp_path)
    (tmp_path / "configuration.yaml").write_text("default_config:\n", encoding="utf-8")
    (tmp_path / "packages").mkdir()
    (tmp_path / "packages" / "jarvis_batterie.yaml").write_text("# version locale\n", encoding="utf-8")
    redemarrages = async_mock_service(hass, "homeassistant", "restart")
    await _create_entry(hass)
    await hass.async_block_till_done()
    assert _issues(hass) == ["etape_packages"]
    flux, entry = await _flux(hass, "packages")
    avant = _fichiers(tmp_path)

    class _Verification:
        errors = []

    ecran = await flux.async_step_init()
    assert ecran["type"] is FlowResultType.FORM and ecran["step_id"] == "init"
    textes = ecran["description_placeholders"]
    assert textes["appareil"] == entry.title and textes["ligne"] == "packages: !include_dir_named packages"
    version = json.loads((PAQUETS.parents[1] / "custom_components/ucaness/manifest.json").read_text())["version"]
    for nom in repairs.PACKAGES:
        assert (PAQUETS / nom).exists()                     # le lien mène à un fichier du dépôt
        assert f"/blob/v{version}/pilotage/packages/{nom})" in textes["liens"]

    with patch("custom_components.ucaness.repairs.async_check_ha_config_file", return_value=_Verification()):
        suite = await flux.async_step_init({})
    assert suite["type"] is FlowResultType.FORM and suite["step_id"] == "redemarrer"
    assert redemarrages == []
    fait = await flux.async_step_redemarrer({})
    assert fait["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    assert len(redemarrages) == 1
    assert _fichiers(tmp_path) == avant


async def test_question_pilotage_configuration_invalide(hass, fake_client, tmp_path):
    hass.config.config_dir = str(tmp_path)
    await _create_entry(hass)
    await hass.async_block_till_done()
    flux, _ = await _flux(hass, "packages")

    class _Erreur:
        message = "Invalid config for 'input_number'"

    class _Verification:
        errors = [_Erreur()]

    with patch("custom_components.ucaness.repairs.async_check_ha_config_file", return_value=_Verification()):
        fin = await flux.async_step_init({})
    assert fin["type"] is FlowResultType.ABORT and fin["reason"] == "configuration_invalide"
    assert "input_number" in fin["description_placeholders"]["erreurs"]


# ------------------------------------------------------------------ revue HACS du 29/12/2026
def _masque(schema, champ):
    return schema.schema[champ].config.get("type") == "password"


async def test_mot_de_passe_masque_a_la_saisie(hass, fake_client):
    flow = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    assert _masque(flow["data_schema"], CONF_PASSWORD)
    await _create_entry(hass)
    await hass.async_block_till_done()
    entry = hass.config_entries.async_entries(DOMAIN)[0]
    entry.async_start_reauth(hass)
    await hass.async_block_till_done()
    reauth = next(f for f in hass.config_entries.flow.async_progress() if f["context"]["source"] == "reauth")
    ecran = await hass.config_entries.flow.async_configure(reauth["flow_id"])
    assert ecran["step_id"] == "reauth_confirm" and _masque(ecran["data_schema"], CONF_PASSWORD)


async def test_panne_a_la_connexion_n_est_pas_un_mauvais_mot_de_passe(hass, fake_client):
    async def panne(self):
        raise UcanessApiError(5000, "busy")

    with patch.object(FakeClient, "login", panne):
        result = await _create_entry(hass)
    assert result["errors"] == {"base": "cannot_connect"}


async def test_diagnostics_masquent_la_cle_des_plateformes(hass, cloud):
    from custom_components.ucaness.diagnostics import async_get_config_entry_diagnostics

    entry = await _entry_with_options(hass, boucles={"plateformes": [
        {"nom": "Plateforme", "url": "https://exemple.org", "cle": "cle-plateforme-789"}], "demonstration": False})
    texte = json.dumps(await async_get_config_entry_diagnostics(hass, entry), ensure_ascii=False)
    assert "https://exemple.org" in texte and "cle-plateforme-789" not in texte


async def _avancer(hass, freezer, secondes):
    from datetime import timedelta

    from homeassistant.util import dt as dt_util
    from pytest_homeassistant_custom_component.common import async_fire_time_changed

    freezer.tick(timedelta(seconds=secondes))
    async_fire_time_changed(hass, dt_util.utcnow())
    await hass.async_block_till_done(wait_background_tasks=True)


@pytest.mark.parametrize(("erreur", "appels_attendus", "reauth"), [
    (UcanessAuthError("refusé"), 1, True),       # un seul essai, puis plus rien jusqu'à la nouvelle saisie
    (UcanessError("injoignable"), 4, False),     # t = 15, 45, 105, 225 s : attente doublée
])
async def test_pince_s_arrete_ou_s_espace_en_cas_d_echec(hass, fake_client, freezer, erreur, appels_attendus, reauth):
    await _entry_with_options(hass, app_key="k", app_secret="s")
    await hass.async_block_till_done(wait_background_tasks=True)
    appels = []

    async def echec(self, device_id):
        appels.append(1)
        raise erreur

    with patch.object(FakeClient, "get_status_v1", echec):
        for _ in range(20):                      # 5 minutes, soit 20 passages de 15 s
            await _avancer(hass, freezer, 15)
    assert len(appels) == appels_attendus
    flux = [f for f in hass.config_entries.flow.async_progress() if f["context"]["source"] == "reauth"]
    assert len(flux) == (1 if reauth else 0)


async def test_retour_autoconsommation_non_confirme_si_l_onduleur_reste_en_arbitrage(hass, fake_client, fast_readback):
    """Mode absent de la configuration et onduleur en arbitrage : jamais « confirmé »."""
    await _entry_with_options(hass, app_key="k", app_secret="s", write_enabled=True)
    client = FakeClient.instances[-1]
    client.store_mode = False
    client.mode_str = "Peak Fill Mode"
    client.apply_writes = False
    with pytest.raises(HomeAssistantError):
        await hass.services.async_call(DOMAIN, "definir_mode", {"mode": "autoconsommation"}, blocking=True)
    assert client.writes[-1] == {1: 0}


async def test_lecture_ratee_ne_confirme_pas_le_mode(hass, fake_client, fast_readback):
    """Le coordinateur garde ses anciennes valeurs quand la lecture échoue : elles ne confirment rien."""
    await _entry_with_options(hass, app_key="k", app_secret="s", write_enabled=True)
    client = FakeClient.instances[-1]
    client.store_mode = False

    async def panne(code, tz=3600):
        raise UcanessError("injoignable")

    client.get_detail = panne                    # dernière lecture connue : « Match Load Mode »
    with pytest.raises(HomeAssistantError):
        await hass.services.async_call(DOMAIN, "definir_mode", {"mode": "autoconsommation"}, blocking=True)
