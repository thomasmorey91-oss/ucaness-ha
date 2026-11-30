"""Carte « Objectif d'usage · simulateur » (lot 4, cartes 0.22.0). Données INVENTÉES.

Rendu dans Chrome sans fenêtre (Playwright), comme test_dashboard.py.
"""
from __future__ import annotations

import pytest

from test_dashboard import open_page, site  # noqa: F401  (fixture partagée)

ETATS = {
    "sensor.ucaness_routage": {"state": "0", "attributes": {"mode": "simulation", "charges": [
        {"id": "switch.ballon", "nom": "Ballon", "puissance_w": 700, "usage": "chauffe_eau"}]}},
    "sensor.ucan_recharge_recommandee": {"state": "surplus_puis_creuses", "attributes": {
        "puissance_max_w": 7400, "besoin_kwh_j": 6.5, "depart": "07:30"}},
}
REPONSE = {
    "jours": 10, "jours_atteints": 8, "taux_atteint": 0.8, "solaire_kwh": 22.5, "reseau_kwh": 7.5,
    "part_solaire": 0.75, "cout_eur": 1.35, "reference_eur": 5.4, "gain_eur": 3.15, "gain_eur_an": 115,
    "hypotheses": ["Prix utilisés …"], "limites": ["Pas horaire …"],
    "codes": {"hypotheses": [{"cle": "rg_hyp_prix", "params": {"hp": {"n": 0.25, "d": 4}, "hc": {"n": 0.18, "d": 4},
                                                             "injection": {"n": 0.04, "d": 4}}}],
              "limites": [{"cle": "rg_lim_horaire", "params": {}}]},
    "detail": [{"jour": f"2026-11-{i + 1:02d}", "solaire_kwh": 2.25, "reseau_kwh": 0.75, "cout_eur": 0.13,
                "atteint": i < 8} for i in range(10)],
}


@pytest.fixture(scope="module")
def pg(site):  # noqa: F811
    p = open_page(site, "/tests/apercu.html")
    yield p
    p.close()


def test_carte_regle(pg):
    got = pg.evaluate("""async ([etats, reponse]) => {
        await import('/www/ucaness/ucaness-cards.js');
        const appels = [];
        const el = document.createElement('ucaness-regle-card');
        el.setConfig({});
        el.hass = { states: etats, language: 'fr', locale: { language: 'fr' },
                    callWS: async (m) => { appels.push(m); return { response: reponse }; } };
        document.body.appendChild(el);
        const r = el.shadowRoot;
        const apps = [...r.querySelectorAll('#ap option')].map((o) => o.textContent);
        const pu0 = r.querySelector('#pu').value, av0 = r.querySelector('#av').value;
        const sel = r.querySelector('#ap'); sel.value = 'recharge_vehicule'; sel.dispatchEvent(new Event('change'));
        const pu1 = r.querySelector('#pu').value, be1 = r.querySelector('#be').value, md1 = r.querySelector('#md').checked;
        r.querySelector('#jo').value = '14';
        r.querySelector('#go').click();
        await new Promise((ok) => setTimeout(ok, 0));
        const out = { apps, pu0, av0, pu1, be1, md1, appel: appels[0],
                      kp: r.querySelector('.kp').textContent.replace(/\\s+/g, ' ').trim(),
                      barres: r.querySelectorAll('.ba .b').length, ko: r.querySelectorAll('.ba .ko').length,
                      det: r.querySelector('details').textContent.replace(/\\s+/g, ' ') };
        el.remove();
        return out;
    }""", [ETATS, REPONSE])
    assert got["apps"] == ["Ballon", "Recharge du véhicule", "Autre appareil"]
    assert got["pu0"] == "0.7" and got["av0"] == "18:00"                     # objectif proposé pour un chauffe-eau
    assert got["pu1"] == "7.4" and got["be1"] == "6.5" and got["md1"] is True  # repris de la recommandation
    assert got["appel"] == {"type": "call_service", "domain": "ucaness", "service": "simuler_regle", "return_response": True,
                            "service_data": {"puissance_w": 7400, "besoin_kwh": 6.5, "mode": "surplus_puis_creuses",
                                             "part_solaire": 1, "modulable": True, "jours": 14, "heure_limite": "07:30:00"}}
    assert "Objectif tenu 8 jours sur 10" in got["kp"] and "75 % au soleil" in got["kp"]
    assert got["barres"] == 10 and got["ko"] == 2
    assert "0,2500" in got["det"] and "Pas horaire" in got["det"]
