#!/usr/bin/env bash
# Assemble la configuration du Home Assistant de démonstration à partir du dépôt.
# Usage : demo/preparer.sh [dossier de configuration]   (défaut : demo/config)
# Rejouable : met à jour l'intégration, les packages, le tableau de bord et les cartes
# sans toucher à .storage (comptes, historique).
set -euo pipefail

DEMO="$(cd "$(dirname "$0")" && pwd)"
DEPOT="$(dirname "$DEMO")"
CONFIG="${1:-$DEMO/config}"

mkdir -p "$CONFIG/packages" "$CONFIG/themes" "$CONFIG/dashboards" "$CONFIG/custom_components" "$CONFIG/www"

cp "$DEMO/ha/configuration.yaml" "$CONFIG/configuration.yaml"
cp "$DEMO/ha/packages/"*.yaml "$CONFIG/packages/"
# Pilotage de nuit, tarif, alertes, conseils et secours (mode alerte avant une coupure) : les packages
# publics du dépôt, sans modification.
for p in jarvis_batterie jarvis_tarif jarvis_alertes ucan_conseils jarvis_secours; do
  cp "$DEPOT/pilotage/packages/$p.yaml" "$CONFIG/packages/"
done
cp "$DEMO/ha/dashboards/"*.yaml "$CONFIG/dashboards/"
mkdir -p "$CONFIG/custom_templates"
cp "$DEMO/ha/custom_templates/"*.jinja "$CONFIG/custom_templates/"

rm -rf "$CONFIG/custom_components/ucaness" "$CONFIG/www/ucaness"
cp -r "$DEPOT/custom_components/ucaness" "$CONFIG/custom_components/ucaness"
find "$CONFIG/custom_components/ucaness" -name "__pycache__" -prune -exec rm -rf {} +
cp -r "$DEPOT/dashboard/www/ucaness" "$CONFIG/www/ucaness"
cp "$DEPOT/dashboard/themes/"*.yaml "$CONFIG/themes/"

# Éléments privés (jamais commités), tirés de l'installation réelle :
#   demo/prive/dashboards/        remplacent les fichiers du tableau de bord (maison réelle, animations)
#   demo/prive/www/               copié dans config/www/ (photos de la maison, image de l'UHome)
#   demo/prive/themes/            thème de l'installation réelle
#   demo/prive/packages/          packages en plus (phrases et réponses d'Ucan…)
#   demo/prive/custom_sentences/  phrases d'Assist
for d in dashboards www themes packages custom_sentences; do
  if [ -d "$DEMO/prive/$d" ]; then
    mkdir -p "$CONFIG/$d"
    cp -r "$DEMO/prive/$d/." "$CONFIG/$d/"
    echo "Éléments privés ajoutés : $d"
  fi
done

# Ressources du tableau de bord : les cartes Ucan (version = date du fichier, pour vider les caches),
# et Kiosk Mode s'il a été fourni (barre de Home Assistant masquée sur téléphone).
VERSION="$(date -r "$CONFIG/www/ucaness/ucaness-cards.js" +%Y%m%d%H%M)"
{
  echo "- url: /local/ucaness/ucaness-cards.js?v=$VERSION"
  echo "  type: module"
  if [ -f "$CONFIG/www/community/kiosk-mode/kiosk-mode.js" ]; then
    echo "- url: /local/community/kiosk-mode/kiosk-mode.js"
    echo "  type: module"
  fi
} > "$CONFIG/ressources.yaml"

# Tableaux anglais et chinois, refaits depuis le tableau français (privé s'il y en a un).
# Les textes sans traduction sont listés (ils restent en français).
python3 "$DEMO/ha/generer_tableaux.py" "$CONFIG/dashboards" || echo "Attention : textes à traduire dans demo/ha/i18n/textes.yaml"

# Compte invité : interface de Home Assistant masquée à toutes les largeurs (barre latérale et
# onglets) ; la navigation passe par l'application. L'administrateur garde tout.
for f in "$CONFIG"/dashboards/ucan-demo*.yaml; do
  grep -q "^kiosk_mode:" "$f" && ! grep -q "non_admin_settings:" "$f" && \
    sed -i 's/^kiosk_mode:$/kiosk_mode:\n  non_admin_settings:\n    hide_header: true\n    hide_sidebar: true/' "$f"
done

touch "$CONFIG/automations.yaml" "$CONFIG/scripts.yaml" "$CONFIG/scenes.yaml"
echo "Configuration prête dans $CONFIG"
