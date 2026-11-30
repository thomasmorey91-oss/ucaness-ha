#!/usr/bin/env bash
# Assemble la configuration du Home Assistant de démonstration à partir du dépôt.
# Usage : demo/preparer.sh [dossier de configuration]   (défaut : demo/config)
# Rejouable : met à jour l'intégration, les packages, le tableau de bord et les cartes
# sans toucher à .storage (comptes, historique).
set -euo pipefail

DEMO="$(cd "$(dirname "$0")" && pwd)"
DEPOT="$(dirname "$DEMO")"
CONFIG="${1:-$DEMO/config}"

mkdir -p "$CONFIG/packages" "$CONFIG/dashboards" "$CONFIG/custom_components" "$CONFIG/www"

cp "$DEMO/ha/configuration.yaml" "$CONFIG/configuration.yaml"
cp "$DEMO/ha/packages/"*.yaml "$CONFIG/packages/"
# Pilotage de nuit, tarif, alertes et conseils : les packages publics du dépôt, sans modification.
for p in jarvis_batterie jarvis_tarif jarvis_alertes ucan_conseils; do
  cp "$DEPOT/pilotage/packages/$p.yaml" "$CONFIG/packages/"
done
cp "$DEMO/ha/dashboards/"*.yaml "$CONFIG/dashboards/"
mkdir -p "$CONFIG/custom_templates"
cp "$DEMO/ha/custom_templates/"*.jinja "$CONFIG/custom_templates/"

rm -rf "$CONFIG/custom_components/ucaness" "$CONFIG/www/ucaness"
cp -r "$DEPOT/custom_components/ucaness" "$CONFIG/custom_components/ucaness"
find "$CONFIG/custom_components/ucaness" -name "__pycache__" -prune -exec rm -rf {} +
cp -r "$DEPOT/dashboard/www/ucaness" "$CONFIG/www/ucaness"

# Éléments privés (jamais commités), tirés de l'installation réelle :
#   demo/prive/dashboards/        remplacent les fichiers du tableau de bord (maison réelle, animations)
#   demo/prive/www/               copié dans config/www/ (photos de la maison, image de l'UHome)
#   demo/prive/packages/          packages en plus (phrases et réponses d'Ucan…)
#   demo/prive/custom_sentences/  phrases d'Assist
for d in dashboards www packages custom_sentences; do
  if [ -d "$DEMO/prive/$d" ]; then
    mkdir -p "$CONFIG/$d"
    cp -r "$DEMO/prive/$d/." "$CONFIG/$d/"
    echo "Éléments privés ajoutés : $d"
  fi
done

# Tableaux anglais et chinois, refaits depuis le tableau français (privé s'il y en a un).
# Les textes sans traduction sont listés (ils restent en français).
python3 "$DEMO/ha/generer_tableaux.py" "$CONFIG/dashboards" || echo "Attention : textes à traduire dans demo/ha/i18n/textes.yaml"

touch "$CONFIG/automations.yaml" "$CONFIG/scripts.yaml" "$CONFIG/scenes.yaml"
echo "Configuration prête dans $CONFIG"
