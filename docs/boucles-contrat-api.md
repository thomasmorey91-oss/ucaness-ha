# Contrat d'API Ucan pour les plateformes d'autoconsommation collective

Version 1 du 30/11/2026. Ucan (intégration Home Assistant) affiche à un foyer les opérations
d'autoconsommation collective proches de chez lui, telles que les plateformes les publient. Aucune liste
n'est tenue à la main : une plateforme qui expose ce format est branchée par son nom, son adresse et,
si elle le souhaite, une clé d'API (options de l'intégration, « Configurer l'électricité partagée »).

## Requête

```
GET {adresse de la plateforme}/ucan/v1/operations?code_insee=34095&rayon_km=20
Accept: application/json
Authorization: Bearer {clé}        (facultatif)
```

| Paramètre | Obligatoire | Contenu |
| --- | --- | --- |
| `code_insee` | oui | Commune du foyer (code officiel géographique de l'Insee) |
| `rayon_km` | non | 2, 10 ou 20 (20 par défaut) : distance au centre de la commune |
| `recrute_particuliers` | non | `true` : seulement les opérations ouvertes aux particuliers |

Aucune donnée personnelle n'est envoyée : ni nom, ni adresse, ni point de livraison du foyer.

## Réponse

```json
{"plateforme": "Nom de la plateforme", "mis_a_jour": "2026-12-01T08:00:00+01:00", "operations": [ ... ]}
```

Champs d'une opération (obligatoires en gras) :

| Champ | Contenu |
| --- | --- |
| **id** | Identifiant stable de l'opération chez la plateforme |
| id_gestionnaire | Identifiant de l'opération chez le gestionnaire de réseau, s'il est connu (évite les doublons entre plateformes) |
| **nom** | Nom public |
| **commune** | `{nom, code_insee}` du site de production principal |
| position | `{lat, lon}` approximatifs, arrondis à 0,01° |
| perimetre_km | 2, 10 ou 20 |
| **etat** | `en_projet`, `en_service`, `complete` ou `terminee` |
| **recrute_particuliers** | `oui`, `non` ou `inconnu` |
| recrutement_verifie_le | Date de la dernière vérification (au-delà de 90 jours, Ucan affiche « À confirmer ») |
| tarif | `{prix_kwh_ttc, abonnement_eur_an, conditions_url, mis_a_jour}` ; absent : « Tarif à demander » |
| production | `{filiere, puissance_kwc}` |
| **adhesion_url** | Page d'adhésion publique (https) |
| **pmo** | `{nom, siren, rna, site}` : personne morale seulement, aucun nom de personne physique |
| preuves | `[{url, type, date_document, date_controle}]` |
| **mis_a_jour** | Date de la dernière modification |

Une opération à laquelle il manque un champ obligatoire est écartée (le nombre d'opérations écartées est
indiqué à l'utilisateur).

## Règles côté Ucan

- Au plus une requête par commune et par jour ; la dernière réponse est gardée 24 h et réutilisée, avec
  sa date, si la plateforme ne répond pas (délai : 8 s).
- Une opération présente sur plusieurs plateformes n'apparaît qu'une fois (identifiant du gestionnaire).
- Chaque fiche cite sa plateforme et sa date ; l'éligibilité est toujours à vérifier auprès de
  l'organisateur (le critère réglementaire porte sur la distance entre participants).
- L'adhésion se fait sur la plateforme : Ucan ouvre `adhesion_url`, rien de plus.
- Licence : réutilisation autorisée par la plateforme, attribution « Source : nom de la plateforme ».
