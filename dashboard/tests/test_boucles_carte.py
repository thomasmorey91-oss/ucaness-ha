"""Carte « Électricité partagée » (cartes 0.25.0). Données INVENTÉES.

Rendu dans Chrome sans fenêtre (Playwright), comme test_dashboard.py.
"""
from __future__ import annotations

import pytest

from test_dashboard import open_page, site  # noqa: F401  (fixture partagée)

FICHE = {"id": "P1:op-1", "nom": "Boucle du stade", "commune": "Commune A", "code_insee": "00001", "distance_km": 1.1,
         "perimetre_km": 2, "etat": "en_service", "recrutement": "oui", "tarif": {"prix_kwh_ttc": 0.16, "ecart_hp_pct": -36},
         "production": {"filiere": "solaire", "puissance_kwc": 99}, "pmo": {"nom": "Association A"},
         "adhesion_url": "https://p1.example/rejoindre", "sources": ["P1"], "mis_a_jour": "2026-12-01T10:00:00+01:00"}
AUTRE = {**FICHE, "id": "P1:op-2", "nom": "Hangar", "distance_km": 6.0, "recrutement": "a_confirmer", "tarif": None,
         "etat": "en_projet", "production": None}


@pytest.fixture(scope="module")
def pg(site):  # noqa: F811
    p = open_page(site, "/tests/apercu.html")
    yield p
    p.close()


def test_carte_boucles(pg):
    got = pg.evaluate("""async ([fiche, autre]) => {
        await import('/www/ucaness/ucaness-cards.js');
        const appels = [];
        let reponse = { commune: { nom: 'Commune A', code_insee: '00001' }, rayon_km: 20, operations: [fiche, autre],
                        plateformes: [{ nom: 'P1', statut: 'ok' }, { nom: 'P2', statut: 'cache' }], demonstration: true, liens: [] };
        const el = document.createElement('ucaness-boucles-card');
        el.setConfig({});
        el.hass = { states: {}, language: 'fr', locale: { language: 'fr' },
                    callWS: async (m) => { appels.push(m); return { response: reponse }; } };
        document.body.appendChild(el);
        for (let i = 0; i < 50 && !el.shadowRoot.querySelector('.fi'); i++) await new Promise((ok) => setTimeout(ok, 20));
        const r = el.shadowRoot;
        const fiches = [...r.querySelectorAll('.fi')].map((f) => f.innerText);
        const entete = [...r.querySelectorAll('.mu, .dm')].map((p) => p.textContent);
        const commune = r.querySelector('#co').value;
        const lien = r.querySelector('.fi a').getAttribute('href');
        // Recherche sans résultat sur une autre commune, filtre coché.
        reponse = { commune: { nom: 'Commune B', code_insee: '00002' }, rayon_km: 10, operations: [], plateformes: [],
                    liens: [{ nom: 'Mon énergie collective', url: 'https://enogrid.com/outils/mon-energie-collective/' }] };
        r.querySelector('#co').value = 'Commune B';
        r.querySelector('#ra').value = '10';
        r.querySelector('#rc').checked = true;
        r.querySelector('#go').click();
        for (let i = 0; i < 50 && !/Aucune/.test(r.textContent); i++) await new Promise((ok) => setTimeout(ok, 20));
        const vide = [...r.querySelectorAll('.li')].map((p) => p.textContent);
        el.remove();
        return { premier: appels[0].service_data, second: appels[1].service_data, fiches, entete, commune, lien, vide };
    }""", [FICHE, AUTRE])
    assert got["premier"] == {"rayon_km": 20, "recrute_seulement": False}          # commune de Home Assistant
    assert got["second"] == {"rayon_km": 10, "recrute_seulement": True, "commune": "Commune B"}
    assert got["commune"] == "Commune A"
    ecole, hangar = got["fiches"]
    for attendu in ("Boucle du stade", "Recrute des particuliers", "1,1 km · Commune A", "en service", "99 kWc",
                    "Organisateur : Association A", "0,16 € le kWh partagé", "-36 % face à vos heures pleines",
                    "Éligibilité à vérifier auprès de l'organisateur.", "Source : P1, mise à jour le 2026-12-01", "Rejoindre"):
        assert attendu in ecole, attendu
    assert "À confirmer" in hangar and "Tarif à demander" in hangar
    assert "Démonstration : les boucles marquées « exemple » sont fictives." in got["entete"]
    assert "P2 ne répond pas : dernière réponse connue affichée." in got["entete"]
    assert got["lien"] == "https://p1.example/rejoindre"
    assert got["vide"][0] == "Aucune boucle recensée pour cette commune."
    assert got["vide"][1].startswith("Chercher aussi sur :") and "Mon énergie collective" in got["vide"][1]
