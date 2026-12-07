"""Génère les tableaux de bord anglais et chinois de la démonstration à partir du tableau français.

  python demo/ha/generer_tableaux.py [dossier des tableaux]   (défaut : demo/ha/dashboards)

Lit ucan-demo.yaml (et carte-maison.yaml), remplace chaque texte français par sa traduction
(i18n/textes.yaml) et écrit ucan-demo-en.yaml, ucan-demo-zh.yaml, carte-maison-en.yaml et
carte-maison-zh.yaml. Les textes sans traduction sont listés et restent en français ; le
programme sort alors avec le code 1.
"""

from __future__ import annotations

import sys
from pathlib import Path

import yaml

ICI = Path(__file__).resolve().parent
LANGUES = ("en", "zh")
CHEMIN_FR = "/ucan-demo/"
NE_PAS_TRADUIRE = {"type", "path", "entity", "icon", "unit", "kind", "color", "hours", "stat_type",
                   "forecast_attribute", "forecast_key", "periode", "alert_state", "pipeline",
                   "navigation_path", "mode_entity", "simulation_entity", "battery_path", "scene",
                   "soc_entity", "state_entity", "logbook_entities", "statistic", "production",
                   "consommation", "achat", "injection", "cout", "economie", "image", "photos", "align",
                   "theme", "action", "heading_style", "state_content", "icon_height",
                   "collapse_id", "perform_action",
                   # valeurs d'état et réglages de cartes (comparés à l'état réel : jamais traduits)
                   "option", "condition", "state", "state_not", "features_position", "attribute",
                   "hvac_modes"}


class Inclusion(str):
    """Valeur « !include fichier » gardée telle quelle."""


def _charger(chemin: Path):
    class Lecteur(yaml.SafeLoader):
        pass
    Lecteur.add_constructor("!include", lambda l, n: Inclusion(l.construct_scalar(n)))
    return yaml.load(chemin.read_text(encoding="utf-8"), Loader=Lecteur)


def _ecrire(chemin: Path, donnees, entete: str) -> None:
    class Ecrivain(yaml.SafeDumper):
        pass
    Ecrivain.add_representer(Inclusion, lambda d, v: d.represent_scalar("!include", str(v)))
    texte = yaml.dump(donnees, Dumper=Ecrivain, allow_unicode=True, sort_keys=False, width=200)
    chemin.write_text(entete + texte, encoding="utf-8")


def _norme(texte: str) -> str:
    return " ".join(texte.split())


def traduire(objet, langue: str, table: dict[str, str], entites: dict, journal: dict, manquants: set,
             cle: str | None = None):
    if isinstance(objet, Inclusion):
        nom = str(objet)
        return Inclusion(nom.replace(".yaml", f"-{langue}.yaml"))
    if isinstance(objet, dict):
        sortie = {}
        for k, v in objet.items():
            if k == "logbook" and v == journal["fr"]:
                sortie[k] = journal[langue]
            elif k == "logbook_entities":
                sortie[k] = ["automation.demo_journal_traduit"]
            elif k == "target" and objet.get("type") == "logbook":
                sortie[k] = {"entity_id": [f"sensor.demo_journal_{langue}"]}
            elif k == "items" and objet.get("type") == "custom:ucaness-shortcuts-card" and any(
                    isinstance(i, dict) and i.get("icon") == "mdi:translate" for i in v):
                sortie[k] = [i if i.get("icon") == "mdi:translate" else
                             traduire(i, langue, table, entites, journal, manquants) for i in v]
            elif k == "entities" and objet.get("type") == "entities":
                sortie[k] = [_entite(e, langue, entites) for e in v]
            else:
                sortie[k] = traduire(v, langue, table, entites, journal, manquants, k)
        return sortie
    if isinstance(objet, list):
        return [traduire(v, langue, table, entites, journal, manquants, cle) for v in objet]
    if isinstance(objet, str):
        if cle == "navigation_path" and objet.startswith(("/ucan-demo-", "/profile")):
            return objet  # liens de choix de langue et profil : inchangés
        if cle in ("path", "navigation_path", "battery_path"):
            return objet.replace(CHEMIN_FR, f"/ucan-demo-{langue}/")
        if cle in NE_PAS_TRADUIRE or "." in objet and " " not in objet:
            return objet
        trad = table.get(_norme(objet))
        if trad is None:
            if any(c.isalpha() for c in objet) and cle not in ("site_id",):
                manquants.add(objet[:120])
            return objet
        return trad
    return objet


def _entite(e, langue: str, entites: dict):
    nom = e if isinstance(e, str) else e.get("entity")
    trad = (entites.get(nom) or {}).get(langue)
    if not trad:
        return e
    return {"entity": nom, "name": trad} if isinstance(e, str) else {**e, "name": trad}


def main() -> int:
    dossier = Path(sys.argv[1]) if len(sys.argv) > 1 else ICI / "dashboards"
    i18n = yaml.safe_load((ICI / "i18n" / "textes.yaml").read_text(encoding="utf-8"))
    code = 0
    for langue in LANGUES:
        table = {_norme(t["fr"]): t[langue] for t in i18n["textes"]}
        for nom in ("ucan-demo", "carte-maison"):
            source = dossier / f"{nom}.yaml"
            manquants: set[str] = set()
            donnees = traduire(_charger(source), langue, table, i18n["entites"], i18n["journal"], manquants)
            if nom == "ucan-demo":
                donnees["title"] = i18n["titres"][langue]
                for vue in donnees.get("views", []):
                    vue["title"] = table.get(_norme(vue.get("title", "")), vue.get("title"))
            entete = (f"# Généré par demo/ha/generer_tableaux.py depuis {source.name} ({langue}). "
                      "Ne pas modifier à la main.\n")
            _ecrire(dossier / f"{nom}-{langue}.yaml", donnees, entete)
            if manquants:
                code = 1
                print(f"{nom} ({langue}) : {len(manquants)} texte(s) sans traduction")
                for m in sorted(manquants):
                    print("   ", m)
    print("Tableaux anglais et chinois écrits dans", dossier)
    return code


if __name__ == "__main__":
    sys.exit(main())
