"""Bilan par période (cartes 0.20.0) : calcul, bornes, carte avec statistiques simulées. Données INVENTÉES."""
from __future__ import annotations

import pytest

from test_dashboard import open_page, site  # noqa: F401  (fixture partagée)


@pytest.fixture(scope="module")
def pg(site):  # noqa: F811
    p = open_page(site, "/tests/apercu.html")
    yield p
    p.close()


SERIES = {   # trois heures : nuit (charge réseau), midi (soleil), soir (batterie)
    "solaire": [{"start": 1, "change": 0}, {"start": 2, "change": 4.0}, {"start": 3, "change": 0}],
    "achat": [{"start": 1, "change": 3.0}, {"start": 2, "change": 0}, {"start": 3, "change": 0.5}],
    "revente": [{"start": 1, "change": 0}, {"start": 2, "change": 1.0}, {"start": 3, "change": 0}],
    "maison": [{"start": 1, "change": 0.5}, {"start": 2, "change": 1.5}, {"start": 3, "change": 3.2}],
    "charge": [{"start": 1, "change": 2.5}, {"start": 2, "change": 1.4}, {"start": 3, "change": 0}],
    "decharge": [{"start": 1, "change": 0}, {"start": 2, "change": 0}, {"start": 3, "change": 2.7}],
}


def test_calcul(pg):
    b = pg.evaluate("""async (series) => (await import('/www/ucaness/ucaness-cards.js')).ucBilanCalcul(series)""", SERIES)
    assert b["solaire"] == pytest.approx(4.0) and b["achat"] == pytest.approx(3.5) and b["maison"] == pytest.approx(5.2)
    assert b["chargeReseau"] == pytest.approx(2.5)                     # nuit : toute la charge vient du réseau
    assert b["autoproduction"] == pytest.approx(1 - 3.5 / 5.2)
    assert b["autoconsommation"] == pytest.approx(0.75)
    # entrées 4 + 3,5 + 2,7 = 10,2 ; sorties 5,2 + 1 + 3,9 = 10,1 : 1 % de pertes
    assert b["ecart"] == pytest.approx(0.1 / 10.2)
    assert len(b["pas"]) == 3


def test_bornes(pg):
    got = pg.evaluate("""async () => {
        const m = await import('/www/ucaness/ucaness-cards.js');
        const ref = new Date(2026, 10, 29, 15, 0);          // dimanche 29/11/2026
        const f = ([a, b]) => [a.getFullYear(), a.getMonth() + 1, a.getDate(), b.getMonth() + 1, b.getDate()];
        return { jour: f(m.ucBilanBornes('jour', ref, 0)), hier: f(m.ucBilanBornes('jour', ref, -1)),
                 semaine: f(m.ucBilanBornes('semaine', ref, 0)), mois: f(m.ucBilanBornes('mois', ref, -1)),
                 perso: f(m.ucBilanBornes('periode', ref, 0, '2026-11-01', '2026-11-10')) };
    }""")
    assert got["jour"] == [2026, 11, 29, 11, 30] and got["hier"] == [2026, 11, 28, 11, 29]
    assert got["semaine"] == [2026, 11, 23, 11, 30]                     # du lundi au lundi suivant
    assert got["mois"] == [2026, 10, 1, 11, 1]
    assert got["perso"] == [2026, 11, 1, 11, 11]                        # fin incluse


def test_carte(pg):
    got = pg.evaluate("""async (series) => {
        await import('/www/ucaness/ucaness-cards.js');
        const roles = { energy_solar_total: 'solaire', energy_grid_import_total: 'achat', energy_grid_export_total: 'revente',
                        energy_load_total: 'maison', energy_battery_charge_total: 'charge', energy_battery_discharge_total: 'decharge' };
        const entities = {};
        for (const k of Object.keys(roles)) entities[`sensor.${k}`] = { entity_id: `sensor.${k}`, platform: 'ucaness', translation_key: k };
        const demandes = [];
        const hass = { states: {}, entities, language: 'fr', locale: { language: 'fr' },
          callWS: async (msg) => { demandes.push(msg); const r = {}; for (const [k, role] of Object.entries(roles)) r[`sensor.${k}`] = series[role]; return r; } };
        const el = document.createElement('ucaness-bilan-periode-card');
        el.setConfig({ periode: 'semaine' });
        el.hass = hass;
        document.body.appendChild(el);
        for (let i = 0; i < 30 && !el.shadowRoot.querySelector('.gd'); i++) await new Promise((ok) => setTimeout(ok, 20));
        const r = el.shadowRoot;
        const out = { taux: [...r.querySelectorAll('.gd .p')].map((x) => x.textContent), tuiles: [...r.querySelectorAll('.tu .v')].map((x) => x.textContent),
                      sous: r.querySelector('.tu .s').textContent, bo: r.querySelector('.bo').textContent, barres: r.querySelectorAll('.co').length,
                      onglet: r.querySelector('.og.on').textContent, suivant: r.querySelector('.fl[data-n="1"]').disabled, demande: demandes[0] };
        r.querySelector('.og[data-p="mois"]').click();
        await new Promise((ok) => setTimeout(ok, 50));
        out.mois = demandes[demandes.length - 1].period;
        el.remove();
        return out;
    }""", SERIES)
    norm = lambda t: t.replace(" ", " ").replace("\xa0", " ")  # noqa: E731
    assert [norm(t) for t in got["taux"]] == ["33 %", "75 %"]
    assert norm(got["tuiles"][0]) == "4,0 kWh" and norm(got["tuiles"][2]) == "3,5 kWh"
    assert "≈" in got["sous"] and "2,5" in got["sous"]
    assert "Bilan bouclé" in got["bo"] and got["barres"] == 3 and got["onglet"] == "Semaine" and got["suivant"] is True
    assert got["demande"]["type"] == "recorder/statistics_during_period" and got["demande"]["period"] == "hour"
    assert got["demande"]["types"] == ["change"] and len(got["demande"]["statistic_ids"]) == 6
    assert got["mois"] == "hour"


def test_barres_par_jour(pg):
    got = pg.evaluate("""async () => {
        const m = await import('/www/ucaness/ucaness-cards.js');
        const debut = new Date(2026, 10, 23, 0, 0).getTime();
        const pas = Array.from({ length: 7 * 24 }, (_, i) => ({ start: debut + i * 3600e3, solaire: i % 24 === 12 ? 2 : 0, achat: 0.5 }));
        const j = m.ucBilanParJour(pas, 48);
        return { n: j.length, solaire: j[0].solaire, achat: j[0].achat, jour: m.ucBilanParJour(pas.slice(0, 24), 0).length };
    }""")
    assert got == {"n": 7, "solaire": 2, "achat": 12, "jour": 24}
