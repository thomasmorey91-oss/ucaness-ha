#!/usr/bin/env bash
# Installation (ou mise à jour) de la démonstration Ucan sur un VPS Ubuntu, en une commande.
#
#   sudo bash installer-vps.sh [sous-domaine]
#   INVITE_LANGUE=en bash installer-vps.sh     (langue du compte invité : fr, en ou zh-Hans)
#
# - Sans sous-domaine : adresse gratuite <IP-avec-tirets>.sslip.io (aucun réglage DNS).
# - Éléments privés : déposer d'abord demo-ucan-prive.tar.gz dans le dossier de l'utilisateur
#   (ex. scp demo-ucan-prive.tar.gz root@<IP>:) ; sinon la démo montre la maison générique.
# - Mots de passe : créés au premier passage, enregistrés dans /opt/ucan-demo/demo/.env
#   et affichés à la fin. Rejouable : met à jour sans toucher aux comptes ni à l'historique.
# - Port 80 déjà pris : la démo n'utilise que 443 (sans-port-80.yml).
# - Port 443 pris par nginx : la démo passe derrière lui (derriere-proxy.yml). Un site
#   « ucan-demo » est ajouté à nginx (sites-available + lien dans sites-enabled), vérifié par
#   nginx -t avant rechargement (retiré si refusé), puis son certificat demandé à certbot.
#   Les autres sites de nginx ne sont pas modifiés. 443 pris par autre chose : arrêt.
set -euo pipefail

[ "$(id -u)" -eq 0 ] || { echo "À lancer avec sudo (ou en root)."; exit 1; }
DEPOT=https://github.com/thomasmorey91-oss/ucaness-ha.git
DIR=/opt/ucan-demo
ARCHIVE="${ARCHIVE:-$(eval echo "~${SUDO_USER:-root}")/demo-ucan-prive.tar.gz}"

IP="$(curl -fsS4 --max-time 10 https://api.ipify.org || hostname -I | awk '{print $1}')"
DOMAINE="${1:-$(echo "$IP" | tr . -).sslip.io}"
# Adresse sans « http:// » ni « https:// » (une ancienne version affichait « http://… » dans la commande de mise à jour).
DOMAINE="${DOMAINE#http://}"; DOMAINE="${DOMAINE#https://}"; DOMAINE="${DOMAINE%%/*}"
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
fi
# Langue du compte invité (fr, en, zh-Hans) : INVITE_LANGUE=en bash installer-vps.sh
if [ -n "${INVITE_LANGUE:-}" ]; then
  sed -i "s|^DEMO_INVITE_LANGUE=.*|DEMO_INVITE_LANGUE=$INVITE_LANGUE|" .env
  grep -q "^DEMO_INVITE_LANGUE=" .env || echo "DEMO_INVITE_LANGUE=$INVITE_LANGUE" >> .env
fi

# Ports : vérifiés seulement tant que la démo ne tourne pas (sinon Caddy les occupe lui-même).
COMPOSE=(docker compose -f docker-compose.yml)
[ -f .ports ] && COMPOSE+=($(cat .ports))
if [ -z "$("${COMPOSE[@]}" ps -q caddy 2>/dev/null)" ]; then
  pris() { ss -ltnH "sport = :$1" | grep -q .; }
  if pris 443; then
    if ss -ltnpH "sport = :443" | grep -q '"nginx"'; then
      echo "-f derriere-proxy.yml" > .ports; echo "Port 443 pris par nginx : la démo passe derrière lui."
    else
      echo "Le port 443 est déjà utilisé sur ce serveur (pas par nginx) : arrêt."; ss -ltnp "sport = :443"; exit 1
    fi
  elif pris 80; then echo "-f sans-port-80.yml" > .ports; echo "Port 80 déjà pris : HTTPS seulement (443)."
  else rm -f .ports; fi
  COMPOSE=(docker compose -f docker-compose.yml)
  [ -f .ports ] && COMPOSE+=($(cat .ports))
fi
NGINX=0; grep -q derriere-proxy .ports 2>/dev/null && NGINX=1
# Caddy sert en HTTP derrière nginx (nginx porte le certificat), en HTTPS sinon.
if [ "$NGINX" = 1 ]; then sed -i "s|^DOMAINE=.*|DOMAINE=http://$DOMAINE|" .env
else sed -i "s|^DOMAINE=.*|DOMAINE=$DOMAINE|" .env; fi

if [ "$NGINX" = 0 ] && command -v ufw >/dev/null && ufw status | grep -q "Status: active"; then
  ufw allow 443/tcp >/dev/null
  [ -f .ports ] || ufw allow 80/tcp >/dev/null
fi

echo "== Démarrage"
DEJA=$("${COMPOSE[@]}" ps -q homeassistant 2>/dev/null || true)
"${COMPOSE[@]}" up -d --build
# Mise à jour : la configuration vient d'être recopiée (intégration, packages, tableaux de bord) ;
# Home Assistant ne la relit qu'au redémarrage.
# Le simulateur relit aussi au démarrage les mesures et les appareils figés (donnees/).
if [ -n "$DEJA" ]; then echo "Redémarrage de Home Assistant et du simulateur (mise à jour)"; "${COMPOSE[@]}" restart homeassistant simulateur; fi
# --build : l'outil de mise en service (profil « outils ») n'est pas reconstruit par « up --build ».
"${COMPOSE[@]}" run --rm --build provision

if [ "$NGINX" = 1 ]; then
  echo "== Site nginx de la démonstration"
  SITE=/etc/nginx/sites-available/ucan-demo
  LIEN=/etc/nginx/sites-enabled/ucan-demo
  if [ ! -f "$SITE" ]; then
    cat > "$SITE" <<NGX
# Démonstration Ucan (installer-vps.sh) : transmis à Caddy, 127.0.0.1:8124.
server {
    listen 80;
    listen [::]:80;
    server_name $DOMAINE;
    client_max_body_size 20m;
    location / {
        proxy_pass http://127.0.0.1:8124;
        proxy_http_version 1.1;
        proxy_set_header Host \$host;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_set_header Upgrade \$http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_read_timeout 1h;
    }
}
NGX
    ln -sf "$SITE" "$LIEN"
    if ! nginx -t; then
      rm -f "$LIEN" "$SITE"; echo "Configuration nginx refusée : site retiré, rien d'autre n'a changé."; exit 1
    fi
    systemctl reload nginx
  fi
  command -v certbot >/dev/null || apt-get install -y -qq certbot python3-certbot-nginx >/dev/null
  certbot --nginx -d "$DOMAINE" --non-interactive --agree-tos --register-unsafely-without-email --redirect
fi

ADRESSE="$DOMAINE"   # .env garde « http://… » derrière nginx : pas pour l'affichage
set -a; . ./.env; set +a
cat <<FIN

== Démonstration en ligne : https://$ADRESSE/ucan-demo/accueil
   (premier accès : le certificat HTTPS peut demander une minute)
   Administrateur : $DEMO_ADMIN_NOM / $DEMO_ADMIN_MDP
   Invité         : $DEMO_INVITE_NOM / $DEMO_INVITE_MDP
   Mots de passe conservés dans $DIR/demo/.env (lisible par root seulement).
   Mise à jour : relancer  sudo bash $DIR/demo/installer-vps.sh $ADRESSE
FIN
