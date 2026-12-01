"""Fige l'état des appareils d'une installation réelle pour la démonstration (lecture seule).

  python demo/figer_appareils.py <copie de home-assistant_v2.db> <entité> [<entité> ...]

Lit, dans une COPIE de la base de Home Assistant, le dernier état connu de chaque entité (valeur et
attributs) et 7 jours de moyennes horaires pour les capteurs qui en ont. Écrit demo/donnees/fige.json
(privé, jamais commité). Dans la démonstration, le simulateur republie ces états toutes les minutes :
ils s'affichent, mais aucun appareil n'existe derrière, donc les commandes n'ont aucun effet.
"""

from __future__ import annotations

import json
import sqlite3
import sys
import time
from pathlib import Path

SORTIE = Path(__file__).resolve().parent / "donnees" / "fige.json"


def main() -> int:
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    base, entites = sys.argv[1], sys.argv[2:]
    c = sqlite3.connect(f"file:{base}?mode=ro", uri=True)
    etats, stats = {}, {}
    depuis = time.time() - 7 * 86400
    for eid in entites:
        r = c.execute(
            """select s.state, a.shared_attrs from states s join states_meta m on m.metadata_id = s.metadata_id
               left join state_attributes a on a.attributes_id = s.attributes_id
               where m.entity_id = ? and s.state not in ('unavailable', 'unknown')
               order by s.last_updated_ts desc limit 1""", (eid,)).fetchone()
        if r:
            etats[eid] = {"state": r[0], "attributes": json.loads(r[1] or "{}")}
        elif eid.startswith("input_button."):
            etats[eid] = {"state": "unknown", "attributes": {}}  # bouton jamais pressé
        rows = c.execute(
            """select s.start_ts, s.mean, s.min, s.max from statistics s join statistics_meta m on m.id = s.metadata_id
               where m.statistic_id = ? and s.start_ts >= ? and s.mean is not null order by s.start_ts""",
            (eid, depuis)).fetchall()
        if rows:
            unite = c.execute("select unit_of_measurement from statistics_meta where statistic_id = ?", (eid,)).fetchone()
            stats[eid] = {"unite": unite[0] if unite else None,
                          "lignes": [{"start": t, "mean": m, "min": mi, "max": ma} for t, m, mi, ma in rows]}
        print(f"{eid} : {'état' if eid in etats else 'aucun état'}, {len(rows)} h de statistiques")
    SORTIE.parent.mkdir(parents=True, exist_ok=True)
    SORTIE.write_text(json.dumps({"etats": etats, "stats": stats}, ensure_ascii=False), encoding="utf-8")
    print("Écrit :", SORTIE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
