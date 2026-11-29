# API UCanpower (UCANESS) : synthèse de la documentation officielle

Source : « App与业务平台接口-第三方 » (interface App ↔ plateforme, pour tiers), PDF de 49 pages en chinois daté du 15/03/2025, fourni par UCanpower. Synthèse du 18/11/2026, complétée le 19/11/2026 par des constats faits sur un onduleur UHome 6K.

## Ce que le document confirme

| Sujet | Contenu |
|---|---|
| Objet | Interface pour applications tierces : lire l'état, les données de l'onduleur et de la batterie, l'historique, et **envoyer des paramètres de fonctionnement à l'onduleur** |
| Serveur | `https://app.ucaness.com`, chemins en `/api/v1/…`, requêtes POST en JSON |
| Authentification | Jeton `Bearer` obtenu par `/api/v1/user/signin`, **plus** une signature par requête : `url=<chemin>&app_key=<clé>&timestamp=<s>` signé en HMAC-SHA256 avec l'AppSecret, valable 3 min, placé dans les en-têtes avec `app_key` et `timestamp` |
| Clés d'application | AppKey et AppSecret délivrés **hors ligne uniquement** par UCanpower. Le document fournit une clé de test (non recopiée ici) |
| Limites d'appel | Seul le code HTTP 429 « Too Many Requests » est cité, **sans aucun chiffre** |

## Écriture des réglages de l'UHome

Point d'accès : `/api/v1/device/settings/update`, corps `{"device_id", "inverter_model": "uhome", "pcs": [{"set_id", "set_data"}]}`. Les réglages peuvent être envoyés un par un. Modèles cités par la documentation : `uhome`, `uhc`, `ufox`.

| set_id | Réglage | Plage | Utile au projet |
|---|---|---|---|
| 1 | Mode de fonctionnement | 0 autoconsommation (Self Consume), 1 arbitrage horaire (Peak Shift), 2 priorité batterie (Bat Priority) | Oui |
| 2 | DOD raccordé au réseau | 10 à 90 % | Non (réglage de fond) |
| 3 | Courant de charge | 1 à 170 A selon le type de batterie | Non (réglage de fond) |
| 4 | Puissance d'export (Grid Power) | 0 à 100 % | Non (réglage de fond) |
| 5 | Puissance de décharge | 0 à 100 % | Non (réglage de fond) |
| 14 | Anti-reflux (zéro export) | 0 / 1 | Non |
| 22 | Backup | 0 / 1 | Non |
| 25 | Hystérésis (Bat EodHyst) | 10 à 90 % | Non (réglage de fond) |
| 44 à 55 | 3 plages de charge et 3 de décharge (début, fin) | 0 à 2359 (HHMM) | Oui (plages de charge seulement) |

**À ne jamais envoyer** (réservé à l'installateur, ou destructif) : 8 à 11 (protections tension et fréquence du réseau), 12 (communication batterie), 16 (type de batterie), 17 et 19 (tensions de charge), 20 (norme réseau), 21 (fonction réseau), 23 (retour usine), 24 et 30 (effacement des historiques), 32 (détection d'arc), ainsi que `/api/v1/device/command` (redémarrage, remise à zéro, retour usine) et `/api/v1/device/config/update`. Le même point d'accès accepte ces réglages : la liste blanche est appliquée dans le client.

## Lectures utiles absentes de l'intégration actuelle

| Point d'accès | Apport |
|---|---|
| `/api/v1/device/status` | Puissance réseau **mesurée** (`grid_power`) alors que l'intégration la calcule ; `work_state` (0 normal, 1 alarme, 2 défaut, 3 perte de communication) ; `alarm_status` ; `bat_status` |
| `/api/v1/device/pcs/detail` | Détail onduleur, MPPT, packs batterie |
| `/api/v1/report/event` et `/api/v1/report/event/desc` | Événements (source EMS, PCS ou BMS, niveau) avec **cause et conseil** fournis par UCanpower |
| `/api/v1/report/errorcode` | Table des codes d'erreur de la plateforme |

Les mesures de l'intégration passent par les chemins du portail web (`/device/detail/load`…), absents de ce document ; seul le pilotage utilise l'API tierce signée.

## Modes de fonctionnement

| Valeur API | Mode du manuel (V1.9, p. 47 à 50) | Mode affiché par l'onduleur `mr` | Comportement observé |
|---|---|---|---|
| 0 | Autoconsommation | « Match Load Mode » | Le solaire alimente la maison, le surplus charge la batterie puis part au réseau ; la batterie complète la maison |
| 1 | Arbitrage horaire | « Peak Fill Mode » | Pendant les plages de charge, le réseau recharge la batterie (3,6 kW mesurés). **Hors plage, la batterie continue d'alimenter la maison** (le manuel indique le contraire). Une plage de décharge injecterait la batterie sur le réseau |
| 2 | Backup | — | Non utilisé (recharge complète sans contrôle de la quantité) |

## Modèle `mr` (constaté sur un UHome 6K)

| Constat (18-19/11/2026) | Détail |
|---|---|
| Modèle déclaré | `mr`, absent de la documentation |
| Table confirmée | Par une requête du portail (`{"inverter_model": "mr", "pcs": [{"set_id": 1, "set_data": 0}]}`) et par la table de son formulaire : mode 1 ; charges 44/45, 48/49, 52/53 ; décharges 46/47, 50/51, 54/55 ; heures en nombre HHMM (01:00 → 100) |
| Échelle des réglages de fond | ×10 par rapport à la documentation `uhome` (DOD 900 pour 90 %, hystérésis 100 pour 10 %, courant 1000 pour 100 A, puissance réseau 600 pour 60 %) |
| Configuration du cloud | Omet les valeurs nulles (mode 0, plages vides) ; le portail lit un réglage absent comme 0 |
| Envoi groupé | 12 réglages d'un coup : « 5019 Device operation timeout ». Un ou deux réglages : accepté, confirmé en 8 à 80 s |
| 5019 sur un envoi appliqué | Un seul réglage (début de plage) a reçu « 5019 Device operation timeout » alors que l'onduleur l'avait enregistré (relu quelques minutes plus tard). Le client relit la configuration avant de conclure à un échec |
| Plancher | Avec un DOD de 90 % et une hystérésis de 10 %, l'onduleur ne descend pas sous 13 % et se recharge seul jusqu'à 16 %, y compris en heures pleines |
| Application du téléphone | Affiche « Arbitrage horaire » par défaut quand le mode n'est pas stocké : ne pas valider ce formulaire sans corriger le mode |

## Clé d'application dédiée à Home Assistant (réponses d'UCanpower, 27/11/2026)

| Question | Réponse |
|---|---|
| Rôle de la paire AppKey / AppSecret | Elle distingue les intégrateurs et fixe les fonctions de l'API autorisées ; l'accès aux appareils passe par la connexion de chaque utilisateur |
| Paire dédiée « HA use » limitée aux fonctions utilisées (connexion, liste, configuration, état, écriture des réglages) | Oui |
| Filtrage, côté UCanpower, des réglages écrits (mode et plages seulement) | Pas encore possible |
| Diffusion publique de la paire avec l'intégration | Confirmée par écrit |
| Limite d'appels | Aucune |
| Renouvellement | Manuel seulement |

## Points encore ouverts

| Point | Nature |
|---|---|
| Recharges automatiques sous le plancher, y compris en heures pleines (DOD et hystérésis, réglages de l'installateur) | Réglage de fond |
| Filtrage des réglages écrits côté UCanpower (mode et plages seulement) : « pas encore possible » (réponse du 27/11/2026) ; le filtrage reste celui du client | Accès à l'API |

## Mise en service (lot 0 bis, 29/11/2026)

**Décision de Thomas (29/11/2026) : Ucan repère seul l'appareil, sans second scan.** Le seul scan du parcours est celui du numéro de série dans l'application UCANESS, qui ajoute l'UHome au compte. Dans Ucan, l'installateur touche « Mettre en service » sur la fiche du chantier ; un appareil apparu dans `/api/v1/device/list` (jusqu'à 30 min avant ce geste) est rattaché seul s'il n'y a pas d'ambiguïté, sinon Ucan propose les candidats (ou la saisie du numéro). La première remontée est lue dans `/api/v1/device/status` (`work_state` normal, mesures de moins de 5 min). Ucan n'associe rien au compte et ne modifie aucun réglage. Code : `custom_components/ucaness/mise_en_service.py`.

| Hypothèse du code | Valeur retenue | À qualifier sur dongle réel |
|---|---|---|
| Contenu du QR code | **Confirmé le 29/11/2026** (lecteur de QR générique) : le numéro de série seul, forme `REW…`. Les formes URL et `SN:…` restent acceptées par tolérance | — |
| Champ de `device/list` portant l'identifiant | **Confirmé le 29/11/2026 : `device_sn`** (autres champs gardés en repli) | Visibilité depuis un compte installateur : **confirmée par Thomas le 29/11/2026** |
| Champ de `device/status` portant l'heure des mesures | Premier présent parmi `update_time`, `last_update_time`, `report_time`, `data_time`, `timestamp`, `time` (secondes, millisecondes ou ISO) | Champ réel ; sans horodatage, la première mesure n'est pas confirmée |
| Délai scan → apparition dans `device/list` | Inconnu ; l'action « hors ligne » s'affiche 5 min après l'association | Chronométrer |

### Parcours UCanPower observé (application UCANESS V3.6.0, 29/11/2026)

Captures de Thomas, compte propriétaire (pas installateur).

| Écran | Constat |
|---|---|
| Connexion | « Se connecter », « Surveillance locale », « S'inscrire », « Invité », « Configuration réseau » |
| Surveillance locale | Choix « Administrateur » ou « Utilisateur » : l'application lit l'UHome **sans le cloud**. Piste pour la mesure locale (lot 1), à documenter par UCanPower (questions 4 et 5 du 29/11) |
| Liste des appareils | Bouton « + », recherche avec scan, filtre « En ligne ». Chaque appareil : nom donné par l'utilisateur, « OnLine », SOC, état (« Discharging ») et numéro de série de forme `REW…` |
| « + » → Ajouter un appareil | Champ « numéro de série ou scanner », boutons « Suivant », « Configuration réseau », « Ajout de groupe ». **La saisie manuelle existe** : recours en cas de QR illisible |
| Configuration réseau | Même champ, puis « Suivant » : mise du dongle sur le Wi-Fi du logement, étape distincte de l'ajout au compte |
| Résultat | Liste passée de 0/0 à 1/1, appareil « OnLine », dans la même minute (10:16). Dongle déjà sur le Wi-Fi : le délai d'une première mise sur le réseau reste à mesurer |

Conséquences pour le code :

- le QR code porte le **numéro de série** ; le portail le range dans `device_info.sn` (forme `REW…`, à côté de `dev_sn` et du `code` EMS). `sn` est désormais le premier champ cherché dans `device/list` ; le nom du champ dans l'API tierce reste à confirmer ;
- le parcours UCanPower compte lui-même le scan (ou la saisie) et, si besoin, la configuration réseau : Ucan ne fait pas scanner une seconde fois (décision du 29/11/2026). La cible de 3 gestes porte sur Ucan seul ;
- **encodage de `work_state`** : le portail renvoie `work_state = 2` avec « PV on grid » (fonctionnement normal), alors que la documentation de l'API tierce donne 2 = défaut. À vérifier sur `/api/v1/device/status` avant l'essai terrain, sinon une UHome normale serait signalée en défaut.

### Relevé de `/api/v1/device/status` et `device/list` (UHome 6K `mr`, 29/11/2026, `ucaness.tester_api`)

| Point | Constat | Conséquence dans le code |
|---|---|---|
| `work_state` | **2 en fonctionnement normal**, comme le portail (« PV on grid »). La documentation de l'API tierce (2 = défaut) ne s'applique pas à ce modèle | N'est plus utilisé pour décider ; publié pour information |
| En ligne | Champ `is_online` (booléen), dans `device/status` et `device/list` | Seule source de l'état en ligne |
| Alarme | Aucun champ `alarm_status` dans la réponse | Alarme signalée seulement si un tel champ apparaît ; à compléter avec `report/event` (clé à étendre) |
| Heure des mesures | `timestamp`, secondes Unix ; mesures de 1 à 8 s d'âge au relevé | Champ cherché en premier |
| Numéro de série (`REW…`) | `device_sn` dans `device/list` ; `dev_sn` de `device/status` est un autre numéro (`S…`, onduleur) | `device_sn` cherché en premier |
| Mesures | `grid_power` (mesurée), `load_power`, `solar_power`, `battery_power` en W ; `soc` ×0,1 ; tensions ×0,1 ; compteurs du jour et totaux en Wh | `grid_power` mesurée : meilleur repli que l'estimation du portail (lot 1, à brancher) |
| Compteurs déclarés | `has_portal_meter` et `has_load_meter` à faux | Sens à éclaircir avec UCanPower (la pince CT est branchée) |
| Valeurs nulles | `grid_power` et `grid_current` **absents** quand ils valent 0 (relevé de 12h40, batterie qui absorbe le surplus), comme dans la configuration | Absent = 0 si `load_power` ou `solar_power` est présent |
| Champ sensible | `wifi_name` (nom du Wi-Fi) | Masqué dans les diagnostics |

## Lectures en attente d'extension de la clé « HA use »

`/api/v1/report/usage2`, `/api/v1/report/event` et `/api/v1/device/pcs/detail` sont dans la liste des chemins du client (`SIGNED_EXTENDED_READ_PATHS`), en lecture seule, mais refusés localement tant que `extended_reads` est faux. Les champs de chaque requête restent à recopier depuis la présentation « OSS API » (non encore versée au dépôt). `config/update` et `command` restent exclus.
