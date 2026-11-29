"""Eau chaude mesurée : habitudes de puisage du foyer et complément juste nécessaire (Python pur).

Deux capteurs possibles, de toute marque :
- un compteur d'eau chaude (litres, en sortie de ballon) : le puisage est mesuré directement ;
- une sonde de température du ballon : l'énergie stockée se déduit de la température ; une baisse
  rapide hors chauffe est un puisage.

À partir de 14 jours de relevés, Ucan établit le profil horaire du puisage (moyenne et 90e
centile par heure, en kWh). Avant le créneau de complément, il compare l'eau chaude disponible
aux besoins jusqu'à la prochaine fenêtre solaire (90e centile, pour le confort) plus une réserve
minimale. Il ne chauffe que l'écart ; le reste attend le surplus du lendemain.

Hypothèses : eau froide à 12 °C ; capacité calorifique 1,163 Wh/L/K ; ballon traité comme un
volume homogène (approximation prudente pour un ballon stratifié).
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime
from typing import Iterable, Mapping

JOURS_MINIMUM = 14
EAU_FROIDE_C = 12.0
WH_PAR_L_K = 1.163
BAISSE_PUISAGE_C = 1.5        # baisse de température (°C) en moins d'une heure, hors chauffe : puisage
CENTILE_CONFORT = 0.9
RESERVE_CONFORT_PART = 0.15   # réserve minimale gardée en permanence (part de la capacité)


def kwh_depuis_litres(litres: float, temp_c: float) -> float:
    """Énergie emportée par un puisage de `litres` à `temp_c`."""
    return max(0.0, litres) * WH_PAR_L_K * max(0.0, temp_c - EAU_FROIDE_C) / 1000


def energie_stockee(temp_c: float, volume_l: float) -> float:
    """Énergie disponible (kWh) d'un ballon à `temp_c` au-dessus de l'eau froide."""
    return max(0.0, volume_l) * WH_PAR_L_K * max(0.0, temp_c - EAU_FROIDE_C) / 1000


def puisages_depuis_temperature(releves: Iterable[tuple[datetime, float, bool]], volume_l: float) -> dict[datetime, float]:
    """Puisages (kWh) déduits des baisses de température, par heure. releves : (instant, °C, en_chauffe)."""
    par_heure: dict[datetime, float] = defaultdict(float)
    precedent: tuple[datetime, float, bool] | None = None
    for instant, temp, chauffe in sorted(releves, key=lambda r: r[0]):
        if precedent is not None:
            t0, temp0, chauffe0 = precedent
            baisse = temp0 - temp
            if (not chauffe and not chauffe0 and baisse >= BAISSE_PUISAGE_C
                    and (instant - t0).total_seconds() <= 3600):
                heure = instant.replace(minute=0, second=0, microsecond=0)
                par_heure[heure] += volume_l * WH_PAR_L_K * baisse / 1000
        precedent = (instant, temp, chauffe)
    return dict(par_heure)


@dataclass
class Profil:
    jours: int
    moyenne: list[float] = field(default_factory=lambda: [0.0] * 24)   # kWh par heure de la journée
    confort: list[float] = field(default_factory=lambda: [0.0] * 24)   # 90e centile

    @property
    def suffisant(self) -> bool:
        return self.jours >= JOURS_MINIMUM

    @property
    def kwh_jour(self) -> float:
        return sum(self.moyenne)

    def pointes(self, n: int = 2) -> list[int]:
        """Heures de plus fort puisage (pour l'écran)."""
        return sorted(sorted(range(24), key=lambda h: self.moyenne[h], reverse=True)[:n])

    def besoin(self, de_heure: int, a_heure: int) -> float:
        """Besoin de confort (kWh) de l'heure `de_heure` incluse à `a_heure` exclue (passe minuit)."""
        total, h = 0.0, de_heure % 24
        while h != a_heure % 24:
            total += self.confort[h]
            h = (h + 1) % 24
        return total

    def vers_dict(self) -> dict:
        return {"jours": self.jours, "kwh_jour": round(self.kwh_jour, 2), "pointes": self.pointes(),
                "moyenne": [round(v, 3) for v in self.moyenne], "confort": [round(v, 3) for v in self.confort]}


def _centile(valeurs: list[float], q: float) -> float:
    if not valeurs:
        return 0.0
    v = sorted(valeurs)
    pos = q * (len(v) - 1)
    bas = int(pos)
    haut = min(bas + 1, len(v) - 1)
    return v[bas] + (v[haut] - v[bas]) * (pos - bas)


def profil(puisages: Mapping[datetime, float]) -> Profil:
    """Profil horaire du puisage à partir des kWh par heure (heures sans puisage comptées à 0)."""
    jours = sorted({i.date() for i in puisages})
    p = Profil(len(jours))
    if not jours:
        return p
    grille: dict[int, list[float]] = {h: [0.0] * len(jours) for h in range(24)}
    index = {j: n for n, j in enumerate(jours)}
    for instant, kwh in puisages.items():
        grille[instant.hour][index[instant.date()]] += max(0.0, kwh)
    for h in range(24):
        p.moyenne[h] = sum(grille[h]) / len(jours)
        p.confort[h] = _centile(grille[h], CENTILE_CONFORT)
    return p


@dataclass(frozen=True)
class Plan:
    complement_kwh: float
    besoin_kwh: float
    disponible_kwh: float
    reserve_kwh: float
    motif: str

    @property
    def complement(self) -> bool:
        return self.complement_kwh > 0.05


def planifier(prof: Profil, disponible_kwh: float, capacite_kwh: float, heure: int, fenetre_solaire: int) -> Plan:
    """Complément à chauffer maintenant pour couvrir les besoins jusqu'à la prochaine fenêtre solaire.

    disponible_kwh : énergie du ballon (sonde) ; capacite_kwh : à la consigne ; fenetre_solaire :
    heure à laquelle le surplus revient (ex. 11).
    """
    reserve = RESERVE_CONFORT_PART * capacite_kwh
    besoin = prof.besoin(heure, fenetre_solaire)
    ecart = besoin + reserve - disponible_kwh
    complement = max(0.0, min(ecart, capacite_kwh - disponible_kwh))
    if complement <= 0.05:
        motif = (f"Eau chaude disponible {disponible_kwh:.1f} kWh, besoins jusqu'à {fenetre_solaire} h "
                 f"{besoin:.1f} kWh + réserve {reserve:.1f} kWh : pas de complément")
    else:
        motif = (f"Complément de {complement:.1f} kWh : disponible {disponible_kwh:.1f} kWh, besoins jusqu'à "
                 f"{fenetre_solaire} h {besoin:.1f} kWh + réserve {reserve:.1f} kWh")
    return Plan(round(complement, 2), round(besoin, 2), round(disponible_kwh, 2), round(reserve, 2), motif)
