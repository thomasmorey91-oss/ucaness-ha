"""Intégration Home Assistant UCANESS (UCanpower UHome), non officielle.

Lecture des mesures par le portail ; pilotage limité (mode autoconsommation ou arbitrage
horaire, plages de charge) par l'API tierce signée d'UCanpower, seulement si l'option
« Écriture autorisée » est activée. Voir services.py et api.py pour les garde-fous.
"""
from __future__ import annotations

from collections import deque

from homeassistant.const import CONF_EMAIL, Platform
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.start import async_at_started
from homeassistant.helpers.typing import ConfigType

from . import assistant
from .mesure_ha import SuiviMesure
from .routage_ha import RoutageSimule
from .recharge_sim_ha import RechargeSimulee
from .boucles_ha import Boucles
from .fonctions_ha import Fonctions
from .surveillance_pv_ha import SurveillancePV
from .couplage_ac_ha import SuiviCouplage
from .cle_application import cle_effective
from .reglages import CONF_REGLAGES
from .api import UcanessClient
from .const import (
    CONF_DEVICE_CODE,
    CONF_PASSWORD_MD5,
    CONF_SCAN_INTERVAL,
    DATA_WRITE_LOG,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
)
from .coordinator import UcanessConfigEntry, UcanessCoordinator
from .services import async_setup_services
from .vehicule_ha import CONF_VEHICULE, async_setup_services as async_setup_services_vehicule

PLATFORMS = [Platform.SENSOR, Platform.BINARY_SENSOR, Platform.NUMBER, Platform.SELECT, Platform.TIME, Platform.SWITCH]
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    await async_setup_services(hass)
    await async_setup_services_vehicule(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: UcanessConfigEntry) -> bool:
    # Plafond d'écritures par onduleur, conservé d'un rechargement à l'autre de l'entrée.
    write_log = hass.data.setdefault(DATA_WRITE_LOG, {}).setdefault(entry.data[CONF_DEVICE_CODE], deque())
    client = UcanessClient(
        async_get_clientsession(hass),
        entry.data[CONF_EMAIL],
        entry.data[CONF_PASSWORD_MD5],
        # Clé personnelle des options si elle est complète, sinon celle livrée avec l'intégration.
        app_key=cle_effective(entry.options)[0],
        app_secret=cle_effective(entry.options)[1],
        write_log=write_log,
    )
    scan = entry.options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)
    coordinator = UcanessCoordinator(hass, client, entry.data[CONF_DEVICE_CODE], scan)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    coordinator.options_chargees = _hors_reglages(entry)
    # Mesure au point de raccordement (compteur choisi dans les options, sinon l'UHome) : lecture seule.
    coordinator.suivi_mesure = SuiviMesure(hass, entry)
    # Routage du surplus vers les charges déclarées : SIMULATION seulement, aucun relais commandé.
    coordinator.routage = RoutageSimule(hass, entry)
    await coordinator.routage.charger()
    # Fonctions disponibles ou en attente, et suggestions chiffrées (lecture seule).
    coordinator.fonctions = Fonctions(hass, entry)
    # Électricité partagée : opérations publiées par les plateformes branchées (lecture seule).
    coordinator.boucles = Boucles(hass, entry)
    await coordinator.fonctions.charger()
    # Recharge du véhicule selon la stratégie recommandée : SIMULATION seulement, rien n'est commandé.
    coordinator.recharge_sim = RechargeSimulee(hass, entry)
    await coordinator.recharge_sim.charger()
    # Surveillance de la production solaire (champ arrêté, écart entre les champs) : lecture seule.
    coordinator.surveillance_pv = SurveillancePV(hass, entry)
    # Couplage AC : passerelle des micro-onduleurs, production totale, recette (lecture seule).
    coordinator.couplage = SuiviCouplage(hass, entry)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(coordinator.suivi_mesure.demarrer())
    entry.async_on_unload(coordinator.routage.demarrer())
    entry.async_on_unload(coordinator.fonctions.demarrer())
    entry.async_on_unload(coordinator.recharge_sim.demarrer())
    entry.async_on_unload(coordinator.surveillance_pv.demarrer())
    entry.async_on_unload(coordinator.couplage.demarrer())
    entry.async_on_unload(entry.add_update_listener(_async_reload))

    # Assistant d'installation : à chaque lecture de l'onduleur, l'étape suivante est signalée dans
    # Paramètres > Système > Réparations (lecture seule, rien n'est modifié).
    @callback
    def _suivre_l_installation(_hass: HomeAssistant | None = None) -> None:
        assistant.signaler_etape_suivante(hass, entry)

    entry.async_on_unload(coordinator.async_add_listener(_suivre_l_installation))
    entry.async_on_unload(async_at_started(hass, _suivre_l_installation))
    # Toutes les plateformes sont chargées : le bilan de l'installation voit maintenant chaque entité.
    coordinator.async_update_listeners()
    return True


async def async_unload_entry(hass: HomeAssistant, entry: UcanessConfigEntry) -> bool:
    assistant.retirer_les_signalements(hass, entry)
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


def _hors_reglages(entry: UcanessConfigEntry) -> dict:
    return {k: v for k, v in entry.options.items() if k not in (CONF_REGLAGES, CONF_VEHICULE)}


async def _async_reload(hass: HomeAssistant, entry: UcanessConfigEntry) -> None:
    # Un réglage du pilotage ou le véhicule modifié ne change rien à la liaison avec l'onduleur : pas de
    # rechargement, les entités sont simplement rafraîchies.
    if _hors_reglages(entry) == getattr(entry.runtime_data, "options_chargees", None):
        entry.runtime_data.async_update_listeners()
        return
    await hass.config_entries.async_reload(entry.entry_id)
