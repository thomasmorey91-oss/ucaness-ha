"""Carte « Historique par appareil » (lot 4, cartes 0.23.0). Données INVENTÉES.

Rendu dans Chrome sans fenêtre (Playwright), comme test_dashboard.py.
"""
from __future__ import annotations

import pytest

from test_dashboard import open_page, site  # noqa: F401  (fixture partagée)


@pytest.fixture(scope="module")
def pg(site):  # noqa: F811
    p = open_page(site, "/tests/apercu.html")
    yield p
    p.close()


def test_series_alignees(pg):
    got = pg.evaluate("""async () => {
        const m = await import('/www/ucaness/ucaness-cards.js');
        const d0 = Date.UTC(2026, 10, 1);
        const pas = 300000;
        const stats = { 'sensor.lave_linge': [
            { start: d0, mean: 2000 }, { start: d0 + pas, mean: 2000 }, { start: d0 + 3 * pas, mean: 10 }] };
        const r = m.ucSuperposeSeries(stats, ['sensor.lave_linge', 'sensor.absent'], d0, d0 + 3600000, 20);
        const s = r.series['sensor.lave_linge'];
        return { n: r.n, v: s.v.slice(0, 5), kwh: Math.round(s.kwh * 1000) / 1000, marche: s.marche_min,
                 vide: r.series['sensor.absent'].v.every((x) => x === null) };
    }""")
    assert got["n"] == 12
    assert got["v"] == [2000, 2000, None, 10, None]
    assert got["kwh"] == round((2000 + 2000 + 10) / 12 / 1000, 3)
    assert got["marche"] == 10 and got["vide"]


def test_carte_superpose(pg):
    got = pg.evaluate("""async () => {
        await import('/www/ucaness/ucaness-cards.js');
        const debut = new Date(); debut.setHours(0, 0, 0, 0);
        const d0 = debut.getTime(), pas = 300000;
        const appels = [];
        const el = document.createElement('ucaness-superpose-card');
        el.setConfig({ appareils: [{ entity: 'sensor.lave_linge', name: 'Lave-linge' }, 'sensor.ballon'] });
        el.hass = { states: { 'sensor.ballon': { state: '0', attributes: { friendly_name: 'Ballon' } } },
                    language: 'fr', locale: { language: 'fr' },
                    callWS: async (msg) => { appels.push(msg); return {
                        'sensor.uhome_6k_puissance_solaire': [{ start: d0 + 144 * pas, mean: 3000 }],
                        'sensor.lave_linge': [{ start: d0 + 144 * pas, mean: 1800 }, { start: d0 + 145 * pas, mean: 1800 }] }; } };
        document.body.appendChild(el);
        await new Promise((ok) => setTimeout(ok, 0));
        const r = el.shadowRoot;
        const legende = [...r.querySelectorAll('.lg button')].map((b) => b.textContent.trim());
        const lignes = [...r.querySelectorAll('.tb li')].map((l) => [...l.children].map((x) => x.textContent.trim()).filter(Boolean).join(' | '));
        const traits = r.querySelectorAll('svg path').length;
        r.querySelector('.lg button[data-id="sensor.lave_linge"]').click();
        const apres = r.querySelectorAll('svg path').length;
        const presse = r.querySelector('.lg button[data-id="sensor.lave_linge"]').getAttribute('aria-pressed');
        const suivantInactif = r.querySelector('#ap').disabled;
        el.remove();
        return { appel: appels[0], legende, lignes, traits, apres, presse, suivantInactif };
    }""")
    assert got["appel"]["type"] == "recorder/statistics_during_period" and got["appel"]["period"] == "5minute"
    assert got["appel"]["statistic_ids"] == ["sensor.uhome_6k_puissance_solaire", "sensor.uhome_puissance_maison",
                                            "sensor.lave_linge", "sensor.ballon"]
    assert got["appel"]["units"] == {"power": "W"}
    assert got["legende"] == ["Solaire", "Maison", "Lave-linge", "Ballon"]
    assert got["lignes"][0] == "Lave-linge | 0,30 kWh | 0 h 10 en marche"
    assert got["traits"] == 4 and got["apres"] == 3 and got["presse"] == "false"
    assert got["suivantInactif"]


def test_sans_appareil(pg):
    txt = pg.evaluate("""async () => {
        await import('/www/ucaness/ucaness-cards.js');
        const el = document.createElement('ucaness-superpose-card');
        el.setConfig({});
        el.hass = { states: {}, language: 'fr', locale: { language: 'fr' }, callWS: async () => ({}) };
        document.body.appendChild(el);
        await new Promise((ok) => setTimeout(ok, 0));
        const t = el.shadowRoot.querySelector('.mu').textContent;
        el.remove();
        return t;
    }""")
    assert "Aucun appareil" in txt


def test_appareils_replies(pg):
    """replie: true : pièces et appareils dans des panneaux réduits par défaut."""
    got = pg.evaluate("""async () => {
        await import('/www/ucaness/ucaness-cards.js');
        localStorage.clear();
        const el = document.createElement('ucaness-appareils-card');
        el.setConfig({ replie: true });
        el.hass = { language: 'fr', locale: { language: 'fr' },
                    states: { 'sensor.prise_puissance': { state: '12', attributes: { unit_of_measurement: 'W', device_class: 'power', friendly_name: 'Prise' } } },
                    devices: { d1: { id: 'd1', name: 'Prise salon', area_id: 'salon' } },
                    areas: { salon: { area_id: 'salon', name: 'Salon' } },
                    entities: { 'sensor.prise_puissance': { entity_id: 'sensor.prise_puissance', device_id: 'd1' } } };
        document.body.appendChild(el);
        for (let i = 0; i < 50 && !el.shadowRoot.querySelector('ucaness-panel-card'); i++) await new Promise((ok) => setTimeout(ok, 20));
        await new Promise((ok) => setTimeout(ok, 50));
        const piece = el.shadowRoot.querySelector('ucaness-panel-card');
        const sec = piece && piece.shadowRoot && piece.shadowRoot.querySelector('section');
        const cfg = piece && piece._config;
        el.remove();
        return { titre: cfg && cfg.title, reduit: !!(sec && sec.classList.contains('reduit')),
                 interne: cfg && cfg.cards && cfg.cards[0] && [cfg.cards[0].type, cfg.cards[0].title, cfg.cards[0].collapsed_default] };
    }""")
    assert got["titre"] == "Salon" and got["reduit"]
    assert got["interne"] == ["custom:ucaness-panel-card", "Prise salon", True]
