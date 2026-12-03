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


def test_ce_qu_ucan_peut_piloter(pg):
    etats = {
        **ETATS,
        "sensor.ucaness_routage": {"state": "1", "attributes": {"mode": "simulation", "charges": [
            {**ETATS["sensor.ucaness_routage"]["attributes"]["charges"][0], "usage": "chauffe_eau"}]}},
        "sensor.ucaness_fonctions": {"state": "2", "attributes": {"fonctions": [
            {"cle": "suivi", "titre": "Suivi de la batterie", "statut": "active", "commande": False, "il_manque": []},
            {"cle": "pilotage_nuit", "titre": "Recharge de nuit", "statut": "active", "commande": True, "il_manque": []},
            {"cle": "chauffe_eau", "titre": "Chauffe-eau sur surplus", "statut": "detectee", "commande": True, "il_manque": []},
            {"cle": "piscine", "titre": "Piscine sur surplus", "statut": "en_attente", "commande": True,
             "il_manque": ["un relais sur la pompe de piscine"]},
            {"cle": "recharge_ve", "titre": "Recharge du véhicule sur surplus", "statut": "en_attente", "commande": True,
             "il_manque": ["une borne"]}]}},
    }
    got = pg.evaluate("""async (etats) => {
        await import('/www/ucaness/ucaness-cards.js');
        const el = document.createElement('ucaness-commandes-card');
        el.setConfig({});
        el.hass = { states: etats, language: 'fr', locale: { language: 'fr' } };
        document.body.appendChild(el);
        const r = el.shadowRoot;
        let vers = null;
        const orig = history.pushState.bind(history);
        history.pushState = (a, b, url) => { vers = url; };
        r.querySelector('.lk').click();
        history.pushState = orig;
        const out = { titres: [...r.querySelectorAll('.cp .nm')].map((x) => x.textContent),
                      statuts: [...r.querySelectorAll('.cp .st')].map((x) => x.textContent),
                      manque: r.querySelector('.cp .pr').textContent, lien: r.querySelector('.lk').textContent, vers };
        el.remove();
        return out;
    }""", etats)
    # le chauffe-eau déclaré a sa ligne de commande : il n'est pas répété ; le véhicule non plus (ligne présente)
    assert got["titres"] == ["Recharge de nuit", "Piscine sur surplus"]
    assert got["statuts"] == ["Activé", "Non activé"]
    assert got["manque"] == "Il manque : un relais sur la pompe de piscine"
    assert got["lien"] == "Paramètres avancés de l'intégration" and got["vers"] == "/config/integrations/integration/ucaness"


def test_fenetre_activation_deroule_le_questionnaire(pg):
    got = pg.evaluate("""async () => {
        const m = await import('/www/ucaness/ucaness-cards.js');
        const appels = [];
        const reponses = {
          start: { flow_id: 'f1', type: 'form', step_id: 'init', data_schema: [
            { name: 'scan_interval', required: true, default: 60, type: 'integer' },
            { name: 'app_key', default: 'cle', type: 'string' },
            { name: 'app_secret', default: '', selector: { text: { type: 'password' } } },
            { name: 'write_enabled', required: true, default: false, type: 'boolean' },
            { name: 'configurer_mesure', default: false, type: 'boolean' },
            { name: 'configurer_routage', default: false, type: 'boolean' },
            { name: 'configurer_recharge', default: false, type: 'boolean' } ] },
          init: { flow_id: 'f1', type: 'form', step_id: 'routage_usage', data_schema: [
            { name: 'usage', required: true, default: 'chauffe_eau', selector: { select: { options: ['chauffe_eau', 'piscine'], mode: 'list' } } } ] },
          routage_usage: { flow_id: 'f1', type: 'form', step_id: 'routage_ballon', data_schema: [
            { name: 'technologie', required: true, default: 'inconnu', selector: { select: { options: ['resistif', 'thermodynamique', 'inconnu'], mode: 'list', translation_key: 'technologie_ballon' } } },
            { name: 'puissance_w', selector: { number: { min: 100, max: 6000, step: 50, unit_of_measurement: 'W' } } },
            { name: 'sonde', selector: { entity: { domain: 'sensor', device_class: 'temperature' } } } ] },
          routage_ballon: { type: 'create_entry' },
        };
        let etape = 'start';
        const hass = { states: { 'sensor.t': { entity_id: 'sensor.t', state: '50', attributes: { device_class: 'temperature', friendly_name: 'Ballon' } } },
          language: 'fr', locale: { language: 'fr' }, localize: (k) => k,
          loadBackendTranslation: async () => (k) => ({ 'component.ucaness.selector.technologie_ballon.options.thermodynamique': 'Thermodynamique',
                                                       'component.ucaness.options.step.routage_ballon.data.sonde': 'Sonde du ballon',
                                                       'component.ucaness.options.step.routage_ballon.title': 'Votre ballon' }[k] || k),
          callWS: async () => [{ entry_id: 'e1', state: 'loaded' }],
          callApi: async (meth, chemin, data) => { appels.push([meth, chemin, data]); if (meth === 'DELETE') return {}; const r = reponses[etape]; etape = r.step_id || 'fin'; return r; } };
        const el = m.ucActiver(hass, { cle: 'chauffe_eau', titre: 'Chauffe-eau sur surplus', manque: ['un relais sur le chauffe-eau'], manquants: ['relais_chauffe_eau'] });
        const r = el.shadowRoot;
        const intro = { titre: r.querySelector('h2').textContent, mq: r.querySelector('.mq').textContent };
        r.querySelector('[data-a="go"]').click();
        for (let i = 0; i < 20 && !r.querySelector('input[name="technologie"]'); i++) await new Promise((ok) => setTimeout(ok, 20));
        const libelles = [...r.querySelectorAll('.ra label')].map((x) => x.textContent.trim());
        const titreEtape = r.querySelector('h2').textContent;
        const lbSonde = r.querySelector('label[for="c_sonde"]').textContent;
        const sondes = [...r.querySelectorAll('select[name="sonde"] option')].map((x) => x.textContent);
        r.querySelector('input[name="technologie"][value="thermodynamique"]').checked = true;
        r.querySelector('input[name="puissance_w"]').value = '700';
        r.querySelector('select[name="sonde"]').value = 'sensor.t';
        r.querySelector('[data-a="ok"]').click();
        for (let i = 0; i < 20 && !r.querySelector('.ok'); i++) await new Promise((ok) => setTimeout(ok, 20));
        const fini = r.querySelector('.ok').textContent;
        el.remove();
        return { intro, libelles, sondes, fini, appels, titreEtape, lbSonde };
    }""")
    assert got["intro"]["titre"] == "Chauffe-eau sur surplus" and "un relais sur le chauffe-eau" in got["intro"]["mq"]
    assert got["libelles"] == ["resistif", "Thermodynamique", "inconnu"] and got["sondes"] == ["", "Ballon"]
    assert "7 jours" in got["fini"]
    assert got["titreEtape"] == "Votre ballon" and got["lbSonde"] == "Sonde du ballon"
    appels = got["appels"]
    assert appels[0] == ["POST", "config/config_entries/options/flow", {"handler": "e1", "show_advanced_options": False}]
    # écran technique : valeurs actuelles, seule la case du routage cochée, secret non envoyé (vide = gardé)
    assert appels[1][2] == {"scan_interval": 60, "app_key": "cle", "write_enabled": False, "configurer_mesure": False,
                            "configurer_routage": True, "configurer_recharge": False}
    assert appels[2][2] == {"usage": "chauffe_eau"}                       # usage déjà connu : question passée
    assert appels[3][2] == {"technologie": "thermodynamique", "puissance_w": 700, "sonde": "sensor.t"}
    assert len(appels) == 4                                                 # terminé : pas de suppression du flux


def test_textes_de_l_integration_traduits(pg):
    etats = {
        "sensor.ucaness_routage": {"state": "1", "attributes": {"mode": "simulation", "charges": [
            {"id": "switch.ballon", "nom": "Ballon", "priorite": 1, "mode": "surplus", "puissance_w": 700, "en_marche_simule": True,
             "motif": "Surplus disponible 1240 W, besoin 700 W (priorité 1)",
             "motif_code": {"cle": "r_surplus_ok", "params": {"dispo": 1240, "besoin": 700, "priorite": 1}},
             "prochaine_action": "Suit le surplus solaire", "prochaine_action_code": {"cle": "p_surplus", "params": {}}}]}},
        "sensor.ucaness_fonctions": {"state": "1", "attributes": {"fonctions": [
            {"cle": "recharge_ve", "titre": "Recharge du véhicule sur surplus", "statut": "en_attente", "commande": True,
             "manquants": ["borne_modulable|prise_pilotee"], "il_manque": ["une borne ou une prise"]}]}},
    }
    got = pg.evaluate("""async (etats) => {
        await import('/www/ucaness/ucaness-cards.js');
        const el = document.createElement('ucaness-commandes-card');
        el.setConfig({});
        el.hass = { states: etats, language: 'en', locale: { language: 'en' } };
        document.body.appendChild(el);
        const r = el.shadowRoot;
        const out = { motif: r.querySelector('.mo').textContent, pr: r.querySelector('.pr').textContent,
                      fn: r.querySelector('.cp .nm').textContent, manque: r.querySelector('.cp .pr').textContent };
        el.remove();
        return out;
    }""", etats)
    assert got["motif"] == "Available surplus 1,240 W, need 700 W (priority 1)"
    assert got["pr"] == "Next: Follows the solar surplus"
    assert got["fn"] == "Vehicle charging on surplus"
    assert got["manque"] == "Missing: a controllable charger or a controlled reinforced socket"


def test_texte_imbrique_et_nombre_fixe(pg):
    got = pg.evaluate("""async () => {
        const m = await import('/www/ucaness/ucaness-cards.js');
        const h = (l) => ({ language: l, locale: { language: l } });
        const resume = { cle: 'rc_resume_depart', params: { titre: { cle: 'rc_titre_heures_creuses', params: {} }, kwh: 7, cible: 80, depart: '07:30' } };
        const ecart = { cle: 's_hyp_ecart', params: { ecart: { n: 0.1312, d: 4 } } };
        return [m.ucTexte(h('de'), resume, ''), m.ucTexte(h('fr'), ecart, ''), m.ucTexte(h('fr'), { cle: 'inconnu' }, 'repli')];
    }""")
    assert got[0].startswith("Im Niedertarif laden: etwa 7 kWh pro Tag")
    assert got[1] == "Écart de prix 0,1312 €/kWh" and got[2] == "repli"


def test_suivi_apres_ajout(pg):
    """Lot 4.8 : sous l'appareil, l'estimation d'avant l'ajout face au gain mesuré (ou le jour en cours)."""
    got = pg.evaluate("""async (etats) => {
        await import('/www/ucaness/ucaness-cards.js');
        const rendu = async (suivi) => {
            const e = JSON.parse(JSON.stringify(etats));
            e['sensor.ucaness_routage'].attributes.charges[0].usage = 'chauffe_eau';
            e['sensor.ucan_suggestions'] = { state: '0', attributes: { suivis: [suivi] } };
            const el = document.createElement('ucaness-commandes-card');
            el.setConfig({});
            el.hass = { states: e, language: 'fr', locale: { language: 'fr' } };
            document.body.appendChild(el);
            const sv = [...el.shadowRoot.querySelectorAll('.sv')].map((x) => [...x.querySelectorAll('span')].map((s) => s.textContent));
            el.remove();
            return sv;
        };
        const est = { euros_an: { bas: 40, haut: 90 } };
        return {
            cours: await rendu({ fonction: 'chauffe_eau', statut: 'en_cours', jours_ecoules: 12, jours_suivi: 30, estimation: est }),
            fini: await rendu({ fonction: 'chauffe_eau', statut: 'termine', estimation: est, provenance: 'simule',
                                mesure: { kwh: 30, kwh_an: 365, euros_an: 58 }, position: 'dans', ecart_pct: -10 }),
            bas: await rendu({ fonction: 'chauffe_eau', statut: 'termine', estimation: est, provenance: 'estime',
                               mesure: { kwh: 6, kwh_an: 73, euros_an: 12 }, position: 'en_dessous', ecart_pct: -82 }),
            sans: await rendu({ fonction: 'chauffe_eau', statut: 'en_cours', jours_ecoules: 3, jours_suivi: 30, estimation: null }),
            autre: await rendu({ fonction: 'piscine', statut: 'en_cours', jours_ecoules: 3, jours_suivi: 30, estimation: est }),
        };
    }""", ETATS)
    assert got["cours"] == [["Estimé avant l'ajout, mesuré après", "Estimé : 40 à 90 € par an",
                             "Comparaison avec l'estimation : jour 12 sur 30"]]
    assert got["fini"][0][2] == "Mesuré : 58 € par an (365 kWh par an) · Simulé"
    assert got["fini"][0][3] == "Dans la fourchette estimée"
    assert got["bas"][0][3] == "En dessous de l'estimation (−82 %)"
    assert got["sans"][0][-1] == "Pas d'estimation avant l'ajout (historique trop court)"
    assert got["autre"] == []                       # pas de ligne piscine : rien n'est affiché


def test_panneau_etat_en_clair_au_titre(pg):
    """status_template : modèle Jinja rendu par Home Assistant, à droite du titre, même panneau réduit."""
    got = pg.evaluate("""async () => {
        await import('/www/ucaness/ucaness-cards.js');
        localStorage.clear();
        let msg = null;
        const el = document.createElement('ucaness-panel-card');
        el.setConfig({ title: 'Lave-linge', collapsed_default: true, status_template: "{{ 'en attente' }}", cards: [] });
        el.hass = { states: {}, language: 'fr', locale: { language: 'fr' },
                    connection: { subscribeMessage: async (cb, m) => { msg = m; setTimeout(() => cb({ result: 'En attente du soleil' }), 5); return () => {}; } } };
        document.body.appendChild(el);
        await new Promise((ok) => setTimeout(ok, 60));
        const r = el.shadowRoot;
        const out = { msg, status: r.querySelector('.status').textContent, reduit: r.querySelector('section').classList.contains('reduit') };
        el.remove();
        return out;
    }""")
    assert got["msg"]["type"] == "render_template" and got["msg"]["template"] == "{{ 'en attente' }}"
    assert got["status"] == "En attente du soleil" and got["reduit"]


def test_fenetre_mode_alerte_suit_le_statut(pg):
    """03/12/2026 : sans parcours de réglage, la fenêtre renvoyait toujours vers l'installateur, même
    l'équipement détecté. Le texte suit désormais le statut. Données INVENTÉES."""
    got = pg.evaluate("""async () => {
        const m = await import('/www/ucaness/ucaness-cards.js');
        const hass = { states: {}, language: 'fr', locale: { language: 'fr' }, localize: (k) => k,
                       callApi: async () => ({}), callWS: async () => [] };
        const texte = (f) => {
            const el = m.ucActiver(hass, Object.assign({ cle: 'mode_alerte', titre: 'Mode alerte avant une coupure', manquants: [] }, f));
            const r = el.shadowRoot;
            const out = { tx: [...r.querySelectorAll('.tx p')].map((x) => x.textContent).join(' | '), mq: !!r.querySelector('.mq'),
                          go: !!r.querySelector('[data-a="go"]') };
            el.remove();
            return out;
        };
        return {
            attente: texte({ statut: 'en_attente', active: false, manque: ['le raccordement de la sortie de secours'] }),
            detectee: texte({ statut: 'detectee', active: false, manque: [] }),
            active: texte({ statut: 'active', active: true, manque: [] }),
            ancien: texte({ active: false, manque: [] }),
        };
    }""")
    assert got["attente"]["mq"] and "installateur" in got["attente"]["tx"]
    assert not got["detectee"]["mq"] and "Équipement détecté. La fonction démarrera" in got["detectee"]["tx"]
    assert "installateur" not in got["detectee"]["tx"]
    assert "la fonction est en service" in got["active"]["tx"] and "installateur" not in got["active"]["tx"]
    assert "installateur" in got["ancien"]["tx"]               # capteur sans statut (version antérieure)
    assert not any(v["go"] for v in got.values())              # pas de parcours de réglage pour cette fonction
