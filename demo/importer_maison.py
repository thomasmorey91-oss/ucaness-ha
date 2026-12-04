"""Prépare demo/prive/ à partir de la vue téléphone d'une installation réelle (maison, animations).

  python demo/importer_maison.py <dossier copié de la configuration Home Assistant source>

Le dossier source contient (copies en lecture seule) :
  dashboards/ucaness-mobile.yaml, www/ucaness/maison/*, themes/ucaness.yaml,
  www/community/kiosk-mode/kiosk-mode.js (facultatif),
  packages/ucan_assist.yaml et custom_sentences/fr/ucan.yaml (facultatifs, « parler à Ucan »),
  packages/ucan_champs.yaml (facultatif, production par champ de panneaux affichée sur la scène),
  www/ucaness/ucaness-cards.js (facultatif : cartes de l'installation, si plus récentes que le dépôt).

Résultat dans demo/prive/ (jamais commité) :
  dashboards/ucan-demo.yaml   vues Accueil et Énergie réelles + Bilan et Démo de la démonstration
  dashboards/carte-maison.yaml  la scène de la maison (photos, animations), sans la borne
  www/, themes/, packages/, custom_sentences/

Retiré : sécurité, caméras, portier, volets, confort, borne, redirection vers le tableau de bord
de la tablette. Les vues Appareils et Pilotage sont gardées : leurs appareils sont figés
(demo/figer_appareils.py), les commandes n'ont aucun effet. Entités renommées pour une installation neuve de l'intégration.
"""

from __future__ import annotations

import copy
import json
import shutil
import sys
from pathlib import Path

import yaml

DEMO = Path(__file__).resolve().parent
PAQUETS_MAISON = ("ucan_assist.yaml", "ucan_champs.yaml")
PRIVE = DEMO / "prive"
CHEMIN_SOURCE, CHEMIN_DEMO = "/ucaness-mobile/", "/ucan-demo/"
# Identifiants de l'installation source → identifiants d'une installation neuve (const.OBJECT_IDS).
ENTITES = {
    "sensor.uhome_6k_puissance_solaire": "sensor.uhome_puissance_solaire",
    "sensor.uhome_6k_production_solaire_totale": "sensor.uhome_production_solaire_totale",
}
VUES_GARDEES = ("accueil", "energie", "appareils", "pilotage")
PANNEAUX_EXCLUS = ("Volets",)  # domotique (et prénoms des chambres)
EXCLUS = ("/portier", "/cameras", "/ouvertures", "/confort", "/borne", "/plus", "/ucaness-maison/")
NAV = [
    {"title": "Accueil", "icon": "mdi:home", "path": "/ucan-demo/accueil"},
    {"title": "Énergie", "icon": "mdi:home-battery", "path": "/ucan-demo/energie"},
    {"title": "Appareils", "icon": "mdi:power-plug-outline", "path": "/ucan-demo/appareils"},
    {"title": "Bilan", "icon": "mdi:chart-bar", "path": "/ucan-demo/bilan"},
    {"title": "Démo", "icon": "mdi:test-tube", "path": "/ucan-demo/demo"},
]
RACCOURCIS = [
    {"name": "Pilotage", "icon": "mdi:battery-clock-outline", "navigation_path": "/ucan-demo/energie"},
    {"name": "Appareils", "icon": "mdi:power-plug-outline", "navigation_path": "/ucan-demo/appareils"},
    {"name": "Bilan", "icon": "mdi:chart-bar", "navigation_path": "/ucan-demo/bilan"},
    {"name": "Démo", "icon": "mdi:test-tube", "navigation_path": "/ucan-demo/demo"},
]


class Inclusion(str):
    pass


def lire(chemin: Path):
    class Lecteur(yaml.SafeLoader):
        pass
    Lecteur.add_constructor("!include", lambda l, n: Inclusion(l.construct_scalar(n)))
    return yaml.load(chemin.read_text(encoding="utf-8"), Loader=Lecteur)


def ecrire(chemin: Path, donnees, entete: str) -> None:
    class Ecrivain(yaml.SafeDumper):
        pass
    Ecrivain.add_representer(Inclusion, lambda d, v: d.represent_scalar("!include", str(v)))
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(entete + yaml.dump(donnees, Dumper=Ecrivain, allow_unicode=True, sort_keys=False, width=200),
                      encoding="utf-8")


def renommer(texte: str) -> str:
    for ancien, nouveau in ENTITES.items():
        texte = texte.replace(ancien, nouveau)
    return texte.replace(CHEMIN_SOURCE, CHEMIN_DEMO)


def exclu(carte: dict) -> bool:
    chemin = str(carte.get("navigation_path") or "")
    return any(x in chemin for x in EXCLUS) or str(carte.get("entity", "")).startswith(("climate.", "cover.", "camera.", "lock."))


def adapter_cartes(cartes: list) -> tuple[list, dict | None]:
    sortie, scene = [], None
    for c in cartes:
        if not isinstance(c, dict) or exclu(c) or c.get("title") in PANNEAUX_EXCLUS:
            continue
        c = copy.deepcopy(c)
        if c.get("type") == "custom:ucaness-flow-card":
            c.pop("ev", None)
            scene = c
            sortie.append(Inclusion("carte-maison.yaml"))
            continue
        if c.get("type") == "custom:ucaness-shortcuts-card":
            c["items"] = RACCOURCIS
        sortie.append(c)
    return sortie, scene


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    src = Path(sys.argv[1])
    source = json.loads(renommer(json.dumps(lire(src / "dashboards" / "ucaness-mobile.yaml"), ensure_ascii=False)))
    demo_fr = lire(DEMO / "ha" / "dashboards" / "ucan-demo.yaml")
    vues_demo = {v["path"]: v for v in demo_fr["views"]}
    vues, scene, bulle = [], None, None
    for vue in source["views"]:
        if vue.get("path") not in VUES_GARDEES:
            continue
        vue = copy.deepcopy(vue)
        app = vue["cards"][0]
        app.pop("wide_redirect", None)
        app["nav"] = NAV
        app["cards"], s = adapter_cartes(app.get("cards", []))
        scene = scene or s
        bulle = bulle or next((c for c in app["cards"] if isinstance(c, dict)
                               and c.get("type") == "custom:ucaness-ucan-card" and c.get("floating")), None)
        vues.append(vue)
    theme = vues[0].get("theme") if vues else None
    # Bilan et Démo : vues de la démonstration, avec le même thème, la même navigation et la bulle d'Ucan.
    for chemin in ("bilan", "demo"):
        vue = copy.deepcopy(vues_demo[chemin])
        app = vue["cards"][0]
        app["nav"] = NAV
        if bulle:
            app["cards"] = [copy.deepcopy(bulle)] + app["cards"]
        if theme:
            vue["theme"] = theme
        vue.pop("type", None)
        vue["panel"] = True
        vues.append(vue)
    sortie = {k: v for k, v in source.items() if k != "views"}
    sortie["title"] = "Ucan"
    sortie["views"] = vues
    entete = "# Maison réelle pour la démonstration (privé, jamais commité). Généré par demo/importer_maison.py.\n"
    ecrire(PRIVE / "dashboards" / "ucan-demo.yaml", sortie, entete)
    if scene:
        ecrire(PRIVE / "dashboards" / "carte-maison.yaml", scene, entete)

    for dossier_src, dossier_dst in (("www/ucaness/maison", "www/ucaness/maison"),
                                     ("www/community/kiosk-mode", "www/community/kiosk-mode")):
        if (src / dossier_src).is_dir():
            shutil.copytree(src / dossier_src, PRIVE / dossier_dst, dirs_exist_ok=True)
    for fichier in ("themes/ucaness.yaml", "custom_sentences/fr/ucan.yaml"):
        if (src / fichier).is_file():
            (PRIVE / fichier).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src / fichier, PRIVE / fichier)
    # Cartes Ucan de l'installation source, si elles sont plus récentes que celles du dépôt (la scène
    # de la maison peut utiliser des options pas encore publiées) : elles remplacent celles du dépôt.
    cartes = src / "www" / "ucaness" / "ucaness-cards.js"
    if cartes.is_file():
        (PRIVE / "www" / "ucaness").mkdir(parents=True, exist_ok=True)
        shutil.copy2(cartes, PRIVE / "www" / "ucaness" / "ucaness-cards.js")
    # Packages propres à la maison : « parler à Ucan », production par champ de panneaux (scène).
    for paquet in PAQUETS_MAISON:
        if (src / "packages" / paquet).is_file():
            (PRIVE / "packages").mkdir(parents=True, exist_ok=True)
            (PRIVE / "packages" / paquet).write_text(
                renommer((src / "packages" / paquet).read_text(encoding="utf-8")), encoding="utf-8")
    print(f"demo/prive/ prêt : {len(vues)} vues ({', '.join(v['path'] for v in vues)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
