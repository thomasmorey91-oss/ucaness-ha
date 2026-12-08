"""Pose du pilotage par l'assistant (pose_pilotage.py) : plan, écriture, copies, annulation.

Sans Home Assistant : pytest -p no:homeassistant -p no:socket tests/test_pose_pilotage.py
"""
from __future__ import annotations

from pathlib import Path

import pytest

from custom_components.ucaness import pose_pilotage as pp

RACINE = Path(__file__).resolve().parent.parent
DEPOT = RACINE / "pilotage" / "packages"
H = "20261208-100000"

# configuration.yaml d'un Home Assistant neuf (Green, 2026).
NEUF = """# Loads default set of integrations. Do not remove.
default_config:

# Load frontend themes from the themes folder
frontend:
  themes: !include_dir_merge_named themes

automation: !include automations.yaml
script: !include scripts.yaml
scene: !include scenes.yaml
"""


@pytest.mark.parametrize("nom", pp.FICHIERS)
def test_copies_identiques_au_depot(nom):
    """Les packages livrés avec l'intégration sont ceux de pilotage/packages (tools/synchroniser_pilotage.py)."""
    assert (pp.SOURCE / nom).read_bytes() == (DEPOT / nom).read_bytes()


def test_configuration_neuve_completee():
    texte, raison = pp.completer_configuration(NEUF)
    assert raison == ""
    assert texte.startswith(NEUF)
    assert texte.endswith("\nhomeassistant:\n  packages: !include_dir_named packages\n")


def test_configuration_vide():
    texte, _ = pp.completer_configuration("")
    assert texte == "\nhomeassistant:\n  packages: !include_dir_named packages\n"


@pytest.mark.parametrize("ligne", [
    "  packages: !include_dir_named packages",
    "    packages: !include_dir_merge_named packages/   # commentaire",
    "  packages: !include_dir_named 'packages'",
])
def test_inclusion_deja_presente(ligne):
    texte = f"homeassistant:\n  name: Maison\n{ligne}\ndefault_config:\n"
    assert pp.completer_configuration(texte) == (texte, "")


def test_section_homeassistant_completee_avec_son_retrait():
    texte = "default_config:\nhomeassistant:\n    name: Maison\n    unit_system: metric\nfrontend:\n  themes: x\n"
    nouveau, _ = pp.completer_configuration(texte)
    assert nouveau == ("default_config:\nhomeassistant:\n    packages: !include_dir_named packages\n"
                       "    name: Maison\n    unit_system: metric\nfrontend:\n  themes: x\n")


@pytest.mark.parametrize(("texte", "raison"), [
    ("homeassistant:\n  packages: !include_dir_named mes_packages\n", "packages_ailleurs"),
    ("homeassistant:\n  packages:\n    a: !include a.yaml\n", "packages_ailleurs"),
    ("homeassistant: !include homeassistant.yaml\n", "homeassistant_inclus"),
])
def test_configuration_a_ne_pas_toucher(texte, raison):
    assert pp.completer_configuration(texte) == (None, raison)


def test_pose_sur_un_green_neuf(tmp_path):
    (tmp_path / "configuration.yaml").write_text(NEUF, encoding="utf-8")
    plan = pp.planifier(tmp_path)
    assert plan.statut == pp.A_POSER and plan.fichiers_a_ecrire == list(pp.FICHIERS) and plan.fichiers_remplaces == []

    r = pp.poser(tmp_path, H)
    assert r.statut == pp.A_POSER and r.ecrits == list(pp.FICHIERS) and r.configuration_modifiee
    for nom in pp.FICHIERS:
        assert (tmp_path / "packages" / nom).read_bytes() == (DEPOT / nom).read_bytes()
    assert pp.LIGNE in (tmp_path / "configuration.yaml").read_text(encoding="utf-8")
    assert (tmp_path / f"configuration.yaml.avant-ucaness-{H}").read_text(encoding="utf-8") == NEUF
    # Rejouée : plus rien à faire.
    assert pp.planifier(tmp_path).statut == pp.DEJA_POSE
    assert pp.poser(tmp_path, "20261208-110000").statut == pp.DEJA_POSE


def test_fichier_different_mis_de_cote(tmp_path):
    (tmp_path / "configuration.yaml").write_text(f"homeassistant:\n  {pp.LIGNE}\n", encoding="utf-8")
    (tmp_path / "packages").mkdir()
    ancien = tmp_path / "packages" / "jarvis_batterie.yaml"
    ancien.write_text("# version locale\n", encoding="utf-8")
    plan = pp.planifier(tmp_path)
    assert plan.fichiers_remplaces == ["jarvis_batterie.yaml"] and plan.configuration is None

    r = pp.poser(tmp_path, H)
    assert not r.configuration_modifiee
    copie = tmp_path / "packages" / f"jarvis_batterie.yaml.avant-ucaness-{H}"
    assert copie.read_text(encoding="utf-8") == "# version locale\n"
    # La copie ne se termine pas par .yaml : !include_dir_named ne la charge pas.
    assert not copie.name.endswith(".yaml")


def test_annuler_remet_tout_comme_avant(tmp_path):
    (tmp_path / "configuration.yaml").write_text(NEUF, encoding="utf-8")
    (tmp_path / "packages").mkdir()
    (tmp_path / "packages" / "jarvis_tarif.yaml").write_text("# local\n", encoding="utf-8")
    r = pp.poser(tmp_path, H)
    pp.annuler(r)
    assert (tmp_path / "configuration.yaml").read_text(encoding="utf-8") == NEUF
    assert (tmp_path / "packages" / "jarvis_tarif.yaml").read_text(encoding="utf-8") == "# local\n"
    assert not (tmp_path / "packages" / "jarvis_batterie.yaml").exists()
    assert not (tmp_path / "packages" / "jarvis_alertes.yaml").exists()


def test_configuration_a_modifier_rien_n_est_ecrit(tmp_path):
    (tmp_path / "configuration.yaml").write_text("homeassistant: !include ha.yaml\n", encoding="utf-8")
    r = pp.poser(tmp_path, H)
    assert r.statut == pp.CONFIGURATION_A_MODIFIER
    assert not (tmp_path / "packages").exists()
    assert sorted(p.name for p in tmp_path.iterdir()) == ["configuration.yaml"]
