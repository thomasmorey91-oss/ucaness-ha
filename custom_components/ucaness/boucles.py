"""Électricité partagée : opérations d'autoconsommation collective publiées par les plateformes (Python pur).

Aucune saisie manuelle : Ucan n'affiche que ce que les plateformes publient par API, au format décrit dans
docs/boucles-contrat-api.md (« contrat d'API Ucan ») :

    GET {adresse}/ucan/v1/operations?code_insee=34095&rayon_km=20
    → {"plateforme", "mis_a_jour", "operations": [ {id, nom, commune, etat, recrute_particuliers,
       adhesion_url, pmo, mis_a_jour, ...} ]}

Ce module valide les réponses, fusionne les plateformes (une opération présente sur deux plateformes
n'apparaît qu'une fois), calcule la distance au foyer et l'état du recrutement affiché :
- « oui » : la plateforme dit qu'elle recrute et l'a vérifié il y a moins de 90 jours ;
- « a_confirmer » : recrutement annoncé sans date, trop ancien, ou état « inconnu » ;
- « non » : la plateforme dit qu'elle ne recrute pas.
Seul « oui » passe le filtre « Recrute des particuliers ». L'éligibilité reste toujours à vérifier auprès
de la personne morale organisatrice (PMO) : le critère légal porte sur la distance entre participants.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from math import asin, cos, radians, sin, sqrt
from typing import Any, Iterable

RECRUTEMENT_VALIDE_JOURS = 90
RAYONS_KM = (2, 10, 20)
ETATS = ("en_projet", "en_service", "complete", "terminee")
RECRUTE_OUI, RECRUTE_A_CONFIRMER, RECRUTE_NON = "oui", "a_confirmer", "non"
OBLIGATOIRES = ("id", "nom", "commune", "etat", "recrute_particuliers", "adhesion_url", "pmo", "mis_a_jour")


@dataclass
class Operation:
    plateforme: str
    id: str
    nom: str
    commune_nom: str
    code_insee: str
    etat: str
    recrute: str                       # oui | non | inconnu (tel que publié)
    adhesion_url: str
    pmo: dict[str, Any]
    mis_a_jour: str
    id_gestionnaire: str | None = None
    position: tuple[float, float] | None = None
    perimetre_km: int | None = None
    recrutement_verifie_le: str | None = None
    tarif: dict[str, Any] | None = None
    production: dict[str, Any] | None = None
    preuves: list[dict[str, Any]] = field(default_factory=list)
    sources: list[str] = field(default_factory=list)   # plateformes qui la publient

    @property
    def cle(self) -> str:
        """Identifiant de fusion : celui du gestionnaire de réseau s'il est connu, sinon plateforme + id."""
        return f"gestionnaire:{self.id_gestionnaire}" if self.id_gestionnaire else f"{self.plateforme}:{self.id}"


def _texte(v: Any) -> str | None:
    return v.strip() if isinstance(v, str) and v.strip() else None


def _url(v: Any) -> str | None:
    t = _texte(v)
    return t if t and t.startswith("https://") else None


def lire_operation(plateforme: str, brut: Any) -> Operation | None:
    """Une opération de la réponse, ou None si un champ obligatoire manque ou est invalide."""
    if not isinstance(brut, dict) or any(k not in brut for k in OBLIGATOIRES):
        return None
    commune = brut.get("commune") or {}
    pmo = brut.get("pmo") or {}
    nom, ident, adhesion = _texte(brut.get("nom")), _texte(str(brut.get("id") or "")), _url(brut.get("adhesion_url"))
    insee = _texte(commune.get("code_insee")) if isinstance(commune, dict) else None
    if not (nom and ident and adhesion and insee and isinstance(pmo, dict) and _texte(pmo.get("nom"))):
        return None
    if brut.get("etat") not in ETATS or brut.get("recrute_particuliers") not in ("oui", "non", "inconnu"):
        return None
    position = None
    pos = brut.get("position")
    if isinstance(pos, dict) and isinstance(pos.get("lat"), (int, float)) and isinstance(pos.get("lon"), (int, float)):
        position = (float(pos["lat"]), float(pos["lon"]))
    tarif = brut.get("tarif") if isinstance(brut.get("tarif"), dict) else None
    if tarif and not isinstance(tarif.get("prix_kwh_ttc"), (int, float)):
        tarif = None
    return Operation(
        plateforme=plateforme, id=ident, nom=nom, commune_nom=_texte(commune.get("nom")) or insee, code_insee=insee,
        etat=brut["etat"], recrute=brut["recrute_particuliers"], adhesion_url=adhesion,
        # Personne morale seulement : on ne garde que ces champs (aucun nom de personne physique).
        pmo={k: pmo[k] for k in ("nom", "siren", "rna", "site") if _texte(str(pmo.get(k) or ""))},
        mis_a_jour=str(brut["mis_a_jour"]), id_gestionnaire=_texte(brut.get("id_gestionnaire")),
        position=position,
        perimetre_km=brut.get("perimetre_km") if brut.get("perimetre_km") in RAYONS_KM else None,
        recrutement_verifie_le=_texte(brut.get("recrutement_verifie_le")), tarif=tarif,
        production=brut.get("production") if isinstance(brut.get("production"), dict) else None,
        preuves=[p for p in brut.get("preuves") or [] if isinstance(p, dict) and _url(p.get("url"))],
        sources=[plateforme],
    )


def lire_reponse(plateforme: str, reponse: Any) -> tuple[list[Operation], int]:
    """(opérations valides, nombre d'opérations écartées) d'une réponse de plateforme."""
    if not isinstance(reponse, dict) or not isinstance(reponse.get("operations"), list):
        raise ValueError("format")
    ops, ecartees = [], 0
    for brut in reponse["operations"]:
        op = lire_operation(plateforme, brut)
        if op is None:
            ecartees += 1
        else:
            ops.append(op)
    return ops, ecartees


def fusionner(listes: Iterable[list[Operation]]) -> list[Operation]:
    """Une opération par identifiant de fusion ; la fiche la plus récente l'emporte, les sources s'additionnent."""
    par_cle: dict[str, Operation] = {}
    for ops in listes:
        for op in ops:
            deja = par_cle.get(op.cle)
            if deja is None:
                par_cle[op.cle] = op
                continue
            sources = sorted(set(deja.sources) | set(op.sources))
            garde = op if op.mis_a_jour > deja.mis_a_jour else deja
            garde.sources = sources
            garde.tarif = garde.tarif or (deja.tarif if garde is op else op.tarif)
            par_cle[op.cle] = garde
    return list(par_cle.values())


def distance_km(a: tuple[float, float], b: tuple[float, float]) -> float:
    lat1, lon1, lat2, lon2 = map(radians, (a[0], a[1], b[0], b[1]))
    h = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2
    return 2 * 6371.0 * asin(sqrt(h))


def recrutement(op: Operation, aujourd_hui: date) -> str:
    if op.recrute == "non":
        return RECRUTE_NON
    if op.recrute == "oui" and op.recrutement_verifie_le:
        try:
            verifie = date.fromisoformat(op.recrutement_verifie_le[:10])
        except ValueError:
            return RECRUTE_A_CONFIRMER
        if (aujourd_hui - verifie).days <= RECRUTEMENT_VALIDE_JOURS:
            return RECRUTE_OUI
    return RECRUTE_A_CONFIRMER


def rechercher(operations: Iterable[Operation], code_insee: str, centre: tuple[float, float] | None,
               rayon_km: int, recrute_seulement: bool, aujourd_hui: date,
               prix_hp: float | None = None) -> list[dict[str, Any]]:
    """Fiches à afficher, triées par distance. Une opération sans position n'est retenue que dans la commune."""
    out = []
    for op in operations:
        dist = distance_km(centre, op.position) if centre and op.position else None
        if dist is None and op.code_insee != code_insee:
            continue
        if dist is not None and dist > rayon_km:
            continue
        if op.etat == "terminee":
            continue
        statut = recrutement(op, aujourd_hui)
        if recrute_seulement and statut != RECRUTE_OUI:
            continue
        tarif = None
        if op.tarif:
            tarif = {k: op.tarif.get(k) for k in ("prix_kwh_ttc", "abonnement_eur_an", "conditions_url", "mis_a_jour")}
            if isinstance(prix_hp, (int, float)) and prix_hp > 0:
                tarif["ecart_hp_pct"] = round((op.tarif["prix_kwh_ttc"] - prix_hp) / prix_hp * 100)
        out.append({
            "id": op.cle, "nom": op.nom, "commune": op.commune_nom, "code_insee": op.code_insee,
            "position": list(op.position) if op.position else None,
            "distance_km": round(dist, 1) if dist is not None else None, "perimetre_km": op.perimetre_km,
            "etat": op.etat, "recrutement": statut, "recrutement_verifie_le": op.recrutement_verifie_le,
            "tarif": tarif, "production": op.production, "pmo": op.pmo, "adhesion_url": op.adhesion_url,
            "sources": op.sources, "preuves": op.preuves, "mis_a_jour": op.mis_a_jour,
        })
    out.sort(key=lambda f: (f["distance_km"] is None, f["distance_km"] or 0, f["nom"]))
    return out


