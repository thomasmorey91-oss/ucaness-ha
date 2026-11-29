"""Provenance des chiffres (cartes 0.19.0) : « ≈ » devant un chiffre estimé, explication au survol. Données INVENTÉES."""
from __future__ import annotations

import pytest

from test_dashboard import open_page, site  # noqa: F401  (fixture partagée)

ETATS = {
    "sensor.uhome_grid": {"state": "1250", "attributes": {"unit_of_measurement": "W", "provenance": "estime",
        "provenance_detail": "Calculé : maison + batterie − solaire.",
        "provenance_detail_code": {"cle": "prov_detail_grid_power", "params": {}}}},
    "sensor.uhome_solar": {"state": "800", "attributes": {"unit_of_measurement": "W", "provenance": "mesure"}},
    "sensor.uhome_home": {"state": "1500", "attributes": {"unit_of_measurement": "W", "provenance": "mesure"}},
    "sensor.uhome_bat": {"state": "-550", "attributes": {"unit_of_measurement": "W", "provenance": "mesure"}},
    "sensor.autre": {"state": "12.5", "attributes": {"unit_of_measurement": "kWh"}},
}


@pytest.fixture(scope="module")
def pg(site):  # noqa: F811
    p = open_page(site, "/tests/apercu.html")
    yield p
    p.close()


def test_affichage_et_explication(pg):
    got = pg.evaluate("""async (etats) => {
        const m = await import('/www/ucaness/ucaness-cards.js');
        const h = (l) => ({ states: etats, language: l, locale: { language: l } });
        return { grid: m.ucDisplay(h('fr'), 'sensor.uhome_grid'), solar: m.ucDisplay(h('fr'), 'sensor.uhome_solar'),
                 autre: m.ucDisplay(h('fr'), 'sensor.autre'), titre_fr: m.ucProvTitre(h('fr'), 'sensor.uhome_grid'),
                 titre_en: m.ucProvTitre(h('en'), 'sensor.uhome_grid'), mesure: m.ucProvTitre(h('fr'), 'sensor.uhome_solar'),
                 rien: m.ucProvTitre(h('fr'), 'sensor.autre') };
    }""", ETATS)
    assert got["grid"].startswith("≈") and got["grid"].endswith("W") and "1" in got["grid"]
    assert not got["solar"].startswith("≈") and not got["autre"].startswith("≈")
    assert got["titre_fr"].startswith("Estimé : Calculé : maison + batterie − solaire")
    assert got["titre_en"].startswith("Estimated: Calculated: home + battery − solar") or got["titre_en"].startswith("Estimated : Calculated")
    assert got["mesure"] == "Mesuré" and got["rien"] == ""


def test_carte_flux_marque_le_reseau_estime(pg):
    got = pg.evaluate("""async (etats) => {
        await import('/www/ucaness/ucaness-cards.js');
        const el = document.createElement('ucaness-flow-card');
        el.setConfig({ nodes: { solar: { entity: 'sensor.uhome_solar' }, grid: { entity: 'sensor.uhome_grid' },
                                battery: { entity: 'sensor.uhome_bat' }, home: { entity: 'sensor.uhome_home' } } });
        el.hass = { states: etats, language: 'fr', locale: { language: 'fr' } };
        document.body.appendChild(el);
        await new Promise((ok) => setTimeout(ok, 50));
        const r = el.shadowRoot;
        const vals = [...r.querySelectorAll('.ball .val')].map((v) => ({ t: v.textContent, title: v.getAttribute('title') }));
        const live = r.querySelector('.live').textContent;
        el.remove();
        return { vals, live };
    }""", ETATS)
    grille = {v["t"]: v["title"] for v in got["vals"]}
    estimes = [t for t in grille if t.startswith("≈")]
    assert len(estimes) == 1 and grille[estimes[0]].startswith("Estimé")
    assert "≈ : estimé" in got["live"]
