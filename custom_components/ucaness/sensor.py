"""Capteurs UCANESS (lecture seule)."""
from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.const import PERCENTAGE, EntityCategory, UnitOfEnergy, UnitOfPower
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import dt as dt_util, slugify

from . import assistant, couplage_ac, installation, mesure_ha, parser, vehicule_ha
from .recommandation import TITRES as _TITRES_RECO


def reco_titres():
    return _TITRES_RECO
from .const import CONF_DEVICE_CODE, DOMAIN, OBJECT_IDS
from .coordinator import UcanessConfigEntry, UcanessCoordinator
from .routage_ha import entite_solaire_absorbe
from .textes import code as code_texte, simple, t

# Provenance de chaque chiffre (lot 4) : mesuré, estimé (calculé) ou simulé. Les cartes la montrent.
PROV_MESURE, PROV_ESTIME, PROV_SIMULE = "mesure", "estime", "simule"
DETAILS_PROVENANCE = {"grid_power": t("prov_detail_grid_power")}

DEVICE_CLASSES = {
    "power": SensorDeviceClass.POWER,
    "energy": SensorDeviceClass.ENERGY,
    "voltage": SensorDeviceClass.VOLTAGE,
    "current": SensorDeviceClass.CURRENT,
    "frequency": SensorDeviceClass.FREQUENCY,
    "temperature": SensorDeviceClass.TEMPERATURE,
    "battery": SensorDeviceClass.BATTERY,
    "timestamp": SensorDeviceClass.TIMESTAMP,
}
STATE_CLASSES = {
    "measurement": SensorStateClass.MEASUREMENT,
    "total_increasing": SensorStateClass.TOTAL_INCREASING,
}


def device_info(entry: UcanessConfigEntry, coordinator: UcanessCoordinator) -> DeviceInfo:
    info = ((coordinator.data or {}).get("raw", {}).get("detail", {}) or {}).get("device_info") or {}
    return DeviceInfo(
        identifiers={(DOMAIN, entry.data[CONF_DEVICE_CODE])},
        name=info.get("device_name") or entry.title,
        manufacturer="UCanpower",
        model=f"UHome {info.get('pcs_model', '')}".strip(),
        sw_version=info.get("firmware"),
        serial_number=info.get("dev_sn"),
    )


async def async_setup_entry(
    hass: HomeAssistant, entry: UcanessConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator = entry.runtime_data
    async_add_entities(
        [*(UcanessSensor(coordinator, entry, m) for m in parser.MEASURES), UcanessInstallation(coordinator, entry),
         UcanessVehicule(coordinator, entry), UcanessMesure(coordinator, entry, "reseau_mesure"),
         UcanessMesure(coordinator, entry, "surplus"), UcanessRoutage(coordinator, entry),
         UcanessRechargeSimulee(coordinator, entry),
         UcanessFonctions(coordinator, entry, "fonctions"), UcanessFonctions(coordinator, entry, "suggestions"),
         UcanessFonctions(coordinator, entry, "recharge_recommandee"),
         *(UcanessSolaireAbsorbe(coordinator, entry, c.id, c.nom) for c in coordinator.routage.charges),
         UcanessCopieCiel(coordinator, entry, "couverture_nuageuse"), UcanessCopieCiel(coordinator, entry, "prevision_solaire_du_jour"),
         UcanessCouplage(coordinator, entry, "solaire_total"), UcanessCouplage(coordinator, entry, "couplage_ac")]
    )


class UcanessSensor(CoordinatorEntity[UcanessCoordinator], SensorEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator: UcanessCoordinator, entry: UcanessConfigEntry, measure: parser.Measure) -> None:
        super().__init__(coordinator)
        self._measure = measure
        self._attr_unique_id = f"{entry.data[CONF_DEVICE_CODE]}_{measure.key}"
        self._attr_translation_key = measure.key
        self._attr_native_unit_of_measurement = measure.unit
        self._attr_device_class = DEVICE_CLASSES.get(measure.device_class or "")
        self._attr_state_class = STATE_CLASSES.get(measure.state_class or "")
        if measure.precision is not None:
            self._attr_suggested_display_precision = measure.precision
        if measure.diagnostic:
            self._attr_entity_category = EntityCategory.DIAGNOSTIC
        self._attr_device_info = device_info(entry, coordinator)
        if measure.key in OBJECT_IDS:
            self.entity_id = f"sensor.{OBJECT_IDS[measure.key]}"

    @property
    def native_value(self) -> Any:
        value = (self.coordinator.data or {}).get("values", {}).get(self._measure.key)
        if value is not None and self._measure.device_class == "timestamp":
            return dt_util.utc_from_timestamp(int(value))
        return value

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        attributs: dict[str, Any] = {"provenance": self._measure.provenance}
        if self._measure.provenance == PROV_ESTIME and self._measure.key in DETAILS_PROVENANCE:
            detail = DETAILS_PROVENANCE[self._measure.key]
            attributs.update(provenance_detail=simple(detail), provenance_detail_code=code_texte(detail))
        if self._measure.key == "event_count":
            last = (self.coordinator.data or {}).get("last_event")
            if last:
                attributs["dernier_evenement"] = last
        return attributs


class UcanessInstallation(CoordinatorEntity[UcanessCoordinator], SensorEntity):
    """Où en est l'installation, et quelle est l'étape suivante (assistant.py). Lecture seule."""

    _attr_has_entity_name = True
    _attr_translation_key = "installation"
    _attr_icon = "mdi:clipboard-check-outline"
    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = list(installation.ETATS)
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator: UcanessCoordinator, entry: UcanessConfigEntry) -> None:
        super().__init__(coordinator)
        self._entry = entry
        self._attr_unique_id = f"{entry.data[CONF_DEVICE_CODE]}_installation"
        self._attr_device_info = device_info(entry, coordinator)
        self.entity_id = "sensor.ucaness_installation"

    @property
    def available(self) -> bool:
        # Le bilan dit lui-même si la batterie ne répond plus : le capteur reste lisible.
        return True

    @property
    def native_value(self) -> str:
        return assistant.bilan(self.hass, self._entry).etat

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return assistant.bilan(self.hass, self._entry).attributs()


class UcanessVehicule(CoordinatorEntity[UcanessCoordinator], SensorEntity):
    """Véhicule électrique de la maison (Options > Votre véhicule) : état de charge connu, fiche et image.

    Valeur : état de charge transmis par la voiture si une entité est indiquée, sinon inconnu.
    Rien n'est envoyé à la borne."""

    _attr_has_entity_name = True
    _attr_translation_key = "vehicule"
    _attr_icon = "mdi:car-electric"
    _attr_device_class = SensorDeviceClass.BATTERY
    _attr_native_unit_of_measurement = "%"

    def __init__(self, coordinator: UcanessCoordinator, entry: UcanessConfigEntry) -> None:
        super().__init__(coordinator)
        self._entry = entry
        self._attr_unique_id = f"{entry.data[CONF_DEVICE_CODE]}_vehicule"
        self._attr_device_info = device_info(entry, coordinator)
        self.entity_id = "sensor.ucaness_vehicule"

    @property
    def available(self) -> bool:
        return vehicule_ha.config(self._entry) is not None

    @property
    def native_value(self) -> float | None:
        cfg = vehicule_ha.config(self._entry)
        return vehicule_ha.soc_mesure(self.hass, cfg) if cfg else None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        cfg = vehicule_ha.config(self._entry) or {}
        cles = ("nom", "marque", "modele", "gabarit", "couleur", "capacite_kwh", "ac_kw", "phases",
                "conso_kwh_100km", "soc_cible", "puissance_borne_kw", "entite_soc", "image")
        attributs = {c: cfg.get(c) for c in cles if c in cfg}
        if cfg.get("entite_soc"):
            attributs["provenance"] = PROV_MESURE        # état de charge transmis par la voiture
        return attributs


class UcanessMesure(CoordinatorEntity[UcanessCoordinator], SensorEntity):
    """Puissance au point de raccordement (soutirage positif) ou surplus lissé sur 30 s (mesure_ha.py).

    Source : compteur choisi dans les options, sinon la puissance réseau de l'UHome (attribut
    « source »). Lecture seule."""

    _attr_has_entity_name = True
    _attr_device_class = SensorDeviceClass.POWER
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_native_unit_of_measurement = "W"
    _attr_suggested_display_precision = 0

    def __init__(self, coordinator: UcanessCoordinator, entry: UcanessConfigEntry, cle: str) -> None:
        super().__init__(coordinator)
        self._cle = cle
        self._attr_translation_key = cle
        self._attr_icon = "mdi:transmission-tower" if cle == "reseau_mesure" else "mdi:solar-power-variant"
        self._attr_unique_id = f"{entry.data[CONF_DEVICE_CODE]}_{cle}"
        self._attr_device_info = device_info(entry, coordinator)
        self.entity_id = f"sensor.ucaness_{cle}"

    @property
    def _suivi(self) -> mesure_ha.SuiviMesure:
        return self.coordinator.suivi_mesure

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self.async_on_remove(self._suivi.ecouter(self.async_write_ha_state))

    @property
    def available(self) -> bool:
        m = self._suivi.mesure
        return m.reseau_w is not None and m.fraiche

    @property
    def native_value(self) -> float | None:
        if self._cle == "surplus":
            return None if self._suivi.surplus_lisse is None else round(self._suivi.surplus_lisse)
        m = self._suivi.mesure
        return None if m.reseau_w is None else round(m.reseau_w)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        attributs = self._suivi.attributs()
        estime = attributs.get("source") == "cloud"
        attributs["provenance"] = PROV_ESTIME if estime else PROV_MESURE
        if estime:
            detail = t("prov_detail_portail")
            attributs.update(provenance_detail=simple(detail), provenance_detail_code=code_texte(detail))
        if self._cle == "surplus":
            attributs["surplus_instantane_w"] = (
                None if self._suivi.mesure.surplus_w is None else round(self._suivi.mesure.surplus_w))
        return attributs


class UcanessRoutage(CoordinatorEntity[UcanessCoordinator], SensorEntity):
    """Routage du surplus en SIMULATION (routage_ha.py) : nombre de charges qui seraient en marche.

    Attributs : décision et motif par charge, jours de simulation, 20 dernières décisions.
    Aucun relais n'est commandé."""

    _attr_has_entity_name = True
    _attr_translation_key = "routage"
    _attr_icon = "mdi:call-split"
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, coordinator: UcanessCoordinator, entry: UcanessConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.data[CONF_DEVICE_CODE]}_routage"
        self._attr_device_info = device_info(entry, coordinator)
        self.entity_id = "sensor.ucaness_routage"

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self.async_on_remove(self.coordinator.routage.ecouter(self.async_write_ha_state))

    @property
    def available(self) -> bool:
        return bool(self.coordinator.routage.charges)

    @property
    def native_value(self) -> int:
        return self.coordinator.routage.en_marche

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {**self.coordinator.routage.attributs(), "provenance": PROV_SIMULE}


class UcanessSolaireAbsorbe(CoordinatorEntity[UcanessCoordinator], SensorEntity):
    """Énergie prise au surplus par une charge du routage (kWh, cumul). Sert au suivi après l'ajout
    d'un module (lot 4.8) : statistiques à long terme. Simulée tant que le routage l'est."""

    _attr_has_entity_name = True
    _attr_translation_key = "solaire_absorbe"
    _attr_icon = "mdi:solar-power-variant"
    _attr_device_class = SensorDeviceClass.ENERGY
    _attr_native_unit_of_measurement = UnitOfEnergy.KILO_WATT_HOUR
    _attr_state_class = SensorStateClass.TOTAL_INCREASING
    _attr_suggested_display_precision = 2

    def __init__(self, coordinator: UcanessCoordinator, entry: UcanessConfigEntry, charge_id: str, nom: str) -> None:
        super().__init__(coordinator)
        self._charge = charge_id
        self._attr_translation_placeholders = {"nom": nom}
        self._attr_unique_id = f"{entry.data[CONF_DEVICE_CODE]}_solaire_absorbe_{slugify(charge_id)}"
        self._attr_device_info = device_info(entry, coordinator)
        self.entity_id = entite_solaire_absorbe(charge_id)

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self.async_on_remove(self.coordinator.routage.ecouter(self.async_write_ha_state))

    @property
    def native_value(self) -> float:
        return round(self.coordinator.routage.solaire_kwh(self._charge), 3)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {"charge": self._charge, "provenance": PROV_SIMULE}


class UcanessRechargeSimulee(CoordinatorEntity[UcanessCoordinator], SensorEntity):
    """Recharge du véhicule en SIMULATION (recharge_sim_ha.py) : puissance qu'Ucan demanderait (W).

    Indisponible sans borne ni prise pilotable déclarée. Rien n'est commandé."""

    _attr_has_entity_name = True
    _attr_translation_key = "recharge_simulee"
    _attr_icon = "mdi:ev-station"
    _attr_device_class = SensorDeviceClass.POWER
    _attr_native_unit_of_measurement = UnitOfPower.WATT
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, coordinator: UcanessCoordinator, entry: UcanessConfigEntry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.data[CONF_DEVICE_CODE]}_recharge_simulee"
        self._attr_device_info = device_info(entry, coordinator)
        self.entity_id = "sensor.ucan_recharge_simulee"

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self.async_on_remove(self.coordinator.recharge_sim.ecouter(self.async_write_ha_state))

    @property
    def available(self) -> bool:
        return self.coordinator.recharge_sim.active

    @property
    def native_value(self) -> float | None:
        d = self.coordinator.recharge_sim.decision
        return round(d.puissance_w) if d else None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {**self.coordinator.recharge_sim.attributs(), "provenance": PROV_SIMULE}


class UcanessFonctions(CoordinatorEntity[UcanessCoordinator], SensorEntity):
    """Fonctions d'Ucan et leur statut (« fonctions »), ou suggestions chiffrées (« suggestions »,
    sensor.ucan_suggestions, lu par Ucan dans la conversation et le résumé du soir). Lecture seule."""

    _attr_has_entity_name = True
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, coordinator: UcanessCoordinator, entry: UcanessConfigEntry, cle: str) -> None:
        super().__init__(coordinator)
        self._cle = cle
        self._attr_translation_key = cle
        self._attr_icon = {"fonctions": "mdi:puzzle-check-outline", "suggestions": "mdi:lightbulb-on-outline",
                           "recharge_recommandee": "mdi:ev-station"}[cle]
        self._attr_unique_id = f"{entry.data[CONF_DEVICE_CODE]}_{cle}"
        self._attr_device_info = device_info(entry, coordinator)
        self.entity_id = {"fonctions": "sensor.ucaness_fonctions", "suggestions": "sensor.ucan_suggestions",
                          "recharge_recommandee": "sensor.ucan_recharge_recommandee"}[cle]
        if cle == "recharge_recommandee":
            self._attr_state_class = None
            self._attr_device_class = SensorDeviceClass.ENUM
            self._attr_options = list(reco_titres())

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self.async_on_remove(self.coordinator.fonctions.ecouter(self.async_write_ha_state))

    @property
    def available(self) -> bool:
        return True

    @property
    def native_value(self) -> int | str:
        f = self.coordinator.fonctions
        if self._cle == "recharge_recommandee":
            return (f.recommandation or f.recommander()).strategie
        if self._cle == "suggestions":
            return len(f.en_vigueur)
        return sum(1 for e in f.etats() if e.statut == "active")

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        f = self.coordinator.fonctions
        if self._cle == "recharge_recommandee":
            return {**f.attributs_recommandation(), "provenance": PROV_ESTIME}
        if self._cle == "suggestions":
            return {**f.attributs_suggestions(), "provenance": PROV_ESTIME}
        return f.attributs_fonctions()


class UcanessCopieCiel(CoordinatorEntity[UcanessCoordinator], SensorEntity):
    """Copie de la couverture nuageuse (entité météo qui la donne) ou de la prévision solaire du jour
    (Solcast), pour en garder les statistiques horaires : contrôle du rendement par ciel clair
    (surveillance_pv_ha.py). Mise à jour à chaque lecture de l'onduleur. Lecture seule."""

    _attr_has_entity_name = True
    _attr_state_class = SensorStateClass.MEASUREMENT
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator: UcanessCoordinator, entry: UcanessConfigEntry, cle: str) -> None:
        super().__init__(coordinator)
        self._cle = cle
        self._attr_translation_key = cle
        self._attr_icon = "mdi:weather-cloudy" if cle == "couverture_nuageuse" else "mdi:solar-power-variant-outline"
        self._attr_native_unit_of_measurement = PERCENTAGE if cle == "couverture_nuageuse" else UnitOfEnergy.KILO_WATT_HOUR
        self._attr_unique_id = f"{entry.data[CONF_DEVICE_CODE]}_{cle}"
        self._attr_device_info = device_info(entry, coordinator)
        self.entity_id = f"sensor.ucan_{cle}"

    def _source(self) -> tuple[str | None, float | None]:
        from .surveillance_pv_ha import SOURCE_PREVISION_JOUR, meteo_nuages
        if self._cle == "couverture_nuageuse":
            source = meteo_nuages(self.hass)
            etat = self.hass.states.get(source) if source else None
            valeur = etat.attributes.get("cloud_coverage") if etat else None
        else:
            source = SOURCE_PREVISION_JOUR
            etat = self.hass.states.get(source)
            try:
                valeur = float(etat.state) if etat else None
            except (TypeError, ValueError):
                valeur = None
        return source, valeur if isinstance(valeur, (int, float)) else None

    @property
    def available(self) -> bool:
        return self._source()[1] is not None

    @property
    def native_value(self) -> float | None:
        return self._source()[1]

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {"source": self._source()[0], "provenance": PROV_MESURE if self._cle == "couverture_nuageuse" else PROV_ESTIME}


class UcanessCouplage(CoordinatorEntity[UcanessCoordinator], SensorEntity):
    """Couplage AC (couplage_ac_ha.py), lecture seule :

    - solaire_total : production solaire du site en W, une source par branche (MPPT de l'UHome,
      passerelle des micro-onduleurs, ou les deux) ; attributs : topologie, état de la passerelle ;
    - couplage_ac : recette de la charge sur surplus AC du jour (conforme, non conforme,
      indéterminé) ; disponible seulement sur un site AC ou mixte."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: UcanessCoordinator, entry: UcanessConfigEntry, cle: str) -> None:
        super().__init__(coordinator)
        self._cle = cle
        self._attr_translation_key = cle
        self._attr_unique_id = f"{entry.data[CONF_DEVICE_CODE]}_{cle}"
        self._attr_device_info = device_info(entry, coordinator)
        self.entity_id = f"sensor.ucan_{cle}"
        if cle == "solaire_total":
            self._attr_icon = "mdi:solar-power-variant"
            self._attr_device_class = SensorDeviceClass.POWER
            self._attr_state_class = SensorStateClass.MEASUREMENT
            self._attr_native_unit_of_measurement = UnitOfPower.WATT
            self._attr_suggested_display_precision = 0
        else:
            self._attr_icon = "mdi:transmission-tower-import"
            self._attr_device_class = SensorDeviceClass.ENUM
            self._attr_options = [couplage_ac.CONFORME, couplage_ac.NON_CONFORME, couplage_ac.INDETERMINE]
            self._attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def _suivi(self):
        return self.coordinator.couplage

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self.async_on_remove(self._suivi.ecouter(self.async_write_ha_state))

    @property
    def available(self) -> bool:
        if self._cle == "solaire_total":
            return self._suivi.solaire_w is not None
        return self._suivi.topologie in (couplage_ac.AC, couplage_ac.MIXTE)

    @property
    def native_value(self) -> float | str | None:
        if self._cle == "solaire_total":
            return None if self._suivi.solaire_w is None else round(self._suivi.solaire_w)
        return self._suivi.controle.statut

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        if self._cle == "solaire_total":
            return {**self._suivi.attributs_solaire(), "provenance": PROV_MESURE}
        return {**self._suivi.controle.attributs(), "topologie": self._suivi.topologie}
