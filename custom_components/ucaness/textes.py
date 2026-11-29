"""Textes produits par l'intégration (motifs de décision, conseils, noms de fonctions), traduisibles.

Python pur. Un texte est un code et ses valeurs : `t("r_surplus_ok", dispo=1240, besoin=700, priorite=1)`.
Il se comporte comme la chaîne française (journal, tests, Ucan) et garde son code (`.code`) pour que les
cartes et les écrans le traduisent dans la langue de l'utilisateur. Catalogue : donnees/textes.json,
sept langues, mêmes clés et mêmes paramètres partout (tests/test_textes.py) ; les cartes en ont une
copie sous le préfixe « t_ » (dashboard/tests/test_traductions_cartes.py vérifie qu'elle est identique).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

FICHIER = Path(__file__).parent / "donnees" / "textes.json"
LANGUES = ("fr", "en", "de", "es", "it", "pt", "zh-Hans")
REFERENCE = "fr"
_CATALOGUE: dict[str, dict[str, str]] | None = None


def catalogue() -> dict[str, dict[str, str]]:
    global _CATALOGUE
    if _CATALOGUE is None:
        _CATALOGUE = json.loads(FICHIER.read_text(encoding="utf-8"))
    return _CATALOGUE


def langue(code: str | None) -> str:
    """Langue du catalogue la plus proche (« fr-FR » → « fr », « zh-Hant » → « zh-Hans », sinon anglais)."""
    if not code:
        return REFERENCE
    if code in LANGUES:
        return code
    base = code.split("-")[0].lower()
    if base == "zh":
        return "zh-Hans"
    return base if base in LANGUES else "en"


VIRGULE = ("fr", "de", "es", "it", "pt")


def _format(valeur: Any, lang: str = REFERENCE) -> str:
    """Nombres : entiers tels quels, décimaux à une décimale au plus (virgule en français…)."""
    if isinstance(valeur, bool) or not isinstance(valeur, (int, float)):
        return str(valeur)
    if isinstance(valeur, float):
        texte = f"{valeur:.0f}" if abs(valeur) >= 100 or valeur == int(valeur) else f"{valeur:.1f}".rstrip("0").rstrip(".")
    else:
        texte = str(valeur)
    return texte.replace(".", ",") if langue(lang) in VIRGULE else texte


def formater(cle: str, params: dict[str, Any], lang: str = REFERENCE) -> str:
    cat = catalogue()
    lg = langue(lang)
    modele = cat.get(lg, {}).get(cle) or cat[REFERENCE][cle]
    return modele.format(**{k: _format(v, lg) for k, v in params.items()})


class Texte(str):
    """Chaîne française qui garde son code et ses valeurs."""

    cle: str
    params: dict[str, Any]

    def __new__(cls, cle: str, **params: Any) -> "Texte":
        obj = super().__new__(cls, formater(cle, params))
        obj.cle = cle
        obj.params = params
        return obj

    def __getnewargs_ex__(self) -> tuple[tuple[str], dict[str, Any]]:
        """Copie et sérialisation (copy, pickle) : recréé depuis son code, pas depuis le texte."""
        return (self.cle,), dict(self.params)

    @property
    def code(self) -> dict[str, Any]:
        """Pour les cartes : nombres laissés en nombres (formatés dans la langue de l'écran)."""
        return {"cle": self.cle, "params": {k: (round(v, 1) if isinstance(v, float) else v) for k, v in self.params.items()}}

    def en(self, lang: str) -> str:
        return formater(self.cle, self.params, lang)


def t(cle: str, **params: Any) -> Texte:
    return Texte(cle, **params)


def rendre(texte: Any, lang: str) -> str:
    """Texte dans la langue demandée ; une chaîne ordinaire est rendue telle quelle."""
    return texte.en(lang) if isinstance(texte, Texte) else str(texte)


def code(texte: Any) -> dict[str, Any] | None:
    return texte.code if isinstance(texte, Texte) else None


def simple(texte: Any) -> str | None:
    """Chaîne ordinaire (attributs d'entité, journal) : le code se publie à part, avec code()."""
    return None if texte is None else str.__str__(texte)
