"""Prépare demo/prive/ à partir de la vue téléphone d'une installation réelle (maison, animations).

  python demo/importer_maison.py <dossier copié de la configuration Home Assistant source>

Le dossier source contient (copies en lecture seule) :
  dashboards/ucaness-mobile.yaml, www/ucaness/maison/*, themes/ucaness.yaml,
  www/community/kiosk-mode/kiosk-mode.js (facultatif),
  packages/ucan_assist.yaml et custom_sentences/fr/ucan.yaml (facultatifs, « parler à Ucan »),
  packages/ucan_champs.yaml (facultatif, production par champ de panneaux affichée sur la scène),
  www/ucaness/ucaness-cards.js (facultatif : cartes de l'installation, si plus récentes que le dépôt).

Résultat dans demo/prive/ (jamais commité) :
  dashboards/ucan-demo.yaml   toutes les vues de l'application réelle + Bilan et Démo de la démonstration
  dashboards/carte-maison.yaml  la scène de la maison (photos, animations)
  www/, themes/, packages/, custom_sentences/

Toute l'application est reprise (Accueil, Énergie, Borne, Caméras, Confort, Volets, Portier,
Appareils, Pilotage, Plus). Les appareils sont figés (demo/figer_appareils.py) : ils s'affichent,
les commandes n'ont aucun effet. Images des caméras et de la sonnette masquées ; prénoms des
chambres, commune et nom neutralisés (table privée demo/prive/neutres.json, appliquée aussi aux
états figés). Liens vers le tableau de la
tablette, les paramètres et les panneaux de Home Assistant retirés. Entités renommées pour une
installation neuve de l'intégration.
"""

from __future__ import annotations

import copy
import json
import re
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
# Noms à neutraliser partout (tableaux et états figés, identifiants compris) : nom du titulaire,
# prénoms, commune… Table PRIVÉE, jamais commitée : demo/prive/neutres.json, {"texte": "remplacement"}.
NEUTRES_FICHIER = PRIVE / "neutres.json"
NEUTRES = json.loads(NEUTRES_FICHIER.read_text(encoding="utf-8")) if NEUTRES_FICHIER.is_file() else {}
# Liens vers le tableau de la tablette : remplacés par la vue équivalente de la démonstration.
TABLETTE = {"/ucaness-maison/batterie": "/ucan-demo/energie", "/ucaness-maison/maison": "/ucan-demo/accueil",
            "/ucaness-maison/": "/ucan-demo/"}
# Retirés de la vue Plus : tableau de la tablette, panneaux et paramètres de Home Assistant.
LIENS_RETIRES = ("/ucan-demo/accueil", "/energy", "/history", "/config", "/profile")
CARTES_CAMERA = ("picture-entity", "picture-glance", "custom:webrtc-camera", "custom:advanced-camera-card")
EXTRA_PLUS = [
    {"type": "custom:ucaness-info-card", "icon": "mdi:chart-bar", "text": "Bilan de la démonstration",
     "navigation_path": "/ucan-demo/bilan"},
    {"type": "custom:ucaness-info-card", "icon": "mdi:test-tube", "text": "Démo : scénarios et réglages",
     "navigation_path": "/ucan-demo/demo"},
]
# Alertes affichées par leur seul identifiant dans l'installation source : le bandeau montrerait le nom
# de l'entité, en français quelle que soit la langue. Nom donné ici, traduit par generer_tableaux.py.
NOMS_ALERTES = {
    "binary_sensor.uhome_defaut_batterie": "Défaut ou alarme de la batterie",
    "binary_sensor.uhome_temperature_hors_plage": "Température de la batterie hors plage de charge (0 à 50 °C)",
}


def nommer_alertes(objet):
    """Donne un nom aux alertes (alert_entities, notice_entities) qui n'en ont pas."""
    if isinstance(objet, dict):
        for cle, val in objet.items():
            if cle in ("alert_entities", "notice_entities") and isinstance(val, list):
                objet[cle] = [{"entity": a, "name": NOMS_ALERTES[a]} if isinstance(a, str) and a in NOMS_ALERTES
                              else a for a in val]
            else:
                nommer_alertes(val)
    elif isinstance(objet, list):
        for val in objet:
            nommer_alertes(val)
    return objet


RACCOURCI_DEMO = {"name": "Démo", "icon": "mdi:test-tube", "navigation_path": "/ucan-demo/demo"}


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


def neutraliser(texte: str) -> str:
    for ancien, nouveau in NEUTRES.items():
        texte = texte.replace(ancien, nouveau)
    return texte


def renommer(texte: str) -> str:
    for ancien, nouveau in ENTITES.items():
        texte = texte.replace(ancien, nouveau)
    for ancien, nouveau in TABLETTE.items():
        texte = texte.replace(ancien, nouveau)
    # Portes et fenêtres : capteurs Zigbee dans l'installation source, états figés dans la démo.
    texte = re.sub(r"integration_entities\('zha'\) \| select\('match', 'binary_sensor\\+\.'\)",
                   "states.binary_sensor | map(attribute='entity_id')", texte)
    texte = texte.replace("device_attr(device_id(e), 'name_by_user') or ", "")   # aucun appareil derrière
    return neutraliser(texte.replace(CHEMIN_SOURCE, CHEMIN_DEMO))


IMAGE_CAMERA = "www/ucaness/demo/camera.webp"   # image d'illustration privée (demo/prive/), facultative


def image_masquee(carte: dict) -> dict:
    """Carte de caméra ou de sonnette remplacée par l'image d'illustration (demo/prive/IMAGE_CAMERA)
    et le nom de la caméra ; sans image, par un cadre « Image masquée »."""
    nom = carte.get("name") or carte.get("title") or ""
    if (PRIVE / IMAGE_CAMERA).is_file():
        return {"type": "markdown", "content": f'<img src="/local/{IMAGE_CAMERA[4:]}?v=1" width="100%">\n'
                                               f"<center>📷 <b>{nom}</b></center>"}
    return {"type": "markdown", "content": f"<center>📷 <b>{nom}</b><br><i>Image masquée pour la démonstration</i></center>"}


def masquer_images(c):
    if isinstance(c, list):
        return [masquer_images(x) for x in c]
    if isinstance(c, dict):
        if c.get("type") in CARTES_CAMERA:
            return image_masquee(c)
        return {k: masquer_images(v) for k, v in c.items()}
    return c


def lien_retire(carte) -> bool:
    return isinstance(carte, dict) and str(carte.get("navigation_path") or "").startswith(LIENS_RETIRES)


def adapter_cartes(cartes: list, vue: str) -> tuple[list, dict | None]:
    sortie, scene = [], None
    for c in cartes:
        if not isinstance(c, dict):
            continue
        if vue == "plus" and lien_retire(c):
            continue
        c = masquer_images(copy.deepcopy(c))
        if c.get("type") == "custom:ucaness-flow-card":
            scene = c
            sortie.append(Inclusion("carte-maison.yaml"))
            continue
        if c.get("type") == "custom:ucaness-shortcuts-card":
            c["items"] = [i for i in c.get("items", []) if not lien_retire(i)] + [RACCOURCI_DEMO]
        sortie.append(c)
    if vue == "plus":
        sortie += copy.deepcopy(EXTRA_PLUS)
    return sortie, scene


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    src = Path(sys.argv[1])
    source = nommer_alertes(json.loads(renommer(json.dumps(lire(src / "dashboards" / "ucaness-mobile.yaml"), ensure_ascii=False))))
    demo_fr = lire(DEMO / "ha" / "dashboards" / "ucan-demo.yaml")
    vues_demo = {v["path"]: v for v in demo_fr["views"]}
    vues, scene, bulle = [], None, None
    for vue in source["views"]:
        vue = copy.deepcopy(vue)
        app = vue["cards"][0]
        app.pop("wide_redirect", None)
        app["cards"], s = adapter_cartes(app.get("cards", []), vue.get("path"))
        scene = scene or s
        bulle = bulle or next((c for c in app["cards"] if isinstance(c, dict)
                               and c.get("type") == "custom:ucaness-ucan-card" and c.get("floating")), None)
        vues.append(vue)
    theme = vues[0].get("theme") if vues else None
    nav = vues[0]["cards"][0].get("nav", []) if vues else []
    # Bilan et Démo : vues de la démonstration, avec le même thème, la même navigation et la bulle d'Ucan.
    for chemin in ("bilan", "demo"):
        vue = copy.deepcopy(vues_demo[chemin])
        app = vue["cards"][0]
        app["nav"] = nav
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
