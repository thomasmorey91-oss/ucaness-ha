# Tableau de bord « UCANESS HOME ASSISTANT »

Un tableau de bord Home Assistant qui prolonge le portail UCANESS : même police, mêmes cartouches de panneau, mêmes couleurs, et la vue en direct de la maison au centre. Autour, le pilotage des appareils de la maison ; dans un second onglet, tout ce qui concerne la batterie.

![Aperçu avec des valeurs inventées](apercu.jpg)

| Onglet | Contenu |
|---|---|
| **Maison** | Au centre, la maison en direct : solaire, réseau, onduleur, batterie et consommation, avec des flux animés dans le sens de l'énergie. Autour, vos appareils : climatisation, eau chaude, piscine, volets, portail et garage, sécurité, caméras, prises mesurées |
| **Batterie** | Production et consommation (tableau de bord Énergie), charge de la batterie, conditions du jour (mode, heures creuses, prévision solaire), détails de l'onduleur, puissances sur 24 h, charge et décharge par jour, santé, pilotage de nuit |

Depuis la version 0.5.0 des cartes : panneaux arrondis et boutons en relief, animations discrètes (apparition en cascade, chiffres qui défilent, anneau de charge avec halo, graphiques qui se tracent), ambiance de jour et de nuit qui suit le soleil, ciel en fond selon la météo, et une vue 3D de la maison en direct sans pastilles (§ 4 et `MAISON.md`). Les cartes de l'écran de téléphone (en-tête compact, navigation en bas, chiffres clés, décision de la nuit, graphique heure par heure) sont aussi fournies (§ 4).

## 1. Contenu du dossier

| Fichier | Rôle |
|---|---|
| `www/ucaness/ucaness-cards.js` | Cartes personnalisées, en un seul fichier, sans dépendance ni compilation |
| `www/ucaness/maison-exemple.svg` | Maison d'exemple affichée tant que vous n'avez pas mis la vôtre |
| `www/ucaness/ciel/` | Huit ciels en fond (jour, nuages, pluie, orage, coucher, nuit claire, nuit couverte, nuit d'orage), images originales calculées, sans photo d'origine |
| `www/ucaness/fonts/` | Police Tinos (métriquement identique à Times New Roman), servie localement |
| `themes/ucaness.yaml` | Thème « UCANESS » pour les cartes standard de Home Assistant |
| `dashboards/ucaness-home-assistant.yaml` | Le tableau de bord (deux onglets), en mode YAML |
| `tools/maison_iso.py`, `tools/maison-exemple.json` | Générateur de maison isométrique (voir `MAISON.md`) |
| `MAISON.md` | Prérequis et méthode pour afficher **votre** maison au centre |
| `tests/` | Aperçu hors Home Assistant et tests |

## 2. Prérequis

| Élément | Remarque |
|---|---|
| Home Assistant 2026.x | Cartes standard utilisées : `tile` (avec fonctions), `entities`, `history-graph`, `statistics-graph`, cartes Énergie, `weather-forecast`, `picture-entity` |
| Intégration `ucaness` (ce dépôt) | Entités renommées en `sensor.uhome_*` (§ 3, étape 5) |
| Tableau de bord Énergie configuré | Pour les panneaux Production et Consommation de l'onglet Batterie (voir le README principal, § 3) |
| Packages de pilotage (`pilotage/`) | Facultatifs : panneau « Pilotage de nuit », plancher et capacité de l'anneau de charge, heures creuses et prix |
| Prévision Solcast, intégration météo | Facultatives : lignes « Solaire prévu » et carte météo |

## 3. Installation

1. **Fichiers.** Copier `www/ucaness/` dans `config/www/ucaness/` (application « Samba share » ou « File editor »). Le dossier `www` est servi à l'adresse `/local/`.
2. **Ressource.** Paramètres → Tableaux de bord → ⋮ → Ressources → Ajouter une ressource :
   - URL : `/local/ucaness/ucaness-cards.js?v=0.26.2`
   - Type : module JavaScript

   Changer le numéro après `?v=` à chaque mise à jour du fichier, pour forcer les navigateurs à le recharger.
3. **Thème.** Copier `themes/ucaness.yaml` dans `config/themes/`, avec dans `configuration.yaml` :
   ```yaml
   frontend:
     themes: !include_dir_merge_named themes/
   ```
   Le tableau de bord applique le thème à ses deux onglets (`theme: UCANESS`) sans changer celui du reste de Home Assistant.
4. **Tableau de bord.** Copier `dashboards/ucaness-home-assistant.yaml` dans `config/dashboards/`, puis dans `configuration.yaml` :
   ```yaml
   lovelace:
     dashboards:
       ucaness-maison:
         mode: yaml
         title: UCANESS
         icon: mdi:home-lightning-bolt
         show_in_sidebar: true
         filename: dashboards/ucaness-home-assistant.yaml
   ```
   Le nom `ucaness-maison` donne l'adresse des onglets (`/ucaness-maison/maison`, `/ucaness-maison/batterie`). Si vous en choisissez un autre, changez aussi les `path` des onglets dans l'en-tête.
5. **Entités.** Sur une installation neuve de l'intégration, les entités portent déjà l'identifiant attendu. Sur une installation plus ancienne, les renommer (Paramètres → Entités, champ « ID de l'entité ») : celles du tableau `pilotage/README.md` (étape 2), plus :

   | Entité d'origine | ID attendu |
   |---|---|
   | UCANESS : puissance solaire | `sensor.uhome_puissance_solaire` |
   | UCANESS : tension solaire | `sensor.uhome_tension_solaire` |
   | UCANESS : tension réseau | `sensor.uhome_tension_reseau` |
   | UCANESS : fréquence réseau | `sensor.uhome_frequence_reseau` |
   | UCANESS : tension batterie | `sensor.uhome_tension_batterie` |
   | UCANESS : courant batterie | `sensor.uhome_courant_batterie` |
   | UCANESS : santé batterie (SOH) | `sensor.uhome_sante_batterie` |
   | UCANESS : température onduleur | `sensor.uhome_temperature_onduleur` |
   | UCANESS : charge batterie totale | `sensor.uhome_charge_batterie_totale` |
   | UCANESS : décharge batterie totale | `sensor.uhome_decharge_batterie_totale` |

   Une entité absente n'empêche pas l'affichage : la valeur est remplacée par « — ».
6. **Vos appareils.** Les entités marquées `# EXEMPLE` dans le fichier YAML (climatisation, ballon, piscine, volets, portail, alarme, caméra, prises) sont à remplacer par les vôtres. Supprimez les cartes des appareils que vous n'avez pas.
7. **Votre maison.** Voir `MAISON.md`.
8. Vérifier la configuration, redémarrer Home Assistant, puis ouvrir « UCANESS » dans la barre latérale.

## 4. Cartes

### `custom:ucaness-layout-card`

| Option | Défaut | Rôle |
|---|---|---|
| `header` | — | Options de l'en-tête (ci-dessous) |
| `columns` | obligatoire | Liste de colonnes : `width` (`300px`, `1fr`…) et `cards` |
| `gap` | `12px` | Espace entre les colonnes |
| `mobile_breakpoint` | `900` | Largeur (px) sous laquelle tout passe sur une colonne |
| `mobile_first_column` | colonne du milieu | Colonne affichée en premier sur téléphone |
| `sky` | `true` | Ciel en fond et ambiance jour / nuit (§ « Ambiance »). `false` : fond bleu uni |
| `sun_entity` | `sun.sun` | Soleil : la nuit commence quand il passe sous l'horizon |
| `weather_entity` | `weather.maison`, sinon la première entité météo | Temps qu'il fait, pour le ciel |

### `custom:ucaness-header-card`

| Option | Rôle |
|---|---|
| `title`, `site` | Titre du bandeau, nom affiché à gauche |
| `tabs` | Onglets : `title`, `path`, et `entity` facultative dont la valeur s'affiche dans l'onglet |
| `connectivity_entity` | Capteur binaire de liaison (icône verte ou rouge) |
| `alert_entities` | Capteurs binaires comptés dans la pastille d'alertes quand ils sont à « on » |
| `subtitle` ou `subtitle_entity` | Texte sous l'heure |
| `weather_entity`, `weather` | Pictogramme et température à côté de l'heure (`weather: false` pour les masquer) |

### `custom:ucaness-panel-card`

| Option | Rôle |
|---|---|
| `title`, `cards` | Titre du cartouche et cartes contenues |
| `slides`, `interval` | Carrousel : liste de `{title, cards}` qui défilent toutes les `interval` secondes (8 par défaut, 0 pour arrêter). Après un choix manuel, le défilement reprend à zéro |
| `tabs` | `true` : les `slides` deviennent des onglets nommés en haut du panneau (`tab` pour le nom, `icon` facultative, `cards`), le titre `title` reste fixe et rien ne défile seul |
| `status_entity` | Valeur affichée à droite du cartouche |
| `status_template` | Modèle Jinja affiché à droite du cartouche, même panneau réduit (par exemple « en attente du soleil ») ; passe avant `status_entity` |

### `custom:ucaness-flow-card`

| Option | Défaut | Rôle |
|---|---|---|
| `image` | `maison-exemple.svg` | Image de la maison (voir `MAISON.md`) |
| `aspect_ratio` | `1.45` | Largeur / hauteur de la carte |
| `image_area` | `{x: 0, y: 6.5, w: 100}` | Position et largeur de l'image, en % de la carte |
| `min_power` | `30` | En dessous (W), un flux est considéré au repos (pointillés gris) |
| `calibration` | `false` | Grille de calage graduée en % |
| `nodes` | voir ci-dessous | `solar`, `grid`, `inverter`, `battery`, `home` |

Chaque nœud accepte `entity`, `x` et `y` (en % de la carte), `label`, `details` (entités affichées à côté, par exemple tension et courant), `details_side` (`left` ou `right`), `invert` (inverse le signe de la puissance) et `path` (tracé imposé, liste de points `[x, y]` en %). Le nœud `battery` prend aussi `soc_entity`.

Conventions de signe de l'intégration : batterie positive en charge, réseau positif en soutirage. Un appui sur une boule ouvre la fiche de l'entité.

**Vue 3D (`scene: 3d`, cartes 0.5.0).** Plus aucune pastille : chaque élément est l'objet dessiné, avec ses chiffres écrits à côté. Les panneaux du toit s'illuminent quand ils produisent ; une colonne UHome (onduleur et trois modules de batterie, jauge de charge sur le flanc) change de couleur selon l'état (cyan en charge, orange en décharge) ; une ampoule représente la maison, le poteau le réseau, une borne facultative la recharge du véhicule. Les flux n'ont pas de flèches : le défilement des tirets montre le sens, et ils sont plus serrés et plus rapides quand la puissance augmente. Trajets colorés : soleil orange, recharge bleue, maison verte, réseau orange ; pointillés gris au repos. Toutes les positions sont en % de la carte (calage : `MAISON.md`, § 3 b).

| Option | Rôle |
|---|---|
| `scene` | `3d` pour la vue 3D ; absente, la vue à pastilles |
| `nodes.solar` | `x`, `y` (chiffres), `align` (`right` par défaut), `routes` (un ou plusieurs trajets des panneaux vers l'UHome), `glow` (`[cx, cy, rx, ry, angle]` : lueur sur chaque champ de panneaux, `rx` et `ry` en % de la largeur), `leader` (pointillé des chiffres vers les panneaux) |
| `nodes.grid` | `x`, `y`, `align` (`left`), `route` (du haut du poteau vers l'UHome ; une onde part du poteau quand le courant passe) |
| `nodes.battery` | `x`, `y`, `align` (`right`) pour les chiffres, `uhome: {x, y, w}` (coin haut gauche et largeur de la colonne) |
| `nodes.home` | `x`, `y`, `align` (`right`), `route` (de l'UHome vers l'ampoule), `bulb: {x, y, w}` |
| `ev` | Facultatif : `entity` (puissance de charge), `state_entity`, `name`, `x`, `y`, `align`, `route`, `borne: {x, y, w}`, `state_names` (traductions des états) |
| `mode_entity` | Mode de l'onduleur, écrit en clair sous l'UHome (`sensor.uhome_mode`) |
| `battery_path` | Page ouverte par un appui sur l'UHome (sinon, la fiche de la charge) |
| `label_scale` | Taille des chiffres (1 par défaut) |
| `details` | `false` : sans tensions ni fréquence. Sous 520 px de large, seuls les noms et les puissances restent |

### Scène vivante (0.8.0, `vivant: true` sur la vue 3D)

Option de `custom:ucaness-flow-card` avec `scene: 3d`. Sans elle, la vue 3D reste telle qu'avant.

- **Flux en néon** : halo, tube coloré et points de lumière qui suivent le trajet, plus nombreux et plus rapides avec la puissance.
- **UHome** : les trois modules se soulèvent l'un après l'autre quand la batterie travaille et s'éteignent en veille ; étiquette au-dessus (barre de charge, puissance) ; carte de niveau à segments qui glisse en bas à gauche tant que la batterie charge ou décharge.
- **Bandeau d'événement** (6 s) : « La batterie se recharge », « La batterie alimente la maison », « Batterie en veille », achat ou injection, recharge de la voiture. `banner_entity` : le bandeau affiche aussi l'état de cette entité quand il change (par exemple une décision du pilotage).
- **Ucan dans la scène** : `ucan: {x, y, w, couleur}` (positions en %, `couleur` en `#rrggbb`). Bulle selon le moment : « Zzz… bonne nuit ! », « Je fais le plein de soleil », et en décharge l'heure jusqu'à laquelle la batterie tient au rythme actuel (réserve au-dessus du plancher ÷ puissance ; `nodes.battery.floor_entity` et `capacity_entity`, par défaut les entrées du pilotage). Sans `ucan`, pas de mascotte.
- **Ciel** : soleil placé d'après `sun.sun` (azimut et hauteur), lune la nuit, oiseaux par beau temps, étoile filante par nuit claire, arc-en-ciel quand il pleut avec le soleil bas, flocons quand la météo annonce de la neige. `lights: [[[x, y], …], …]` : fenêtres éclairées la nuit (un polygone par fenêtre).
- **Pastilles** : « 100 % autonome » (les panneaux passent au doré) quand le soleil produit et que rien n'est pris au réseau ; `nodes.grid.limit_kw` : « Seuil réseau », orange à partir de 80 % de la puissance souscrite.
- `nodes.home.outline` et `ev.outline` : contour lumineux de la maison ou du garage quand ils sont alimentés.
- Mode allégé ou moins de mouvement : tirets habituels, ni points de lumière, ni oiseaux, ni flocons.
- Essayer sans Home Assistant : `tests/scene.html?vivant=1`, avec `&ambiance=nuit`, `&effet=neige` ou `&effet=arcenciel`.

Les chiffres clés (`custom:ucaness-stats-card`) ont une lueur à leur couleur (sauf en mode allégé).

### Cartes de l'écran de téléphone

| Carte | Rôle et options principales |
|---|---|
| `custom:ucaness-app-card` | Écran complet dans une vue `panel: true` : en-tête compact (lieu, météo, titre, alertes, heure), cartes en une colonne, navigation collée en bas. `site`, `alert_entities` (entité, ou `{entity, alert_state, name}`), `nav` (`title`, `icon`, `path`, `badge_entities`), `cards`, `wide_redirect: {min_width, path}` (sur grand écran, ouvre plutôt le tableau complet ; `?mobile` dans l'adresse l'empêche), `sky`, `sun_entity`, `weather_entity` |
| `custom:ucaness-status-card` | « Tout va bien » en vert, ou les alertes en cours en rouge (`alert_entities`) ou en orange (`notice_entities`) ; `ok_text`, `info_template` (texte à droite) |
| `custom:ucaness-stats-card` | Deux à quatre chiffres côte à côte : `items` (`name`, `entity`, `attribute`, `unit`, `digits`, `color`, `sub` ou `sub_template`, `value_template`, `navigation_path`) |
| `custom:ucaness-info-card` | Une phrase calculée (`template`, `title` ou `title_template`, `icon`), lien facultatif (`navigation_path` ou `entity`) |
| `custom:ucaness-shortcuts-card` | Raccourcis icône et nom (`items` : `name`, `icon`, `color`, `navigation_path` ou `entity`) ; un raccourci dont l'entité n'existe pas est masqué ; la tuile se remplit de cyan quand l'appareil est allumé |
| `custom:ucaness-detail-card` | Une décision en clair : `title` ou `title_template`, `aside_template`, `headline` ou `headline_template`, `template` ; `details` (petit markdown) affiché par « Pourquoi ? » ; `buttons` (`name`, `icon`, `entity`, `navigation_path`, ou `logbook` pour déplier le journal écrit sous ce nom, avec `logbook_entities`, `days`, `limit`). La carte se retourne quand la décision change |
| `custom:ucaness-hours-card` | Graphique de la journée heure par heure, avec un choix en haut : `tabs` (`name`, `statistic`, `stat_type`, `kind: line`, `unit`, `color`, `digits`, `min`, `max`, `hours: auto`, `total_label`, `forecast_entity` et `forecast_attribute`, `forecast_key`, `forecast_label`, `floor_entity`). Les barres poussent en cascade, la courbe se trace avec un dégradé dessous ; un appui sur une heure affiche sa valeur dans une bulle |

`custom:ucaness-soc-card` accepte aussi `compact: true` (petit anneau, réserve et énergie utilisable à droite), avec `title`, `mode_entity` et `simulation_entity`.

### `custom:ucaness-ucan-card` (0.5.1)

Ucan, la batterie UHome avec un visage, et son conseil du moment (package `pilotage/packages/ucan_conseils.yaml`). L'écran du module du haut change d'expression : orange « à surveiller » si une alerte de `alert_entities` est en cours, « un conseil » si `sensor.ucan_conseil` en propose un, yeux fermés quand le soleil est couché (`sun.sun`), sourire sinon. Les barres des trois modules s'allument avec la charge (`soc`, `sensor.uhome_soc` par défaut : au-dessus de 0, 33 et 66 %). Le conseil s'affiche dans une bulle (constat, geste, gain, avertissement) avec trois boutons : « Je le fais », « Pas maintenant », « Ne plus proposer », envoyés à `script.ucan_conseil_reponse`. Options : `conseil`, `soc`, `script`, `alert_entities`, `compact: true` (petit avatar, pour une colonne de 300 px ou le téléphone). Dans une colonne étroite, la bulle passe sous l'avatar (0.5.2). `floating: true` (0.5.3) : Ucan devient un bouton rond en bas à droite de l'écran, devant les cartes, comme une fenêtre de discussion ; un appui ouvre le conseil, la croix ou Échap le referme ; une pastille et un léger battement signalent un conseil ou une alerte (sans animation en mode allégé ou si l'appareil demande moins de mouvement). `offset_bottom` et `offset_right` (px, 20 par défaut) le décalent, par exemple au-dessus de la barre de navigation du téléphone. Placée n'importe où dans la page, la carte n'y prend aucune place. Depuis la 0.5.4, la bulle se déplace en la faisant glisser (souris ou doigt) si elle cache quelque chose ; la position est gardée sur cet appareil, et « Replacer » dans la fenêtre la remet à sa place d'origine. Depuis la 0.5.5, l'option `simulateur` (`puissance_actuelle_kva`, `abonnement_actuel_eur_an`, `jours`, 30 par défaut) ajoute dans la fenêtre deux questions « Et si… je changeais de contrat ? » et « … de puissance ? » : l'action `ucaness.simuler` calcule sur les mesures de la maison, sans rien appliquer, et Ucan répond dans la fenêtre.

### `custom:ucaness-vehicle-card` (0.7.0)

La voiture de la maison, telle que réglée dans les options de l'intégration (« Configurer votre véhicule ») : `sensor.ucaness_vehicule`.

- **Image** : silhouette dessinée dans le style de la maison en direct (citadine, compacte, berline, SUV, grand SUV ou utilitaire, à la couleur choisie ; formes génériques, pas la reproduction d'un modèle), ou **photo de votre voiture**, le seul moyen d'afficher votre vrai modèle : « Ajouter la photo de ma voiture », choisir une photo, le fond est retiré, « Utiliser cette image ». Le détourage se fait dans le navigateur : la photo n'est envoyée qu'à votre Home Assistant (`/api/image/upload`, fourni par `default_config`, compte administrateur). « Revenir au dessin » remet la silhouette.
- **Détourage automatique (facultatif)** : lancer `tools/vehicules/installer_detourage.sh`, puis copier `www/ucaness/detourage/` (19 Mo : modèle u2netp, Apache-2.0 ; onnxruntime-web 1.31.1, MIT) dans `/config/www/ucaness/detourage/`. Sans ces fichiers, détourage simple d'un fond uni, avec une tolérance réglable : photographier la voiture devant un mur ou un ciel dégagé.
- **Charge** : barre avec l'objectif (trait orange) ; si la voiture ne transmet pas sa charge, un champ permet de la saisir au branchement.
- **Planifier la recharge** : appelle `ucaness.planifier_recharge_vehicule` (calcul seul) et affiche les plages, l'énergie, le coût estimé et la part solaire ; « réseau, batterie maison tenue » signale les plages où la batterie de la maison ne doit pas alimenter la voiture.
- **Silhouette par image** (0.21.0) : déposer des PNG détourés, fond transparent, nommés `citadine.png`, `compacte.png`, `berline.png`, `suv.png`, `grand_suv.png`, `utilitaire.png` dans `/config/www/ucaness/vehicules/` ; la carte affiche celle du gabarit choisi, sinon le dessin. La couleur choisie ne s'applique qu'au dessin. Aucune image n'est fournie dans le dépôt : n'y déposez que des images que vous avez le droit d'utiliser.
- **Pilotage de la recharge** (0.21.0) : niveau de gestion (observation, non activé, simulation jour n sur 7), stratégie recommandée avec ses seuils et « Pourquoi ce choix » (motifs, hypothèses, autres stratégies). Pendant la simulation, recharge immédiate de 2, 4 ou 10 h ou suspension, avec compte à rebours (`ucaness.deroger`) : rien n'est envoyé à la borne.
- Options : `entity` (`sensor.ucaness_vehicule`), `charger_entity` (état de la borne, par exemple `sensor.wallbox_status_description`), `title`, `pilotage: false` (masque le bloc de pilotage), `recommandation` (`sensor.ucan_recharge_recommandee`), `recharge` (`sensor.ucan_recharge_simulee`), `silhouettes: false` (toujours le dessin), `silhouettes_dossier` (`/local/ucaness/vehicules`).

L'image téléversée est servie par Home Assistant à une adresse difficile à deviner mais sans mot de passe, comme le dossier `www` : n'utilisez pas une photo où l'on voit la plaque d'immatriculation ou la maison si cela vous gêne.

### Vue « Appareils » automatique (0.9.0)

Une vue construite à chaque ouverture d'après les appareils de Home Assistant : chaque appareil reconnu reçoit une carte des [Appliance Électroménager Cards](https://github.com/skyrotter/ha-appliance-electromenager-cards) (skyrotter, licence MIT, à installer à part par HACS), groupée par pièce. Un appareil ajouté plus tard apparaît tout seul.

```yaml
views:
  - theme: UCANESS                            # facultatif : le thème se règle sur la vue, à côté de la stratégie
    strategy:
      type: custom:ucaness-appareils
      prix: sensor.prix_du_kwh                # facultatif : coût du jour au prix du tarif en cours
      exclure: [Mon serveur]                  # facultatif : noms ou identifiants d'appareils
      appareils:                              # facultatif : réglages d'un appareil (false = masqué)
        Prise lave-linge: { entity: binary_sensor.lave_linge_en_marche }
```

- **Lecture seule** : chaque carte est enveloppée dans `custom:ucaness-appareil-card`, qui la rend inerte (ni bouton, ni curseur, ni commande, même si la carte en propose) ; un appui ouvre la fiche de l'appareil.
- **Reconnaissance** : volet, porte de garage ou portail (`cover`), sonnette vidéo, caméra, borne de recharge, compteur Linky, batterie (charge en % et puissance), téléviseur ou box (`media_player`), ouvrant (contact), sonde de température, et appareil branché sur une prise qui mesure, reconnu par son nom (lave-linge, lave-vaisselle, sèche-linge, sèche-serviettes, chauffe-eau, four, réfrigérateur, congélateur, téléviseur, hi-fi, cafetière…, en sept langues), sinon carte de prise connectée. Un appareil sans rien d'utile à montrer (téléphone, service) n'a pas de carte.
- Sans les Appliance Électroménager Cards, Home Assistant affiche une carte d'erreur à la place de chaque appareil.
- **Dans une page existante** (0.9.1) : `custom:ucaness-appareils-card`, mêmes options (`prix`, `exclure`, `appareils`) et `largeur` (largeur minimale d'une colonne, `320px` par défaut). Un panneau UCANESS par pièce, en colonnes ; la liste se refait quand un appareil est ajouté ou retiré. Par exemple dans une colonne de `custom:ucaness-layout-card` (onglet de la tablette) ou dans les `cards` de `custom:ucaness-app-card` (téléphone).

### Bilan du jour, météo des 5 jours, résumé du soir (0.10.0)

| Carte | Rôle et options |
|---|---|
| `custom:ucaness-bilan-card` | Bilan chiffré de la journée : anneau d'autonomie (part des besoins couverte sans le réseau), soleil (et part utilisée), maison, réseau (et coût), économie. `production`, `consommation`, `achat` (une entité ou une liste, additionnées), `injection`, `cout` (sinon achat × prix), `economie` (sinon (consommation − achat) × prix, marquée « estimée »), `prix` (entité ou nombre). Compteurs du jour en kWh (Wh et MWh convertis). Un appui sur une tuile ouvre la fiche |
| `custom:ucaness-forecast-card` | Météo des prochains jours (`entity`, `jours`, 5 par défaut), lue par l'abonnement aux prévisions quotidiennes de Home Assistant ; `solaire` : liste des capteurs de production prévue, un par jour (kWh) |
| `custom:ucaness-ucan-card`, option `resume` | Résumé du soir dans la bulle d'Ucan, à partir de `heure` (`20:00` par défaut) quand aucun conseil n'attend ; mêmes clés que la carte de bilan |

### `custom:ucaness-commandes-card` (0.15.0)

Les appareils pilotés par Ucan, par ordre de priorité : chauffe-eau et autres charges du routage (`sensor.ucaness_routage`), recharge du véhicule (`sensor.ucan_recharge_simulee`). Pour chacun : état, puissance, priorité, mode, raison de la décision, prochaine action. Dérogation de 2, 4 ou 10 h (marche ou arrêt imposés, « Recharger maintenant » pour le véhicule) avec compte à rebours, et « Reprendre le mode » (service `ucaness.deroger`). Tant que le pilotage est en simulation, la carte l'affiche : rien n'est commandé.

```yaml
type: custom:ucaness-commandes-card
# routage: sensor.ucaness_routage        # par défaut
# recharge: sensor.ucan_recharge_simulee # par défaut
# show_title: false                      # dans un ucaness-panel-card qui a déjà son titre (0.15.1)
```

Sous les appareils pilotés, « Ce qu'Ucan peut piloter » (0.16.0) liste toutes les fonctions de commande avec leur statut. Le bouton « Activer » (0.17.0) ouvre une fenêtre qui explique la fonction et déroule le questionnaire des options de l'intégration sans quitter le tableau de bord.

### `custom:ucaness-superpose-card` (0.23.0)

Historique superposé par appareil sur une journée (lot 4) : production solaire en fond (aire jaune), consommation de la maison (trait cyan pointillé) et puissance de chaque appareil (un trait par appareil), au pas de 5 minutes depuis les statistiques longues de Home Assistant (moyenne, convertie en W). Navigation jour par jour, légende qui masque ou affiche chaque courbe, valeurs de l'instant au survol. Sous le graphique : énergie du jour et durée de marche de chaque appareil. Les statistiques sur 5 minutes ne sont gardées que quelques jours (10 par défaut dans Home Assistant).

```yaml
type: custom:ucaness-superpose-card
appareils:
  - entity: sensor.prise_lave_linge_puissance
    name: Lave-linge
  - sensor.prise_lave_vaisselle_puissance
```

Options : `appareils` (entités de puissance, avec `name` et `color` facultatifs), `solaire` (`sensor.uhome_6k_puissance_solaire`), `maison` (`sensor.uhome_puissance_maison`, `false` pour la masquer), `seuil_marche_w` (20), `title`, `show_title: false`.

### `custom:ucaness-boucles-card` (0.25.0)

Électricité partagée : boucles d'autoconsommation collective publiées par les plateformes branchées (options de l'intégration, « Configurer l'électricité partagée »), autour d'une commune (celle de Home Assistant à l'ouverture). Commune, rayon (2, 10 ou 20 km) et filtre « Recrute des particuliers » ; chaque fiche donne la distance, l'état, l'organisateur, le tarif ou « Tarif à demander », la source et sa date, et le bouton « Rejoindre » qui ouvre la page d'adhésion de la plateforme. Aucune liste tenue à la main : format des plateformes dans `docs/boucles-contrat-api.md`. L'option « Démonstration » de l'intégration ajoute des boucles fictives, marquées comme telles.

Sous « Chercher », deux vues (0.26.0) : « Liste » et « Carte ». La carte (fond Plan IGN de la Géoplateforme, licence ouverte, attribution affichée ; couvre la France) met la commune au centre avec le cercle du rayon, et un repère par boucle à la position publiée par la plateforme (vert : recrute ; orange : à confirmer ; gris : ne recrute pas) ; un appui sur un repère affiche la fiche.

Options : `title`, `show_title: false`, `rayon_km` (20), `recrute_seulement` (false), `vue` (`liste` ou `carte`).

### `custom:ucaness-regle-card` (0.22.0)

Objectif d'usage d'un appareil et simulateur de la règle sur les jours passés (lot 4). Choisir un appareil (charges déclarées dans le routage, recharge du véhicule, ou autre), sa puissance, l'objectif du jour (« 3 kWh avant 18 h »), le mode (soleil seul, soleil puis heures creuses, heures creuses, plage programmée), la part solaire pour démarrer et le nombre de jours. « Simuler » appelle `ucaness.simuler_regle` : objectif tenu jour par jour, part de soleil, énergie solaire et réseau, coût, gain estimé (et à l'année), barres par jour, hypothèses et limites. Calcul seul : rien n'est commandé.

Options : `title`, `show_title: false`, `routage` (`sensor.ucaness_routage`), `recommandation` (`sensor.ucan_recharge_recommandee`).

### `custom:ucaness-bilan-periode-card` (0.20.0)

Bilan d'énergie du jour, de la semaine, du mois ou d'une période choisie (onglets, flèches vers les périodes précédentes, dates libres) : autoproduction et autoconsommation, solaire, maison, achat, revente, batterie chargée (dont part venue du réseau, ≈) et déchargée, barres solaire / achat, contrôle du bilan. Lit les statistiques longues de Home Assistant ; les compteurs de l'UHome sont trouvés seuls.

```yaml
type: custom:ucaness-bilan-periode-card
periode: jour          # jour, semaine, mois ou periode
# solaire: sensor.…    # pour remplacer un compteur trouvé seul (achat, revente, maison, charge, decharge)
```

### Provenance des chiffres (0.19.0)

Un chiffre estimé par Ucan (attribut `provenance: estime`, par exemple la puissance réseau calculée « maison + batterie − solaire » quand l'installation n'a pas de mesure au point de raccordement) est précédé de « ≈ » ; son explication s'affiche au survol. « Maison en direct » ajoute « ≈ : estimé » à côté de « En direct » quand un de ses chiffres est estimé.

### Étiquettes masquables (0.14.1)

- **`hide_label: true`** sur `nodes.battery` ou sur `ev` (vue 3D) : retire l'étiquette chiffrée de l'UHome ou de la borne, par exemple quand la carte de niveau et l'étiquette au-dessus de l'UHome suffisent. L'objet dessiné reste, et un appui l'ouvre toujours.

### Parler à Ucan (0.14.0)

- **`parler`** (`custom:ucaness-ucan-card` flottante) : bouton « Parler à Ucan » dans le panneau d'Ucan, qui ouvre Assist, l'assistant de Home Assistant. `parler: true` (dernier assistant utilisé), `parler: {pipeline: Home Assistant}` (assistant désigné par son nom) ou `parler: {pipeline_id: …, start_listening: true}`. Ucan ne répond qu'à ce qu'Assist sait faire : pour des questions sur l'énergie, ajouter des phrases personnalisées (`custom_sentences`) et des réponses (`intent_script`) qui lisent les capteurs.

### Replay de la journée et trophées (0.13.0)

- **Replay** : cinquième bouton des outils de la scène vivante. La journée depuis minuit défile en 30 secondes, à partir des statistiques sur 5 minutes de Home Assistant (puissances de la scène et charge de la batterie). Le soleil suit le lever et le coucher calculés pour la position de la maison (`latitude`, `longitude` de Home Assistant) ; la météo reste celle du moment. « Arrêter le replay » ou le même bouton pour revenir au direct.
- **`custom:ucaness-trophees-card`** : record de production sur une journée et nombre de journées 100 % autonomes (aucun achat au réseau entre le lever et le coucher du soleil, heures entières, au plus `tolerance` kWh, 0,1 par défaut). Calculés à l'affichage depuis les statistiques horaires, gardées sans limite par Home Assistant ; rien à installer. Options : `production` (énergie produite, `sensor.uhome_production_solaire_aujourdhui` par défaut), `achat` (énergie achetée au réseau, `sensor.uhome_soutirage_reseau_total` par défaut), `tolerance`, `depuis` (AAAA-MM-JJ, un an par défaut). Le record passe en doré quand la production du jour le dépasse.

### Scène sur photo (0.12.0)

- **`photos`** : une photo de la maison par ambiance, toutes au même cadrage : `jour`, `coucher`, `nuit`, `couvert`, `pluie`, `orage` (adresses, par exemple `/local/ucaness/maison/maison-jour.jpg`). La scène passe de l'une à l'autre en fondu selon le soleil (`sun.sun`) et la météo. Une photo absente est remplacée par la plus proche (orage → pluie → couvert → jour ; coucher → jour). Avec des photos : `aspect_ratio` au format des photos (1.5 pour 1536 × 1024), `image_area: {x: 0, y: 0, w: 100}`, pas de soleil, de lune, d'arc-en-ciel ni de reflet dessinés (la photo a son propre ciel), et `lights` inutile si la photo de nuit montre déjà les fenêtres éclairées.
- **`nodes.battery.uhome.image`** : image de la batterie (PNG à fond transparent, recadrée au plus près) à la place du dessin, avec `ratio` = hauteur ÷ largeur de l'image (2,37 par défaut).

### Outils de la scène, glissement entre vues, cadran (0.11.0)

- **Outils de la scène vivante** (`vivant: true` ; `outils: false` pour les retirer) : quatre boutons en bas à droite de la scène.
  - **Infos du jour** : lever et coucher du soleil, météo, état de la batterie (heure jusqu'à laquelle elle tient en décharge).
  - **Visite guidée** : panneaux, réseau, batterie, maison et borne, l'un après l'autre, avec un halo et une explication.
  - **Animations** : Ucan dans la scène, ciel animé, bandeau d'événement, reflet ; réglage gardé sur l'appareil.
  - **Mode cinéma** : la scène seule sur tout l'écran (plein écran si le navigateur l'accepte) ; Échap ou le même bouton pour revenir.
- **Reflet** : sous la pluie, la scène se reflète sur le sol mouillé (`reflet` : hauteur de l'axe en % de l'image, 85 par défaut ; coupé en mode allégé).
- **Glissement entre vues** : sur écran tactile, un geste horizontal ouvre l'onglet voisin (`ucaness-layout-card`, onglets de l'en-tête) ou la page voisine de la navigation (`ucaness-app-card`). Pas sur la scène ni sur les curseurs ; `swipe: false` pour l'arrêter.
- **`custom:ucaness-gauge-card`** : cadran à aiguille. `entity` (ou `attribute`), `name`, `min` (0), `max` ou `max_entity`, `unit`, `digits`, `color`, `zones: [{from, color}]`.

### `custom:ucaness-note-card`

Texte replié sur quelques lignes et terminé par « … » : le module garde la taille des autres. Un appui sur le texte ou sur « … » le déplie en entier, « Réduire » le replie. Un texte assez court pour tenir s'affiche normalement, sans « … ». Un lien dans le texte s'ouvre sans le déplier.

Pour l'utiliser, remplacer `type: markdown` par `type: custom:ucaness-note-card` en gardant `content:`.

| Option | Défaut | Rôle |
|---|---|---|
| `content` | — | Texte markdown (modèles acceptés, comme dans une carte markdown) |
| `card` | — | À la place de `content` : n'importe quelle autre carte à replier |
| `lines` | `4` | Nombre de lignes visibles, texte replié |
| `mobile_lines` | `lines` | Nombre de lignes visibles sous 900 px de large |

```yaml
- type: custom:ucaness-note-card
  lines: 4
  content: |-
    #### Une journée de la batterie
    ...
```

### `custom:ucaness-soc-card`

Options : `soc_entity`, `power_entity`, `floor_entity` ou `floor` (%), `capacity_entity` ou `capacity` (kWh). Par défaut, les entrées des packages de pilotage. L'anneau est en dégradé : cyan en charge, orange en décharge, vert au repos, avec un halo qui bat d'autant plus vite que la puissance est forte.

### Langues (0.6.0 et 0.6.1)

Les textes des cartes (libellés, états, bulles, messages d'Ucan, simulateur « Et si… », textes lus par les lecteurs d'écran, erreurs de configuration, noms dans le sélecteur de cartes) suivent la langue du profil Home Assistant : français, anglais, chinois simplifié, allemand, italien, espagnol ou portugais (0.6.1) ; une variante (portugais du Brésil, chinois traditionnel…) prend la langue de base, et toute autre langue s'affiche en anglais. Les nombres et les heures suivent aussi la langue.
- Restent tels quels : les textes que vous écrivez dans la configuration (titres, `label`, `ok_text`, `mode_names`…), ceux calculés par Home Assistant (modèles Jinja, conseils et explications du pilotage, journal), encore en français. Le tableau de bord d'exemple (`dashboards/ucaness-home-assistant.yaml`) est rédigé en français.
- Les libellés par défaut de la maison en direct (« Solaire », « Réseau », « Onduleur », « Maison ») sont traduits ; un `label` saisi dans la configuration est gardé.
- Dictionnaire `UC_I18N` en tête de `ucaness-cards.js`, français en référence ; `tests/test_traductions_cartes.py` vérifie que chaque langue a les mêmes clés et les mêmes paramètres, et que chaque clé utilisée existe.

### Ambiance : jour, nuit et ciel

- **Jour et nuit.** L'interface passe en tons plus sombres (panneaux plus foncés, filets des cartouches ambrés) quand le soleil (`sun.sun`) passe sous l'horizon, en fondu de 1,4 s. Autour du coucher (soleil entre −4° et 6°, beau temps ou nuageux), le ciel est doré.
- **Ciel.** Une image derrière tous les panneaux, sous un voile bleu nuit, selon l'entité météo : `sunny`, `clear-night` → beau ; `partlycloudy`, `cloudy`, `fog` → nuageux ; `rainy`, `pouring`, `snowy-rainy` → pluie (avec pluie animée) ; `lightning`, `lightning-rainy` → orage (avec une lueur d'éclair).
- **Aperçu** sans rien changer dans Home Assistant : `?ambiance=nuit` (ou `jour`), `?meteo=beau|nuageux|pluie|orage`, `?coucher=1` à la fin de l'adresse. Affichage seulement, sur cet appareil.

### Animations

Apparition des cartes en cascade et vague cyan à l'ouverture d'un écran ; chiffres qui défilent jusqu'à la nouvelle valeur ; boutons en relief qui s'enfoncent au clic avec une onde cyan (le survol n'existe qu'avec une souris). Seules la position et l'opacité sont animées. Tout est coupé si l'appareil demande moins de mouvement (réglage d'accessibilité du système).

### Mode allégé

Sur une tablette peu puissante, ajouter `?leger=1` à l'adresse du tableau de bord (par exemple `/ucaness-maison/maison?leger=1`) : ni flou, ni vague, ni retournement (fondu à la place), ciel figé, aucune animation continue sauf les flux de la maison en direct. Le choix est mémorisé sur l'appareil ; `?leger=0` le retire. Les cartes ne se redessinent que lorsque leurs propres entités changent ; la vue 3D ne redessine ses flux que si leur état ou leur allure change.

## 5. Sécurité

- **Confirmations.** Le portail, la porte de garage et le mode de pilotage de la batterie s'actionnent par un appui avec confirmation. N'ajoutez pas de boutons rapides (`features`) sur ces cartes : ils agissent sans confirmation.
- **Fichiers publics.** Tout ce qui est dans `config/www` est lisible sans mot de passe à l'adresse `/local/…` par quiconque atteint votre Home Assistant. N'y mettez rien de confidentiel (voir `MAISON.md`, § 4).
- **Caméras.** Respectez la vie privée des voisins et des personnes filmées.

## 6. Aperçu sans Home Assistant

```bash
cd dashboard
python -m http.server 8765
# puis ouvrir http://localhost:8765/tests/apercu.html
```

L'aperçu utilise des valeurs inventées et remplace les cartes standard par des lignes simples. `tests/cartes.html` montre de la même façon le texte repliable et le panneau à onglets, `tests/scene.html` la vue 3D, le ciel et les cartes du téléphone (`?ambiance=nuit`, `?meteo=orage`, `?leger=1` pour essayer).

## 7. Tests

```bash
pip install -r requirements_test.txt playwright==1.63.0   # depuis la racine du dépôt
python -m playwright install chromium
pytest -p no:homeassistant -p no:socket dashboard/tests -q
```

Les tests vérifient le fichier YAML, la cohérence entre le tableau de bord, les cartes et la liste des entités, le générateur de maison, l'absence de données personnelles dans le dossier, la version annoncée de la ressource, et le rendu des cartes dans Chrome : flux, carrousel, onglets, texte repliable (ordinateur et téléphone), redessin limité, mode allégé, vue 3D (flux selon l'état, sens du réseau, chiffres, appui sur l'UHome), ciel et ambiance jour / nuit, réduction des animations, cartes du téléphone (ignoré si Playwright n'est pas installé).

## 8. Licences et marques

Code et ciels de `www/ucaness/ciel/` : MIT (fichier `LICENSE` du dépôt). Police Tinos : SIL Open Font License 1.1 (`www/ucaness/fonts/OFL-Tinos.txt`). UCANESS est le nom du portail d'UCanpower ; ce tableau de bord en reprend la présentation pour s'y intégrer.
