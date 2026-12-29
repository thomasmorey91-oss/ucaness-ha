# Journal des changements

Versions de l'intégration (`custom_components/ucaness`) et des cartes du tableau de bord (`dashboard/www/ucaness/ucaness-cards.js`). Les packages de `pilotage/` n'ont pas de numéro : leurs changements sont datés.

## 29/12/2026 (branche `revue-hacs-20261229`)

### Intégration 0.26.0 : corrections demandées par la revue HACS
- **L'intégration n'écrit plus dans la configuration de Home Assistant.** L'étape « Pilotage installé » montre la ligne `packages:` et les liens vers les trois packages ; l'utilisateur les copie, puis l'assistant vérifie la configuration et propose de redémarrer. `pose_pilotage.py`, `packages_pilotage/` et `tools/synchroniser_pilotage.py` sont supprimés. Les installations existantes ne changent pas.
- Mot de passe du portail masqué pendant la saisie (connexion et réauthentification).
- Diagnostics : la clé d'API des plateformes d'électricité partagée est masquée.
- Lecture de la pince toutes les 15 s : arrêt et demande du nouveau mot de passe si UCANESS refuse les identifiants ; essais espacés (15 min au plus) si le service ne répond pas.
- Une erreur du service à la connexion n'est plus prise pour un mauvais mot de passe (code 5032 seulement).
- Retour en autoconsommation : si le mode est absent de la configuration du cloud, le mode affiché par l'onduleur est vérifié avant de renoncer à l'envoi et avant de confirmer. Attente de confirmation du mode portée à 2 min environ.
- Textes en 7 langues (allemand, espagnol, italien, portugais et chinois à faire relire).

## 22/12/2026 (branche `demo-correctifs-22-12`)

### Démonstration : deux correctifs
- `installer-vps.sh` : l'adresse affichée en fin d'installation n'est plus « https://http://… » derrière nginx, et une adresse donnée avec « http:// » ou « https:// » est nettoyée.
- `importer_maison.py` : les alertes du bandeau reçoivent un nom (`NOMS_ALERTES`), traduit en anglais et en chinois. Avant, la démo affichait le nom français de l'entité dans toutes les langues.

## 22/12/2026 (branche `demo-maj-22-12`)

### Démonstration à jour du Green (22/12/2026)
- Traductions anglaises et chinoises des écrans ajoutés depuis le 07/12 : clim de l'étage et mode manuel de la clim du rez-de-chaussée (onglet Confort), présence simulée et mode vacances, image Front door (Portier). **À faire relire** par un locuteur natif.
- Données de la maison (tableaux, cartes 0.29.2 avec le replay discret, états figés, mesures rejouées avec MPPT 1 = carport depuis l'échange des entrées du 12/12) : archive privée hors dépôt, comme d'habitude.

## 09/12/2026 (branche `demo-raccourci-mobile`)

### Démonstration : raccourci « Ucan » pour l'écran d'accueil du téléphone
- Page `https://<sous-domaine>/ucan` : étapes d'ajout à l'écran d'accueil selon le téléphone (iPhone, Android, ordinateur), bouton « Installer l'application » quand le navigateur le propose, lien pour ouvrir la démonstration sans installer. Français, anglais, chinois.
- Manifeste d'application (`Ucan`, plein écran, couleurs du thème Ucan) et icônes originales (iPhone, Android, Android à découpe). Ouverte depuis l'icône, la page part directement sur le tableau de la langue du téléphone.
- Caddy sert `demo/app/` sous `/ucan/` ; le reste ne change pas. Tests : `tests/test_demo_app.py`.

## 08/12/2026 (branche `marketplace-hacs`)

### Intégration 0.25.1 : préparation à la Marketplace
- Icônes de l'intégration dans `custom_components/ucaness/brand/` (affichées depuis Home Assistant 2026.3). Dessin original, sans logo UCanpower.
- `manifest.json` conforme à Hassfest : clés triées, `recorder` en `after_dependencies`.
- Descriptions de services : `{debut, fin}` écrit `(debut, fin)` dans les 7 langues (Hassfest refuse les accolades qui ne sont pas des variables).
- `hacs.json` : README affiché dans la Marketplace. Workflow « Validation HACS et Hassfest ».

## 08/12/2026 (branche `pose-pilotage-assistant`)

### Intégration 0.25.0 : l'assistant installe le pilotage
- Étape « Pilotage installé » de l'assistant (Paramètres → Système → Réparations) : bouton **Réparer**. Après confirmation qu'une sauvegarde a été faite, l'intégration copie les packages `jarvis_tarif.yaml`, `jarvis_alertes.yaml` et `jarvis_batterie.yaml` dans `config/packages/`, ajoute si besoin `packages: !include_dir_named packages` sous `homeassistant:` dans `configuration.yaml`, vérifie la configuration, puis propose de redémarrer. Plus aucune copie manuelle ni modification à la main de `configuration.yaml` sur une installation neuve.
- Garde-fous : chaque fichier modifié est d'abord copié à côté de lui (`<nom>.avant-ucaness-<horodatage>`, non chargé par Home Assistant) ; si la vérification de la configuration échoue, tout est remis comme avant ; si `configuration.yaml` a une section `homeassistant:` qui ne se complète pas sans risque (packages dans un autre dossier, section incluse d'un autre fichier), rien n'est écrit et la ligne à ajouter est indiquée. Le pilotage démarre en mode simulation : rien n'est envoyé à l'onduleur.
- Les packages livrés avec l'intégration (`custom_components/ucaness/packages_pilotage/`) sont des copies exactes de `pilotage/packages/` : `tools/synchroniser_pilotage.py` les recopie, `tests/test_pose_pilotage.py` vérifie qu'elles sont identiques.
- Textes en 7 langues (allemand, espagnol, italien, portugais et chinois à faire relire).
- Tests : `tests/test_pose_pilotage.py` (16 tests, sans Home Assistant) et 3 tests dans `tests/test_ha_integration.py` (pose, annulation si la configuration est invalide, section à compléter à la main).

## 07/12/2026 (branche `demo-clim-confort`)

### Démonstration : clim, onglet Confort, Volets et sections réductibles
- Traductions anglaises et chinoises des nouveaux écrans de l'application : climatisation dans l'onglet Confort (commande, état dans le titre, récapitulatif des scénarios), panneaux réductibles des onglets Confort, Volets (volets d'abord, puis portes et fenêtres, avec le nombre d'ouvrants ouverts dans le titre), Portier et Pilotage, commandes de la caméra Front door. Textes à faire relire par un locuteur natif.
- `generer_tableaux.py` : les modes de la clim (`hvac_modes` : off, heat, cool, auto) ne sont plus traduits (valeurs comparées à l'état réel).
- Aucune donnée personnelle : les tableaux et états figés de la maison restent dans `demo/prive/` et `demo/donnees/`, jamais commités.

## 04/12/2026 (branche `gain-compteurs`)

### Pilotage v7.3 : gain réel calculé sur les compteurs de l'onduleur
- `jarvis_batterie.yaml`, gain réel du jour : la consommation de la maison et la production solaire de chaque heure viennent des compteurs de l'onduleur (`sensor.uhome_consommation_maison_totale` / `sensor.uhome_production_solaire_totale`, ou les identifiants `sensor.uhome_6k_…`), les moyennes de puissance ne servant plus qu'en repli pour une heure sans compteur. Les moyennes sous-estimaient la consommation (gain faussé de 0,1 à 0,5 € par jour) et manquaient pendant un arrêt de Home Assistant, ce qui rendait le jour incalculable.
- Après un arrêt de Home Assistant, l'énergie rattrapée par les compteurs au redémarrage est répartie sur les heures de l'arrêt : le jour reste calculable.
- Nouveaux attributs : `consommation_kwh`, `solaire_kwh`, `consommation_source`, `solaire_source`, `heures_reparties`. Aucun changement du calcul de la recharge ni des commandes envoyées.
- Tests : 3 contrôles ajoutés à `pilotage/tests/test_v7.py` (moyennes faussées, arrêt de 2 h, variation de compteur absurde).

## 03/12/2026 (branche `mode-alerte-en-service`)

### Intégration 0.24.3 et cartes 0.26.2 : mode alerte en service
- Statut : la fonction « Mode alerte avant une coupure » restait « Détectée », faute d'essai pour la faire avancer. Elle passe désormais « Active » quand le package `jarvis_secours.yaml` l'assure : ses automatisations de coupure et de risque (repérées par leur `id` : `jarvis_secours_debut_coupure`, `_suivi_coupure`, `_fin_coupure`, `_risque`) sont actives et les alertes Jarvis sont autorisées (`input_boolean.jarvis_alertes_actives`). Sinon elle reste « Détectée ». Lecture seule.
- Fenêtre d'activation (carte « Commandes ») : pour une fonction sans parcours de réglage, le texte renvoyait toujours vers l'installateur, même l'équipement détecté. Il suit maintenant le statut : équipement absent (installateur), détecté (« la fonction démarrera dès que ses automatismes seront en service ») ou fonction en service (« rien à régler ici »). Textes en 7 langues (à faire relire).
- Tests : un test Home Assistant (statut) et un test de la fenêtre dans Chrome.

## 03/12/2026 (branche `sortie-secours-detectee`)

### Intégration 0.24.2 : sortie de secours reconnue
- La fonction « Mode alerte avant une coupure » restait « En attente du raccordement de la sortie de secours » même une fois la sortie raccordée : aucun module n'apportait la sortie de secours au registre des capacités. Constaté sur le Green le 03/12/2026, après le raccordement de 8 circuits sur la sortie LOAD de l'UHome.
- Le réglage « Sortie de secours raccordée » du package `jarvis_secours.yaml` (`input_boolean.jarvis_secours_cablee`) apporte désormais le module `sortie_secours` quand il est allumé. Ni l'onduleur ni l'API ne disent si des circuits sont branchés sur la sortie LOAD : la déclaration reste celle de l'utilisateur.
- Lecture seule : aucune commande, rien n'est écrit sur l'onduleur. La fonction suit ensuite le parcours d'essai habituel (Détectée, À confirmer…).
- Test Home Assistant ajouté.

## 01/12/2026 (branche `couplage-ac-valeurs-onduleur`)

### Intégration 0.24.1 : correctif du couplage AC constaté sur le Green
- `sensor.ucan_solaire_total` restait indisponible après le dépôt de la 0.24.0 : il lisait des entités par leur identifiant (`sensor.uhome_production_solaire_totale`, puissances des MPPT), or ces identifiants varient d'une installation à l'autre (`sensor.uhome_6k_…` sur le Green) et les puissances des MPPT sont inconnues la nuit. Les valeurs sont désormais lues dans l'onduleur (coordinateur) : puissance solaire (0 la nuit), production cumulée, puissance et charge de la batterie.
- Test Home Assistant ajouté (entités renommées, MPPT inconnus).

## 01/12/2026 (branche `lot-1bis-couplage-ac`)

### Intégration 0.24.0 : couplage AC et passerelles solaires (lot 1 bis, partie testable sans site pilote)
- `couplage_ac.py` (Python pur) : trois topologies, une source de référence par branche, sans double comptage — panneaux sur l'UHome (MPPT), sur micro-onduleurs (passerelle), ou les deux. Un site AC est reconnu même avec les MPPT à zéro. Consommation recalculée par bilan au point de raccordement, surplus AC.
- Recette de la charge sur surplus AC, évaluée sur les mesures sans rien commander : surplus AC ≥ 500 W et batterie non pleine ⇒ soutirage moyen ≤ 50 W sur 10 min et ≤ 2 % de l'énergie chargée prise au réseau sur la journée (critères réglables, `criteres.py`).
- Options : étape « Passerelle solaire » — choix d'une entité de puissance déjà présente dans Home Assistant (Enphase Envoy, Hoymiles, APsystems… repérés automatiquement), test de connexion (valeur, unité, date de dernière mesure), type d'installation (automatique par défaut). Aucune ressaisie, rien n'est recopié.
- Nouveaux capteurs : `sensor.ucan_solaire_total` (W ; topologie et état de la passerelle en attributs) et `sensor.ucan_couplage_ac` (conforme, non conforme, pas assez de données ; site AC ou mixte seulement).
- Registre des capacités : la passerelle devient un module ; la fonction « Solaire des micro-onduleurs » passe de « En attente » à « Active » quand elle répond.
- Traductions en 7 langues (à faire relire). Tests : `tests/test_couplage_ac.py` (12) et 3 tests Home Assistant.
- Reste en attente : confirmation par UCanPower du comportement de l'UHome sur un surplus AC externe, connecteurs Modbus (Hoymiles DTU-Pro) et APsystems ECU directs, intégration à Solcast et à l'optimiseur, recette sur un site pilote.

## 01/12/2026 (branche `readme-a-jour-0-23`)

### Documentation et tests
- `README.md` à jour des versions 0.7 à 0.23.2 : fonctions ajoutées (tableau), options du questionnaire, cinq actions (`ne_plus_proposer`, `recommander_recharge`, `deroger`, `simuler_regle`, `chercher_boucles`), limites (simulation, électricité partagée, relecture des traductions), liste des tests, contenu du dépôt (dont `demo/`), sources de la carte des boucles. Il annonçait encore la 0.6.0.
- GitHub Actions lance aussi `tests/test_ballon.py`, `test_recharge_sim.py`, `test_regles.py`, `test_textes.py` et `test_simulateur.py`, qui n'y figuraient pas.

## 30/11/2026 (branche `demo-ucanpower`)

### Intégration 0.23.2 et démonstration
- Adresse du service réglable par la variable d'environnement `UCANESS_BASE_URL`, pour la démonstration seulement (journalisée) ; sans elle, rien ne change.
- `demo/` : Home Assistant de démonstration avec un simulateur d'UHome (portail et API tierce imités, batterie modélisée, mesures rejouées), pilotage de nuit en mode réel sur la batterie simulée, compte invité sans administration, scénarios de défaut et remise à zéro, déploiement Docker avec HTTPS, mise en service automatique et export des mesures en lecture seule (`demo/README.md`).

## 30/11/2026 (branche `boucles-fond-ign`)

### Cartes 0.26.1
- Carte des boucles : fond Plan IGN (Géoplateforme, licence ouverte Etalab 2.0, sans clé) à la place d'OpenStreetMap, dont les serveurs refusent les tuiles demandées depuis Home Assistant. Couvre la France ; un autre fond sera à choisir pour les autres pays.

## 30/11/2026 (branche `boucles-carte`)

### Intégration 0.23.1 et cartes 0.26.0 : boucles sur une carte
- `ucaness.chercher_boucles` renvoie le centre de la commune et la position de chaque boucle.
- `custom:ucaness-boucles-card` : vues « Liste » et « Carte » sous « Chercher ». Carte sans bibliothèque (tuiles OpenStreetMap, projection Web Mercator) : commune au centre, cercle du rayon, un repère par boucle selon son recrutement ; un appui affiche la fiche. Option `vue`.

## 30/11/2026 (branche `electricite-partagee`)

### Intégration 0.23.0 et cartes 0.25.0 : électricité partagée (dernier lot, option A)
- Recherche par commune des opérations d'autoconsommation collective **publiées par les plateformes**, sans liste tenue à la main : contrat d'API Ucan (`docs/boucles-contrat-api.md`), un connecteur générique par plateforme (nom, adresse, clé d'API) dans les options de l'intégration.
- Service `ucaness.chercher_boucles` (commune par nom ou code Insee, sinon celle de Home Assistant via geo.api.gouv.fr ; rayon 2, 10 ou 20 km ; filtre « Recrute des particuliers ») : réponses validées, fusionnées entre plateformes, distance, recrutement « oui / à confirmer / non » (vérification de moins de 90 jours), tarif ou « Tarif à demander », écart avec le prix des heures pleines. Cache de 24 h et dernière réponse réutilisée si une plateforme est muette. Personnes morales seulement.
- Option « Démonstration » : boucles fictives, marquées comme telles, pour montrer l'écran avant le premier branchement.
- Carte `custom:ucaness-boucles-card` : recherche, fiches, bouton « Rejoindre » vers la page d'adhésion de la plateforme. Sept langues (relecture native à prévoir).

## 30/11/2026 (branche `surveillance-ciel-clair`)

### Intégration 0.22.0 et cartes 0.24.3 : rendement par ciel clair
- Troisième contrôle de `binary_sensor.ucan_defaut_solaire` : production du jour ÷ prévision du jour (Solcast, lue de 6 h à 10 h), les jours où la couverture nuageuse reste sous 20 % de 10 h à 15 h, face à sa médiane des 14 jours clairs précédents. Baisse de plus de 15 %, 2 jours clairs sur les 3 derniers : salissure ou ombre ; perte estimée en kWh par mois.
- Deux capteurs de diagnostic recopient leurs sources pour en garder les statistiques : `sensor.ucan_couverture_nuageuse` (entité météo qui donne la couverture, met.no de préférence) et `sensor.ucan_prevision_solaire_du_jour`. L'apprentissage commence à l'installation de cette version.
- Messages en sept langues (relecture native à prévoir).

## 30/11/2026 (branche `surveillance-solaire`)

### Intégration 0.21.0 et cartes 0.24.2 : surveillance de la production solaire
- `binary_sensor.ucan_defaut_solaire` (problème), lecture seule. Deux contrôles sur les entrées MPPT 1 et 2 :
  - champ arrêté : un champ au-dessus de 500 W, l'autre sous 20 W pendant 30 min ; le défaut tombe dès que le champ produit de nouveau ;
  - écart entre les champs : rapport champ 1 ÷ champ 2 de 10 h à 15 h, jours ensoleillés, face à sa médiane des 14 jours ensoleillés précédents ; plus de 20 % dans le même sens, 3 jours sur 5.
- Seulement si les deux champs sont utilisés (chacun au moins 1 kWh un des 14 derniers jours). Messages en sept langues (relecture native à prévoir), codes recopiés dans les cartes.
- Reste : rendement par ciel clair face à la prévision.

## 30/11/2026 (branche `appareils-mobile-ux`)

### Cartes 0.24.1
- `custom:ucaness-panel-card` : option `status_template`, état en clair à droite du titre (modèle Jinja), visible même panneau réduit ; tronqué s'il est trop long.

## 30/11/2026 (branche `lot-4-suivi-apres-ajout`)

### Intégration 0.20.0 et cartes 0.24.0 : estimation d'avant face au mesuré après l'ajout d'un module (lot 4.8)
- Routage : cumul par charge de l'énergie prise au surplus (`sensor.ucan_solaire_absorbe_<charge>`, kWh, statistiques à long terme ; simulé tant que le routage l'est). Énergie : mesure de la charge si elle existe, sinon sa puissance nominale ; part solaire minimale exigée par la charge.
- Quand une fonction du routage (chauffe-eau, piscine, PAC) quitte « En attente », un suivi s'ouvre avec la dernière estimation publiée. Trente jours plus tard : gain mesuré = solaire pris par le module × (prix évité − prix de revente), ramené à l'année, comparé à la fourchette (dans, en dessous, au-dessus, écart au milieu en %). Résultat figé ensuite. Attribut `suivis` de `sensor.ucan_suggestions`.
- Carte Commandes : sous l'appareil, estimation d'avant, jour en cours sur 30, puis mesuré et position. Sept langues (relecture native à prévoir).
- Pas encore pour la recharge du véhicule : aucune suggestion chiffrée n'existe pour elle.

## 30/11/2026 (branche `appareils-replies`)

### Cartes 0.23.1
- `custom:ucaness-appareils-card` : option `replie: true`, chaque pièce et chaque appareil réduits ; un appui sur un titre les déplie (demande de Thomas, 30/11/2026).

## 30/11/2026 (branche `lot-4-historique-appareils`)

### Cartes 0.23.0 : historique superposé par appareil (lot 4)
- `custom:ucaness-superpose-card` : sur une journée, la production solaire en fond, la consommation de la maison et la puissance de chaque appareil choisi, au pas de 5 minutes (statistiques longues, moyenne, converties en W). Jour précédent et suivant ; un appareil se masque en touchant sa légende ; valeurs de l'instant au survol ou à l'appui. Sous le graphique : énergie du jour et durée de marche par appareil (seuil 20 W réglable). Sept langues.
- Feuille de route : deux sujets reportés en fin de plan (électricité partagée ; variante « avant la batterie » du simulateur de règle).

## 30/11/2026 (branche `lot-4-objectifs`)

### Intégration 0.19.0 et cartes 0.22.0 : objectifs d'usage et simulateur de règle (lot 4)
- `regles.py` (Python pur) : une règle d'appareil (puissance, mode, part solaire, tout-ou-rien ou modulable, plage autorisée) et son objectif d'usage (énergie par jour avant une heure). Rejeu heure par heure sur le surplus réellement injecté : soleil d'abord, complément en heures creuses ou au tarif plein selon le mode ; objectif tenu ou non chaque jour, coût, gain face à la même énergie prise au réseau (surplus non revendu déduit). Hypothèses et limites traduites (sept langues).
- Action `ucaness.simuler_regle` (réponse seule) : lit les statistiques horaires d'injection et les prix des réglages du tarif. Calcul seul, rien n'est commandé.
- `custom:ucaness-regle-card` : formulaire (appareils déclarés, véhicule, autre ; objectif proposé selon l'usage), résultat et barres par jour. Sept langues.

## 30/11/2026 (branche `lot-4-vue-vehicule`)

### Cartes 0.21.0 : vue véhicule (lot 4)
- `custom:ucaness-vehicle-card`, bloc « Pilotage de la recharge » : niveau de gestion (observation, non activé avec bouton « Activer », simulation avec le jour en cours sur 7) ; stratégie recommandée (`sensor.ucan_recharge_recommandee`) avec ses seuils (démarrage en kW de surplus, puissance plafonnée, objectif au départ, besoin par jour, part solaire, gain estimé) ; « Pourquoi ce choix » : motifs, hypothèses et autres stratégies avec leurs pour et contre.
- Recharge immédiate pendant la simulation : 2, 4 ou 10 h, « Recharger maintenant » ou « Suspendre », compte à rebours et « Reprendre le mode » (service `ucaness.deroger`, charge `recharge_vehicule`). La carte rappelle que la borne n'est pas commandée. Options : `pilotage: false`, `recommandation`, `recharge`. Sept langues.
- Silhouette par image : si `www/ucaness/vehicules/<gabarit>.png` existe dans Home Assistant (`citadine`, `compacte`, `berline`, `suv`, `grand_suv`, `utilitaire`), la carte l'affiche à la place du dessin ; sinon, le dessin reste. Les images ne sont pas dans le dépôt. Options : `silhouettes: false` (toujours le dessin), `silhouettes_dossier`.

## 29/11/2026 (branche `bilan-barres-jour`)

### Cartes 0.20.1
- Bilan par période : en semaine, en mois et sur une période de plus de deux jours, les barres solaire / achat sont regroupées par jour (elles n'apparaissaient pas au-delà de 62 pas horaires).

## 29/11/2026 (branche `lot-4-bilans`)

### Cartes 0.20.0 : bilan par période (lot 4)
- `custom:ucaness-bilan-periode-card` : bilan du jour, de la semaine (lundi à dimanche), du mois ou d'une période choisie, avec navigation vers les périodes précédentes. Source : statistiques longues de Home Assistant des compteurs totaux de l'UHome (variation horaire jusqu'à 62 jours, journalière au-delà), entités trouvées seules.
- Autoproduction (1 − achat / maison) et autoconsommation (1 − revente / solaire) distinctes ; solaire, maison, achat, revente, batterie chargée (dont part venue du réseau, estimée heure par heure, exacte la nuit) et déchargée séparés ; barres solaire / achat par pas ; contrôle du bilan (écart signalé au-delà de 5 %). Sept langues.

## 29/11/2026 (branche `lot-4-provenance`)

### Intégration 0.18.0 et cartes 0.19.0 : provenance des chiffres (lot 4)
- Attribut `provenance` sur les capteurs d'Ucan : `mesure` (UHome, compteur, voiture), `estime` (calculé : puissance réseau du portail = maison + batterie − solaire, recommandation, suggestions) ou `simule` (routage, recharge simulée). Pour un chiffre estimé, `provenance_detail` et son code de traduction expliquent le calcul.
- `sensor.ucaness_reseau_mesure` : estimé quand la source est l'estimation du portail (pas de mesure récente au point de raccordement).
- Cartes : « ≈ » devant un chiffre estimé (valeurs détaillées et « Maison en direct », 2D et 3D), explication au survol, légende « ≈ : estimé » quand un chiffre de la scène est estimé. Sept langues.

## 29/11/2026 (branche `textes-recommandation`)

### Intégration 0.17.1 et cartes 0.18.1 : recommandation et suggestions traduites
- Recommandation de recharge (titre, résumé, raisons, conseils, autres solutions, hypothèses, informations manquantes) et suggestions chiffrées (module, fonction, hypothèses) : textes du catalogue, sept langues. Attribut `codes` (même structure que les textes) sur `sensor.ucan_recharge_recommandee`, chaque suggestion de `sensor.ucan_suggestions` et la réponse de `ucaness.recommander_recharge`.
- Textes imbriqués (titre dans un résumé) et nombres à décimales fixes (prix au kWh, 4 décimales) gérés par le catalogue et par les cartes.
- Catalogue lu au chargement de l'intégration, jamais pendant une décision.
- Conseil du ballon : rubriques en gras.

## 29/11/2026 (branche `textes-traduits`)

### Intégration 0.17.0 et cartes 0.18.0 : textes de l'intégration traduits
- `textes.py` et `donnees/textes.json` : les phrases produites par l'intégration sont des codes avec leurs valeurs, en sept langues (mêmes clés, mêmes paramètres ; nombres avec la virgule décimale en français, allemand, espagnol, italien, portugais). Une phrase se comporte comme le texte français (journal, Ucan) et garde son code.
- Traduits : motifs du routage et de la recharge simulée, prochaine action, conseil du questionnaire du ballon (dans la langue du système), calcul de l'eau chaude ; noms des fonctions et ce qui leur manque (côté cartes).
- Attributs `motif_code` et `prochaine_action_code` (routage, recharge simulée, journal) ; les cartes traduisent avec les clés `t_…`, copie exacte du catalogue vérifiée par un test.

## 29/11/2026 (branche `activation-libelles`)

### Cartes 0.17.1
- Fenêtre « Activer » : libellés, titres, descriptions et choix du questionnaire traduits (lecture avec la fonction de traduction renvoyée par `loadBackendTranslation` ; constaté sur le Green : les noms techniques des champs s'affichaient).

## 29/11/2026 (branche `carte-activation`)

### Cartes 0.17.0 : activer une fonction sans quitter le tableau de bord
- Bouton « Activer » sur chaque fonction « Non activé » de la carte Commandes. La fenêtre UCANESS explique la fonction et ce qu'il faut installer, puis déroule le questionnaire des options de l'intégration (API `config_entries/options/flow`), une étape à la fois.
- L'écran technique de départ (fréquence, clé d'application) est rempli avec les valeurs actuelles et passé ; seule la case de la fonction est cochée (plus « compteur » s'il manque). L'usage déjà connu (chauffe-eau, piscine, PAC) n'est pas redemandé.
- Champs : choix (boutons ou liste), nombres, heures, cases, textes, entités (liste des entités qui conviennent, par domaine et classe). Libellés, descriptions et erreurs repris des traductions de l'intégration.
- Fonctions sans questionnaire (recharge de nuit, mode alerte) : explication et « raccordement par votre installateur ».
- Le lien vers la page de l'intégration reste en secours (« Paramètres avancés de l'intégration »).

## 29/11/2026 (branche `carte-commandes-titre`)

### Cartes 0.16.0 et intégration 0.16.1 : ce qu'Ucan peut piloter
- `custom:ucaness-commandes-card` : option `show_title: false` pour la placer dans un `ucaness-panel-card` qui a déjà son titre (la mention « Simulation » reste affichée).
- Sous les appareils pilotés, « Ce qu'Ucan peut piloter » : toutes les fonctions de commande (recharge de nuit, chauffe-eau, piscine, PAC, véhicule, limite par phase, mode alerte), « Activé » ou « Non activé » avec ce qui manque, et le lien « Activer dans les options d'Ucan » (page de l'intégration). Option `catalogue: false` pour la masquer.
- `sensor.ucaness_fonctions` : attributs `commande` et `il_manque` (ce qui manque, en clair) par fonction ; `sensor.ucaness_routage` : `usage` par charge.

## 29/11/2026 (branche `lot-4-commandes`)

### Intégration 0.16.0 et cartes 0.15.0 : carte « Commandes » et dérogations (lot 4)
- Service `ucaness.deroger` : marche ou arrêt imposés pendant 2, 4 ou 10 h sur une charge du routage, ou recharge immédiate / suspension du véhicule (`charge: recharge_vehicule`) ; « lever » annule. Le mode reprend seul à l'échéance. Simulation : rien n'est commandé. Dérogations gardées en mémoire (perdues au redémarrage).
- Attributs par charge (`sensor.ucaness_routage`) et du véhicule (`sensor.ucan_recharge_simulee`) : `derogation`, `derogation_fin`, `prochaine_action`.
- Recharge simulée : la dérogation passe avant le départ, les heures creuses et le surplus ; le plafond de soutirage et les durées minimales du matériel restent respectés.
- Carte `custom:ucaness-commandes-card` : appareils pilotés par priorité (état, puissance, priorité, mode, raison, prochaine action), dérogation 2/4/10 h avec compte à rebours, « Reprendre le mode », mention « Simulation : rien n'est commandé ». Sept langues.

## 29/11/2026 (branche `lot-3-arbitrage`)

### Intégration 0.15.0 : arbitrage chauffe-eau, véhicule et autres charges (lot 3, simulation)
- Priorité du véhicule face aux charges du routage (questionnaire de recharge, étape « Habitudes » ; 2 par défaut, le chauffe-eau étant à 1).
- Les charges au moins aussi prioritaires que le véhicule se servent d'abord dans le surplus ; un véhicule plus prioritaire que toutes les charges passe avant elles.
- Correction de la simulation du routage : rien n'étant commandé, la mesure du site est corrigée « comme si » les charges simulées tournaient (maison sans la consommation réelle mesurée des charges déclarées, plus leur puissance simulée). Avant, le surplus simulé n'était pas diminué par les charges simulées en marche. La mesure de puissance d'une charge ne sert plus à détecter le thermostat en simulation (elle ne reflète pas l'état simulé).
- Journal : `reseau_simule_w` à côté de `reseau_w`.

## 29/11/2026 (branche `recharge-exclure-ucan`)

### Intégration 0.14.2
- Repérage des équipements de recharge : les entités d'Ucan (batterie UHome comprise) sont exclues ; la batterie n'apparaît plus comme une prise de recharge possible.

## 29/11/2026 (branche `recharge-vehicule-branche`)

### Intégration 0.14.1 : véhicule branché
- Questionnaire de recharge (borne et prise) : champ facultatif « Véhicule branché », prérempli avec l'entité repérée sur la borne (capteur d'état) ou sur le véhicule (capteur « prise »), sans supposer de marque.
- Lecture neutre de l'état : binaire (on/off) ou texte d'état de borne (« Connected », « Charging », « Ready », « Débranché »…) ; état inconnu → repli sur la puissance mesurée.
- `sensor.ucan_recharge_simulee` : attributs `branche` et `source_branche`.

## 29/11/2026 (branche `lot-3-recharge-simulee`)

### Intégration 0.14.0 : recharge du véhicule en simulation (lot 3)
- `recharge_sim.py` : toutes les 30 s, puissance qu'Ucan demanderait selon la stratégie recommandée. Ordre : véhicule débranché ou cible atteinte, matériel (prise : marche 15 min, arrêt 10 min, 4 bascules par heure ; borne : pas d'1 A entre son minimum et son maximum), plafond de soutirage maison comprise, départ (recharge à la puissance permise quand le temps restant ne suffit plus, marge 30 min), heures creuses, surplus mesuré (hystérésis 300 W).
- Avec la seule pince de la batterie, une borne réglable est traitée en tout-ou-rien à son intensité minimale (charge lente).
- `sensor.ucan_recharge_simulee` (W) : stratégie, intensité, motif, jours de simulation, 20 dernières décisions ; indisponible sans borne ni prise pilotable. Journal des décisions en mode simulation. Rien n'est commandé.

## 29/11/2026 (branche `suggestion-ballon-neutre`)

### Intégration 0.13.0 : chauffe-eau de toute technologie, eau chaude selon les habitudes
- Options > charge sur le surplus : nouvelle question « Usage ». Pour un chauffe-eau, un questionnaire (technologie, commande actuelle, puissance de la plaque, volume, consigne, capteurs facultatifs) préremplit la charge et affiche le conseil de matériel, de câblage et de réglage, avec les points à faire valider (`ballon.py`).
- Ballon électrique sur contacteur heures creuses : relais en parallèle du signal heures creuses (relais ouvert = comportement actuel, sans risque pendant la simulation). Alimenté en permanence : relais en série et complément en heures creuses par Ucan quand le surplus n'a pas suffi.
- Ballon thermodynamique : contact sec sur l'entrée photovoltaïque, alimentation jamais coupée.
- Routage : mesure de puissance facultative de la charge ; thermostat coupé détecté (moins de 10 % du nominal), surplus rendu aux charges suivantes. Complément en heures creuses (`Charge.complement`), toujours en simulation.
- Eau chaude selon les habitudes (`eau_chaude.py`) : avec une sonde du ballon ou un compteur d'eau chaude, profil horaire du puisage sur 30 jours (moyenne, 90e centile), dès 14 jours ; le complément ne chauffe que l'écart entre l'eau chaude disponible et les besoins jusqu'à 11 h, plus une réserve de 15 %.
- Fonction « Eau chaude selon vos habitudes » : en attente d'un capteur d'eau chaude (sonde ou compteur).

### Intégration 0.12.1 : suggestion chauffe-eau neutre
- La suggestion « Chauffe-eau sur surplus » ne suppose plus un ballon thermodynamique. Elle prend le type déclaré dans les options (électrique : 6 kWh/j, pompe à chaleur : 2 kWh/j) ; sans type déclaré, elle donne une fourchette de 2 à 6 kWh/j.
- Hypothèses de la recommandation de recharge (part de surplus captée, présence le soir 2 jours sur 7) notées comme validées le 29/11/2026.

## 29/11/2026 (branche `lot-3-profil-recharge`)

### Intégration 0.12.0 : profil de recharge neutre, par questionnaire (lot 3)
- Options > « Configurer la recharge du véhicule » : questionnaire qui ne pose que les questions utiles. Équipement (repéré ou décrit) : borne pilotable, prise commandée, recharge observée seulement, ou pas de recharge ; raccordement mono ou triphasé ; puissance souscrite.
- **Aucune marque supposée** (décision de Thomas, 29/11/2026) : les bornes sont repérées par leurs capacités (réglage d'intensité en A, interrupteur, mesures sur un même appareil), les prises par un interrupteur et une mesure dont le nom évoque la recharge. L'utilisateur confirme ou corrige.
- Borne : consigne d'intensité et/ou marche-arrêt, mesures, intensités minimale et maximale (6 à 32 A).
- Prise : type (renforcée, classique, autre) avec puissance par défaut modifiable, commande par n'importe quel interrupteur, mesure, intensité réglable par l'intégration du véhicule (facultatif), reprise de la charge après une coupure.
- Le profil débloque les fonctions de recharge dans `sensor.ucaness_fonctions` (borne ou prise modulable, prise tout-ou-rien). Remarques enregistrées sans bloquer (pas de mesure, reprise à vérifier, plafond inconnu, borne au-dessus de l'abonnement…).
- Les options cochées s'enchaînent dans l'ordre : compteur, charge sur le surplus, recharge, véhicule.
- Questionnaire, dernière étape « Vos habitudes » : kilomètres par jour, présence de la voiture en journée, heure de départ.
- **Recharge recommandée par Ucan** (`recommandation.py`, `sensor.ucan_recharge_recommandee`, action `ucaness.recommander_recharge`) : à partir de l'équipement, du véhicule, des habitudes, du surplus réellement mesuré (après la batterie de la maison) et du contrat, Ucan propose une stratégie (observer ; soleil avec complément de sécurité ; soleil puis heures creuses ; heures creuses ; soleil puis complément programmé), avec la puissance réellement disponible (phases de la voiture, abonnement), le seuil de démarrage, le besoin quotidien, la part couverte par le soleil, le gain estimé, ses motifs, ses hypothèses, les alternatives (pour, contre), des conseils d'équipement (commutation 1P/3P, prise classique, puissance insuffisante en heures creuses, reprise après coupure, mesure) et les données manquantes. Calcul seul ; l'utilisateur choisit.
- Rien n'est commandé : les stratégies de recharge (tout-ou-rien, modulation) viennent ensuite, en simulation.

## 29/11/2026 (PR #53)

### Intégration 0.11.0 : fonctions disponibles et suggestions chiffrées
- `sensor.ucaness_fonctions` : chaque fonction d'Ucan et son statut, calculé par le registre des capacités à partir de ce qui est présent (UHome, mesure réseau, contrat, prévision, charges déclarées). Une fonction en attente dit ce qui lui manque (« Chauffe-eau sur surplus · en attente d'un relais sur le chauffe-eau »).
- `sensor.ucan_suggestions` : chaque soir à 21 h (et 2 min après le démarrage), le gain que le module manquant aurait apporté, calculé sur les 30 derniers jours (injection mesurée, consommation de la maison), extrapolé à l'année en fourchette. Pas d'estimation avant 14 jours ; fourchette basse positive seulement ; « a_annoncer » quand c'est nouveau ou que le gain change de plus de 20 %. Sortie de secours : heures d'autonomie, sans euros.
- Action `ucaness.ne_plus_proposer` (et `retablir`).
- Options d'une charge sur le surplus : nouveau champ « Usage » (chauffe-eau, piscine, pompe à chaleur, autre), qui relie la charge à sa fonction.

## 29/11/2026 (PR #52)

### Intégration 0.10.1
- Pince de l'UHome : le cloud omet `grid_power` quand il vaut 0 (batterie qui absorbe tout le surplus, constat du 29/11/2026 sur le Green). La valeur absente compte pour 0 W si la réponse porte les autres puissances ; avant, la pince était ignorée.

## 29/11/2026 (PR #51)

### Intégration 0.10.0 : pince de l'UHome pour les charges lentes (choix B de Thomas)
- Sans compteur local, la puissance réseau **mesurée** par la pince de l'UHome est lue toutes les 15 s par l'API tierce (`/api/v1/device/status`, lecture seule). Elle suffit aux charges lentes (marche et arrêt minimaux d'au moins 10 min, comme le chauffe-eau thermodynamique) si elle a moins de 60 s ; jamais aux autres charges.
- Contrôle de sens de la pince contre l'estimation du portail ; anomalie : la pince n'est plus utilisée.
- Nouveaux attributs de `sensor.ucaness_reseau_mesure` : `pilotable_charges_lentes`, `pince_uhome` (âge, contrôle de sens, erreurs).
- Toujours en simulation : aucun relais commandé.

## 29/11/2026 (PR #50)

### Intégration 0.9.1 : état de l'UHome par l'API tierce
- Relevé sur l'UHome 6K : `work_state` vaut 2 en marche normale (codage du portail, pas celui de la documentation). La mise en service s'appuie désormais sur `is_online` et l'heure `timestamp` ; `work_state` n'est plus lu comme une alarme.
- Numéro de série cherché d'abord dans `device_sn` ; nom du Wi-Fi masqué dans le diagnostic de `ucaness.tester_api`.

## 29/11/2026 (PR #49)

### Intégration 0.9.0 : routage du surplus en simulation (lot 2)
- `routage.py` : une boucle de décision par site. Ordre : matériel (marche et arrêt minimaux, 6 bascules par heure), arrêt ou dérogation de l'utilisateur (2 h, 4 h, 10 h, retour seul à l'échéance), programme, surplus réparti par priorité avec part solaire et hystérésis de 300 W. Mesure inutilisable : charges sur surplus coupées, motif journalisé.
- Options > « Configurer une charge sur le surplus solaire » : relais, type (résistif ou PAC), puissance, priorité, mode (Arrêt, Manuel, Surplus, Programmé), part solaire, créneau autorisé.
- `sensor.ucaness_routage` : charges qui seraient en marche, motif par charge, jours de simulation, 20 dernières décisions. Journal conservé entre deux redémarrages.
- **Simulation seulement** : aucun relais n'est commandé. L'activation réelle suivra 7 jours de simulation relus et l'accord de Thomas.

## 29/11/2026 (PR #48)

### Intégration 0.8.0 : mesure au point de raccordement (lot 1)
- Options > « Choisir le compteur au point de raccordement » : une entité de puissance totale, ou une par phase (3 au plus), et le sens de la mesure. Compteurs repérés et proposés (Shelly, TIC, P1…), l'UHome et la production écartées.
- Nouvelles entités `sensor.ucaness_reseau_mesure` (puissance au point de raccordement, soutirage positif) et `sensor.ucaness_surplus` (surplus lissé sur 30 s). Attributs : source (locale ou UHome), âge, fraîcheur, « pilotable », détail par phase, anomalies.
- Repli sur la puissance réseau de l'UHome quand le compteur manque ou se tait : suivi seulement, jamais de décision sur le surplus (mesure locale de plus de 30 s).
- Réparations : compteur muet depuis plus de 5 min, sens inversé ou unité douteuse (comparaison passive avec l'UHome), unité inconnue (VA…). Lecture seule, aucune commande.

## 29/11/2026 (PR #47)

### Lot 0 bis : mise en service (Python pur, pas encore branché dans Home Assistant)
- `mise_en_service.py` : Ucan repère seul l'UHome ajoutée dans l'application UCANESS (aucun scan dans Ucan) et la rattache au chantier ; choix seulement si plusieurs appareils ou chantiers sont possibles. Quatre étapes confirmées (détectée, rattachée, en ligne, premières mesures), rattachement unique (double appui, relance, reprise), droits vérifiés à chaque geste, appareil déjà rattaché sans rien dévoiler d'un site non attribué, rapport de base avec identifiants masqués. Aucune écriture de réglage.
- Action `ucaness.tester_api` : ajoute `etat_api_tierce`, l'état lu par `/api/v1/device/status` comparé à celui du portail (identifiants masqués), pour trancher l'encodage de `work_state`. Lecture seule.
- Client API : `get_status_v1` (lecture signée de `device/status`) ; `report/usage2`, `report/event` et `pcs/detail` prévus en lecture et désactivés jusqu'à l'extension de la clé.

### Lot 0 : socle commun
- `capacites.py` : registre des capacités par site ; toutes les fonctions listées, « En attente » avec ce qui leur manque, « À retester » après remplacement d'un module.
- `criteres.py` : critères chiffrés du plan, valeurs par défaut et bornes ; `journal.py` : journal des décisions et classement de l'effet ; `donnees/matrice_capacites.json` : matrice par modèle, en commençant par l'UHome 6K `mr`.

## 28/11/2026

### Cartes 0.14.1 : étiquettes masquables
- Option `hide_label` de l'UHome et de la borne dans la vue 3D.

### Cartes 0.14.0 : parler à Ucan
- Option `parler` de la bulle d'Ucan : bouton qui ouvre Assist, l'assistant de Home Assistant.

### Cartes 0.13.0 : replay de la journée, trophées
- Bouton « Replay de la journée » dans les outils de la scène : la journée en 30 s depuis les statistiques sur 5 minutes.
- **`custom:ucaness-trophees-card`** : record de production et journées 100 % autonomes, calculés depuis les statistiques horaires.

### Cartes 0.12.0 : scène sur photo
- Option `photos` de la vue 3D : une photo par ambiance (jour, coucher, nuit, couvert, pluie, orage) avec fondu enchaîné.
- Option `nodes.battery.uhome.image` : image de la batterie à la place du dessin.

### Cartes 0.11.0 : outils de la scène, glissement entre vues, cadran
- Scène vivante : menu des animations (gardé sur l'appareil), tiroir d'infos du jour, visite guidée, mode cinéma ; reflet sur le sol mouillé quand il pleut.
- Glissement entre vues sur écran tactile (tablette et téléphone).
- **`custom:ucaness-gauge-card`** : cadran à aiguille.

### Cartes 0.10.0 : bilan du jour, météo des 5 jours, résumé du soir
- **`custom:ucaness-bilan-card`** : autonomie de la journée, soleil, maison, réseau et économie (estimée si aucun capteur ne la donne).
- **`custom:ucaness-forecast-card`** : météo des prochains jours (prévisions quotidiennes de Home Assistant), avec le soleil prévu par jour.
- **Résumé du soir d'Ucan** (`resume` de `custom:ucaness-ucan-card`) : la journée racontée dans la bulle à partir de 20 h.

### Cartes 0.9.1 : liste des appareils dans une page
- **`custom:ucaness-appareils-card`** : la liste automatique des appareils (lecture seule) dans une page existante, un panneau UCANESS par pièce ; refaite quand un appareil est ajouté ou retiré.

### Cartes 0.9.0 : vue « Appareils » automatique
- Stratégie de vue **`custom:ucaness-appareils`** : une carte par appareil reconnu (Appliance Électroménager Cards, facultatives), groupées par pièce ; les nouveaux appareils apparaissent seuls. Réglages : `theme`, `prix`, `exclure`, `appareils`.
- **`custom:ucaness-appareil-card`** : carte rendue inerte (aucune commande), un appui ouvre la fiche de l'appareil. Sept langues.

### Pilotage : vigilance du lendemain pour le secours
- `jarvis_secours.yaml` : « Jarvis risque de coupure » lit aussi l'intégration communautaire **« Vigilance Météo France »** (`sensor.vigilance_<département>_aujourd_hui` et `_demain`, clé gratuite de l'API Météo-France). Un créneau orange ou rouge compte s'il commence dans les 12 h et n'est pas fini ; motif avec l'heure de début ; nouvel attribut `debut`, `fin` = fin du dernier créneau retenu. Capteur trouvé d'office (zone littorale écartée), sinon l'intégration Météo-France d'origine, inchangée.

## 27/11/2026

### Cartes 0.8.0 : scène vivante
- Vue 3D de la maison en direct, option **`vivant: true`** : flux en néon avec points de lumière, modules de l'UHome qui se soulèvent et s'éteignent en veille, étiquette et carte de niveau, bandeau d'événement, Ucan dans la scène (bulle, autonomie estimée, couleur au choix), soleil et lune, oiseaux, étoile filante, arc-en-ciel, neige, fenêtres éclairées la nuit, panneaux dorés et pastille « 100 % autonome », pastille « Seuil réseau ». Rien ne change sans l'option.
- Lueur colorée des chiffres clés.

### Intégration 0.7.0 et cartes 0.7.0 : véhicule électrique
- **Options « Configurer votre véhicule »** : marque, modèle et version choisis dans le catalogue OpenEV Data (CDLA-Permissive-2.0, `donnees/vehicules.json`, 1 157 versions depuis 2018, `tools/vehicules/construire_catalogue.py`), caractéristiques proposées puis confirmées ou corrigées ; les dix modèles les plus vendus du pays (FR, DE, IT, ES, PT) en tête de liste ; silhouette, couleur, charge visée, puissance de la borne, entité de charge transmise par la voiture. Capteur `sensor.ucaness_vehicule`.
- **`ucaness.planifier_recharge_vehicule`** (calcul seul) : énergie à prendre, puissance la plus faible de la borne et du véhicule, surplus solaire d'abord puis heures les moins chères avant le départ ; plages à réseau marquées pour tenir la batterie de la maison (`vehicules.py`).
- **`ucaness.definir_image_vehicule`** : image de la voiture (adresses servies par Home Assistant seulement).
- **Carte `custom:ucaness-vehicle-card`** : silhouette dessinée (six gabarits : citadine, compacte, berline, SUV, grand SUV, utilitaire) ou photo détourée, bouton photo mis en avant dans le navigateur (modèle u2netp facultatif, `tools/vehicules/installer_detourage.sh` ; sinon fond uni), charge et objectif, plan de recharge. Sept langues.

### Intégration 0.6.0 : offres par pays
- **Formule « plages »** dans le moteur d'offres (`tarifs.py`) : plusieurs niveaux de prix, plages horaires par type de jour (ouvré, samedi, dimanche et férié) et par heure légale (été, hiver) ; recharge réseau estimée dans le niveau le moins cher ; prix hors taxes signalés ; grille datée signalée une fois périmée ; puissances non entières (3,45 kVA).
- **Catalogue par pays** (`catalogue.py`), choisi d'après le pays réglé dans Home Assistant :
  - Espagne : grille 2.0TD (pointe 10h-14h et 18h-22h, plein 8h-10h, 14h-18h et 22h-24h, vallée 0h-8h ; week-end et fériés en vallée) ;
  - Italie : tranches F1, F2, F3 et F1, F23 de l'ARERA ;
  - Portugal : cycle quotidien bi- et tri-horaire (été et hiver), valable jusqu'au 30/06/2027, et tarifs réglementés transitoires de l'ERSE en vigueur depuis le 01/10/2026 (simple, bi-horaire, tri-horaire, 3,45 à 20,7 kVA, hors TVA).
- `ucaness.simuler` : offres de référence, puissance par défaut et paliers de puissance du pays ; réponse avec `pays`.

### Intégration 0.4.1 → 0.5.4
- **0.4.1** : clé d'application livrée avec l'intégration (fournie par UCanpower) ; une clé personnelle, si vous en avez une, passe avant (#14, #16). Texte de l'action `evaluer_offres` lisible par Home Assistant (#17).
- **Offres** : formule **Tempo** dans le moteur d'offres (`tarifs.py`), jours de 6h à 6h, couleurs du jour passées à `evaluer_offres` (`couleurs_tempo`) ou année type 300 bleus, 43 blancs, 22 rouges (#19).
- **0.4.2** : action **`ucaness.simuler`**, simulateur « et si » en calcul seul sur les statistiques de l'enregistreur : `question: contrat` (contrat actuel comparé aux tarifs réglementés heures creuses et Tempo de `catalogue.py`, ramenés à la puissance demandée) et `question: puissance` (pointe prise au réseau chaque jour) (#25).
- **0.5.0 à 0.5.4** : traductions de l'intégration. Français de référence, puis anglais, chinois simplifié, allemand (tutoiement), italien, espagnol, portugais ; test de complétude des clés (#26, #27, #28, #30, #31).

### Cartes 0.5.1 → 0.6.1
- **0.5.1** : carte **Ucan** (`custom:ucaness-ucan-card`) : avatar « pile avec un visage », humeur et niveau de charge, conseil du moment avec boutons de réponse (#20).
- **0.5.2** : carte Ucan lisible dans une colonne de 300 px (#21).
- **0.5.3** : option `floating: true` : Ucan en **bulle de discussion** en bas à droite, devant les cartes, sur toutes les vues (#22).
- **0.5.4** : bulle **déplaçable** (glisser, position gardée par le navigateur, bouton « Replacer ») (#23).
- **0.5.5** : option `simulateur` : questions **« Et si… je changeais de contrat / de puissance ? »** dans la fenêtre d'Ucan, réponse calculée par `ucaness.simuler` (#25).
- **0.6.0 et 0.6.1** : traductions des cartes dans les sept langues (#30, #31).

### Pilotage (`pilotage/packages`)
- `jarvis_batterie.yaml` :
  - **gain réel** : injection lue au compteur de l'onduleur (`sensor.uhome_injection_reseau_totale`), avec repli sur l'estimation ; attribut `injection_source` (#15) ;
  - **Solcast de nuit** : mise à jour seulement après minuit UTC (quota), journal fidèle (#15) ;
  - **jours exceptionnels** écartés de la prévision de consommation (`input_text.jarvis_jours_exceptionnels`), nettoyés au bout de 7 jours (#18) ;
  - **calibration de la durée de charge** : mesure de chaque nuit (charge réelle ÷ charge calculée), médiane des 5 dernières nuits ; facteur appliqué seulement en mode « Automatique » (borné de 0,9 à 1,3) (#18).
- `ucan_conseils.yaml` (nouveau) : conseils d'Ucan tirés des mesures, un seul à la fois, chaque matin, avec mesure de l'effet et pause de 30 jours après deux refus :
  - **machines** (achats en heures pleines la veille) (#20) ;
  - **lavage** (cycle du lave-linge plus gourmand que d'habitude, cycles détectés par une prise mesurée) (#24) ;
  - **veilles** (talon de nuit en hausse, le plus bas des 7 nuits pour écarter le chauffage) (#24).
- `jarvis_secours.yaml` : capteur de vigilance Météo-France trouvé d'office ; choix « niveau de vigilance » (**rouge** par défaut, ou orange et rouge) ; attribut `capteur_vigilance` (#29).
- `jarvis_meteo.yaml` (nouveau, facultatif) : **température extérieure** enregistrée (`sensor.jarvis_temperature_exterieure`), pour la future prévision selon la météo (#29).

### Documentation
- `docs/feuille-de-route.md` : fonctions spécifiées, pas encore développées.
- `docs/ucan-conversation.md` : conversation avec Ucan par un assistant relié à Home Assistant (ha-mcp), en lecture seule.
