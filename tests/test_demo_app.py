"""Raccourci « Ucan · démo » pour l'écran d'accueil du téléphone (demo/app, route /ucan/ de Caddy)."""
import json
import pathlib
import re

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
APP = ROOT / "demo" / "app"


def _manifeste():
    return json.loads((APP / "manifest.webmanifest").read_text(encoding="utf-8"))


def test_manifeste_installable():
    m = _manifeste()
    assert m["display"] == "standalone"
    assert m["start_url"].startswith(m["scope"])          # l'adresse de départ est dans la portée
    assert m["scope"] == "/"                               # Home Assistant reste dans l'application
    tailles = {(i["sizes"], i.get("purpose", "any")) for i in m["icons"]}
    assert ("192x192", "any") in tailles and ("512x512", "any") in tailles
    assert ("512x512", "maskable") in tailles


def test_icones_presentes_et_aux_bonnes_tailles():
    m = _manifeste()
    for icone in m["icons"]:
        fichier = APP / icone["src"].removeprefix("/ucan/")
        largeur, hauteur = Image.open(fichier).size
        assert f"{largeur}x{hauteur}" == icone["sizes"]
    apple = Image.open(APP / "icones" / "ucan-apple-180.png")
    assert apple.size == (180, 180) and apple.mode == "RGB"   # iOS : pas de transparence


def test_page_relie_manifeste_icone_iphone_et_tableaux():
    page = (APP / "index.html").read_text(encoding="utf-8")
    assert 'rel="manifest" href="/ucan/manifest.webmanifest"' in page
    assert 'rel="apple-touch-icon" href="/ucan/icones/ucan-apple-180.png"' in page
    tableaux = {p.stem for p in (ROOT / "demo" / "ha" / "dashboards").glob("ucan-demo*.yaml")}
    for t in re.findall(r'"(ucan-demo[a-z-]*)"', page):
        assert t in tableaux
    # mêmes clés de texte dans les trois langues
    blocs = re.findall(r"\n    (fr|en|zh): \{(.*?)\n    \}", page, re.S)
    cles = [set(re.findall(r"\n      (\w+):", b)) for _, b in blocs]
    assert len(cles) == 3 and cles[0] == cles[1] == cles[2]


def test_caddy_sert_le_dossier_et_le_monte():
    caddy = (ROOT / "demo" / "Caddyfile").read_text(encoding="utf-8")
    assert "handle_path /ucan/*" in caddy and "root * /srv/ucan" in caddy
    assert "application/manifest+json" in caddy
    compose = (ROOT / "demo" / "docker-compose.yml").read_text(encoding="utf-8")
    assert "./app:/srv/ucan:ro" in compose
    assert not list(APP.glob("*.py"))                       # rien d'autre que la page n'est servi
