# Démonstration Ucan (Home Assistant + UHome simulé)

Instance Home Assistant de démonstration, à héberger sur un serveur à part, pour faire essayer Ucan
sans donner accès à une vraie installation.

- **Batterie simulée.** L'intégration Ucan n'appelle pas le cloud UCANESS : elle parle à un
  simulateur d'UHome (`simulateur/`) qui imite le portail et l'API tierce. Le simulateur rejoue des
  mesures réelles exportées (maison, MPPT 1 et 2) et calcule la batterie : SOC, plancher, plages de
  charge, mode autoconsommation ou arbitrage horaire, recharge automatique au plancher.
- **Pilotage réel sur batterie fictive.** Le pilotage de nuit (`pilotage/packages`, sans
  modification) tourne en mode réel : à 23h, il écrit les plages et le mode… dans le simulateur.
- **Aucune domotique, aucune caméra.** Seuls l'intégration, les packages batterie, tarif, alertes et
  conseils, et le tableau de bord « Ucan » (vue téléphone) sont installés.
- **Comptes.** Un administrateur, et un compte invité (`ucanpower`) sans droits d'administration :
  il voit les écrans, change les réglages du pilotage et lance les scénarios de la vue « Démo »
  (défauts simulés, remise à zéro), sans accès à la configuration.
- **Exposition.** Seul Caddy (HTTPS automatique) est ouvert sur internet. Le simulateur n'est
  joignable que sur le réseau interne. Bannissement d'adresse après 5 connexions refusées.

## Maison réelle (facultatif, privé)

Par défaut, la scène de l'accueil montre une maison générique. Pour montrer une vraie maison
(photos, image de l'UHome, thème, « parler à Ucan », barre masquée par Kiosk Mode) :
1. copier, depuis la configuration Home Assistant source, `dashboards/ucaness-mobile.yaml`,
   `www/ucaness/maison/`, `themes/ucaness.yaml`, `www/community/kiosk-mode/`,
   `packages/ucan_assist.yaml` et `custom_sentences/fr/ucan.yaml` dans un dossier ;
2. `python demo/importer_maison.py <ce dossier>` : écrit `demo/prive/` (vues Accueil et Énergie
   réelles, sans sécurité, caméras, volets, confort, borne ni appareils) ;
3. copier `demo/prive/` sur le serveur, puis `./preparer.sh`.

`demo/prive/` n'est jamais commité.

**Appareils figés.** Les vues Appareils et Pilotage montrent les appareils de la maison réelle
avec leur dernier état connu, figé : `python demo/figer_appareils.py <copie de home-assistant_v2.db>
<entités…>` écrit `demo/donnees/fige.json` (dernier état et 7 jours d'historique, lus dans une copie
de la base). Le simulateur republie ces états chaque minute ; aucun appareil n'existe derrière, les
boutons et commandes n'ont donc aucun effet. Le jeton qu'il utilise est créé par la mise en service
(`demo/donnees/jeton`, privé).

**Mesures réelles.** `demo/donnees/mesures.json` peut aussi être tiré d'une copie de la base
(statistiques à 5 min de la maison et des MPPT), sans jeton.

## Raccourci sur le téléphone

`https://<sous-domaine>/ucan` ouvre une page qui explique, selon le téléphone, comment ajouter
« Ucan » à l'écran d'accueil (iPhone : Safari → Partager → Sur l'écran d'accueil ; Android : bouton
« Installer l'application » ou menu de Chrome). L'icône ouvre la démonstration en plein écran, sans
barre du navigateur, sur le tableau de la langue du téléphone (français, chinois, sinon anglais ;
`?lang=fr|en|zh` à la fin de l'adresse force la langue). C'est l'adresse à envoyer aux personnes
invitées, avec les identifiants du compte invité.

- Fichiers : `app/` (page, manifeste, icônes), servis par Caddy sous `/ucan/` ; tout le reste va à
  Home Assistant. Icônes régénérées par `python demo/generer_icones_app.py`.
- L'application garde sa propre session : la personne se connecte une fois dans l'application.
- Textes anglais et chinois de la page à faire relire.

## Langues

Trois tableaux de bord : « Ucan » (français), « Ucan (EN) » et « Ucan（中文） ». Les cartes et
Home Assistant suivent la langue du profil ; le compte invité est réglé à la mise en service
(`DEMO_INVITE_LANGUE`, chinois par défaut) et peut la changer dans son profil. Les textes du
tableau de bord et les phrases du pilotage (justification de la recharge, journal) sont traduits
pour la démonstration : `ha/i18n/textes.yaml`, `ha/custom_templates/ucan_demo.jinja` et le journal
traduit de `ha/packages/demo_ucan.yaml`. Les tableaux anglais et chinois sont générés par
`ha/generer_tableaux.py` (lancé par `preparer.sh`) ; un texte français sans traduction y est
signalé. **Traductions à faire relire par un locuteur natif.**

## Contenu

| Fichier | Rôle |
|---|---|
| `simulateur/` | Simulateur d'UHome (Python, aiohttp) et son image Docker |
| `ha/configuration.yaml`, `ha/packages/demo_ucan.yaml` | Configuration de Home Assistant ; prévision solaire et scénarios fournis par le simulateur |
| `ha/dashboards/ucan-demo.yaml` | Tableau de bord (Accueil, Énergie, Ucan, Bilan, Démo) |
| `preparer.sh` | Assemble `config/` à partir du dépôt (intégration, packages, cartes) |
| `provisionner.py` | Mise en service : comptes, intégrations Ucan et Workday, valeurs de départ, 7 jours d'historique |
| `exporter_mesures.py` | Export des mesures à rejouer depuis un Home Assistant existant (lecture seule) |
| `docker-compose.yml`, `Caddyfile`, `env.exemple` | Déploiement |

`config/`, `donnees/` et `.env` restent sur le serveur : ils ne sont jamais commités.

## 1. Exporter les mesures (sur le réseau de la maison, de jour)

Lecture seule de l'historique ; rien n'est modifié dans Home Assistant.

1. Home Assistant source : profil → Sécurité → créer un jeton d'accès longue durée « export démo ».
2. Sur un ordinateur du même réseau (Python 3.9 ou plus) :
   ```
   python demo/exporter_mesures.py --url http://<adresse>:8123 --jeton <jeton> --jours 7 --sortie mesures.json
   ```
3. Supprimer le jeton dans Home Assistant.

Le fichier ne contient que trois séries de puissance au pas de 5 min, sans identifiant. Un multiple
de 7 jours garde l'alignement sur les jours de la semaine.

## 2. Serveur AWS (région Paris)

1. Lightsail → Créer une instance : région **Paris (eu-west-3)**, Linux, **Ubuntu 24.04 LTS**,
   offre avec **2 Go de mémoire** au moins.
2. Réseau de l'instance : attacher une **IP statique** ; pare-feu : ouvrir **80** et **443**,
   restreindre **22** (SSH) à votre adresse.
3. DNS : enregistrement **A** du sous-domaine choisi vers l'IP statique.

(Une instance EC2 équivalente convient aussi : même système, mêmes ports.)

## 3. Installation

En SSH sur le serveur :
```
curl -fsSL https://get.docker.com | sudo sh
sudo apt-get install -y python3-yaml git
sudo usermod -aG docker $USER && newgrp docker
git clone https://github.com/thomasmorey91-oss/ucaness-ha.git
cd ucaness-ha/demo
./preparer.sh
mkdir -p donnees && cp env.exemple .env && nano .env        # domaine et deux mots de passe
```
Copier `mesures.json` dans `demo/donnees/` (par exemple `scp mesures.json ubuntu@<ip>:ucaness-ha/demo/donnees/`).

```
docker compose up -d --build
docker compose run --rm --build provision
```
La mise en service affiche « Démonstration prête. ». Ouvrir `https://<sous-domaine>/ucan-demo/accueil`.

**Port 80 déjà pris sur le serveur** (port 443 libre) : ajouter `-f sans-port-80.yml` aux commandes
`docker compose` (`up`, `run`, `restart`, `logs`…), par exemple
`docker compose -f docker-compose.yml -f sans-port-80.yml up -d --build`. Caddy n'écoute alors que sur
443 et obtient le certificat par le défi TLS-ALPN ; il n'y a pas de redirection http → https.

## Installation en une commande (VPS Ubuntu, Hostinger ou autre)

1. Depuis votre ordinateur, déposer l'archive des éléments privés : `scp demo-ucan-prive.tar.gz root@<IP>:`
2. En SSH sur le serveur (ou terminal du navigateur de l'hébergeur) :
   ```
   curl -fsSL https://raw.githubusercontent.com/thomasmorey91-oss/ucaness-ha/main/demo/installer-vps.sh -o installer-vps.sh
   sudo bash installer-vps.sh [sous-domaine]
   ```
   Sans sous-domaine, l'adresse est `<IP-avec-tirets>.sslip.io`. Le script installe Docker, place le
   dépôt dans `/opt/ucan-demo`, extrait l'archive, crée les mots de passe (`.env`, root seulement),
   choisit `sans-port-80.yml` si le port 80 est pris, démarre et met en service, puis affiche
   l'adresse et les identifiants. Le relancer met la démo à jour.

## 4. Exploitation

| Besoin | Commande (dans `ucaness-ha/demo`) |
|---|---|
| Mettre à jour Ucan | `git pull && ./preparer.sh && docker compose restart homeassistant` |
| Remettre la démo à zéro | Vue « Démo » → « Remettre la démonstration à zéro » |
| Journal du simulateur | `docker compose logs -f simulateur` |
| Couper l'accès | `docker compose stop caddy` |
| Tout arrêter | `docker compose down` (les données restent dans `config/` et `donnees/`) |

## Limites

- Le simulateur suit un modèle simple (rendement constant, puissances plafonnées) ; il ne reproduit
  pas l'électronique de l'onduleur.
- Les écrans qui dépendent d'appareils (ballon, véhicule, prises) n'ont rien à montrer.
- La surveillance « ciel clair » n'a pas de météo : elle reste inactive.
