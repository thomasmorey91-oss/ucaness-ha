"""Republie dans Home Assistant les états figés des appareils (demo/figer_appareils.py).

Les entités n'appartiennent à aucune intégration : elles s'affichent, mais une commande envoyée
(bouton, interrupteur, thermostat) ne trouve aucun appareil et n'a aucun effet. Republiées toutes
les minutes, elles reviennent d'elles-mêmes après un redémarrage de Home Assistant.

Variables : HA_URL (http://homeassistant:8123), fichier /data/fige.json, jeton dans /data/jeton
(écrit par provisionner.py). Sans l'un des trois, le figeur ne fait rien.
"""

from __future__ import annotations

import asyncio
import json
import logging
import os
from pathlib import Path

import aiohttp

_LOGGER = logging.getLogger("simulateur.figeur")


async def boucle(dossier: str = "/data", pas_s: float = 60.0) -> None:
    url = os.environ.get("HA_URL", "").rstrip("/")
    fige, jeton = Path(dossier) / "fige.json", Path(dossier) / "jeton"
    if not url or not fige.exists():
        _LOGGER.info("Figeur inactif (HA_URL ou fige.json absent)")
        return
    etats = json.loads(fige.read_text(encoding="utf-8")).get("etats", {})
    async with aiohttp.ClientSession() as session:
        while True:
            if jeton.exists():
                entetes = {"Authorization": f"Bearer {jeton.read_text().strip()}"}
                for eid, e in etats.items():
                    try:
                        async with session.post(f"{url}/api/states/{eid}", json=e, headers=entetes,
                                                timeout=aiohttp.ClientTimeout(total=10)) as r:
                            if r.status >= 400:
                                _LOGGER.debug("%s : HTTP %s", eid, r.status)
                    except (aiohttp.ClientError, asyncio.TimeoutError):
                        break  # Home Assistant pas encore prêt : nouvel essai au prochain tour
            await asyncio.sleep(pas_s)
