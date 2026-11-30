"""Carte véhicule, bloc « Pilotage de la recharge » (lot 4, cartes 0.21.0). Données INVENTÉES.

Rendu dans Chrome sans fenêtre (Playwright), comme test_dashboard.py.
"""
from __future__ import annotations

import pytest

from test_dashboard import open_page, site  # noqa: F401  (fixture partagée)

FIN = "2099-01-01T00:00:00+00:00"
VEHICULE = {"state": "45", "attributes": {"nom": "Voiture", "soc_cible": 80, "capacite_kwh": 50, "ac_kw": 7.4,
                                          "puissance_borne_kw": 7.4, "gabarit": "compacte", "couleur": "#3366CC"}}
RECO = {"state": "surplus_puis_creuses", "attributes": {
    "strategie": "surplus_puis_creuses", "titre": "Soleil d'abord, complément en heures creuses",
    "resume": "Résumé", "seuil_demarrage_w": 1400, "puissance_max_w": 7400, "cible_pct": 80, "depart": "07:30",
    "besoin_kwh_j": 6.5, "couverture_solaire": 0.42, "gain_euros_an": {"bas": 60, "haut": 110},
    "motifs": ["Le soleil couvre environ 42 % du besoin ; le reste est complété en heures creuses."],
    "hypotheses": ["Consommation du véhicule supposée à 17 kWh/100 km"],
    "alternatives": [{"strategie": "heures_creuses", "titre": "Recharger en heures creuses",
                      "pour": "Charge garantie chaque matin", "contre": "Le surplus solaire part sur le réseau"}],
    "codes": {"titre": {"cle": "rc_titre_surplus_puis_creuses", "params": {}},
              "resume": None,
              "motifs": [{"cle": "rc_motif_soleil_creuses", "params": {"pct": 42}}],
              "hypotheses": [{"cle": "rc_hyp_conso", "params": {"conso": 17}}],
              "alternatives": [{"strategie": None, "titre": {"cle": "rc_titre_heures_creuses", "params": {}},
                                "pour": {"cle": "rc_pour_heures_creuses", "params": {}},
                                "contre": {"cle": "rc_contre_heures_creuses", "params": {}}}]}}}
SIM = {"state": "0", "attributes": {"mode": "simulation", "jours_de_simulation": 2.4, "motif": "Véhicule débranché",
                                    "derogation": None, "derogation_fin": None}}

MONTER = """async ([etats, langue]) => {
    await import('/www/ucaness/ucaness-cards.js');
    const appels = [];
    const el = document.createElement('ucaness-vehicle-card');
    el.setConfig({});
    el.hass = { states: etats, language: langue, locale: { language: langue },
                callService: async (d, s, data) => { appels.push([d, s, data]); } };
    document.body.appendChild(el);
    const r = el.shadowRoot;
    const txt = (q) => { const x = r.querySelector(q); return x ? x.textContent.replace(/\\s+/g, ' ').trim() : null; };
    const out = { niv: txt('.niv'), st: txt('.st'), seuils: [...r.querySelectorAll('.seuils li')].map((x) => x.textContent),
                  why: txt('.why'), imm: txt('.imm'), activer: !!r.querySelector('#activer'), appels };
    const ch = r.querySelector('.pil .ch[data-duree="4"]');
    if (ch) {
        ch.click();
        r.querySelector('.pil [data-etat="marche"]').click();
        await new Promise((ok) => setTimeout(ok, 0));
    }
    el.remove();
    return out;
}"""


@pytest.fixture(scope="module")
def pg(site):  # noqa: F811
    p = open_page(site, "/tests/apercu.html")
    yield p
    p.close()


def test_simulation_seuils_et_recharge_immediate(pg):
    etats = {"sensor.ucaness_vehicule": VEHICULE, "sensor.ucan_recharge_recommandee": RECO,
             "sensor.ucan_recharge_simulee": SIM}
    got = pg.evaluate(MONTER, [etats, "fr"])
    assert got["niv"] == "Simulation"
    assert got["st"] == "Soleil d'abord, complément en heures creuses"
    assert got["seuils"] == ["Démarrage dès 1,4 kW de surplus solaire", "Puissance plafonnée à 7,4 kW",
                             "80 % visés au départ de 07:30", "Besoin estimé : 6,5 kWh par jour",
                             "Part couverte par le soleil : environ 42 %", "Gain estimé : 60 à 110 € par an"]
    assert "42 %" in got["why"] and "17 kWh/100 km" in got["why"] and "Charge garantie chaque matin" in got["why"]
    assert "Décision : Véhicule débranché" in got["imm"] and "la borne n'est pas commandée" in got["imm"]
    assert not got["activer"]
    assert got["appels"] == [["ucaness", "deroger", {"charge": "recharge_vehicule", "etat": "marche", "heures": 4}]]


def test_derogation_en_cours(pg):
    sim = {"state": "7400", "attributes": {**SIM["attributes"], "derogation": "recharge", "derogation_fin": FIN}}
    etats = {"sensor.ucaness_vehicule": VEHICULE, "sensor.ucan_recharge_recommandee": RECO,
             "sensor.ucan_recharge_simulee": sim}
    got = pg.evaluate(MONTER, [etats, "fr"])
    assert "Marche imposée" in got["imm"] and "Reprendre le mode" in got["imm"]


def test_non_active(pg):
    etats = {"sensor.ucaness_vehicule": VEHICULE, "sensor.ucan_recharge_recommandee": RECO}
    got = pg.evaluate(MONTER, [etats, "fr"])
    assert got["niv"] == "Non activé" and got["activer"] and got["imm"] is None


def test_anglais(pg):
    etats = {"sensor.ucaness_vehicule": VEHICULE, "sensor.ucan_recharge_recommandee": RECO,
             "sensor.ucan_recharge_simulee": SIM}
    got = pg.evaluate(MONTER, [etats, "en"])
    assert got["niv"] == "Simulation" and got["st"] == "Sunshine first, off-peak top-up"
    assert got["seuils"][0] == "Starts from 1.4 kW of solar surplus"


def test_silhouette_image_puis_dessin(pg):
    """Image du gabarit demandée à /local/ucaness/vehicules/ ; introuvable ici (404) : retour au dessin."""
    got = pg.evaluate("""async (v) => {
        const m = await import('/www/ucaness/ucaness-cards.js');
        m.UC_SILHOUETTES_ABSENTES.clear();   // les tests précédents de cette page l'ont déjà rempli
        const el = document.createElement('ucaness-vehicle-card');
        el.setConfig({ pilotage: false });
        const hass = { states: { 'sensor.ucaness_vehicule': v }, language: 'fr', locale: { language: 'fr' } };
        el.hass = hass;
        document.body.appendChild(el);
        const avant = el.shadowRoot.querySelector('.car .gab');
        const src = avant && avant.getAttribute('src');
        for (let i = 0; i < 50 && el.shadowRoot.querySelector('.car .gab'); i++) await new Promise((ok) => setTimeout(ok, 20));
        const svg = !!el.shadowRoot.querySelector('.car svg');
        const sans = document.createElement('ucaness-vehicle-card');
        sans.setConfig({ silhouettes: false, pilotage: false });
        sans.hass = hass;
        document.body.appendChild(sans);
        const dessin = !!sans.shadowRoot.querySelector('.car svg') && !sans.shadowRoot.querySelector('.car .gab');
        el.remove(); sans.remove();
        return { src, svg, dessin };
    }""", VEHICULE)
    assert got["src"] == "/local/ucaness/vehicules/compacte.png"
    assert got["svg"] and got["dessin"]
