# Lots 0 et 0 bis : synthèse de livraison (29/11/2026)

Branche `lot-0bis-mise-en-service-qr`, partie de `main` au commit `cc477f6` (manifest en **0.7.0**, alors que les documents de passation indiquent 0.6.0 : écart sans effet sur ce lot).

## Ce qui est livré

| Élément | Fichier | État |
|---|---|---|
| Machine d'états de mise en service (appareil détecté, rattaché, en ligne, premières mesures). **Ucan repère seul l'UHome ajoutée dans l'application UCANESS** (décision du 29/11), choix seulement si ambigu, rattachement unique, droits, appareil déjà rattaché, reprise, rapport de base | `custom_components/ucaness/mise_en_service.py` | Python pur, testé sur données fictives |
| Lecture signée de `device/status` ; lectures `report/usage2`, `report/event`, `pcs/detail` prêtes mais désactivées | `custom_components/ucaness/api.py` | Testé avec le faux serveur |
| Registre des capacités par site | `custom_components/ucaness/capacites.py` | Testé |
| Critères chiffrés réglables | `custom_components/ucaness/criteres.py` | Testé ; pas encore dans l'écran d'options |
| Journal des décisions et classement de l'effet | `custom_components/ucaness/journal.py` | Testé |
| Matrice des capacités (UHome 6K `mr`, puis `uhome`) | `custom_components/ucaness/donnees/matrice_capacites.json` | Valeurs inconnues marquées `a_qualifier` |
| Démonstration cliquable sur données fictives | `docs/demo/mise-en-service.html` | 5 scénarios de la recette |

**Cible de 3 gestes : gestes faits dans Ucan seul** (décision du 29/11/2026). Le parcours standard en demande 1 (« Mettre en service »), 2 avec « Voir le site ». Les gestes de l'application UCANESS ne sont pas comptés.

**Visibilité côté installateur : confirmée par Thomas le 29/11/2026** — un compte installateur voit dans `device/list` les UHome de ses chantiers.

Aucune écriture de réglage n'est ajoutée. Les règles du dépôt sont inchangées.

## Tests

`tests/test_mise_en_service.py` (23 tests, un par cas du tableau de recette et quelques cas limites), `tests/test_socle.py` (25), 3 tests ajoutés à `tests/test_pilotage.py`. Tout le banc existant reste vert, y compris l'intégration Home Assistant.

## Ce qui reste ouvert

| Point | Dépend de |
|---|---|
| Délai entre le scan UCANESS et l'apparition dans `device/list` sur un dongle neuf (moins d'une minute observé sur un dongle déjà sur le Wi-Fi) | Essai terrain |
| Nom du champ du numéro de série dans `device/list` de l'API tierce, champ d'horodatage de `device/status` | Essai sur un dongle réel (parcours UCANESS observé le 29/11, voir `docs/api-ucanpower.md`) |
| Encodage de `work_state` dans l'API tierce : le portail renvoie 2 pour un fonctionnement normal, la documentation 2 pour un défaut | Lancer `ucaness.tester_api` sur l'UHome de Thomas (Outils de développement > Actions) et lire `etat_api_tierce` |
| Délai jusqu'à la première mesure : mesuré depuis l'apparition dans le compte, le scan UCANESS n'étant pas observable par Ucan | Chronométrage manuel du scan lors de l'essai terrain |
| **App installateur : sur le VPS Hostinger (KVM) de Thomas** (décision du 29/11/2026). Reste à définir : nom de domaine, comptes installateurs, stockage des accès UCanPower côté serveur | Point d'intégration avec UCanPower (question 3) ; validation RGPD (données de consommation) |
| Branchement dans Home Assistant (service, capteur d'état, stockage) et écran d'options des critères | Décision ci-dessus |
| Essai terrain chronométré (gestes, délai jusqu'à la première mesure) | Accès compte installateur et dongle |
| Champs des requêtes `report/usage2`, `report/event`, `pcs/detail` | Présentation « OSS API » à verser au dépôt ; extension de la clé |
