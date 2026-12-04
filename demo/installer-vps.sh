#!/usr/bin/env bash
# Installation (ou mise à jour) de la démonstration Ucan sur un VPS Ubuntu, en une commande.
#
#   sudo bash installer-vps.sh [sous-domaine]
#
# - Sans sous-domaine : adresse gratuite <IP-avec-tirets>.sslip.io (aucun réglage DNS).
# - Éléments privés : déposer d'abord demo-ucan-prive.tar.gz dans le dossier de l'utilisateur
#   (ex. scp demo-ucan-prive.tar.gz root@<IP>:) ; sinon la démo montre la maison générique.
# - Mots de passe : créés au premier passage, enregistrés dans /opt/ucan-demo/demo/.env
#   et affichés à la fin. Rejouable : met à jour sans toucher aux comptes ni à l'historique.
# - Port 80 déjà pris : la démo n'utilise que 443 (sans-port-80.yml). Port 443 pris : arrêt.
set -euo pipefail

[ "$(id -u)" -eq 0 ] || { echo "À lancer avec sudo (ou en root)."; exit 1; }
DEPOT=https://github.com/thomasmorey91-oss/ucaness-ha.git
DIR=/opt/ucan-demo
ARCHIVE="${ARCHIVE:-$(eval echo "~${SUDO_USER:-root}")/demo-ucan-prive.tar.gz}"

IP="$(curl -fsS4 --max-time 10 https://api.ipify.org || hostname -I | awk '{print $1}')"
DOMAINE="${1:-$(echo "$IP" | tr . -).sslip.io}"
echo "== Adresse de la démonstration : https://$DOMAINE/ucan-demo/accueil"

echo "== Logiciels"
command -v docker >/dev/null || curl -fsSL https://get.docker.com | sh
apt-get install -y -qq python3-yaml git openssl >/dev/null

echo "== Dépôt"
if [ -d "$DIR/.git" ]; then git -C "$DIR" pull -q; else git clone -q "$DEPOT" "$DIR"; fi
cd "$DIR/demo"

if [ -f "$ARCHIVE" ]; then
  tar xzf "$ARCHIVE" -C .
  echo "Éléments privés extraits de $ARCHIVE"
elif [ ! -d prive ]; then
  echo "Attention : $ARCHIVE absent, la démo montrera la maison générique."
fi
mkdir -p donnees
./preparer.sh

echo "== Réglages"
if [ ! -f .env ]; then
  mdp() { openssl rand -base64 24 | tr -d '/+=' | cut -c1-20; }
  sed -e "s|^DOMAINE=.*|DOMAINE=$DOMAINE|" \
      -e "s|^DEMO_ADMIN_MDP=.*|DEMO_ADMIN_MDP=$(mdp)|" \
      -e "s|^DEMO_INVITE_MDP=.*|DEMO_INVITE_MDP=$(mdp)|" env.exemple > .env
  chmod 600 .env
else
  sed -i "s|^DOMAINE=.*|DOMAINE=$DOMAINE|" .env
fi

# Ports : vérifiés seulement tant que la démo ne tourne pas (sinon Caddy les occupe lui-même).
COMPOSE=(docker compose -f docker-compose.yml)
[ -f .ports ] && COMPOSE+=($(cat .ports))
if [ -z "$("${COMPOSE[@]}" ps -q caddy 2>/dev/null)" ]; then
  pris() { ss -ltnH "sport = :$1" | grep -q .; }
  if pris 443; then echo "Le port 443 est déjà utilisé sur ce serveur : arrêt."; ss -ltnp "sport = :443"; exit 1; fi
  if pris 80; then echo "-f sans-port-80.yml" > .ports; echo "Port 80 déjà pris : HTTPS seulement (443)."; else rm -f .ports; fi
  COMPOSE=(docker compose -f docker-compose.yml)
  [ -f .ports ] && COMPOSE+=($(cat .ports))
fi
if command -v ufw >/dev/null && ufw status | grep -q "Status: active"; then
  ufw allow 443/tcp >/dev/null
  [ -f .ports ] || ufw allow 80/tcp >/dev/null
fi

echo "== Démarrage"
"${COMPOSE[@]}" up -d --build
"${COMPOSE[@]}" run --rm provision

set -a; . ./.env; set +a
cat <<FIN

== Démonstration en ligne : https://$DOMAINE/ucan-demo/accueil
   (premier accès : le certificat HTTPS peut demander une minute)
   Administrateur : $DEMO_ADMIN_NOM / $DEMO_ADMIN_MDP
   Invité         : $DEMO_INVITE_NOM / $DEMO_INVITE_MDP
   Mots de passe conservés dans $DIR/demo/.env (lisible par root seulement).
   Mise à jour : relancer  sudo bash $DIR/demo/installer-vps.sh $DOMAINE
FIN
