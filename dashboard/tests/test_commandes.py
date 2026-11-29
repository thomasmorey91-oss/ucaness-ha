"""Carte « Commandes » (0.15.0) : appareils pilotés, dérogations. Données INVENTÉES.

Rendu dans Chrome sans fenêtre (Playwright), comme test_dashboard.py.
"""
from __future__ import annotations

import pytest

from test_dashboard import open_page, site  # noqa: F401  (fixture partagée)

FIN = "2099-01-01T00:00:00+00:00"
ETATS = {
    "sensor.ucaness_routage": {"state": "1", "attributes": {"mode": "simulation", "charges": [
        {"id": "switch.ballon", "nom": "Ballon", "priorite": 1, "mode": "surplus", "puissance_w": 700,
         "en_marche_simule": True, "motif": "Surplus disponible 1200 W, besoin 700 W (priorité 1)",
         "prochaine_action": "Suit le surplus solaire", "derogation": None, "derogation_fin": None},
        {"id": "switch.piscine", "nom": "Piscine", "priorite": 3, "mode": "programme", "puissance_w": 800,
         "en_marche_simule": False, "motif": "Hors du programme horaire", "prochaine_action": "Programme : changement à 14:00",
         "derogation": "arret", "derogation_fin": FIN}]}},
    "sensor.ucan_recharge_simulee": {"state": "0", "attributes": {"mode": "simulation", "priorite": 2,
        "en_charge_simule": False, "motif": "Véhicule débranché", "prochaine_action": "Départ prévu à 07:30",
        "derogation": None, "derogation_fin": None}},
}


@pytest.fixture(scope="module")
def pg(site):  # noqa: F811
    p = open_page(site, "/tests/apercu.html")
    yield p
    p.close()


def test_carte_commandes(pg):
    got = pg.evaluate("""async (etats) => {
        await import('/www/ucaness/ucaness-cards.js');
        const appels = [];
        const el = document.createElement('ucaness-commandes-card');
        el.setConfig({});
        el.hass = { states: etats, language: 'fr', locale: { language: 'fr' },
                    callService: async (d, s, data) => { appels.push([d, s, data]); } };
        document.body.appendChild(el);
        const r = el.shadowRoot;
        const noms = [...r.querySelectorAll('.nm')].map((x) => x.textContent);
        r.querySelector('.ch[data-id="switch.ballon"][data-duree="4"]').click();
        r.querySelector('.bt[data-id="switch.ballon"][data-etat="marche"]').click();
        r.querySelector('.bt[data-id="switch.piscine"][data-etat="lever"]').click();
        r.querySelector('.bt[data-id="recharge_vehicule"][data-etat="marche"]').click();
        await new Promise((ok) => setTimeout(ok, 0));
        const out = { noms, sim: r.querySelector('.sim').textContent, dg: r.querySelector('.dg').textContent,
                      tg: r.querySelector('.tg').textContent, pr: r.querySelector('.pr').textContent, appels };
        el.remove();
        return out;
    }""", ETATS)
    assert got["noms"] == ["Ballon", "Véhicule", "Piscine"]                 # par priorité
    assert "rien n'est commandé" in got["sim"]
    assert "Arrêt imposé" in got["dg"] and "Reprendre le mode" in got["dg"]
    assert got["tg"] == "Priorité 1 · Surplus" and got["pr"] == "Ensuite : Suit le surplus solaire"
    assert got["appels"] == [
        ["ucaness", "deroger", {"charge": "switch.ballon", "etat": "marche", "heures": 4}],
        ["ucaness", "deroger", {"charge": "switch.piscine", "etat": "lever"}],
        ["ucaness", "deroger", {"charge": "recharge_vehicule", "etat": "marche", "heures": 2}],
    ]


def test_carte_commandes_vide(pg):
    txt = pg.evaluate("""async () => {
        await import('/www/ucaness/ucaness-cards.js');
        const el = document.createElement('ucaness-commandes-card');
        el.setConfig({});
        el.hass = { states: {}, language: 'fr', locale: { language: 'fr' } };
        document.body.appendChild(el);
        const t = el.shadowRoot.querySelector('.vi').textContent;
        el.remove();
        return t;
    }""")
    assert "Aucun appareil piloté" in txt


def test_carte_commandes_sans_titre(pg):
    got = pg.evaluate("""async (etats) => {
        await import('/www/ucaness/ucaness-cards.js');
        const el = document.createElement('ucaness-commandes-card');
        el.setConfig({ show_title: false });
        el.hass = { states: etats, language: 'fr', locale: { language: 'fr' } };
        document.body.appendChild(el);
        const r = { h2: !!el.shadowRoot.querySelector('h2'), sim: !!el.shadowRoot.querySelector('.sim') };
        el.remove();
        return r;
    }""", ETATS)
    assert got == {"h2": False, "sim": True}
