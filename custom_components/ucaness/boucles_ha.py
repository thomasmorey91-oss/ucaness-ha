"""Électricité partagée, côté Home Assistant (boucles.py) : connecteurs vers les plateformes, commune du
foyer, cache. Lecture seule : Ucan ne gère pas l'adhésion, il renvoie vers la page de la plateforme.

- Plateformes branchées : options de l'intégration (`boucles.plateformes` : nom, adresse, clé d'API).
  Chacune expose le contrat d'API Ucan (docs/boucles-contrat-api.md). Aucune liste tenue à la main.
- Commune : API Découpage administratif (geo.api.gouv.fr, licence ouverte Etalab) ; par défaut la
  commune de la position de Home Assistant.
- Cache : dernière réponse de chaque plateforme par commune et rayon, gardée 24 h, et réutilisée avec sa
  date si la plateforme ne répond pas.
- Démonstration : option `boucles.demonstration`, des opérations FICTIVES placées autour de la commune,
  marquées comme telles, pour montrer l'écran avant qu'une plateforme soit branchée.
"""
from __future__ import annotations

import asyncio
from datetime import timedelta
import logging
from typing import Any

import aiohttp

from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from . import boucles as bc
from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

CONF_BOUCLES = "boucles"
GEO_API = "https://geo.api.gouv.fr/communes"
CHEMIN = "/ucan/v1/operations"
DELAI_S = 8
CACHE_H = 24
DEMONSTRATION = "Démonstration (données fictives)"


def plateformes(options: dict[str, Any]) -> list[dict[str, str]]:
    """Plateformes branchées, valides (nom et adresse en https)."""
    out = []
    for p in (options.get(CONF_BOUCLES) or {}).get("plateformes") or []:
        if isinstance(p, dict) and p.get("nom") and str(p.get("url", "")).startswith("https://"):
            out.append({"nom": str(p["nom"]), "url": str(p["url"]).rstrip("/"), "cle": str(p.get("cle") or "")})
    return out


def demonstration(code_insee: str, nom_commune: str, centre: tuple[float, float] | None) -> dict[str, Any]:
    """Réponse fictive au format du contrat, autour du centre de la commune (marquée « données fictives »)."""
    lat, lon = centre or (46.6, 2.4)
    jour = dt_util.now().date()

    def op(i, nom, dlat, etat, recrute, verifie, tarif, kwc):
        return {
            "id": f"demo-{i}", "nom": nom, "commune": {"nom": nom_commune, "code_insee": code_insee},
            "position": {"lat": round(lat + dlat, 2), "lon": round(lon, 2)}, "perimetre_km": 2 if dlat < 0.03 else 10,
            "etat": etat, "recrute_particuliers": recrute,
            "recrutement_verifie_le": (jour - timedelta(days=verifie)).isoformat() if verifie is not None else None,
            "tarif": tarif, "production": {"filiere": "solaire", "puissance_kwc": kwc},
            "adhesion_url": "https://example.org/ucan-demonstration",
            "pmo": {"nom": f"PMO fictive {i}"}, "mis_a_jour": jour.isoformat(),
        }
    return {"plateforme": DEMONSTRATION, "mis_a_jour": jour.isoformat(), "operations": [
        op(1, "Toit de l'école (exemple)", 0.011, "en_service", "oui", 12,
           {"prix_kwh_ttc": 0.16, "abonnement_eur_an": 24, "conditions_url": "https://example.org/ucan-demonstration"}, 99),
        op(2, "Hangar agricole (exemple)", 0.055, "en_projet", "inconnu", None, None, 250),
        op(3, "Gymnase (exemple)", 0.12, "en_service", "non", 40, None, 120),
    ]}


class Boucles:
    def __init__(self, hass: HomeAssistant, entry) -> None:
        self.hass = hass
        self.entry = entry
        self._store: Store = Store(hass, 1, f"{DOMAIN}.{entry.entry_id}.boucles")
        self._cache: dict[str, Any] | None = None

    async def _cache_charge(self) -> dict[str, Any]:
        if self._cache is None:
            self._cache = await self._store.async_load() or {}
        return self._cache

    async def commune(self, saisie: str | None) -> dict[str, Any] | None:
        """{nom, code_insee, centre} d'après un nom, un code Insee, ou la position de Home Assistant."""
        session = async_get_clientsession(self.hass)
        champs = {"fields": "nom,code,centre", "format": "json"}
        if saisie and saisie.strip().isdigit() or (saisie or "").strip()[:2] in ("2A", "2B"):
            url, params = f"{GEO_API}/{saisie.strip()}", champs
        elif saisie and saisie.strip():
            url, params = GEO_API, {**champs, "nom": saisie.strip(), "boost": "population", "limit": "1"}
        else:
            url, params = GEO_API, {**champs, "lat": str(self.hass.config.latitude), "lon": str(self.hass.config.longitude)}
        try:
            async with asyncio.timeout(DELAI_S):
                r = await session.get(url, params=params)
                r.raise_for_status()
                donnees = await r.json(content_type=None)
        except (aiohttp.ClientError, TimeoutError, ValueError) as err:
            _LOGGER.debug("Commune introuvable (%s) : %s", saisie, err)
            return None
        c = donnees[0] if isinstance(donnees, list) and donnees else donnees if isinstance(donnees, dict) else None
        if not c or not c.get("code"):
            return None
        coords = ((c.get("centre") or {}).get("coordinates") or [None, None])
        centre = (coords[1], coords[0]) if all(isinstance(v, (int, float)) for v in coords) else None
        return {"nom": c.get("nom"), "code_insee": c["code"], "centre": centre}

    async def _interroger(self, p: dict[str, str], code_insee: str, rayon_km: int) -> tuple[Any, str]:
        """(réponse, statut) : « ok », « cache » (plateforme muette, dernière réponse) ou « erreur »."""
        cache = await self._cache_charge()
        cle = f"{p['nom']}|{code_insee}|{rayon_km}"
        garde = cache.get(cle)
        maintenant = dt_util.utcnow()
        if garde and maintenant - dt_util.parse_datetime(garde["date"]) < timedelta(hours=CACHE_H):
            return garde["reponse"], "ok"
        entetes = {"Accept": "application/json"}
        if p["cle"]:
            entetes["Authorization"] = f"Bearer {p['cle']}"
        try:
            async with asyncio.timeout(DELAI_S):
                r = await async_get_clientsession(self.hass).get(
                    p["url"] + CHEMIN, params={"code_insee": code_insee, "rayon_km": str(rayon_km)}, headers=entetes)
                r.raise_for_status()
                reponse = await r.json(content_type=None)
            bc.lire_reponse(p["nom"], reponse)                    # format vérifié avant d'être gardé
        except (aiohttp.ClientError, TimeoutError, ValueError) as err:
            _LOGGER.warning("Plateforme %s injoignable ou réponse invalide : %s", p["nom"], err)
            return (garde["reponse"], "cache") if garde else (None, "erreur")
        cache[cle] = {"date": maintenant.isoformat(), "reponse": reponse}
        self._store.async_delay_save(lambda: self._cache, 10)
        return reponse, "ok"

    async def chercher(self, saisie: str | None, rayon_km: int, recrute_seulement: bool,
                       prix_hp: float | None) -> dict[str, Any]:
        commune = await self.commune(saisie)
        if commune is None:
            return {"commune": None, "operations": [], "plateformes": [], "erreur": "commune_introuvable"}
        options = self.entry.options
        sources = plateformes(options)
        resultats = await asyncio.gather(*(self._interroger(p, commune["code_insee"], rayon_km) for p in sources))
        listes, etat_plateformes = [], []
        for p, (reponse, statut) in zip(sources, resultats):
            ecartees = 0
            if reponse is not None:
                ops, ecartees = bc.lire_reponse(p["nom"], reponse)
                listes.append(ops)
            etat_plateformes.append({"nom": p["nom"], "statut": statut, "ecartees": ecartees,
                                     "mis_a_jour": (reponse or {}).get("mis_a_jour")})
        demo = bool((options.get(CONF_BOUCLES) or {}).get("demonstration"))
        if demo:
            ops, _ = bc.lire_reponse(DEMONSTRATION, demonstration(commune["code_insee"], commune["nom"], commune["centre"]))
            listes.append(ops)
            etat_plateformes.append({"nom": DEMONSTRATION, "statut": "ok", "ecartees": 0, "mis_a_jour": None})
        fiches = bc.rechercher(bc.fusionner(listes), commune["code_insee"], commune["centre"], rayon_km,
                               recrute_seulement, dt_util.now().date(), prix_hp)
        return {
            "commune": {"nom": commune["nom"], "code_insee": commune["code_insee"],
                        "centre": list(commune["centre"]) if commune["centre"] else None},
            "rayon_km": rayon_km, "recrute_seulement": recrute_seulement, "operations": fiches,
            "plateformes": etat_plateformes, "demonstration": demo,
            "liens": [{"nom": "Mon énergie collective", "url": "https://enogrid.com/outils/mon-energie-collective/"}],
        }
