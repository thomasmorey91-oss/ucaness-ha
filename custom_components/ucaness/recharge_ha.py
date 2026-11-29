"""Profil de recharge du véhicule, côté Home Assistant (lot 3) : repérage des équipements et lecture.

Le profil est saisi par le questionnaire des options (« Configurer la recharge du véhicule ») et
enregistré sous options["recharge"]. Ce module repère, sans supposer de marque, les équipements
de recharge présents (recharge.reperer) à partir du registre des entités. Lecture seule.
"""
from __future__ import annotations

from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

from . import recharge
from .const import DOMAIN
from .coordinator import UcanessConfigEntry

CONF_RECHARGE = "recharge"


def profil(entry: UcanessConfigEntry) -> recharge.Profil:
    return recharge.Profil.depuis_dict(entry.options.get(CONF_RECHARGE))


def _entites(hass: HomeAssistant) -> list[recharge.Entite]:
    registre = er.async_get(hass)
    entites = []
    for inscrite in registre.entities.values():
        if inscrite.disabled_by or inscrite.domain not in ("switch", "number", "sensor", "binary_sensor", "select"):
            continue
        if inscrite.platform == DOMAIN:      # la batterie et les entités d'Ucan ne sont pas une recharge
            continue
        etat = hass.states.get(inscrite.entity_id)
        attributs = etat.attributes if etat is not None else {}
        entites.append(recharge.Entite(
            inscrite.entity_id, inscrite.device_id, inscrite.domain,
            unite=attributs.get("unit_of_measurement") or inscrite.unit_of_measurement,
            device_class=attributs.get("device_class") or inscrite.device_class or inscrite.original_device_class,
            mini=attributs.get("min"), maxi=attributs.get("max"),
            nom=str(attributs.get("friendly_name") or inscrite.original_name or ""),
        ))
    return entites


def reperer(hass: HomeAssistant) -> list[recharge.Candidat]:
    return recharge.reperer(_entites(hass))


def reperer_branche(hass: HomeAssistant) -> list[str]:
    return recharge.reperer_branche(_entites(hass))


def branche(hass: HomeAssistant, p: recharge.Profil) -> bool | None:
    """Véhicule branché d'après l'entité choisie ; None si aucune ou état illisible."""
    etat = hass.states.get(p.branche) if p.branche else None
    return recharge.etat_branche(p.branche.split(".")[0], etat.state) if etat is not None else None
