"""Séries de puissance rejouées par le simulateur : mesures exportées, ou profil fictif.

Format d'un fichier de mesures (JSON) :
    {
      "debut": "2026-11-16T00:00:00+01:00",   # minuit local du premier jour
      "pas_s": 300,                           # pas des séries, en secondes
      "maison_w": [...], "mppt1_w": [...], "mppt2_w": [...]
    }
Les séries couvrent un nombre entier de jours. Le simulateur les rejoue en boucle, alignées sur
l'heure du jour et, quand la durée est un multiple de 7 jours, sur le jour de la semaine.
"""

from __future__ import annotations

import json
import math
import random
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo


@dataclass
class Series:
    debut: datetime
    pas_s: int
    maison_w: list[float]
    mppt1_w: list[float]
    mppt2_w: list[float]

    @property
    def jours(self) -> int:
        return max(1, len(self.maison_w) * self.pas_s // 86400)

    def _position(self, quand: datetime) -> float:
        """Position (en pas, fractionnaire) du moment `quand` dans les séries rejouées."""
        local = quand.astimezone(self.debut.tzinfo)
        duree_s = self.jours * 86400
        # Même heure du jour ; jour de la semaine conservé si la durée est un multiple de 7 jours.
        jours = (local.date() - self.debut.date()).days % self.jours
        seconde = jours * 86400 + local.hour * 3600 + local.minute * 60 + local.second
        return (seconde % duree_s) / self.pas_s

    def _lire(self, serie: list[float], position: float) -> float:
        n = len(serie)
        i = int(position) % n
        frac = position - int(position)
        a, b = serie[i], serie[(i + 1) % n]
        return max(0.0, a + (b - a) * frac)

    def puissances(self, quand: datetime) -> tuple[float, float, float]:
        """(maison, MPPT 1, MPPT 2) en W au moment donné, interpolées entre deux pas."""
        p = self._position(quand)
        return self._lire(self.maison_w, p), self._lire(self.mppt1_w, p), self._lire(self.mppt2_w, p)

    def solaire_horaire(self, jour: datetime) -> list[float]:
        """Production rejouée heure par heure (kWh) pour le jour local donné."""
        base = jour.replace(hour=0, minute=0, second=0, microsecond=0)
        valeurs = []
        for h in range(24):
            total = 0.0
            for m in range(0, 60, 5):
                _, p1, p2 = self.puissances(base + timedelta(hours=h, minutes=m))
                total += (p1 + p2) * 300 / 3600 / 1000
            valeurs.append(round(total, 3))
        return valeurs


def charger(chemin: Path) -> Series:
    brut = json.loads(chemin.read_text(encoding="utf-8"))
    n = len(brut["maison_w"])
    if not (len(brut["mppt1_w"]) == len(brut["mppt2_w"]) == n):
        raise ValueError("Séries de longueurs différentes")
    return Series(
        debut=datetime.fromisoformat(brut["debut"]),
        pas_s=int(brut["pas_s"]),
        maison_w=[float(v or 0) for v in brut["maison_w"]],
        mppt1_w=[float(v or 0) for v in brut["mppt1_w"]],
        mppt2_w=[float(v or 0) for v in brut["mppt2_w"]],
    )


def fictives(tz: ZoneInfo, jours: int = 14, graine: int = 7) -> Series:
    """Profil d'hiver fictif : maison 15 à 25 kWh par jour, deux champs solaires, jours nuageux."""
    rnd = random.Random(graine)
    pas = 300
    debut = (datetime.now(tz) - timedelta(days=jours)).replace(hour=0, minute=0, second=0, microsecond=0)
    maison, p1, p2 = [], [], []
    for j in range(jours):
        echelle = rnd.uniform(0.8, 1.25)
        ciel = rnd.choice((0.25, 0.5, 0.8, 1.0))
        for k in range(86400 // pas):
            h = k * pas / 3600
            # Talon, pointe du matin et pointe du soir (chauffage, cuisine).
            base = 450 + 900 * math.exp(-((h - 7.5) ** 2) / 1.5) + 1500 * math.exp(-((h - 19.5) ** 2) / 4)
            maison.append(round(base * echelle * rnd.uniform(0.85, 1.15), 1))
            soleil = max(0.0, math.sin(math.pi * (h - 8.3) / 8.6)) if 8.3 < h < 16.9 else 0.0
            nuage = ciel * rnd.uniform(0.7, 1.0)
            p1.append(round(2600 * soleil * nuage, 1))
            p2.append(round(2200 * soleil * nuage, 1))
    return Series(debut=debut, pas_s=pas, maison_w=maison, mppt1_w=p1, mppt2_w=p2)
