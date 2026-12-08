"""Pose du pilotage sur le Home Assistant : packages copiés, configuration.yaml complété.

Python pur, sans Home Assistant : le module reçoit le dossier de configuration et y écrit les
packages de pilotage livrés avec l'intégration (dossier `packages_pilotage/`, copies exactes de
`pilotage/packages/` du dépôt). Appelé par l'étape « Pilotage installé » de l'assistant
(repairs.py), après confirmation de l'utilisateur.

Règles :
- rien n'est écrit tant que le plan n'est pas sûr : une section `homeassistant:` qui ne se
  complète pas sans risque (packages ailleurs, inclusion d'un autre fichier) arrête tout ;
- chaque fichier remplacé est d'abord copié (`<nom>.avant-ucaness-<horodatage>`, extension
  hors `.yaml` : Home Assistant ne le charge pas) ; `configuration.yaml` aussi ;
- `annuler()` remet tout comme avant si la vérification de la configuration échoue ;
- rien n'est envoyé à l'onduleur : les packages démarrent en mode simulation.
"""
from __future__ import annotations

import re
import shutil
from dataclasses import dataclass, field
from pathlib import Path

SOURCE = Path(__file__).resolve().parent / "packages_pilotage"
# Packages posés, dans l'ordre : tarif et alertes d'abord, le pilotage les lit.
FICHIERS = ("jarvis_tarif.yaml", "jarvis_alertes.yaml", "jarvis_batterie.yaml")
DOSSIER = "packages"
CONFIGURATION = "configuration.yaml"
LIGNE = f"packages: !include_dir_named {DOSSIER}"

# Statuts du plan et du résultat.
A_POSER = "a_poser"                          # au moins un fichier à écrire
DEJA_POSE = "deja_pose"                      # tout est déjà en place (redémarrage peut-être en attente)
CONFIGURATION_A_MODIFIER = "configuration_a_modifier"   # section homeassistant: à compléter à la main

_HA = re.compile(r"^homeassistant:[ \t]*(#.*)?$")
_HA_AUTRE = re.compile(r"^homeassistant:[ \t]*[^#\s]")           # homeassistant: !include …, valeur en ligne
_PACKAGES_ICI = re.compile(
    r"^[ \t]+packages:[ \t]*!include_dir_(merge_)?named[ \t]+[\"']?\.?/?" + DOSSIER + r"/?[\"']?[ \t]*(#.*)?$"
)
_PACKAGES = re.compile(r"^[ \t]+packages:")


@dataclass
class Plan:
    statut: str
    fichiers_a_ecrire: list[str] = field(default_factory=list)      # absents ou différents
    fichiers_remplaces: list[str] = field(default_factory=list)     # présents et différents
    configuration: str | None = None        # nouveau texte de configuration.yaml, None = inchangé
    raison: str = ""


@dataclass
class Resultat:
    statut: str
    ecrits: list[str] = field(default_factory=list)
    configuration_modifiee: bool = False
    # (fichier posé ou modifié, copie d'origine ou None s'il n'existait pas) : pour annuler().
    retours: list[tuple[str, str | None]] = field(default_factory=list)


def completer_configuration(texte: str) -> tuple[str | None, str]:
    """Nouveau texte de configuration.yaml, ou (None, raison) s'il ne faut pas y toucher.

    Rend (texte inchangé, "") si l'inclusion des packages est déjà là.
    """
    lignes = texte.splitlines()
    if any(_PACKAGES_ICI.match(l) for l in lignes):
        return texte, ""
    if any(_HA_AUTRE.match(l) for l in lignes):
        return None, "homeassistant_inclus"
    debut = next((i for i, l in enumerate(lignes) if _HA.match(l)), None)
    if debut is None:
        fin = "" if texte.endswith("\n") or not texte else "\n"
        return f"{texte}{fin}\nhomeassistant:\n  {LIGNE}\n", ""
    # Bloc homeassistant: existant : les lignes indentées qui suivent.
    bloc_fin = debut + 1
    retrait = None
    while bloc_fin < len(lignes) and (not lignes[bloc_fin].strip() or lignes[bloc_fin][:1] in (" ", "\t")):
        ligne = lignes[bloc_fin]
        if ligne.strip() and not ligne.lstrip().startswith("#"):
            if _PACKAGES.match(ligne):
                return None, "packages_ailleurs"
            if retrait is None:
                retrait = ligne[: len(ligne) - len(ligne.lstrip())]
        bloc_fin += 1
    nouveau = lignes[: debut + 1] + [f"{retrait or '  '}{LIGNE}"] + lignes[debut + 1:]
    return "\n".join(nouveau) + ("\n" if texte.endswith("\n") else ""), ""


def planifier(config_dir: str | Path, source: str | Path = SOURCE) -> Plan:
    """Ce qu'il faudrait écrire, sans rien écrire."""
    config_dir, source = Path(config_dir), Path(source)
    chemin_conf = config_dir / CONFIGURATION
    texte = chemin_conf.read_text(encoding="utf-8") if chemin_conf.exists() else ""
    nouveau, raison = completer_configuration(texte)
    if nouveau is None:
        return Plan(CONFIGURATION_A_MODIFIER, raison=raison)
    a_ecrire, remplaces = [], []
    for nom in FICHIERS:
        cible = config_dir / DOSSIER / nom
        contenu = (source / nom).read_bytes()
        if not cible.exists():
            a_ecrire.append(nom)
        elif cible.read_bytes() != contenu:
            a_ecrire.append(nom)
            remplaces.append(nom)
    modifiee = nouveau if nouveau != texte else None
    statut = A_POSER if a_ecrire or modifiee is not None else DEJA_POSE
    return Plan(statut, a_ecrire, remplaces, modifiee)


def poser(config_dir: str | Path, horodatage: str, source: str | Path = SOURCE) -> Resultat:
    """Écrit les packages et complète configuration.yaml. `horodatage` : AAAAMMJJ-HHMMSS."""
    config_dir, source = Path(config_dir), Path(source)
    plan = planifier(config_dir, source)
    if plan.statut != A_POSER:
        return Resultat(plan.statut)
    resultat = Resultat(A_POSER)
    try:
        (config_dir / DOSSIER).mkdir(exist_ok=True)
        for nom in plan.fichiers_a_ecrire:
            cible = config_dir / DOSSIER / nom
            resultat.retours.append((str(cible), _mettre_de_cote(cible, horodatage)))
            shutil.copyfile(source / nom, cible)
            resultat.ecrits.append(nom)
        if plan.configuration is not None:
            cible = config_dir / CONFIGURATION
            copie = _mettre_de_cote(cible, horodatage)
            resultat.retours.append((str(cible), copie))
            cible.write_text(plan.configuration, encoding="utf-8")
            resultat.configuration_modifiee = True
    except OSError:
        annuler(resultat)
        raise
    return resultat


def annuler(resultat: Resultat) -> None:
    """Remet chaque fichier touché comme avant la pose (ordre inverse)."""
    for cible, copie in reversed(resultat.retours):
        chemin = Path(cible)
        if copie is None:
            chemin.unlink(missing_ok=True)
        else:
            shutil.copyfile(copie, chemin)
    resultat.retours.clear()


def _mettre_de_cote(cible: Path, horodatage: str) -> str | None:
    """Copie du fichier existant à côté de lui ; None s'il n'existait pas."""
    if not cible.exists():
        return None
    copie = cible.with_name(f"{cible.name}.avant-ucaness-{horodatage}")
    shutil.copyfile(cible, copie)
    return str(copie)
