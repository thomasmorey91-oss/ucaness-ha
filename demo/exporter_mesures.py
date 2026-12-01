"""Exporte les mesures à rejouer dans la démonstration, depuis un Home Assistant existant.

LECTURE SEULE : interroge l'historique (API REST /api/history/period), n'écrit rien dans
Home Assistant. Python 3.9 ou plus, sans dépendance.

Sortie : fichier JSON au format de demo/simulateur/donnees.py (pas de 5 min, jours entiers),
sans aucun identifiant : seulement trois séries de puissance (maison, MPPT 1, MPPT 2).

Usage :
  python exporter_mesures.py --url http://192.168.1.13:8123 --jeton <jeton longue durée> \
      --jours 7 --sortie mesures.json
Le jeton se crée dans Home Assistant : profil → Sécurité → Jetons d'accès longue durée
(à supprimer après l'export).
"""

from __future__ import annotations

import argparse
import json
import urllib.parse
import urllib.request
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

ENTITES = {
    "maison_w": "sensor.uhome_puissance_maison",
    "mppt1_w": "sensor.uhome_puissance_mppt_1",
    "mppt2_w": "sensor.uhome_puissance_mppt_2",
}
PAS_S = 300


def historique(url: str, jeton: str, entite: str, debut: datetime, fin: datetime) -> list[tuple[float, float]]:
    params = urllib.parse.urlencode({
        "filter_entity_id": entite, "end_time": fin.isoformat(),
        "minimal_response": "", "no_attributes": "",
    })
    req = urllib.request.Request(
        f"{url}/api/history/period/{urllib.parse.quote(debut.isoformat())}?{params}",
        headers={"Authorization": f"Bearer {jeton}"},
    )
    with urllib.request.urlopen(req, timeout=120) as r:
        brut = json.load(r)
    points = []
    for e in (brut[0] if brut else []):
        try:
            valeur = float(e["state"])
        except (KeyError, TypeError, ValueError):
            continue
        quand = e.get("last_changed") or e.get("last_updated")
        points.append((datetime.fromisoformat(quand).timestamp(), valeur))
    return points


def moyennes(points: list[tuple[float, float]], debut: datetime, n: int) -> list[float]:
    """Moyenne pondérée par la durée de chaque état, par pas de 5 min (état maintenu jusqu'au suivant)."""
    t0 = debut.timestamp()
    sorties = [0.0] * n
    for i, (t, v) in enumerate(points):
        t_fin = points[i + 1][0] if i + 1 < len(points) else t0 + n * PAS_S
        a, b = max(t, t0), min(t_fin, t0 + n * PAS_S)
        while a < b:
            k = int((a - t0) // PAS_S)
            fin_pas = t0 + (k + 1) * PAS_S
            morceau = min(b, fin_pas) - a
            if 0 <= k < n:
                sorties[k] += v * morceau / PAS_S
            a += morceau
    return [round(max(0.0, x), 1) for x in sorties]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True)
    ap.add_argument("--jeton", required=True)
    ap.add_argument("--jours", type=int, default=7)
    ap.add_argument("--sortie", default="mesures.json")
    ap.add_argument("--fuseau", default="Europe/Paris")
    a = ap.parse_args()
    tz = ZoneInfo(a.fuseau)
    fin = datetime.now(tz).replace(hour=0, minute=0, second=0, microsecond=0)  # minuit : jours entiers
    debut = fin - timedelta(days=a.jours)
    n = a.jours * 86400 // PAS_S
    sortie = {"debut": debut.isoformat(), "pas_s": PAS_S}
    for cle, entite in ENTITES.items():
        points = historique(a.url.rstrip("/"), a.jeton, entite, debut - timedelta(hours=1), fin)
        sortie[cle] = moyennes(points, debut, n)
        print(f"{entite} : {len(points)} mesures, {sum(sortie[cle]) * PAS_S / 3600 / 1000:.1f} kWh")
    with open(a.sortie, "w", encoding="utf-8") as f:
        json.dump(sortie, f)
    print(f"Écrit : {a.sortie} ({a.jours} jours depuis le {debut:%d/%m})")


if __name__ == "__main__":
    main()
