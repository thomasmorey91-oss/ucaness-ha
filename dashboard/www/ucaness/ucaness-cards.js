/*
 * UCANESS HOME ASSISTANT : cartes Lovelace dans le style du portail UCANESS.
 * Un seul fichier, sans dépendance ni compilation. Licence MIT (voir LICENSE du dépôt).
 *
 * Cartes fournies :
 *   custom:ucaness-layout-card  en-tête + colonnes (300 px | reste | 300 px), une seule colonne sur téléphone
 *   custom:ucaness-header-card  bandeau titre, onglets, heure, liaison, alertes
 *   custom:ucaness-panel-card   panneau titré (losange, barres orange et cyan), carrousel ou onglets facultatifs,
 *                               réduit ou déplié d'un appui sur son titre (0.4.2 ; collapsible: false pour l'empêcher)
 *                               status_template : état en clair à droite du titre, modèle Jinja (0.24.0)
 *   custom:ucaness-flow-card    vue en direct de la maison : image, boules, onduleur, flux animés
 *   custom:ucaness-soc-card     anneau de charge de la batterie (compact: true pour le téléphone)
 *   custom:ucaness-note-card    texte replié sur quelques lignes, terminé par « … », déplié d'un appui
 *   custom:ucaness-app-card     écran de téléphone : en-tête compact, une colonne, navigation en bas
 *   custom:ucaness-status-card  bandeau d'état : « Tout va bien » ou les alertes en cours
 *   custom:ucaness-stats-card   deux à quatre chiffres clés côte à côte
 *   custom:ucaness-info-card    une ligne de texte (modèle Jinja), avec lien facultatif
 *   custom:ucaness-shortcuts-card  raccourcis (icône + nom) vers une page ou une fiche
 *   custom:ucaness-detail-card  une décision en clair, l'explication (« Pourquoi ? ») sur demande
 *   custom:ucaness-hours-card   graphique de la journée heure par heure, avec un choix en haut
 *   custom:ucaness-ucan-card    Ucan, la batterie UHome avec un visage, et son conseil du moment (0.5.1)
 *   custom:ucaness-vehicle-card la voiture de la maison : silhouette ou photo détourée, charge, plan de recharge (0.7.0)
 *   custom:ucaness-appareil-card une carte d'appareil rendue inerte (aucune commande), appui = fiche (0.9.0)
 *   stratégie custom:ucaness-appareils  vue « Appareils » construite d'après les appareils de la maison (0.9.0)
 *   custom:ucaness-appareils-card la même liste dans une page existante, un panneau par pièce (0.9.1)
 *   custom:ucaness-bilan-card    bilan chiffré de la journée : autonomie, soleil, maison, réseau, économie (0.10.0)
 *   custom:ucaness-forecast-card météo des 5 prochains jours, avec le soleil prévu (0.10.0)
 *   custom:ucaness-gauge-card    cadran à aiguille (0.11.0)
 *   custom:ucaness-trophees-card record de production et journées 100 % autonomes (0.13.0)
 *
 * Conventions de signe de l'intégration ucaness : batterie > 0 = charge, réseau > 0 = soutirage.
 *
 * 0.11.0 (28/11/2026) : outils de la scène vivante (menu des animations, tiroir d'infos du jour, visite guidée, mode cinéma),
 *   reflet sur le sol mouillé, glissement entre vues (tablette et téléphone), cadran à aiguille (custom:ucaness-gauge-card).
 *
 * 0.10.0 (28/11/2026) : bilan du jour (custom:ucaness-bilan-card), météo des 5 jours (custom:ucaness-forecast-card),
 *   résumé du soir dans la bulle d'Ucan (option resume de custom:ucaness-ucan-card).
 *
 * 0.9.1 (28/11/2026) : carte custom:ucaness-appareils-card (la liste automatique dans une page UCANESS, un panneau par pièce).
 *
 * 0.9.0 (28/11/2026) : vue « Appareils » automatique (stratégie custom:ucaness-appareils) : chaque appareil reconnu
 *   reçoit une carte « Appliance Électroménager Cards », en lecture seule ; les nouveaux appareils apparaissent seuls.
 *
 * 0.8.0 (27/11/2026) : scène vivante de la maison en direct (vivant: true) : néons et particules, modules de l'UHome
 *   qui s'allument, étiquette et carte de niveau, bandeau d'événement, Ucan dans la scène, soleil et lune, oiseaux,
 *   étoile filante, arc-en-ciel, neige, panneaux dorés à 100 % d'autonomie, seuil réseau ; lueur des chiffres clés.
 *
 * 0.7.0 (27/11/2026) : carte du véhicule électrique (custom:ucaness-vehicle-card).
 *
 * 0.5.5 (27/11/2026) : « Et si… » dans la bulle Ucan (option simulateur, action ucaness.simuler).
 *
 * 0.5.4 (27/11/2026) : bulle Ucan déplaçable (glisser, position gardée sur l'appareil, « Replacer »).
 *
 * 0.5.3 (27/11/2026) : Ucan en bulle de discussion en bas à droite (floating: true).
 *
 * 0.5.2 (27/11/2026) : carte Ucan dans une colonne étroite (300 px) : la bulle passe sous l'avatar.
 *
 * 0.5.1 (27/11/2026) : carte Ucan (custom:ucaness-ucan-card), avatar et conseil du moment.
 *
 * 0.5.0 (27/11/2026) : style et animations.
 *   Encadrés arrondis à bordure fine, boutons en relief (survol à la souris seulement, enfoncement et onde au clic) ;
 *   cartes en cascade et vague cyan à l'ouverture d'un écran ; chiffres qui défilent ; anneau de charge en dégradé
 *   avec halo ; barres heure par heure en cascade et courbe tracée avec un dégradé dessous ; carte de décision qui se
 *   retourne quand la décision change ; bascule jour / nuit sur sun.sun (fondu 1,4 s) et fond de ciel selon
 *   weather.maison, sous un voile bleu ; « Maison en direct » en vue 3D (scene: 3d) : colonne UHome, borne,
 *   ampoule, poteau, chiffres écrits à côté des objets, flux sans flèches sur des trajets séparés.
 *   Seulement transform et opacité ; tout est coupé si l'appareil demande moins de mouvement ; mode allégé ?leger=1 :
 *   ni flou, ni vague, ni retournement, fond figé, aucune animation continue sauf les flux de la maison en direct.
 *   Aperçu sans rien changer dans Home Assistant : « ?ambiance=nuit » ou « jour », « ?meteo=beau|nuageux|pluie|orage »,
 *   « ?coucher=1 » dans l'adresse (affichage seulement, cet appareil, cette page).
 */

const UC_VERSION = '0.26.2';

/* Traductions des cartes : français (référence), anglais, chinois simplifié, allemand, italien, espagnol, portugais.
 * Entre les marqueurs I18N : JSON strict, vérifié par dashboard/tests/test_traductions_cartes.py
 * (mêmes clés et mêmes paramètres {…} dans chaque langue, toute clé utilisée existe). */
const UC_I18N = /* I18N-DEBUT */{
 "fr": {
  "meteo": "Météo : {etat}",
  "vues": "Vues",
  "alertes_en_cours": "{n} alerte(s) en cours",
  "aucune_alerte": "Aucune alerte",
  "cloud_en_ligne": "Liaison au cloud en ligne",
  "cloud_perdu": "Liaison au cloud perdue",
  "deplier": "Déplier",
  "reduire": "Réduire",
  "afficher": "Afficher {titre}",
  "lire_la_suite": "Lire la suite",
  "navigation": "Navigation",
  "fermer": "Fermer",
  "replacer": "Replacer",
  "flux_direct": "Flux d'énergie en direct",
  "solaire": "Solaire",
  "reseau": "Réseau",
  "batterie": "Batterie",
  "maison": "Maison",
  "onduleur": "Onduleur",
  "panneaux_solaires": "Panneaux solaires",
  "recharge": "Recharge",
  "borne": "Borne",
  "injection": "injection",
  "bat_chargement": "Chargement",
  "bat_decharge": "Décharge",
  "bat_veille": "Veille",
  "en_charge": "en charge",
  "en_decharge": "en décharge",
  "au_repos": "au repos",
  "batterie_a": "Batterie à {soc} %, {etat}",
  "uhome_batterie_a": "UHome : batterie à {soc} %, {etat}",
  "ouvrir_page_batterie": "Ouvrir la page de la batterie",
  "en_attente_mesures": "en attente des mesures",
  "en_direct": "en direct · relevé il y a {age}",
  "batterie_deux_points": "Batterie : ",
  "onduleur_mode": "Onduleur : {mode}",
  "scene_soleil": "Le soleil produit {kw} kW.",
  "scene_batterie": "La batterie est {etat}.",
  "scene_batterie_soc": "La batterie est {etat} à {soc} %.",
  "scene_maison": "La maison consomme {kw} kW.",
  "scene_achat": "Achat au réseau.",
  "scene_injection": "Injection sur le réseau.",
  "scene_voiture": "Voiture en charge.",
  "scene_mode_autoconsommation": "autoconsommation",
  "scene_mode_arbitrage": "arbitrage horaire",
  "scene_mode_secours": "secours",
  "mode_autoconsommation": "Autoconsommation",
  "mode_arbitrage": "Arbitrage horaire",
  "mode_secours": "Secours",
  "borne_en_charge": "en charge",
  "borne_libre": "libre",
  "borne_en_pause": "en pause",
  "borne_programmee": "programmée",
  "borne_branchee": "branchée",
  "borne_hors_ligne": "hors ligne",
  "borne_en_defaut": "en défaut",
  "borne_indisponible": "indisponible",
  "borne_inconnue": "inconnue",
  "charge_de_la_batterie": "Charge de la batterie : {v}",
  "indisponible": "indisponible",
  "charge_majuscules": "CHARGE",
  "stockee": "Stockée",
  "avant_plancher": "Avant plancher",
  "batterie_etat": "Batterie : {v}",
  "charge_indisponible": "charge indisponible",
  "simulation": "Simulation",
  "en_reserve": "En réserve",
  "utilisable_avant_plancher": "Utilisable avant le plancher",
  "plancher": "Plancher {v} %",
  "tout_va_bien": "Tout va bien",
  "n_alertes": "{n} alertes : ",
  "pourquoi": "Pourquoi ?",
  "chargement": "Chargement…",
  "journal_indisponible": "Journal indisponible.",
  "journal_vide": "Aucune entrée sur la période.",
  "journal_simulation": "simulation",
  "historique_indisponible": "Historique indisponible",
  "pas_de_mesure": "Pas encore de mesure aujourd’hui",
  "prevu": "prévu",
  "de_a": "{nom} : de {min} à {max}",
  "heure_en_cours": "barre estompée : heure en cours",
  "pointilles_prevision": "pointillés : prévision",
  "graphique_heures": "Graphique heure par heure",
  "nom_heures": "{nom} heure par heure",
  "un_conseil": "Un conseil",
  "je_le_fais": "Je le fais",
  "pas_maintenant": "Pas maintenant",
  "ne_plus_proposer": "Ne plus proposer",
  "alerte_conseils_attendront": "Une alerte est en cours : {noms}. Les conseils attendront.",
  "ucan_tout_va_bien": "Tout va bien. Je vous ferai signe quand un geste en vaudra la peine.",
  "calcul_en_cours": "Je calcule avec vos mesures…",
  "calcul_impossible": "Calcul impossible : {erreur}",
  "sur_vos_jours": "Sur vos {jours} derniers jours de mesures (estimation {fiabilite}) :",
  "fiab_fiable": "fiable",
  "fiab_indicatif": "indicative",
  "fiab_insuffisant": "insuffisante",
  "contrat_actuel_par_an": "Contrat actuel : {montant} par an.",
  "offre_par_an": "{nom} : {montant} par an",
  "prix_a_verifier": "Prix à vérifier chez le fournisseur avant de changer.",
  "puissance_garder": "Pointe prise au réseau : {pointe} kVA sur {jours} jours. Votre puissance de {actuelle} kVA convient : {reco} kVA suffiraient avec {marge} % de marge.",
  "puissance_baisser": "Pointe prise au réseau : {pointe} kVA sur {jours} jours. Votre puissance de {actuelle} kVA pourrait baisser : {reco} kVA suffiraient avec {marge} % de marge.",
  "puissance_augmenter": "Pointe prise au réseau : {pointe} kVA sur {jours} jours. Votre puissance de {actuelle} kVA est trop juste : {reco} kVA suffiraient avec {marge} % de marge.",
  "et_si": "Et si…",
  "q_contrat": "je changeais de contrat ?",
  "q_puissance": "je changeais de puissance ?",
  "erreur_inconnue": "erreur inconnue",
  "ucan_conseil_attend": "Ucan : un conseil vous attend",
  "ucan_alerte": "Ucan : une alerte est en cours",
  "err_layout": "ucaness-layout-card : « columns » est obligatoire (liste de colonnes avec « cards »).",
  "err_panel": "ucaness-panel-card : indiquez « cards » ou « slides ».",
  "err_note": "ucaness-note-card : indiquez « content » (texte markdown) ou « card ».",
  "err_app": "ucaness-app-card : « cards » est obligatoire.",
  "err_stats": "ucaness-stats-card : « items » est obligatoire.",
  "err_info": "ucaness-info-card : indiquez « template » ou « text ».",
  "err_shortcuts": "ucaness-shortcuts-card : « items » est obligatoire.",
  "err_detail": "ucaness-detail-card : indiquez « headline » ou « headline_template ».",
  "err_hours_tabs": "ucaness-hours-card : « tabs » est obligatoire.",
  "err_hours_stat": "ucaness-hours-card : chaque onglet demande « statistic ».",
  "carte_layout_nom": "UCANESS : mise en page",
  "carte_layout_desc": "En-tête et colonnes du tableau de bord UCANESS HOME ASSISTANT.",
  "carte_header_nom": "UCANESS : en-tête",
  "carte_header_desc": "Bandeau titre, onglets, heure, liaison et alertes.",
  "carte_panel_nom": "UCANESS : panneau",
  "carte_panel_desc": "Panneau titré dans le style UCANESS, avec carrousel ou onglets facultatifs.",
  "carte_flow_nom": "UCANESS : maison en direct",
  "carte_flow_desc": "Flux solaire, réseau, batterie et maison sur l’image de votre maison.",
  "carte_note_nom": "UCANESS : texte repliable",
  "carte_note_desc": "Texte replié sur quelques lignes, déplié d’un appui.",
  "carte_soc_nom": "UCANESS : charge batterie",
  "carte_soc_desc": "Anneau de charge, énergie stockée et réserve avant le plancher.",
  "carte_app_nom": "UCANESS : écran de téléphone",
  "carte_app_desc": "En-tête compact, cartes en une colonne, navigation en bas.",
  "carte_status_nom": "UCANESS : bandeau d’état",
  "carte_status_desc": "« Tout va bien » ou les alertes en cours.",
  "carte_stats_nom": "UCANESS : chiffres clés",
  "carte_stats_desc": "Deux à quatre chiffres côte à côte.",
  "carte_info_nom": "UCANESS : ligne d’information",
  "carte_info_desc": "Une phrase calculée par un modèle, avec lien facultatif.",
  "carte_shortcuts_nom": "UCANESS : raccourcis",
  "carte_shortcuts_desc": "Tuiles icône et nom vers une page ou une fiche.",
  "carte_detail_nom": "UCANESS : décision expliquée",
  "carte_detail_desc": "Une décision en clair, l’explication sur demande.",
  "carte_ucan_nom": "UCANESS : Ucan",
  "carte_ucan_desc": "Ucan, la batterie qui conseille : son expression et le conseil du moment.",
  "carte_hours_nom": "UCANESS : heure par heure",
  "carte_hours_desc": "Graphique de la journée heure par heure, avec un choix en haut.",
  "veh_titre": "Véhicule",
  "bcl_vue_liste": "Liste",
  "bcl_vue_carte": "Carte",
  "bcl_carte_aide": "Touchez un repère pour voir la boucle.",
  "bcl_carte_sans_centre": "Position de la commune inconnue : carte indisponible.",
  "bcl_sans_position": "{n} sans position",
  "bcl_titre": "Électricité partagée",
  "bcl_note": "Boucles d'autoconsommation collective publiées par les plateformes partenaires, autour de votre commune. L'adhésion se fait sur la plateforme.",
  "bcl_commune": "Commune",
  "bcl_commune_aide": "Nom ou code Insee",
  "bcl_rayon": "Rayon",
  "bcl_km": "{km} km",
  "bcl_filtre_recrute": "Recrute des particuliers",
  "bcl_chercher": "Chercher",
  "bcl_recherche": "Recherche en cours…",
  "bcl_erreur": "La recherche a échoué : {message}",
  "bcl_commune_introuvable": "Commune introuvable. Vérifiez le nom ou le code Insee.",
  "bcl_autour": "Autour de {commune}, {km} km",
  "bcl_aucune_plateforme": "aucune plateforme branchée",
  "bcl_demonstration": "Démonstration : les boucles marquées « exemple » sont fictives.",
  "bcl_cache": "{nom} ne répond pas : dernière réponse connue affichée.",
  "bcl_muette": "{nom} ne répond pas.",
  "bcl_aucune": "Aucune boucle recensée pour cette commune.",
  "bcl_ailleurs": "Chercher aussi sur :",
  "bcl_recrute": "Recrute des particuliers",
  "bcl_a_confirmer": "À confirmer",
  "bcl_ne_recrute_pas": "Ne recrute pas",
  "bcl_distance": "{km} km · {commune}",
  "bcl_etat_en_projet": "en projet",
  "bcl_etat_en_service": "en service",
  "bcl_etat_complete": "complète",
  "bcl_etat_terminee": "terminée",
  "bcl_puissance": "{kwc} kWc",
  "bcl_pmo": "Organisateur : {nom}",
  "bcl_tarif": "{prix} € le kWh partagé",
  "bcl_ecart_hp": "{pct} % face à vos heures pleines",
  "bcl_tarif_a_demander": "Tarif à demander",
  "bcl_eligibilite": "Éligibilité à vérifier auprès de l'organisateur.",
  "bcl_source": "Source : {plateformes}, mise à jour le {date}",
  "bcl_rejoindre": "Rejoindre",
  "carte_boucles_nom": "UCANESS électricité partagée",
  "carte_boucles_desc": "Boucles d'autoconsommation collective publiées par les plateformes, autour d'une commune.",
  "sv_titre": "Estimé avant l'ajout, mesuré après",
  "sv_en_cours": "Comparaison avec l'estimation : jour {n} sur {total}",
  "sv_estime": "Estimé : {bas} à {haut} € par an",
  "sv_mesure": "Mesuré : {euros} € par an ({kwh} kWh par an)",
  "sv_dans": "Dans la fourchette estimée",
  "sv_en_dessous": "En dessous de l'estimation ({pct} %)",
  "sv_au_dessus": "Au-dessus de l'estimation (+{pct} %)",
  "sv_sans_estimation": "Pas d'estimation avant l'ajout (historique trop court)",
  "sv_insuffisant": "Comparaison impossible : jours mesurés ou prix manquants",
  "sup_titre": "Historique par appareil",
  "sup_aria": "Puissance de chaque appareil face au soleil, sur la journée",
  "sup_aujourdhui": "Aujourd'hui",
  "sup_hier": "Hier",
  "sup_precedent": "Jour précédent",
  "sup_suivant": "Jour suivant",
  "sup_solaire": "Solaire",
  "sup_maison": "Maison",
  "sup_chargement": "Chargement de l'historique…",
  "sup_erreur": "Historique indisponible : {message}",
  "sup_aucun": "Aucun appareil à afficher : ajoutez-les dans l'option « appareils » de la carte.",
  "sup_energie": "{e} kWh",
  "sup_marche": "{h} h {m} en marche",
  "carte_superpose_nom": "UCANESS historique par appareil",
  "carte_superpose_desc": "Puissance de chaque appareil superposée au solaire et à la maison, jour par jour.",
  "rg_titre": "Objectif d'usage · simulateur",
  "rg_note": "Choisissez un appareil et son objectif du jour : Ucan rejoue la règle heure par heure sur le surplus des jours passés. Calcul seul, rien n'est commandé.",
  "rg_appareil": "Appareil",
  "rg_autre": "Autre appareil",
  "rg_vehicule": "Recharge du véhicule",
  "rg_puissance": "Puissance (kW)",
  "rg_besoin": "Objectif (kWh par jour)",
  "rg_avant": "Avant",
  "rg_mode": "Mode",
  "rg_mode_surplus": "Soleil seul",
  "rg_mode_surplus_puis_creuses": "Soleil puis heures creuses",
  "rg_mode_creuses": "Heures creuses",
  "rg_mode_programme": "Plage programmée",
  "rg_part": "Part solaire pour démarrer (%)",
  "rg_jours": "Jours rejoués",
  "rg_n_jours": "{n} jours",
  "rg_modulable": "Suit le surplus (réglable)",
  "rg_simuler": "Simuler",
  "rg_calcul": "Calcul en cours…",
  "rg_tenu": "Objectif tenu {a} jours sur {n}",
  "rg_soleil": "{p} % au soleil",
  "rg_energie": "Soleil {s} kWh · réseau {g} kWh",
  "rg_cout": "Coût {c}",
  "rg_gain": "gain estimé {g}",
  "rg_gain_an": "environ {g} € par an",
  "rg_legende": "Énergie par jour, soleil et réseau",
  "rg_legende_solaire": "Soleil",
  "rg_legende_reseau": "Réseau",
  "rg_manque": "Objectif manqué",
  "rg_details": "Hypothèses et limites",
  "rg_hypotheses": "Hypothèses",
  "rg_limites": "Limites",
  "rg_erreur": "Simulation impossible : {message}",
  "carte_regle_nom": "UCANESS objectif d'usage",
  "carte_regle_desc": "Objectif d'usage d'un appareil et simulateur de la règle sur les jours passés (calcul seul).",
  "veh_pilotage": "Pilotage de la recharge",
  "veh_niv_non": "Non activé",
  "veh_niv_non_txt": "Ucan ne pilote pas encore la recharge. Activez-la pour qu'il propose une stratégie et la simule.",
  "veh_niv_observation": "Observation",
  "veh_niv_observation_txt": "Ucan mesure la recharge et apprend vos habitudes : rien n'est commandé.",
  "veh_niv_simulation": "Simulation",
  "veh_niv_simulation_txt": "Jour {j} sur {n} de simulation : Ucan décide, mais rien n'est commandé.",
  "veh_seuil_demarrage": "Démarrage dès {v} kW de surplus solaire",
  "veh_seuil_max": "Puissance plafonnée à {v} kW",
  "veh_seuil_cible": "{v} % visés au départ",
  "veh_seuil_cible_depart": "{v} % visés au départ de {h}",
  "veh_seuil_besoin": "Besoin estimé : {v} kWh par jour",
  "veh_seuil_soleil": "Part couverte par le soleil : environ {v} %",
  "veh_gain": "Gain estimé : {bas} à {haut} € par an",
  "veh_pourquoi": "Pourquoi ce choix",
  "veh_hypotheses": "Hypothèses",
  "veh_alternatives": "Autres stratégies possibles",
  "veh_immediate": "Recharge immédiate",
  "veh_immediate_sim": "En simulation : Ucan enregistre la décision, la borne n'est pas commandée.",
  "veh_decision": "Décision : {m}",
  "veh_absent": "Aucun véhicule : Paramètres > Appareils et services > UCANESS > Configurer, puis « Configurer votre véhicule ».",
  "veh_soc_inconnu": "Charge inconnue",
  "veh_cible": "Objectif {v} %",
  "veh_batterie": "{v} kWh utiles",
  "veh_recharge": "Recharge {v} kW",
  "veh_planifier": "Planifier la recharge",
  "veh_saisir_soc": "Charge actuelle (%)",
  "veh_plan_titre": "Plan de recharge (calcul seul)",
  "veh_depart": "départ {h}",
  "veh_plan_total": "{e} kWh · {c} · {s} % solaire",
  "veh_plan_incomplet": "Il manquera {e} kWh au départ.",
  "veh_plage_solaire": "soleil",
  "veh_plage_reseau": "réseau, batterie maison tenue",
  "veh_rien": "Déjà chargé : rien à faire.",
  "veh_photo": "Ma photo",
  "veh_dessin": "Revenir au dessin",
  "veh_detourage": "Détourage en cours… La photo reste dans ce navigateur.",
  "veh_detourage_simple": "Détourage simple (fond uni) : réglez la tolérance.",
  "veh_tolerance": "Tolérance",
  "veh_utiliser": "Utiliser cette image",
  "veh_annuler": "Annuler",
  "veh_envoi": "Enregistrement…",
  "veh_erreur": "Échec : {e}",
  "carte_vehicle_nom": "UCANESS : véhicule",
  "carte_vehicle_desc": "Votre voiture électrique, sa charge et le plan de recharge.",
  "veh_photo_ajouter": "Ajouter la photo de ma voiture",
  "ban_charge": "La batterie se recharge",
  "ban_decharge": "La batterie alimente la maison",
  "ban_veille": "Batterie en veille",
  "ban_achat": "Achat au réseau",
  "ban_injection": "Surplus envoyé au réseau",
  "ban_fin_reseau": "Plus rien n'est pris au réseau",
  "ban_voiture": "Recharge de la voiture lancée",
  "ban_voiture_fin": "Recharge de la voiture terminée",
  "ban_soleil": "Les panneaux produisent",
  "ucan_nuit": "Zzz… bonne nuit !",
  "ucan_charge_soleil": "Je fais le plein de soleil",
  "ucan_charge": "Je me recharge",
  "ucan_tient": "À ce rythme, je tiens jusqu'à {h} (≈ {n} h)",
  "ucan_tient_long": "À ce rythme, je tiens plus de 24 h",
  "ucan_repos": "Tout roule",
  "autonome": "100 % autonome",
  "seuil_reseau": "Seuil réseau {v} kW",
  "carte_appareil_nom": "UCANESS appareil (lecture seule)",
  "carte_appareil_desc": "Carte d'un appareil sans bouton d'action : un appui ouvre sa fiche.",
  "appareils_titre": "Appareils",
  "appareils_sans_piece": "Autres appareils",
  "appareils_ouvrir": "Ouvrir la fiche de {nom}",
  "appareils_vide": "Aucun appareil reconnu.",
  "carte_appareils_nom": "UCANESS appareils (liste automatique)",
  "carte_appareils_desc": "Tous les appareils de la maison, un panneau par pièce, en lecture seule.",
  "carte_bilan_nom": "UCANESS bilan du jour",
  "carte_bilan_desc": "Autonomie, soleil, maison, réseau et économie de la journée.",
  "carte_forecast_nom": "UCANESS météo 5 jours",
  "carte_forecast_desc": "La météo des prochains jours, avec le soleil prévu.",
  "bilan_autonomie": "Autonomie",
  "bilan_soleil": "Soleil",
  "bilan_maison": "Maison",
  "bilan_reseau": "Réseau",
  "bilan_economie": "Économie",
  "bilan_utilise": "{pct} % utilisé",
  "bilan_estimee": "estimée",
  "bilan_phrase": "La maison a couvert {pct} % de ses besoins aujourd'hui, avec {soleil} kWh de soleil.",
  "bilan_phrase_100": "Journée 100 % autonome : {soleil} kWh de soleil, rien pris au réseau.",
  "aujourdhui": "Auj.",
  "meteo_5_jours": "Météo des 5 prochains jours",
  "meteo_attente": "Prévision en attente…",
  "resume_titre": "Ma journée",
  "resume_soir": "Aujourd'hui, {soleil} kWh de soleil : la maison a tenu à {pct} % sans le réseau, environ {eco} € économisés. Bonne soirée !",
  "resume_soir_sans_eco": "Aujourd'hui, {soleil} kWh de soleil : la maison a tenu à {pct} % sans le réseau. Bonne soirée !",
  "carte_gauge_nom": "UCANESS cadran",
  "carte_gauge_desc": "Cadran à aiguille pour une mesure (production, autoconsommation…).",
  "outil_infos": "Infos du jour",
  "outil_visite": "Visite guidée",
  "outil_animations": "Animations",
  "outil_cinema": "Mode cinéma",
  "ucan_parler": "Parler à Ucan",
  "outil_replay": "Replay de la journée",
  "replay_charge": "Chargement de la journée…",
  "replay_vide": "Pas encore de mesures aujourd'hui.",
  "replay_arreter": "Arrêter le replay",
  "replay_titre": "Replay · {heure}",
  "carte_trophees_nom": "UCANESS trophées",
  "carte_trophees_desc": "Record de production et journées 100 % autonomes, calculés depuis l'historique.",
  "trophee_record": "Record de production",
  "trophee_record_le": "le {date}",
  "trophee_record_battu": "Record battu aujourd'hui !",
  "trophee_autonomes": "Journées 100 % autonomes",
  "trophee_derniere": "dernière le {date}",
  "trophee_aucune": "pas encore",
  "trophee_calcul": "Calcul en cours…",
  "trophee_indispo": "Historique indisponible",
  "anim_ucan": "Ucan dans la scène",
  "anim_ciel": "Ciel animé (oiseaux, étoiles, neige)",
  "anim_bandeau": "Bandeau d'événement",
  "anim_reflet": "Reflet sous la pluie",
  "infos_lever": "Lever du soleil",
  "infos_coucher": "Coucher du soleil",
  "infos_meteo": "Météo",
  "infos_batterie": "Batterie",
  "visite_etape": "Étape {n} sur {total}",
  "visite_solaire": "Les panneaux solaires : la puissance produite en ce moment.",
  "visite_reseau": "Le réseau : ce que la maison achète, ou renvoie quand il y a trop de soleil.",
  "visite_batterie": "La batterie UHome : sa charge et ce qu'elle reçoit ou fournit. Un appui ouvre la page Batterie.",
  "visite_maison": "La maison : ce qu'elle consomme en ce moment.",
  "visite_borne": "La borne : la recharge de la voiture.",
  "visite_suivant": "Suivant",
  "visite_fin": "Terminer",
  "carte_commandes_nom": "UCANESS commandes",
  "carte_commandes_desc": "Appareils pilotés : état, priorité, mode, motif, prochaine action et dérogations de 2, 4 ou 10 h.",
  "commandes_titre": "Commandes",
  "commandes_simulation": "Simulation : rien n'est commandé",
  "commandes_vide": "Aucun appareil piloté. Déclarez-en un dans les options d'Ucan.",
  "cmd_marche": "En marche",
  "cmd_arret": "À l'arrêt",
  "cmd_priorite": "Priorité {n}",
  "cmd_mode_surplus": "Surplus",
  "cmd_mode_programme": "Programmé",
  "cmd_mode_manuel": "Manuel",
  "cmd_mode_arret": "Arrêt",
  "cmd_vehicule": "Véhicule",
  "cmd_derogation_marche": "Marche imposée · reste {reste}",
  "cmd_derogation_arret": "Arrêt imposé · reste {reste}",
  "cmd_lever": "Reprendre le mode",
  "cmd_forcer_marche": "Forcer la marche",
  "cmd_forcer_arret": "Forcer l'arrêt",
  "cmd_recharger": "Recharger maintenant",
  "cmd_suspendre": "Suspendre la recharge",
  "cmd_duree": "Durée",
  "cmd_heures": "{n} h",
  "cmd_reste": "{h} h {m} min",
  "cmd_prochaine": "Ensuite : {action}",
  "cmd_erreur": "Action refusée : {message}",
  "cmd_capacites": "Ce qu'Ucan peut piloter",
  "cmd_active": "Activé",
  "cmd_non_active": "Non activé",
  "cmd_il_manque": "Il manque : {liste}",
  "cmd_activer": "Activer",
  "act_fermer": "Fermer",
  "act_avance": "Paramètres avancés de l'intégration",
  "act_il_faut": "Il faut d'abord installer :",
  "act_suite": "Ucan vous pose ensuite quelques questions sur votre équipement. Tout reste en simulation 7 jours : rien n'est commandé avant votre accord.",
  "act_installateur": "Cette fonction demande un raccordement par votre installateur. Ucan l'activera dès que l'équipement sera détecté.",
  "act_en_service": "Équipement détecté : la fonction est en service. Ucan s'en occupe, il n'y a rien à régler ici.",
  "act_detectee_attente": "Équipement détecté. La fonction démarrera dès que ses automatismes seront en service.",
  "act_commencer": "Commencer",
  "act_plus_tard": "Plus tard",
  "act_chargement": "Ouverture du questionnaire…",
  "act_introuvable": "Intégration UCANESS introuvable.",
  "act_erreur": "Le questionnaire n'a pas pu continuer : {message}",
  "act_fini": "C'est enregistré. Ucan simule le pilotage pendant 7 jours avant toute commande ; suivez-le dans cette page.",
  "act_annuler": "Annuler",
  "act_valider": "Continuer",
  "act_chauffe_eau": "Ucan chauffe l'eau avec le surplus solaire au lieu de l'acheter au réseau, et garde de l'eau chaude pour vos besoins.",
  "act_piscine": "Ucan fait tourner la pompe de la piscine quand le soleil produit plus que la maison ne consomme.",
  "act_pac": "Ucan décale la pompe à chaleur vers les heures de soleil, dans les limites de votre confort.",
  "act_recharge_ve": "Ucan recharge la voiture avec le soleil d'abord, puis en heures creuses si besoin, pour qu'elle soit prête au départ.",
  "act_limite_phase": "Ucan règle la puissance de la borne phase par phase pour ne jamais dépasser votre abonnement.",
  "act_pilotage_nuit": "Ucan recharge la batterie la nuit au meilleur prix quand le soleil du lendemain ne suffira pas.",
  "act_mode_alerte": "Avant une coupure annoncée, Ucan remplit la batterie pour que la maison reste alimentée.",
  "prov_mesure": "Mesuré",
  "prov_estime": "Estimé",
  "prov_simule": "Simulé",
  "prov_legende": "≈ : estimé",
  "t_r_derogation": "Dérogation de l'utilisateur jusqu'à {fin}",
  "t_r_mode_arret": "Mode Arrêt",
  "t_r_mode_manuel": "Mode Manuel : état laissé à l'utilisateur",
  "t_r_programme_dans": "Dans le programme horaire",
  "t_r_programme_hors": "Hors du programme horaire",
  "t_r_complement_chaud": "Complément : ballon chaud (thermostat coupé)",
  "t_r_complement_objectif": "Complément en heures creuses : {fait} h de chauffe sur {vise} h visées",
  "t_r_complement_besoin": "Complément en heures creuses : l'eau chaude prévue ne couvre pas les besoins à venir",
  "t_r_complement_couvert": "Pas de complément : l'eau chaude prévue couvre les besoins à venir",
  "t_r_complement_atteint": "Pas de complément : objectif de chauffe atteint",
  "t_r_hors_creneau": "Hors du créneau autorisé {debut}–{fin}",
  "t_r_mesure_absente": "Mesure au point de raccordement indisponible ou périmée : repli, charge coupée",
  "t_r_marche_min": "Marche minimale de {min} min non atteinte",
  "t_r_arret_min": "Arrêt minimal de {min} min non atteint",
  "t_r_bascules": "{n} bascules dans l'heure : état maintenu",
  "t_r_thermostat": "Ballon chaud (thermostat coupé) : surplus laissé aux charges suivantes",
  "t_r_surplus_ok": "Surplus disponible {dispo} W, besoin {besoin} W (priorité {priorite})",
  "t_r_surplus_insuffisant": "Surplus disponible {dispo} W insuffisant pour {besoin} W (priorité {priorite})",
  "t_p_fin_derogation": "Fin de la dérogation à {fin}, retour au mode habituel",
  "t_p_programme": "Programme : changement à {heure}",
  "t_p_complement": "Complément en heures creuses à {heure} si besoin",
  "t_p_creneau": "Créneau autorisé à partir de {heure}",
  "t_p_surplus": "Suit le surplus solaire",
  "t_v_observer": "Recharge observée seulement : rien à piloter",
  "t_v_debranche": "Véhicule débranché",
  "t_v_cible": "Cible de {cible} % atteinte",
  "t_v_arret_utilisateur": "Recharge arrêtée par l'utilisateur jusqu'à {fin}",
  "t_v_immediate_impossible": "Recharge immédiate demandée : impossible sous le plafond de soutirage",
  "t_v_immediate": "Recharge immédiate demandée jusqu'à {fin} : {p} W",
  "t_v_depart_impossible": "Départ à {depart} : recharge impossible sous le plafond de soutirage",
  "t_v_depart": "Départ à {depart} : {kwh} kWh à prendre, recharge à {p} W",
  "t_v_creuses_impossible": "Heures creuses : puissance indisponible sous le plafond de soutirage",
  "t_v_creuses": "Heures creuses : recharge à {p} W",
  "t_v_hors_creuses": "Hors heures creuses : attente",
  "t_v_mesure_absente": "Mesure au point de raccordement indisponible : pas de recharge au soleil",
  "t_v_surplus_a": "Surplus {surplus} W : recharge à {a} A",
  "t_v_surplus_w": "Surplus {surplus} W : recharge à {p} W",
  "t_v_surplus_w_lent": "Surplus {surplus} W : recharge à {p} W (pince de la batterie : charge lente)",
  "t_v_surplus_insuffisant": "Surplus {surplus} W insuffisant pour {besoin} W",
  "t_v_strategie_inconnue": "Stratégie inconnue : rien",
  "t_vp_fin_derogation": "Fin de la dérogation à {fin}, retour à la stratégie",
  "t_vp_creuses": "Heures creuses à {heure}",
  "t_vp_creuses_depart": "Heures creuses à {heure}, départ à {depart}",
  "t_vp_depart": "Départ prévu à {depart}",
  "t_fonction_suivi": "Suivi de la batterie",
  "t_fonction_mise_en_service": "Mise en service par QR code",
  "t_fonction_pilotage_nuit": "Recharge de nuit",
  "t_fonction_surplus": "Mesure du surplus",
  "t_fonction_chauffe_eau": "Chauffe-eau sur surplus",
  "t_fonction_eau_chaude_mesuree": "Eau chaude selon vos habitudes",
  "t_fonction_piscine": "Piscine sur surplus",
  "t_fonction_pac": "Pompe à chaleur sur surplus",
  "t_fonction_solaire_ac": "Solaire des micro-onduleurs",
  "t_fonction_recharge_ve": "Recharge du véhicule sur surplus",
  "t_fonction_limite_phase": "Recharge limitée par phase",
  "t_fonction_mode_alerte": "Mode alerte avant une coupure",
  "t_apport_mesure_uhome": "la télémétrie de l'UHome",
  "t_apport_mesure_reseau": "un compteur au point de raccordement",
  "t_apport_mesure_par_phase": "une mesure par phase",
  "t_apport_relais_chauffe_eau": "un relais sur le chauffe-eau",
  "t_apport_relais_piscine": "un relais sur la pompe de piscine",
  "t_apport_commande_pac": "une commande compatible de la pompe à chaleur",
  "t_apport_sonde_eau_chaude": "un capteur d'eau chaude (sonde de température du ballon ou compteur d'eau chaude)",
  "t_apport_borne_modulable": "une borne de recharge pilotable",
  "t_apport_prise_pilotee": "une prise renforcée pilotée",
  "t_apport_passerelle_pv": "une passerelle solaire (micro-onduleurs)",
  "t_apport_sortie_secours": "le raccordement de la sortie de secours",
  "t_apport_prevision_solaire": "une prévision de production solaire",
  "t_apport_tarif": "le contrat d'électricité",
  "t_ou": "{a} ou {b}",
  "t_en_attente": "{titre} · en attente : {liste}",
  "t_b_titre_inconnu": "Identifier le ballon avant de le configurer",
  "t_b_titre_thermo": "Ballon thermodynamique : commande par l'entrée photovoltaïque",
  "t_b_titre_resistif": "Ballon électrique : relais sur la commande du contacteur",
  "t_b_section_materiel": "Matériel",
  "t_b_section_cablage": "Câblage",
  "t_b_section_reglages": "Réglages",
  "t_b_section_valider": "À faire valider",
  "t_b_section_plus_loin": "Pour aller plus loin",
  "t_b_section_completer": "À compléter",
  "t_b_plaque": "Regardez la plaque signalétique : un fluide frigorigène (R134a, R290, R513A…) ou une puissance de pompe à chaleur indique un ballon thermodynamique ; une seule puissance de résistance (1 500 à 3 000 W) indique un ballon électrique.",
  "t_b_revenir": "Revenez ensuite à cette étape avec la technologie.",
  "t_b_manque_technologie": "technologie du ballon",
  "t_b_manque_puissance_pac": "puissance de la pompe à chaleur (plaque signalétique)",
  "t_b_manque_puissance_resistance": "puissance de la résistance (plaque signalétique)",
  "t_b_manque_commande": "commande actuelle (contacteur heures creuses ou alimentation permanente)",
  "t_b_plus_loin_capteur": "Un capteur d'eau chaude (sonde de température du ballon, ou compteur sur la sortie d'eau chaude) : Ucan apprend en 14 jours les heures où le foyer tire de l'eau chaude et ne chauffe en heures creuses que ce qui manque pour les besoins à venir, en gardant une réserve de confort.",
  "t_b_valider_electricien": "Câblage par un électricien qualifié, selon la NF C 15-100.",
  "t_b_valider_simulation": "Ucan reste en simulation 7 jours ; aucun relais n'est commandé avant votre accord.",
  "t_b_reg_pince": "Sans compteur au point de raccordement, Ucan s'appuie sur la pince de la batterie (lue toutes les 15 s) : marche et arrêt minimaux de {min} min.",
  "t_b_reg_local": "Compteur local présent : marche et arrêt minimaux de {min} min.",
  "t_b_thermo_materiel": "Un relais à contact sec (sans tension) pilotable par Home Assistant.",
  "t_b_thermo_cablage_pv": "Contact sec du relais sur l'entrée photovoltaïque (PV) du ballon, selon sa notice.",
  "t_b_thermo_cablage_alim": "Ne jamais couper l'alimentation du ballon : le compresseur doit garder sa régulation.",
  "t_b_thermo_reg_pv": "Activer le mode PV du ballon (menu installateur) et choisir la consigne de température en mode solaire.",
  "t_b_thermo_reg_puissance": "Puissance à déclarer : celle de la pompe à chaleur, hors appoint électrique.",
  "t_b_thermo_valider_borne": "Borne PV et consigne solaire : vérifier dans la notice du fabricant ; si la borne est partagée avec le signal heures creuses, l'électricien choisit le raccordement.",
  "t_b_res_materiel_relais": "Un relais à contact sec pilotable par Home Assistant, sur la bobine du contacteur.",
  "t_b_res_materiel_mesure": "Facultatif : une mesure de la puissance du ballon (module avec mesure ou pince). Ucan voit alors quand le thermostat a coupé et donne le surplus aux charges suivantes.",
  "t_b_res_reg_part": "Part solaire 100 % : le ballon ne démarre que si le surplus couvre toute sa puissance. Une part plus basse le fait démarrer plus tôt, en prenant le reste au réseau.",
  "t_b_res_valider_contacteur": "Contacteur dimensionné pour la puissance du ballon : le relais ne porte jamais la puissance lui-même.",
  "t_b_res_valider_hygiene": "Hygiène de l'eau : un ballon électrique doit monter régulièrement à 55-60 °C ; vérifier le réglage de son thermostat.",
  "t_b_hc_parallele": "Relais EN PARALLÈLE du contact heures creuses sur la bobine du contacteur jour/nuit.",
  "t_b_hc_ouvert": "Relais ouvert : le ballon chauffe la nuit comme aujourd'hui (c'est l'état pendant la simulation). Relais fermé : il chauffe aussi en journée sur le surplus.",
  "t_b_hc_auto": "Le contacteur reste sur « Auto » ; la nuit reste le secours si le soleil n'a pas suffi.",
  "t_b_perm_serie": "Relais en série sur la bobine d'un contacteur de puissance qui alimente le ballon.",
  "t_b_perm_simulation": "Pendant la simulation, laisser le relais fermé : le ballon reste alimenté comme aujourd'hui.",
  "t_b_perm_complement": "Ucan rallume le ballon en heures creuses si le surplus de la journée n'a pas donné {h} h de chauffe.",
  "t_e_pas_de_complement": "Eau chaude disponible {dispo} kWh, besoins jusqu'à {fenetre} h {besoin} kWh + réserve {reserve} kWh : pas de complément",
  "t_e_complement": "Complément de {complement} kWh : disponible {dispo} kWh, besoins jusqu'à {fenetre} h {besoin} kWh + réserve {reserve} kWh",
  "t_rc_titre_observer": "Observer la recharge et apprendre vos habitudes",
  "t_rc_titre_surplus_seul": "Recharger au soleil, avec un complément de sécurité avant le départ",
  "t_rc_titre_surplus_puis_creuses": "Soleil d'abord, complément en heures creuses",
  "t_rc_titre_heures_creuses": "Recharger en heures creuses",
  "t_rc_titre_surplus_puis_programme": "Soleil d'abord, complément programmé avant le départ",
  "t_rc_resume_aucun": "Pas de recharge déclarée à la maison : Ucan n'a rien à piloter pour l'instant.",
  "t_rc_resume_suivi": "La recharge est mesurée mais pas commandable : Ucan l'observe, apprend vos habitudes et chiffre ce qu'un pilotage rapporterait.",
  "t_rc_conseil_rendre_pilotable": "Une prise commandée ou une borne pilotable permettrait de recharger sur le surplus solaire.",
  "t_rc_motif_mono": "La voiture ne charge que sur une phase : la borne triphasée travaille en monophasé, ce qui abaisse le seuil de démarrage (bon pour le surplus).",
  "t_rc_conseil_1p3p": "En triphasé, la recharge ne démarre qu'à partir de {seuil} kW de surplus. Si la borne sait passer en monophasé, le seuil tombe à {seuil_mono} kW.",
  "t_rc_manque_puissance_vehicule": "puissance de charge du véhicule",
  "t_rc_motif_plafond": "La recharge sera plafonnée à {plafond} kW pour ne pas dépasser la puissance souscrite.",
  "t_rc_manque_puissance_souscrite": "puissance souscrite",
  "t_rc_hyp_conso": "Consommation du véhicule supposée à {conso} kWh/100 km",
  "t_rc_manque_km": "kilomètres par jour",
  "t_rc_manque_presence": "présence de la voiture en journée",
  "t_rc_hyp_captation": "Part du surplus captée avec un seuil de démarrage de {seuil} kW : {pct} %",
  "t_rc_hyp_surplus": "Surplus mesuré {surplus} kWh/j sur {jours} jours (après la batterie de la maison), sans correction de saison",
  "t_rc_manque_14j": "14 jours de mesures du surplus",
  "t_rc_motif_couverture": "Le surplus solaire couvre environ {pct} % de vos besoins quotidiens.",
  "t_rc_motif_soleil_creuses": "Le soleil couvre environ {pct} % du besoin ; le reste est complété en heures creuses.",
  "t_rc_motif_soleil_programme": "Le soleil couvre environ {pct} % du besoin ; le reste est complété avant le départ, au moment le moins cher.",
  "t_rc_motif_creuses_faible": "Le surplus disponible quand la voiture est là est faible : les heures creuses sont la source la moins chère.",
  "t_rc_motif_creuses_attente": "En attendant assez de mesures, les heures creuses sont le choix le plus sûr.",
  "t_rc_motif_sans_creuses": "Sans heures creuses, Ucan prend le surplus quand il y en a et complète avant le départ.",
  "t_rc_conseil_puissance": "En heures creuses, l'équipement charge au plus {hc} kWh pour un besoin de {besoin} kWh par jour : une prise renforcée ou une borne plus puissante serait utile.",
  "t_rc_conseil_prise_classique": "Une prise classique n'est pas faite pour des recharges longues et répétées : une prise renforcée ou une borne est plus sûre (avis d'un électricien).",
  "t_rc_motif_tout_ou_rien": "La prise charge en tout-ou-rien à {p} kW : Ucan ne la lance que si le surplus couvre cette puissance pendant quelques minutes.",
  "t_rc_conseil_reprise": "Vérifiez que la voiture reprend seule la charge après une coupure : sinon le pilotage par la prise peut laisser la voiture non chargée.",
  "t_rc_conseil_mesure": "Une mesure de la puissance de recharge permettrait de vérifier chaque ordre et d'apprendre vos habitudes plus vite.",
  "t_rc_motif_batterie": "La batterie de la maison n'est pas vidée dans la voiture : elle reste pour la maison le soir.",
  "t_rc_hyp_gain": "Gain : kWh solaires mis dans la voiture × (prix évité − revente), fourchette basse à 70 % pour les jours où la voiture est absente",
  "t_rc_pour_surplus_seul": "Coût le plus bas",
  "t_rc_contre_surplus_seul": "Charge incertaine les jours sans soleil",
  "t_rc_pour_surplus_puis_creuses": "Bon compromis coût et sécurité",
  "t_rc_contre_surplus_puis_creuses": "Une partie achetée au réseau",
  "t_rc_pour_heures_creuses": "Charge garantie chaque matin",
  "t_rc_contre_heures_creuses": "Le surplus solaire part sur le réseau",
  "t_rc_pour_surplus_puis_programme": "Soleil d'abord sans heures creuses",
  "t_rc_contre_surplus_puis_programme": "Complément au prix plein",
  "t_rc_manque_depart": "heure de départ habituelle",
  "t_rc_resume_simple": "{titre}.",
  "t_rc_resume": "{titre} : environ {kwh} kWh par jour, {cible} % visés au départ.",
  "t_rc_resume_soleil": "{titre} : environ {kwh} kWh par jour, dont {pct} % au soleil, {cible} % visés au départ.",
  "t_rc_resume_depart": "{titre} : environ {kwh} kWh par jour, {cible} % visés au départ de {depart}.",
  "t_rc_resume_soleil_depart": "{titre} : environ {kwh} kWh par jour, dont {pct} % au soleil, {cible} % visés au départ de {depart}.",
  "t_s_module_chauffe_eau": "un relais sur le chauffe-eau",
  "t_s_module_recharge": "une prise renforcée pilotée ou une borne pilotable",
  "t_s_module_secours": "le raccordement de la sortie de secours (LOAD) de l'UHome",
  "t_s_techno_resistif": "électrique",
  "t_s_techno_thermodynamique": "thermodynamique",
  "t_s_techno_inconnu": "type de ballon non déclaré",
  "t_s_hyp_ballon": "Injection mesurée réaffectée au ballon, plafonnée à {max} kWh par jour ({technologie})",
  "t_s_hyp_ballon_fourchette": "Injection mesurée réaffectée au ballon, plafonnée à {min} à {max} kWh par jour ({technologie})",
  "t_s_hyp_ecart_detail": "Écart de prix {ecart} €/kWh (électricité évitée {evite}, revente {revente})",
  "t_s_hyp_ecart": "Écart de prix {ecart} €/kWh",
  "t_s_hyp_extrapolation": "Extrapolation à l'année sans correction de saison",
  "t_s_hyp_recharge": "Recharge de {kwh} kWh par jour déplaçable vers le surplus (voiture présente)",
  "t_s_hyp_batterie_pleine": "Batterie pleine, {kwh} kWh utiles",
  "t_s_hyp_conso_moyenne": "Consommation moyenne de la maison {kw} kW, sans solaire",
  "t_s_hyp_circuits": "Circuits secourus à définir avec l'installateur : l'autonomie réelle dépend de ce qui y est raccordé",
  "t_b_section_titre": "**{titre}** :",
  "t_prov_detail_grid_power": "Calculé : maison + batterie − solaire. L'installation n'a pas de mesure au point de raccordement.",
  "t_prov_detail_portail": "Estimation du portail UCanPower, mise à jour toutes les 5 minutes : pas de mesure récente au point de raccordement.",
  "t_rg_hyp_prix": "Prix utilisés : heures pleines {hp} €/kWh, complément {hc} €/kWh, revente du surplus {injection} €/kWh",
  "t_rg_hyp_reference": "Gain : la même énergie prise au réseau au prix du complément, moins le surplus qui n'est plus revendu",
  "t_rg_lim_horaire": "Pas horaire : à l'intérieur d'une heure, le surplus est supposé régulier.",
  "t_rg_lim_apres_batterie": "Surplus réellement injecté, après la batterie de la maison : la règle ne prend rien à la batterie.",
  "t_rg_lim_passe": "Rejeu des jours passés : la météo et les habitudes à venir peuvent différer.",
  "t_rg_lim_tout_ou_rien": "Tout-ou-rien : l'appareil ne démarre que si le surplus couvre {part} % de sa puissance.",
  "t_rg_lim_peu_de_jours": "Seulement {n} jours complets (minimum conseillé : {mini}) : résultat peu représentatif.",
  "t_s_hyp_suivi_mesure": "Gain mesuré : énergie prise au surplus par le module sur les 30 jours suivant son ajout, multipliée par l'écart de prix",
  "t_pv_nom_champ": "champ {n}",
  "t_pv_champ_arrete": "Les panneaux du {champ} ne produisent plus depuis {heure} alors que l'autre champ donne {kw} kW : disjoncteur ou câble à vérifier",
  "t_pv_ecart": "Les panneaux du {champ} produisent {pct} % de moins que d'habitude face à l'autre champ, {jours} jours ensoleillés sur les 5 derniers : ombre nouvelle ou salissure",
  "t_pv_rendement": "Par ciel clair, les panneaux donnent {pct} % de moins que d'habitude : salissure ou ombre nouvelle",
  "t_pv_rendement_perte": "Par ciel clair, les panneaux donnent {pct} % de moins que d'habitude : salissure ou ombre nouvelle. Un nettoyage rapporterait environ {kwh} kWh par mois",
  "carte_bilan_periode_nom": "UCANESS bilan par période",
  "carte_bilan_periode_desc": "Bilan d'énergie du jour, de la semaine, du mois ou d'une période choisie : autoproduction, autoconsommation, solaire, achat, revente, batterie.",
  "bp_titre": "Période du bilan",
  "bp_jour": "Jour",
  "bp_semaine": "Semaine",
  "bp_mois": "Mois",
  "bp_periode": "Période",
  "bp_du": "Du",
  "bp_au": "au",
  "bp_precedent": "Période précédente",
  "bp_suivant": "Période suivante",
  "bp_sans_entite": "Compteurs d'énergie de l'UHome introuvables.",
  "bp_erreur": "Bilan indisponible : {message}",
  "bp_chargement": "Calcul du bilan…",
  "bp_graphique": "Solaire et achat au réseau, pas par pas",
  "bp_autoproduction": "Autoproduction",
  "bp_autoproduction_aide": "part de la maison couverte sans acheter au réseau",
  "bp_autoconsommation": "Autoconsommation",
  "bp_autoconsommation_aide": "part du solaire utilisée sur place",
  "bp_solaire": "Solaire",
  "bp_maison": "Maison",
  "bp_achat": "Achat au réseau",
  "bp_revente": "Revente",
  "bp_charge": "Batterie chargée",
  "bp_dont_reseau": "dont réseau {kwh}",
  "bp_decharge": "Batterie déchargée",
  "bp_boucle": "Bilan bouclé à {pct} % près (pertes de conversion).",
  "bp_boucle_ecart": "Écart de bilan de {pct} % : compteurs incomplets sur la période ?"
 },
 "en": {
  "meteo": "Weather: {etat}",
  "vues": "Views",
  "alertes_en_cours": "{n} active alert(s)",
  "aucune_alerte": "No alerts",
  "cloud_en_ligne": "Cloud link online",
  "cloud_perdu": "Cloud link lost",
  "deplier": "Expand",
  "reduire": "Collapse",
  "afficher": "Show {titre}",
  "lire_la_suite": "Read more",
  "navigation": "Navigation",
  "fermer": "Close",
  "replacer": "Reset position",
  "flux_direct": "Live energy flow",
  "solaire": "Solar",
  "reseau": "Grid",
  "batterie": "Battery",
  "maison": "Home",
  "onduleur": "Inverter",
  "panneaux_solaires": "Solar panels",
  "recharge": "Charging",
  "borne": "Charger",
  "injection": "export",
  "bat_chargement": "Charging",
  "bat_decharge": "Discharging",
  "bat_veille": "Standby",
  "en_charge": "charging",
  "en_decharge": "discharging",
  "au_repos": "idle",
  "batterie_a": "Battery at {soc} %, {etat}",
  "uhome_batterie_a": "UHome: battery at {soc} %, {etat}",
  "ouvrir_page_batterie": "Open the battery page",
  "en_attente_mesures": "waiting for readings",
  "en_direct": "live · read {age} ago",
  "batterie_deux_points": "Battery: ",
  "onduleur_mode": "Inverter: {mode}",
  "scene_soleil": "The sun is producing {kw} kW.",
  "scene_batterie": "The battery is {etat}.",
  "scene_batterie_soc": "The battery is {etat} at {soc} %.",
  "scene_maison": "The house is using {kw} kW.",
  "scene_achat": "Buying from the grid.",
  "scene_injection": "Exporting to the grid.",
  "scene_voiture": "Car charging.",
  "scene_mode_autoconsommation": "self-consumption",
  "scene_mode_arbitrage": "time arbitrage",
  "scene_mode_secours": "backup",
  "mode_autoconsommation": "Self-consumption",
  "mode_arbitrage": "Time arbitrage",
  "mode_secours": "Backup",
  "borne_en_charge": "charging",
  "borne_libre": "available",
  "borne_en_pause": "paused",
  "borne_programmee": "scheduled",
  "borne_branchee": "plugged in",
  "borne_hors_ligne": "offline",
  "borne_en_defaut": "fault",
  "borne_indisponible": "unavailable",
  "borne_inconnue": "unknown",
  "charge_de_la_batterie": "Battery charge: {v}",
  "indisponible": "unavailable",
  "charge_majuscules": "CHARGE",
  "stockee": "Stored",
  "avant_plancher": "Above floor",
  "batterie_etat": "Battery: {v}",
  "charge_indisponible": "charge unavailable",
  "simulation": "Simulation",
  "en_reserve": "In reserve",
  "utilisable_avant_plancher": "Usable above the floor",
  "plancher": "Floor {v} %",
  "tout_va_bien": "All good",
  "n_alertes": "{n} alerts: ",
  "pourquoi": "Why?",
  "chargement": "Loading…",
  "journal_indisponible": "Logbook unavailable.",
  "journal_vide": "No entries for this period.",
  "journal_simulation": "simulation",
  "historique_indisponible": "History unavailable",
  "pas_de_mesure": "No readings yet today",
  "prevu": "forecast",
  "de_a": "{nom}: from {min} to {max}",
  "heure_en_cours": "faded bar: current hour",
  "pointilles_prevision": "dotted: forecast",
  "graphique_heures": "Hour-by-hour chart",
  "nom_heures": "{nom} hour by hour",
  "un_conseil": "A tip",
  "je_le_fais": "I'll do it",
  "pas_maintenant": "Not now",
  "ne_plus_proposer": "Don't suggest again",
  "alerte_conseils_attendront": "An alert is active: {noms}. Tips will wait.",
  "ucan_tout_va_bien": "All good. I'll let you know when something is worth doing.",
  "calcul_en_cours": "Calculating with your readings…",
  "calcul_impossible": "Calculation failed: {erreur}",
  "sur_vos_jours": "Over your last {jours} days of readings ({fiabilite} estimate):",
  "fiab_fiable": "reliable",
  "fiab_indicatif": "indicative",
  "fiab_insuffisant": "insufficient",
  "contrat_actuel_par_an": "Current contract: {montant} per year.",
  "offre_par_an": "{nom}: {montant} per year",
  "prix_a_verifier": "Check prices with the supplier before switching.",
  "puissance_garder": "Peak drawn from the grid: {pointe} kVA over {jours} days. Your {actuelle} kVA is right: {reco} kVA would be enough with a {marge} % margin.",
  "puissance_baisser": "Peak drawn from the grid: {pointe} kVA over {jours} days. Your {actuelle} kVA could be lowered: {reco} kVA would be enough with a {marge} % margin.",
  "puissance_augmenter": "Peak drawn from the grid: {pointe} kVA over {jours} days. Your {actuelle} kVA is too tight: {reco} kVA would be enough with a {marge} % margin.",
  "et_si": "What if…",
  "q_contrat": "I changed my contract?",
  "q_puissance": "I changed my power rating?",
  "erreur_inconnue": "unknown error",
  "ucan_conseil_attend": "Ucan: a tip is waiting for you",
  "ucan_alerte": "Ucan: an alert is active",
  "err_layout": "ucaness-layout-card: 'columns' is required (list of columns with 'cards').",
  "err_panel": "ucaness-panel-card: provide 'cards' or 'slides'.",
  "err_note": "ucaness-note-card: provide 'content' (markdown text) or 'card'.",
  "err_app": "ucaness-app-card: 'cards' is required.",
  "err_stats": "ucaness-stats-card: 'items' is required.",
  "err_info": "ucaness-info-card: provide 'template' or 'text'.",
  "err_shortcuts": "ucaness-shortcuts-card: 'items' is required.",
  "err_detail": "ucaness-detail-card: provide 'headline' or 'headline_template'.",
  "err_hours_tabs": "ucaness-hours-card: 'tabs' is required.",
  "err_hours_stat": "ucaness-hours-card: each tab needs 'statistic'.",
  "carte_layout_nom": "UCANESS: layout",
  "carte_layout_desc": "Header and columns of the UCANESS HOME ASSISTANT dashboard.",
  "carte_header_nom": "UCANESS: header",
  "carte_header_desc": "Title bar, tabs, time, link and alerts.",
  "carte_panel_nom": "UCANESS: panel",
  "carte_panel_desc": "Titled panel in the UCANESS style, with optional carousel or tabs.",
  "carte_flow_nom": "UCANESS: live home",
  "carte_flow_desc": "Solar, grid, battery and home flows on a picture of your home.",
  "carte_note_nom": "UCANESS: collapsible text",
  "carte_note_desc": "Text folded to a few lines, expanded with a tap.",
  "carte_soc_nom": "UCANESS: battery charge",
  "carte_soc_desc": "Charge ring, stored energy and reserve above the floor.",
  "carte_app_nom": "UCANESS: phone screen",
  "carte_app_desc": "Compact header, single-column cards, bottom navigation.",
  "carte_status_nom": "UCANESS: status bar",
  "carte_status_desc": "\"All good\" or the active alerts.",
  "carte_stats_nom": "UCANESS: key figures",
  "carte_stats_desc": "Two to four figures side by side.",
  "carte_info_nom": "UCANESS: info line",
  "carte_info_desc": "A sentence computed by a template, with an optional link.",
  "carte_shortcuts_nom": "UCANESS: shortcuts",
  "carte_shortcuts_desc": "Icon and name tiles linking to a page or a card.",
  "carte_detail_nom": "UCANESS: explained decision",
  "carte_detail_desc": "A decision in plain words, the explanation on request.",
  "carte_ucan_nom": "UCANESS: Ucan",
  "carte_ucan_desc": "Ucan, the battery that gives advice: its mood and the current tip.",
  "carte_hours_nom": "UCANESS: hour by hour",
  "carte_hours_desc": "Hour-by-hour chart of the day, with a selector at the top.",
  "veh_titre": "Vehicle",
  "bcl_vue_liste": "List",
  "bcl_vue_carte": "Map",
  "bcl_carte_aide": "Tap a marker to see the loop.",
  "bcl_carte_sans_centre": "Town position unknown: map unavailable.",
  "bcl_sans_position": "{n} without position",
  "bcl_titre": "Shared electricity",
  "bcl_note": "Collective self-consumption loops published by partner platforms around your town. Joining happens on the platform.",
  "bcl_commune": "Town",
  "bcl_commune_aide": "Name or INSEE code",
  "bcl_rayon": "Radius",
  "bcl_km": "{km} km",
  "bcl_filtre_recrute": "Recruiting households",
  "bcl_chercher": "Search",
  "bcl_recherche": "Searching…",
  "bcl_erreur": "The search failed: {message}",
  "bcl_commune_introuvable": "Town not found. Check the name or INSEE code.",
  "bcl_autour": "Around {commune}, {km} km",
  "bcl_aucune_plateforme": "no platform connected",
  "bcl_demonstration": "Demonstration: loops marked “example” are fictitious.",
  "bcl_cache": "{nom} is not responding: last known answer shown.",
  "bcl_muette": "{nom} is not responding.",
  "bcl_aucune": "No loop listed for this town.",
  "bcl_ailleurs": "Also search on:",
  "bcl_recrute": "Recruiting households",
  "bcl_a_confirmer": "To be confirmed",
  "bcl_ne_recrute_pas": "Not recruiting",
  "bcl_distance": "{km} km · {commune}",
  "bcl_etat_en_projet": "planned",
  "bcl_etat_en_service": "in operation",
  "bcl_etat_complete": "full",
  "bcl_etat_terminee": "ended",
  "bcl_puissance": "{kwc} kWp",
  "bcl_pmo": "Organiser: {nom}",
  "bcl_tarif": "€{prix} per shared kWh",
  "bcl_ecart_hp": "{pct}% compared with your peak-hour price",
  "bcl_tarif_a_demander": "Price on request",
  "bcl_eligibilite": "Eligibility to be checked with the organiser.",
  "bcl_source": "Source: {plateformes}, updated {date}",
  "bcl_rejoindre": "Join",
  "carte_boucles_nom": "UCANESS shared electricity",
  "carte_boucles_desc": "Collective self-consumption loops published by platforms around a town.",
  "sv_titre": "Estimated before, measured after",
  "sv_en_cours": "Comparison with the estimate: day {n} of {total}",
  "sv_estime": "Estimated: {bas} to {haut} € per year",
  "sv_mesure": "Measured: {euros} € per year ({kwh} kWh per year)",
  "sv_dans": "Within the estimated range",
  "sv_en_dessous": "Below the estimate ({pct} %)",
  "sv_au_dessus": "Above the estimate (+{pct} %)",
  "sv_sans_estimation": "No estimate before it was added (history too short)",
  "sv_insuffisant": "Comparison not possible: measured days or prices missing",
  "sup_titre": "History by appliance",
  "sup_aria": "Power of each appliance against solar, over the day",
  "sup_aujourdhui": "Today",
  "sup_hier": "Yesterday",
  "sup_precedent": "Previous day",
  "sup_suivant": "Next day",
  "sup_solaire": "Solar",
  "sup_maison": "Home",
  "sup_chargement": "Loading history…",
  "sup_erreur": "History unavailable: {message}",
  "sup_aucun": "No appliance to show: add them in the card's \"appareils\" option.",
  "sup_energie": "{e} kWh",
  "sup_marche": "{h} h {m} running",
  "carte_superpose_nom": "UCANESS history by appliance",
  "carte_superpose_desc": "Power of each appliance overlaid on solar and home, day by day.",
  "rg_titre": "Usage goal · simulator",
  "rg_note": "Choose an appliance and its daily goal: Ucan replays the rule hour by hour on the surplus of past days. Calculation only, nothing is controlled.",
  "rg_appareil": "Appliance",
  "rg_autre": "Other appliance",
  "rg_vehicule": "Vehicle charging",
  "rg_puissance": "Power (kW)",
  "rg_besoin": "Goal (kWh per day)",
  "rg_avant": "Before",
  "rg_mode": "Mode",
  "rg_mode_surplus": "Sunshine only",
  "rg_mode_surplus_puis_creuses": "Sunshine then off-peak",
  "rg_mode_creuses": "Off-peak",
  "rg_mode_programme": "Scheduled window",
  "rg_part": "Solar share to start (%)",
  "rg_jours": "Days replayed",
  "rg_n_jours": "{n} days",
  "rg_modulable": "Follows the surplus (adjustable)",
  "rg_simuler": "Simulate",
  "rg_calcul": "Calculating…",
  "rg_tenu": "Goal met {a} days out of {n}",
  "rg_soleil": "{p} % from sunshine",
  "rg_energie": "Sunshine {s} kWh · grid {g} kWh",
  "rg_cout": "Cost {c}",
  "rg_gain": "estimated saving {g}",
  "rg_gain_an": "about {g} € per year",
  "rg_legende": "Energy per day, sunshine and grid",
  "rg_legende_solaire": "Sunshine",
  "rg_legende_reseau": "Grid",
  "rg_manque": "Goal missed",
  "rg_details": "Assumptions and limits",
  "rg_hypotheses": "Assumptions",
  "rg_limites": "Limits",
  "rg_erreur": "Simulation not possible: {message}",
  "carte_regle_nom": "UCANESS usage goal",
  "carte_regle_desc": "Usage goal of an appliance and simulator of the rule over past days (calculation only).",
  "veh_pilotage": "Charging control",
  "veh_niv_non": "Not enabled",
  "veh_niv_non_txt": "Ucan does not control charging yet. Enable it so Ucan can suggest a strategy and simulate it.",
  "veh_niv_observation": "Monitoring",
  "veh_niv_observation_txt": "Ucan measures charging and learns your habits: nothing is controlled.",
  "veh_niv_simulation": "Simulation",
  "veh_niv_simulation_txt": "Simulation day {j} of {n}: Ucan decides, but nothing is controlled.",
  "veh_seuil_demarrage": "Starts from {v} kW of solar surplus",
  "veh_seuil_max": "Power capped at {v} kW",
  "veh_seuil_cible": "{v} % targeted at departure",
  "veh_seuil_cible_depart": "{v} % targeted at {h} departure",
  "veh_seuil_besoin": "Estimated need: {v} kWh per day",
  "veh_seuil_soleil": "Share covered by sunshine: about {v} %",
  "veh_gain": "Estimated saving: {bas} to {haut} € per year",
  "veh_pourquoi": "Why this choice",
  "veh_hypotheses": "Assumptions",
  "veh_alternatives": "Other possible strategies",
  "veh_immediate": "Charge now",
  "veh_immediate_sim": "Simulation: Ucan records the decision, the charger is not controlled.",
  "veh_decision": "Decision: {m}",
  "veh_absent": "No vehicle: Settings > Devices & services > UCANESS > Configure, then “Set up your electric vehicle”.",
  "veh_soc_inconnu": "Charge unknown",
  "veh_cible": "Target {v} %",
  "veh_batterie": "{v} kWh usable",
  "veh_recharge": "Charging {v} kW",
  "veh_planifier": "Plan charging",
  "veh_saisir_soc": "Current charge (%)",
  "veh_plan_titre": "Charging plan (calculation only)",
  "veh_depart": "departure {h}",
  "veh_plan_total": "{e} kWh · {c} · {s} % solar",
  "veh_plan_incomplet": "{e} kWh will be missing at departure.",
  "veh_plage_solaire": "sun",
  "veh_plage_reseau": "grid, house battery held",
  "veh_rien": "Already charged: nothing to do.",
  "veh_photo": "My photo",
  "veh_dessin": "Back to the drawing",
  "veh_detourage": "Removing background… The photo stays in this browser.",
  "veh_detourage_simple": "Simple cut-out (plain background): adjust the tolerance.",
  "veh_tolerance": "Tolerance",
  "veh_utiliser": "Use this image",
  "veh_annuler": "Cancel",
  "veh_envoi": "Saving…",
  "veh_erreur": "Failed: {e}",
  "carte_vehicle_nom": "UCANESS: vehicle",
  "carte_vehicle_desc": "Your electric car, its charge and the charging plan.",
  "veh_photo_ajouter": "Add a photo of my car",
  "ban_charge": "The battery is charging",
  "ban_decharge": "The battery is powering the house",
  "ban_veille": "Battery on standby",
  "ban_achat": "Buying from the grid",
  "ban_injection": "Surplus sent to the grid",
  "ban_fin_reseau": "Nothing taken from the grid any more",
  "ban_voiture": "Car charging started",
  "ban_voiture_fin": "Car charging finished",
  "ban_soleil": "The panels are producing",
  "ucan_nuit": "Zzz… good night!",
  "ucan_charge_soleil": "Filling up on sunshine",
  "ucan_charge": "Recharging",
  "ucan_tient": "At this rate, I last until {h} (≈ {n} h)",
  "ucan_tient_long": "At this rate, I last more than 24 h",
  "ucan_repos": "All good",
  "autonome": "100 % self-sufficient",
  "seuil_reseau": "Grid limit {v} kW",
  "carte_appareil_nom": "UCANESS device (read-only)",
  "carte_appareil_desc": "A device card without action buttons: tap to open its details.",
  "appareils_titre": "Devices",
  "appareils_sans_piece": "Other devices",
  "appareils_ouvrir": "Open the details of {nom}",
  "appareils_vide": "No device recognised.",
  "carte_appareils_nom": "UCANESS devices (automatic list)",
  "carte_appareils_desc": "Every device in the home, one panel per room, read-only.",
  "carte_bilan_nom": "UCANESS day summary",
  "carte_bilan_desc": "Self-sufficiency, sun, home, grid and savings for the day.",
  "carte_forecast_nom": "UCANESS 5-day weather",
  "carte_forecast_desc": "The weather for the coming days, with the expected sun.",
  "bilan_autonomie": "Self-sufficiency",
  "bilan_soleil": "Sun",
  "bilan_maison": "Home",
  "bilan_reseau": "Grid",
  "bilan_economie": "Savings",
  "bilan_utilise": "{pct} % used",
  "bilan_estimee": "estimated",
  "bilan_phrase": "The home covered {pct} % of its needs today, with {soleil} kWh of sun.",
  "bilan_phrase_100": "100 % self-sufficient day: {soleil} kWh of sun, nothing taken from the grid.",
  "aujourdhui": "Today",
  "meteo_5_jours": "Weather for the next 5 days",
  "meteo_attente": "Forecast pending…",
  "resume_titre": "My day",
  "resume_soir": "Today, {soleil} kWh of sun: the home ran {pct} % without the grid, about {eco} € saved. Have a nice evening!",
  "resume_soir_sans_eco": "Today, {soleil} kWh of sun: the home ran {pct} % without the grid. Have a nice evening!",
  "carte_gauge_nom": "UCANESS gauge",
  "carte_gauge_desc": "Needle gauge for a measurement (production, self-consumption…).",
  "outil_infos": "Today's info",
  "outil_visite": "Guided tour",
  "outil_animations": "Animations",
  "outil_cinema": "Cinema mode",
  "ucan_parler": "Talk to Ucan",
  "outil_replay": "Replay of the day",
  "replay_charge": "Loading the day…",
  "replay_vide": "No readings yet today.",
  "replay_arreter": "Stop the replay",
  "replay_titre": "Replay · {heure}",
  "carte_trophees_nom": "UCANESS trophies",
  "carte_trophees_desc": "Production record and 100% self-sufficient days, computed from history.",
  "trophee_record": "Production record",
  "trophee_record_le": "on {date}",
  "trophee_record_battu": "Record beaten today!",
  "trophee_autonomes": "100% self-sufficient days",
  "trophee_derniere": "last on {date}",
  "trophee_aucune": "not yet",
  "trophee_calcul": "Calculating…",
  "trophee_indispo": "History unavailable",
  "anim_ucan": "Ucan in the scene",
  "anim_ciel": "Animated sky (birds, stars, snow)",
  "anim_bandeau": "Event banner",
  "anim_reflet": "Reflection in the rain",
  "infos_lever": "Sunrise",
  "infos_coucher": "Sunset",
  "infos_meteo": "Weather",
  "infos_batterie": "Battery",
  "visite_etape": "Step {n} of {total}",
  "visite_solaire": "The solar panels: the power produced right now.",
  "visite_reseau": "The grid: what the home buys, or sends back when there is too much sun.",
  "visite_batterie": "The UHome battery: its charge and what it receives or supplies. Tap to open the Battery page.",
  "visite_maison": "The home: what it uses right now.",
  "visite_borne": "The charger: the car's charging.",
  "visite_suivant": "Next",
  "visite_fin": "Finish",
  "carte_commandes_nom": "UCANESS controls",
  "carte_commandes_desc": "Controlled appliances: state, priority, mode, reason, next action and 2, 4 or 10 h overrides.",
  "commandes_titre": "Controls",
  "commandes_simulation": "Simulation: nothing is commanded",
  "commandes_vide": "No controlled appliance. Declare one in Ucan's options.",
  "cmd_marche": "On",
  "cmd_arret": "Off",
  "cmd_priorite": "Priority {n}",
  "cmd_mode_surplus": "Surplus",
  "cmd_mode_programme": "Scheduled",
  "cmd_mode_manuel": "Manual",
  "cmd_mode_arret": "Off",
  "cmd_vehicule": "Vehicle",
  "cmd_derogation_marche": "Forced on · {reste} left",
  "cmd_derogation_arret": "Forced off · {reste} left",
  "cmd_lever": "Resume mode",
  "cmd_forcer_marche": "Force on",
  "cmd_forcer_arret": "Force off",
  "cmd_recharger": "Charge now",
  "cmd_suspendre": "Pause charging",
  "cmd_duree": "Duration",
  "cmd_heures": "{n} h",
  "cmd_reste": "{h} h {m} min",
  "cmd_prochaine": "Next: {action}",
  "cmd_erreur": "Action refused: {message}",
  "cmd_capacites": "What Ucan can control",
  "cmd_active": "Enabled",
  "cmd_non_active": "Not enabled",
  "cmd_il_manque": "Missing: {liste}",
  "cmd_activer": "Enable",
  "act_fermer": "Close",
  "act_avance": "Advanced integration settings",
  "act_il_faut": "First install:",
  "act_suite": "Ucan then asks a few questions about your equipment. Everything stays in simulation for 7 days: nothing is commanded without your approval.",
  "act_installateur": "This feature needs a connection by your installer. Ucan enables it as soon as the equipment is detected.",
  "act_en_service": "Equipment detected: the feature is running. Ucan takes care of it, there is nothing to set here.",
  "act_detectee_attente": "Equipment detected. The feature will start as soon as its automations are running.",
  "act_commencer": "Start",
  "act_plus_tard": "Later",
  "act_chargement": "Opening the questionnaire…",
  "act_introuvable": "UCANESS integration not found.",
  "act_erreur": "The questionnaire could not continue: {message}",
  "act_fini": "Saved. Ucan simulates control for 7 days before any command; follow it on this page.",
  "act_annuler": "Cancel",
  "act_valider": "Continue",
  "act_chauffe_eau": "Ucan heats water with the solar surplus instead of buying it from the grid, and keeps hot water for your needs.",
  "act_piscine": "Ucan runs the pool pump when the sun produces more than the house uses.",
  "act_pac": "Ucan shifts the heat pump to sunny hours, within your comfort limits.",
  "act_recharge_ve": "Ucan charges the car with sunshine first, then off-peak if needed, so it is ready to leave.",
  "act_limite_phase": "Ucan sets the charger power phase by phase so you never exceed your subscription.",
  "act_pilotage_nuit": "Ucan charges the battery at night at the best price when tomorrow's sun will not be enough.",
  "act_mode_alerte": "Before an announced outage, Ucan fills the battery so the house stays powered.",
  "prov_mesure": "Measured",
  "prov_estime": "Estimated",
  "prov_simule": "Simulated",
  "prov_legende": "≈: estimated",
  "t_r_derogation": "User override until {fin}",
  "t_r_mode_arret": "Off mode",
  "t_r_mode_manuel": "Manual mode: state left to the user",
  "t_r_programme_dans": "Within the schedule",
  "t_r_programme_hors": "Outside the schedule",
  "t_r_complement_chaud": "Top-up: tank hot (thermostat off)",
  "t_r_complement_objectif": "Off-peak top-up: {fait} h of heating out of {vise} h targeted",
  "t_r_complement_besoin": "Off-peak top-up: the expected hot water does not cover upcoming needs",
  "t_r_complement_couvert": "No top-up: the expected hot water covers upcoming needs",
  "t_r_complement_atteint": "No top-up: heating target reached",
  "t_r_hors_creneau": "Outside the allowed slot {debut}–{fin}",
  "t_r_mesure_absente": "Grid connection measurement unavailable or stale: fallback, load off",
  "t_r_marche_min": "Minimum run time of {min} min not reached",
  "t_r_arret_min": "Minimum off time of {min} min not reached",
  "t_r_bascules": "{n} switches this hour: state kept",
  "t_r_thermostat": "Tank hot (thermostat off): surplus left to the next loads",
  "t_r_surplus_ok": "Available surplus {dispo} W, need {besoin} W (priority {priorite})",
  "t_r_surplus_insuffisant": "Available surplus {dispo} W not enough for {besoin} W (priority {priorite})",
  "t_p_fin_derogation": "Override ends at {fin}, back to the usual mode",
  "t_p_programme": "Schedule: change at {heure}",
  "t_p_complement": "Off-peak top-up at {heure} if needed",
  "t_p_creneau": "Allowed slot from {heure}",
  "t_p_surplus": "Follows the solar surplus",
  "t_v_observer": "Charging monitored only: nothing to control",
  "t_v_debranche": "Vehicle unplugged",
  "t_v_cible": "Target of {cible}% reached",
  "t_v_arret_utilisateur": "Charging stopped by the user until {fin}",
  "t_v_immediate_impossible": "Immediate charging requested: impossible under the import limit",
  "t_v_immediate": "Immediate charging requested until {fin}: {p} W",
  "t_v_depart_impossible": "Departure at {depart}: charging impossible under the import limit",
  "t_v_depart": "Departure at {depart}: {kwh} kWh to add, charging at {p} W",
  "t_v_creuses_impossible": "Off-peak: no power available under the import limit",
  "t_v_creuses": "Off-peak: charging at {p} W",
  "t_v_hors_creuses": "Outside off-peak hours: waiting",
  "t_v_mesure_absente": "Grid connection measurement unavailable: no solar charging",
  "t_v_surplus_a": "Surplus {surplus} W: charging at {a} A",
  "t_v_surplus_w": "Surplus {surplus} W: charging at {p} W",
  "t_v_surplus_w_lent": "Surplus {surplus} W: charging at {p} W (battery clamp: slow load)",
  "t_v_surplus_insuffisant": "Surplus {surplus} W not enough for {besoin} W",
  "t_v_strategie_inconnue": "Unknown strategy: nothing",
  "t_vp_fin_derogation": "Override ends at {fin}, back to the strategy",
  "t_vp_creuses": "Off-peak at {heure}",
  "t_vp_creuses_depart": "Off-peak at {heure}, departure at {depart}",
  "t_vp_depart": "Departure planned at {depart}",
  "t_fonction_suivi": "Battery monitoring",
  "t_fonction_mise_en_service": "QR code commissioning",
  "t_fonction_pilotage_nuit": "Night charging",
  "t_fonction_surplus": "Surplus measurement",
  "t_fonction_chauffe_eau": "Water heater on surplus",
  "t_fonction_eau_chaude_mesuree": "Hot water that follows your habits",
  "t_fonction_piscine": "Pool on surplus",
  "t_fonction_pac": "Heat pump on surplus",
  "t_fonction_solaire_ac": "Micro-inverter solar",
  "t_fonction_recharge_ve": "Vehicle charging on surplus",
  "t_fonction_limite_phase": "Per-phase limited charging",
  "t_fonction_mode_alerte": "Alert mode before an outage",
  "t_apport_mesure_uhome": "UHome telemetry",
  "t_apport_mesure_reseau": "a meter at the grid connection",
  "t_apport_mesure_par_phase": "a per-phase measurement",
  "t_apport_relais_chauffe_eau": "a relay on the water heater",
  "t_apport_relais_piscine": "a relay on the pool pump",
  "t_apport_commande_pac": "a compatible heat pump control",
  "t_apport_sonde_eau_chaude": "a hot water sensor (tank temperature probe or hot water meter)",
  "t_apport_borne_modulable": "a controllable charger",
  "t_apport_prise_pilotee": "a controlled reinforced socket",
  "t_apport_passerelle_pv": "a solar gateway (micro-inverters)",
  "t_apport_sortie_secours": "the backup output connection",
  "t_apport_prevision_solaire": "a solar production forecast",
  "t_apport_tarif": "the electricity contract",
  "t_ou": "{a} or {b}",
  "t_en_attente": "{titre} · waiting for: {liste}",
  "t_b_titre_inconnu": "Identify the tank before configuring it",
  "t_b_titre_thermo": "Heat pump water heater: control through the photovoltaic input",
  "t_b_titre_resistif": "Electric water heater: relay on the contactor control",
  "t_b_section_materiel": "Hardware",
  "t_b_section_cablage": "Wiring",
  "t_b_section_reglages": "Settings",
  "t_b_section_valider": "To be validated",
  "t_b_section_plus_loin": "Going further",
  "t_b_section_completer": "To complete",
  "t_b_plaque": "Check the nameplate: a refrigerant (R134a, R290, R513A…) or a heat pump power means a heat pump water heater; a single heating element power (1,500 to 3,000 W) means an electric water heater.",
  "t_b_revenir": "Then come back to this step with the technology.",
  "t_b_manque_technologie": "tank technology",
  "t_b_manque_puissance_pac": "heat pump power (nameplate)",
  "t_b_manque_puissance_resistance": "heating element power (nameplate)",
  "t_b_manque_commande": "current control (off-peak contactor or always powered)",
  "t_b_plus_loin_capteur": "A hot water sensor (tank temperature probe, or meter on the hot water outlet): within 14 days Ucan learns when the household draws hot water and only heats off-peak what is missing for upcoming needs, keeping a comfort reserve.",
  "t_b_valider_electricien": "Wiring by a qualified electrician, according to local electrical standards.",
  "t_b_valider_simulation": "Ucan stays in simulation for 7 days; no relay is commanded before your approval.",
  "t_b_reg_pince": "Without a meter at the grid connection, Ucan relies on the battery clamp (read every 15 s): minimum on and off times of {min} min.",
  "t_b_reg_local": "Local meter present: minimum on and off times of {min} min.",
  "t_b_thermo_materiel": "A dry-contact (voltage-free) relay controllable by Home Assistant.",
  "t_b_thermo_cablage_pv": "Relay dry contact on the tank's photovoltaic (PV) input, according to its manual.",
  "t_b_thermo_cablage_alim": "Never cut the tank's power supply: the compressor must keep its own regulation.",
  "t_b_thermo_reg_pv": "Enable the tank's PV mode (installer menu) and choose the solar mode temperature setpoint.",
  "t_b_thermo_reg_puissance": "Power to declare: the heat pump's, without the electric back-up.",
  "t_b_thermo_valider_borne": "PV terminal and solar setpoint: check the manufacturer's manual; if the terminal is shared with the off-peak signal, the electrician chooses the wiring.",
  "t_b_res_materiel_relais": "A dry-contact relay controllable by Home Assistant, on the contactor coil.",
  "t_b_res_materiel_mesure": "Optional: a measurement of the tank's power (metering module or clamp). Ucan then sees when the thermostat has cut off and gives the surplus to the next loads.",
  "t_b_res_reg_part": "Solar share 100%: the tank only starts if the surplus covers its full power. A lower share starts it earlier, taking the rest from the grid.",
  "t_b_res_valider_contacteur": "Contactor sized for the tank's power: the relay never carries the power itself.",
  "t_b_res_valider_hygiene": "Water hygiene: an electric water heater must regularly reach 55-60 °C; check its thermostat setting.",
  "t_b_hc_parallele": "Relay IN PARALLEL with the off-peak contact on the day/night contactor coil.",
  "t_b_hc_ouvert": "Relay open: the tank heats at night as today (this is the state during the simulation). Relay closed: it also heats during the day on surplus.",
  "t_b_hc_auto": "The contactor stays on \"Auto\"; the night remains the fallback if the sun was not enough.",
  "t_b_perm_serie": "Relay in series on the coil of a power contactor that supplies the tank.",
  "t_b_perm_simulation": "During the simulation, leave the relay closed: the tank stays powered as today.",
  "t_b_perm_complement": "Ucan turns the tank back on off-peak if the day's surplus did not give {h} h of heating.",
  "t_e_pas_de_complement": "Hot water available {dispo} kWh, needs until {fenetre}:00 {besoin} kWh + reserve {reserve} kWh: no top-up",
  "t_e_complement": "Top-up of {complement} kWh: available {dispo} kWh, needs until {fenetre}:00 {besoin} kWh + reserve {reserve} kWh",
  "t_rc_titre_observer": "Monitor charging and learn your habits",
  "t_rc_titre_surplus_seul": "Charge with sunshine, with a safety top-up before departure",
  "t_rc_titre_surplus_puis_creuses": "Sunshine first, off-peak top-up",
  "t_rc_titre_heures_creuses": "Charge off-peak",
  "t_rc_titre_surplus_puis_programme": "Sunshine first, scheduled top-up before departure",
  "t_rc_resume_aucun": "No home charging declared: Ucan has nothing to control for now.",
  "t_rc_resume_suivi": "Charging is measured but not controllable: Ucan monitors it, learns your habits and estimates what control would save.",
  "t_rc_conseil_rendre_pilotable": "A controlled socket or a controllable charger would allow charging on the solar surplus.",
  "t_rc_motif_mono": "The car only charges on one phase: the three-phase charger works single-phase, which lowers the start threshold (good for surplus).",
  "t_rc_conseil_1p3p": "On three phases, charging only starts from {seuil} kW of surplus. If the charger can switch to single-phase, the threshold drops to {seuil_mono} kW.",
  "t_rc_manque_puissance_vehicule": "vehicle charging power",
  "t_rc_motif_plafond": "Charging will be capped at {plafond} kW so as not to exceed the subscribed power.",
  "t_rc_manque_puissance_souscrite": "subscribed power",
  "t_rc_hyp_conso": "Vehicle consumption assumed at {conso} kWh/100 km",
  "t_rc_manque_km": "kilometres per day",
  "t_rc_manque_presence": "car at home during the day",
  "t_rc_hyp_captation": "Share of surplus captured with a start threshold of {seuil} kW: {pct}%",
  "t_rc_hyp_surplus": "Measured surplus {surplus} kWh/day over {jours} days (after the home battery), without seasonal correction",
  "t_rc_manque_14j": "14 days of surplus measurements",
  "t_rc_motif_couverture": "The solar surplus covers about {pct}% of your daily needs.",
  "t_rc_motif_soleil_creuses": "Sunshine covers about {pct}% of the need; the rest is topped up off-peak.",
  "t_rc_motif_soleil_programme": "Sunshine covers about {pct}% of the need; the rest is topped up before departure, at the cheapest time.",
  "t_rc_motif_creuses_faible": "The surplus available when the car is home is low: off-peak hours are the cheapest source.",
  "t_rc_motif_creuses_attente": "Until there are enough measurements, off-peak hours are the safest choice.",
  "t_rc_motif_sans_creuses": "Without off-peak hours, Ucan takes the surplus when there is some and tops up before departure.",
  "t_rc_conseil_puissance": "During off-peak hours, the equipment charges at most {hc} kWh for a need of {besoin} kWh per day: a reinforced socket or a more powerful charger would help.",
  "t_rc_conseil_prise_classique": "A standard socket is not made for long, repeated charging: a reinforced socket or a charger is safer (ask an electrician).",
  "t_rc_motif_tout_ou_rien": "The socket charges on/off at {p} kW: Ucan only starts it if the surplus covers that power for a few minutes.",
  "t_rc_conseil_reprise": "Check that the car resumes charging by itself after a power cut: otherwise socket control may leave the car uncharged.",
  "t_rc_conseil_mesure": "A measurement of the charging power would allow each command to be checked and your habits to be learned faster.",
  "t_rc_motif_batterie": "The home battery is not emptied into the car: it stays for the house in the evening.",
  "t_rc_hyp_gain": "Savings: solar kWh put into the car × (avoided price − feed-in price), low end at 70% for days when the car is away",
  "t_rc_pour_surplus_seul": "Lowest cost",
  "t_rc_contre_surplus_seul": "Uncertain charge on days without sun",
  "t_rc_pour_surplus_puis_creuses": "Good balance of cost and safety",
  "t_rc_contre_surplus_puis_creuses": "Part bought from the grid",
  "t_rc_pour_heures_creuses": "Charge guaranteed every morning",
  "t_rc_contre_heures_creuses": "The solar surplus goes to the grid",
  "t_rc_pour_surplus_puis_programme": "Sunshine first without off-peak hours",
  "t_rc_contre_surplus_puis_programme": "Top-up at full price",
  "t_rc_manque_depart": "usual departure time",
  "t_rc_resume_simple": "{titre}.",
  "t_rc_resume": "{titre}: about {kwh} kWh per day, {cible}% targeted at departure.",
  "t_rc_resume_soleil": "{titre}: about {kwh} kWh per day, {pct}% from sunshine, {cible}% targeted at departure.",
  "t_rc_resume_depart": "{titre}: about {kwh} kWh per day, {cible}% targeted at the {depart} departure.",
  "t_rc_resume_soleil_depart": "{titre}: about {kwh} kWh per day, {pct}% from sunshine, {cible}% targeted at the {depart} departure.",
  "t_s_module_chauffe_eau": "a relay on the water heater",
  "t_s_module_recharge": "a controlled reinforced socket or a controllable charger",
  "t_s_module_secours": "the connection of the UHome backup output (LOAD)",
  "t_s_techno_resistif": "electric",
  "t_s_techno_thermodynamique": "heat pump",
  "t_s_techno_inconnu": "tank type not declared",
  "t_s_hyp_ballon": "Measured feed-in redirected to the tank, capped at {max} kWh per day ({technologie})",
  "t_s_hyp_ballon_fourchette": "Measured feed-in redirected to the tank, capped at {min} to {max} kWh per day ({technologie})",
  "t_s_hyp_ecart_detail": "Price difference {ecart} €/kWh (avoided electricity {evite}, feed-in {revente})",
  "t_s_hyp_ecart": "Price difference {ecart} €/kWh",
  "t_s_hyp_extrapolation": "Extrapolated to a year without seasonal correction",
  "t_s_hyp_recharge": "Charging of {kwh} kWh per day movable to the surplus (car at home)",
  "t_s_hyp_batterie_pleine": "Battery full, {kwh} kWh usable",
  "t_s_hyp_conso_moyenne": "Average home consumption {kw} kW, without solar",
  "t_s_hyp_circuits": "Backed-up circuits to be defined with the installer: actual autonomy depends on what is connected",
  "t_b_section_titre": "**{titre}**:",
  "t_prov_detail_grid_power": "Calculated: home + battery − solar. The installation has no measurement at the grid connection.",
  "t_prov_detail_portail": "UCanPower portal estimate, updated every 5 minutes: no recent measurement at the grid connection.",
  "t_rg_hyp_prix": "Prices used: peak {hp} €/kWh, top-up {hc} €/kWh, surplus resale {injection} €/kWh",
  "t_rg_hyp_reference": "Saving: the same energy taken from the grid at the top-up price, minus the surplus no longer sold",
  "t_rg_lim_horaire": "Hourly step: within an hour, the surplus is assumed to be steady.",
  "t_rg_lim_apres_batterie": "Surplus actually exported, after the home battery: the rule takes nothing from the battery.",
  "t_rg_lim_passe": "Replay of past days: future weather and habits may differ.",
  "t_rg_lim_tout_ou_rien": "On/off: the appliance only starts if the surplus covers {part} % of its power.",
  "t_rg_lim_peu_de_jours": "Only {n} complete days (recommended minimum: {mini}): result not very representative.",
  "t_s_hyp_suivi_mesure": "Measured gain: energy the module took from the surplus over the 30 days after it was added, multiplied by the price difference",
  "t_pv_nom_champ": "string {n}",
  "t_pv_champ_arrete": "The panels of {champ} have produced nothing since {heure} while the other string gives {kw} kW: check the breaker or cable",
  "t_pv_ecart": "The panels of {champ} produce {pct} % less than usual compared with the other string, on {jours} of the last 5 sunny days: new shade or dirt",
  "t_pv_rendement": "In clear weather, the panels produce {pct} % less than usual: dirt or new shade",
  "t_pv_rendement_perte": "In clear weather, the panels produce {pct} % less than usual: dirt or new shade. Cleaning would bring back about {kwh} kWh per month",
  "carte_bilan_periode_nom": "UCANESS period summary",
  "carte_bilan_periode_desc": "Energy summary for the day, week, month or a chosen period: self-sufficiency, self-consumption, solar, purchase, feed-in, battery.",
  "bp_titre": "Summary period",
  "bp_jour": "Day",
  "bp_semaine": "Week",
  "bp_mois": "Month",
  "bp_periode": "Period",
  "bp_du": "From",
  "bp_au": "to",
  "bp_precedent": "Previous period",
  "bp_suivant": "Next period",
  "bp_sans_entite": "UHome energy counters not found.",
  "bp_erreur": "Summary unavailable: {message}",
  "bp_chargement": "Computing the summary…",
  "bp_graphique": "Solar and grid purchase, step by step",
  "bp_autoproduction": "Self-sufficiency",
  "bp_autoproduction_aide": "share of the home covered without buying from the grid",
  "bp_autoconsommation": "Self-consumption",
  "bp_autoconsommation_aide": "share of solar used on site",
  "bp_solaire": "Solar",
  "bp_maison": "Home",
  "bp_achat": "Grid purchase",
  "bp_revente": "Feed-in",
  "bp_charge": "Battery charged",
  "bp_dont_reseau": "of which grid {kwh}",
  "bp_decharge": "Battery discharged",
  "bp_boucle": "Summary balanced within {pct}% (conversion losses).",
  "bp_boucle_ecart": "Summary gap of {pct}%: incomplete counters over the period?"
 },
 "zh-Hans": {
  "meteo": "天气：{etat}",
  "vues": "视图",
  "alertes_en_cours": "{n} 条告警进行中",
  "aucune_alerte": "无告警",
  "cloud_en_ligne": "云连接在线",
  "cloud_perdu": "云连接已断开",
  "deplier": "展开",
  "reduire": "收起",
  "afficher": "显示 {titre}",
  "lire_la_suite": "阅读更多",
  "navigation": "导航",
  "fermer": "关闭",
  "replacer": "复位",
  "flux_direct": "实时能量流",
  "solaire": "光伏",
  "reseau": "电网",
  "batterie": "电池",
  "maison": "家庭",
  "onduleur": "逆变器",
  "panneaux_solaires": "光伏板",
  "recharge": "充电",
  "borne": "充电桩",
  "injection": "上网",
  "bat_chargement": "充电中",
  "bat_decharge": "放电中",
  "bat_veille": "待机",
  "en_charge": "充电中",
  "en_decharge": "放电中",
  "au_repos": "静置",
  "batterie_a": "电池 {soc}%，{etat}",
  "uhome_batterie_a": "UHome：电池 {soc}%，{etat}",
  "ouvrir_page_batterie": "打开电池页面",
  "en_attente_mesures": "等待测量数据",
  "en_direct": "实时 · {age}前读取",
  "batterie_deux_points": "电池：",
  "onduleur_mode": "逆变器：{mode}",
  "scene_soleil": "太阳正在发电 {kw} kW。",
  "scene_batterie": "电池{etat}。",
  "scene_batterie_soc": "电池{etat}，电量 {soc}%。",
  "scene_maison": "家庭正在用电 {kw} kW。",
  "scene_achat": "正在从电网购电。",
  "scene_injection": "正在向电网送电。",
  "scene_voiture": "汽车充电中。",
  "scene_mode_autoconsommation": "自发自用",
  "scene_mode_arbitrage": "峰谷套利",
  "scene_mode_secours": "备用",
  "mode_autoconsommation": "自发自用",
  "mode_arbitrage": "峰谷套利",
  "mode_secours": "备用",
  "borne_en_charge": "充电中",
  "borne_libre": "空闲",
  "borne_en_pause": "已暂停",
  "borne_programmee": "已预约",
  "borne_branchee": "已连接",
  "borne_hors_ligne": "离线",
  "borne_en_defaut": "故障",
  "borne_indisponible": "不可用",
  "borne_inconnue": "未知",
  "charge_de_la_batterie": "电池电量：{v}",
  "indisponible": "不可用",
  "charge_majuscules": "电量",
  "stockee": "已储存",
  "avant_plancher": "下限以上",
  "batterie_etat": "电池：{v}",
  "charge_indisponible": "电量不可用",
  "simulation": "模拟",
  "en_reserve": "储备电量",
  "utilisable_avant_plancher": "下限以上可用",
  "plancher": "下限 {v}%",
  "tout_va_bien": "一切正常",
  "n_alertes": "{n} 条告警：",
  "pourquoi": "为什么？",
  "chargement": "加载中…",
  "journal_indisponible": "日志不可用。",
  "journal_vide": "此期间没有记录。",
  "journal_simulation": "模拟",
  "historique_indisponible": "历史数据不可用",
  "pas_de_mesure": "今天还没有测量数据",
  "prevu": "预计",
  "de_a": "{nom}：从 {min} 到 {max}",
  "heure_en_cours": "浅色柱：当前小时",
  "pointilles_prevision": "虚线：预测",
  "graphique_heures": "逐小时图表",
  "nom_heures": "{nom} 逐小时",
  "un_conseil": "一条建议",
  "je_le_fais": "我来做",
  "pas_maintenant": "以后再说",
  "ne_plus_proposer": "不再提示",
  "alerte_conseils_attendront": "有告警进行中：{noms}。建议稍后再说。",
  "ucan_tout_va_bien": "一切正常。有值得做的事情时我会通知您。",
  "calcul_en_cours": "正在根据您的测量数据计算…",
  "calcul_impossible": "无法计算：{erreur}",
  "sur_vos_jours": "根据您最近 {jours} 天的测量数据（{fiabilite}估算）：",
  "fiab_fiable": "可靠",
  "fiab_indicatif": "参考性",
  "fiab_insuffisant": "数据不足",
  "contrat_actuel_par_an": "当前合同：每年 {montant}。",
  "offre_par_an": "{nom}：每年 {montant}",
  "prix_a_verifier": "更换前请向供应商核实价格。",
  "puissance_garder": "电网取电峰值：{jours} 天内 {pointe} kVA。您的 {actuelle} kVA 合适：留 {marge}% 余量时 {reco} kVA 即可。",
  "puissance_baisser": "电网取电峰值：{jours} 天内 {pointe} kVA。您的 {actuelle} kVA 可以降低：留 {marge}% 余量时 {reco} kVA 即可。",
  "puissance_augmenter": "电网取电峰值：{jours} 天内 {pointe} kVA。您的 {actuelle} kVA 偏小：留 {marge}% 余量时需要 {reco} kVA。",
  "et_si": "如果……",
  "q_contrat": "我更换合同？",
  "q_puissance": "我更改签约功率？",
  "erreur_inconnue": "未知错误",
  "ucan_conseil_attend": "Ucan：有一条建议等着您",
  "ucan_alerte": "Ucan：有告警进行中",
  "err_layout": "ucaness-layout-card：必须提供“columns”（包含“cards”的列列表）。",
  "err_panel": "ucaness-panel-card：请提供“cards”或“slides”。",
  "err_note": "ucaness-note-card：请提供“content”（markdown 文本）或“card”。",
  "err_app": "ucaness-app-card：必须提供“cards”。",
  "err_stats": "ucaness-stats-card：必须提供“items”。",
  "err_info": "ucaness-info-card：请提供“template”或“text”。",
  "err_shortcuts": "ucaness-shortcuts-card：必须提供“items”。",
  "err_detail": "ucaness-detail-card：请提供“headline”或“headline_template”。",
  "err_hours_tabs": "ucaness-hours-card：必须提供“tabs”。",
  "err_hours_stat": "ucaness-hours-card：每个标签页都需要“statistic”。",
  "carte_layout_nom": "UCANESS：布局",
  "carte_layout_desc": "UCANESS HOME ASSISTANT 仪表板的页眉和列。",
  "carte_header_nom": "UCANESS：页眉",
  "carte_header_desc": "标题栏、标签页、时间、连接和告警。",
  "carte_panel_nom": "UCANESS：面板",
  "carte_panel_desc": "UCANESS 风格的带标题面板，可选轮播或标签页。",
  "carte_flow_nom": "UCANESS：实时家庭",
  "carte_flow_desc": "在您的房屋图片上显示光伏、电网、电池和家庭能量流。",
  "carte_note_nom": "UCANESS：可折叠文本",
  "carte_note_desc": "文本折叠为几行，轻点即可展开。",
  "carte_soc_nom": "UCANESS：电池电量",
  "carte_soc_desc": "电量环、已储存电量和下限以上的储备。",
  "carte_app_nom": "UCANESS：手机界面",
  "carte_app_desc": "紧凑页眉、单列卡片、底部导航。",
  "carte_status_nom": "UCANESS：状态栏",
  "carte_status_desc": "“一切正常”或进行中的告警。",
  "carte_stats_nom": "UCANESS：关键数据",
  "carte_stats_desc": "并排显示两到四个数字。",
  "carte_info_nom": "UCANESS：信息行",
  "carte_info_desc": "由模板计算的一句话，可附链接。",
  "carte_shortcuts_nom": "UCANESS：快捷方式",
  "carte_shortcuts_desc": "带图标和名称的磁贴，链接到页面或详情。",
  "carte_detail_nom": "UCANESS：决策说明",
  "carte_detail_desc": "用平实语言说明决策，按需查看原因。",
  "carte_ucan_nom": "UCANESS：Ucan",
  "carte_ucan_desc": "Ucan，会提建议的电池：它的表情和当前建议。",
  "carte_hours_nom": "UCANESS：逐小时",
  "carte_hours_desc": "当天逐小时图表，顶部可切换。",
  "veh_titre": "车辆",
  "bcl_vue_liste": "列表",
  "bcl_vue_carte": "地图",
  "bcl_carte_aide": "点按标记查看社区。",
  "bcl_carte_sans_centre": "市镇位置未知：无法显示地图。",
  "bcl_sans_position": "{n} 个无位置",
  "bcl_titre": "共享电力",
  "bcl_note": "合作平台在您所在市镇周边发布的集体自发自用社区。加入需在平台上完成。",
  "bcl_commune": "市镇",
  "bcl_commune_aide": "名称或 INSEE 代码",
  "bcl_rayon": "半径",
  "bcl_km": "{km} 公里",
  "bcl_filtre_recrute": "招募家庭",
  "bcl_chercher": "搜索",
  "bcl_recherche": "正在搜索…",
  "bcl_erreur": "搜索失败：{message}",
  "bcl_commune_introuvable": "未找到该市镇。请检查名称或 INSEE 代码。",
  "bcl_autour": "{commune} 周边 {km} 公里",
  "bcl_aucune_plateforme": "尚未接入平台",
  "bcl_demonstration": "演示：标为“示例”的社区为虚构。",
  "bcl_cache": "{nom} 无响应：显示最近一次结果。",
  "bcl_muette": "{nom} 无响应。",
  "bcl_aucune": "该市镇暂无已登记的社区。",
  "bcl_ailleurs": "也可以在以下平台搜索：",
  "bcl_recrute": "招募家庭",
  "bcl_a_confirmer": "待确认",
  "bcl_ne_recrute_pas": "不招募",
  "bcl_distance": "{km} 公里 · {commune}",
  "bcl_etat_en_projet": "筹备中",
  "bcl_etat_en_service": "运行中",
  "bcl_etat_complete": "已满员",
  "bcl_etat_terminee": "已结束",
  "bcl_puissance": "{kwc} kWp",
  "bcl_pmo": "组织方：{nom}",
  "bcl_tarif": "共享电每度 {prix} €",
  "bcl_ecart_hp": "与您的高峰电价相比 {pct}%",
  "bcl_tarif_a_demander": "价格需询问",
  "bcl_eligibilite": "是否符合条件请向组织方确认。",
  "bcl_source": "来源：{plateformes}，更新于 {date}",
  "bcl_rejoindre": "加入",
  "carte_boucles_nom": "UCANESS 共享电力",
  "carte_boucles_desc": "平台在某市镇周边发布的集体自发自用社区。",
  "sv_titre": "加装前估算，加装后实测",
  "sv_en_cours": "与估算对比：第 {n} 天，共 {total} 天",
  "sv_estime": "估算：每年 {bas} 至 {haut} €",
  "sv_mesure": "实测：每年 {euros} €（每年 {kwh} kWh）",
  "sv_dans": "在估算范围内",
  "sv_en_dessous": "低于估算（{pct} %）",
  "sv_au_dessus": "高于估算（+{pct} %）",
  "sv_sans_estimation": "加装前没有估算（历史数据不足）",
  "sv_insuffisant": "无法对比：实测天数或电价缺失",
  "sup_titre": "按设备的历史",
  "sup_aria": "全天各设备功率与太阳能对比",
  "sup_aujourdhui": "今天",
  "sup_hier": "昨天",
  "sup_precedent": "前一天",
  "sup_suivant": "后一天",
  "sup_solaire": "太阳能",
  "sup_maison": "住宅",
  "sup_chargement": "正在加载历史…",
  "sup_erreur": "历史不可用：{message}",
  "sup_aucun": "没有可显示的设备：请在卡片的“appareils”选项中添加。",
  "sup_energie": "{e} kWh",
  "sup_marche": "运行 {h} 小时 {m} 分",
  "carte_superpose_nom": "UCANESS 按设备的历史",
  "carte_superpose_desc": "逐日显示各设备功率，叠加太阳能和住宅用电。",
  "rg_titre": "使用目标 · 模拟器",
  "rg_note": "选择设备及其每日目标：Ucan 在过去几天的余电上逐小时回放规则。仅计算，不发出任何指令。",
  "rg_appareil": "设备",
  "rg_autre": "其他设备",
  "rg_vehicule": "车辆充电",
  "rg_puissance": "功率（kW）",
  "rg_besoin": "目标（每天 kWh）",
  "rg_avant": "截止时间",
  "rg_mode": "模式",
  "rg_mode_surplus": "仅太阳能",
  "rg_mode_surplus_puis_creuses": "先太阳能后谷时",
  "rg_mode_creuses": "谷时",
  "rg_mode_programme": "预设时段",
  "rg_part": "启动所需太阳能占比（%）",
  "rg_jours": "回放天数",
  "rg_n_jours": "{n} 天",
  "rg_modulable": "跟随余电（可调）",
  "rg_simuler": "模拟",
  "rg_calcul": "正在计算…",
  "rg_tenu": "{n} 天中有 {a} 天达到目标",
  "rg_soleil": "{p} % 来自太阳能",
  "rg_energie": "太阳能 {s} kWh · 电网 {g} kWh",
  "rg_cout": "成本 {c}",
  "rg_gain": "估计收益 {g}",
  "rg_gain_an": "每年约 {g} €",
  "rg_legende": "每日电量：太阳能和电网",
  "rg_legende_solaire": "太阳能",
  "rg_legende_reseau": "电网",
  "rg_manque": "未达目标",
  "rg_details": "假设和局限",
  "rg_hypotheses": "假设",
  "rg_limites": "局限",
  "rg_erreur": "无法模拟：{message}",
  "carte_regle_nom": "UCANESS 使用目标",
  "carte_regle_desc": "设备的使用目标及在过去几天上的规则模拟（仅计算）。",
  "veh_pilotage": "充电控制",
  "veh_niv_non": "未启用",
  "veh_niv_non_txt": "Ucan 尚未控制充电。启用后，Ucan 会提出并模拟一种充电策略。",
  "veh_niv_observation": "观察",
  "veh_niv_observation_txt": "Ucan 测量充电并学习您的习惯：不发出任何指令。",
  "veh_niv_simulation": "模拟",
  "veh_niv_simulation_txt": "模拟第 {j} 天，共 {n} 天：Ucan 做出决定，但不发出任何指令。",
  "veh_seuil_demarrage": "太阳能余电达到 {v} kW 时开始",
  "veh_seuil_max": "功率上限 {v} kW",
  "veh_seuil_cible": "出发时目标 {v} %",
  "veh_seuil_cible_depart": "{h} 出发时目标 {v} %",
  "veh_seuil_besoin": "估计需求：每天 {v} kWh",
  "veh_seuil_soleil": "太阳能覆盖比例：约 {v} %",
  "veh_gain": "估计收益：每年 {bas} 至 {haut} €",
  "veh_pourquoi": "为何这样选择",
  "veh_hypotheses": "假设",
  "veh_alternatives": "其他可选策略",
  "veh_immediate": "立即充电",
  "veh_immediate_sim": "模拟中：Ucan 记录决定，不控制充电桩。",
  "veh_decision": "决定：{m}",
  "veh_absent": "尚无车辆：设置 > 设备与服务 > UCANESS > 配置，然后选择“设置您的电动汽车”。",
  "veh_soc_inconnu": "电量未知",
  "veh_cible": "目标 {v} %",
  "veh_batterie": "可用 {v} kWh",
  "veh_recharge": "充电 {v} kW",
  "veh_planifier": "规划充电",
  "veh_saisir_soc": "当前电量 (%)",
  "veh_plan_titre": "充电计划（仅计算）",
  "veh_depart": "出发 {h}",
  "veh_plan_total": "{e} kWh · {c} · 光伏 {s} %",
  "veh_plan_incomplet": "出发时将缺少 {e} kWh。",
  "veh_plage_solaire": "光伏",
  "veh_plage_reseau": "电网，保持家用电池",
  "veh_rien": "已充满：无需操作。",
  "veh_photo": "我的照片",
  "veh_dessin": "恢复绘制图",
  "veh_detourage": "正在抠图… 照片只保留在此浏览器中。",
  "veh_detourage_simple": "简单抠图（纯色背景）：请调节容差。",
  "veh_tolerance": "容差",
  "veh_utiliser": "使用此图片",
  "veh_annuler": "取消",
  "veh_envoi": "正在保存…",
  "veh_erreur": "失败：{e}",
  "carte_vehicle_nom": "UCANESS：车辆",
  "carte_vehicle_desc": "您的电动汽车、电量和充电计划。",
  "veh_photo_ajouter": "添加我的汽车照片",
  "ban_charge": "电池正在充电",
  "ban_decharge": "电池正在为房屋供电",
  "ban_veille": "电池待机",
  "ban_achat": "正在从电网购电",
  "ban_injection": "余电已送入电网",
  "ban_fin_reseau": "不再从电网取电",
  "ban_voiture": "汽车开始充电",
  "ban_voiture_fin": "汽车充电结束",
  "ban_soleil": "光伏板正在发电",
  "ucan_nuit": "Zzz… 晚安！",
  "ucan_charge_soleil": "正在吸收阳光充电",
  "ucan_charge": "正在充电",
  "ucan_tient": "按此速度，我能撑到 {h}（约 {n} 小时）",
  "ucan_tient_long": "按此速度，我能撑 24 小时以上",
  "ucan_repos": "一切正常",
  "autonome": "100 % 自给",
  "seuil_reseau": "电网上限 {v} kW",
  "carte_appareil_nom": "UCANESS 设备（只读）",
  "carte_appareil_desc": "不带操作按钮的设备卡片：点按打开其详情。",
  "appareils_titre": "设备",
  "appareils_sans_piece": "其他设备",
  "appareils_ouvrir": "打开 {nom} 的详情",
  "appareils_vide": "未识别到设备。",
  "carte_appareils_nom": "UCANESS 设备（自动列表）",
  "carte_appareils_desc": "家中所有设备，每个房间一个面板，只读。",
  "carte_bilan_nom": "UCANESS 今日总结",
  "carte_bilan_desc": "今日的自给率、太阳能、家庭用电、电网和节省。",
  "carte_forecast_nom": "UCANESS 5 天天气",
  "carte_forecast_desc": "未来几天的天气及预计太阳能。",
  "bilan_autonomie": "自给率",
  "bilan_soleil": "太阳能",
  "bilan_maison": "家庭",
  "bilan_reseau": "电网",
  "bilan_economie": "节省",
  "bilan_utilise": "已利用 {pct} %",
  "bilan_estimee": "估算",
  "bilan_phrase": "今天家里 {pct} % 的用电自给，太阳能 {soleil} kWh。",
  "bilan_phrase_100": "今天 100 % 自给：太阳能 {soleil} kWh，未从电网取电。",
  "aujourdhui": "今天",
  "meteo_5_jours": "未来 5 天天气",
  "meteo_attente": "等待预报…",
  "resume_titre": "我的一天",
  "resume_soir": "今天太阳能 {soleil} kWh：家里 {pct} % 的时间无需电网，约节省 {eco} €。晚上好！",
  "resume_soir_sans_eco": "今天太阳能 {soleil} kWh：家里 {pct} % 的时间无需电网。晚上好！",
  "carte_gauge_nom": "UCANESS 仪表盘",
  "carte_gauge_desc": "用于某项测量的指针仪表（发电、自用…）。",
  "outil_infos": "今日信息",
  "outil_visite": "导览",
  "outil_animations": "动画",
  "outil_cinema": "影院模式",
  "ucan_parler": "和 Ucan 对话",
  "outil_replay": "回放今天",
  "replay_charge": "正在加载今天的数据…",
  "replay_vide": "今天还没有数据。",
  "replay_arreter": "停止回放",
  "replay_titre": "回放 · {heure}",
  "carte_trophees_nom": "UCANESS 奖杯",
  "carte_trophees_desc": "根据历史数据计算的发电记录和 100% 自给的天数。",
  "trophee_record": "发电记录",
  "trophee_record_le": "{date}",
  "trophee_record_battu": "今天打破记录！",
  "trophee_autonomes": "100% 自给的天数",
  "trophee_derniere": "最近一次 {date}",
  "trophee_aucune": "暂无",
  "trophee_calcul": "正在计算…",
  "trophee_indispo": "历史数据不可用",
  "anim_ucan": "场景中的 Ucan",
  "anim_ciel": "动态天空（飞鸟、星星、雪）",
  "anim_bandeau": "事件横幅",
  "anim_reflet": "雨中倒影",
  "infos_lever": "日出",
  "infos_coucher": "日落",
  "infos_meteo": "天气",
  "infos_batterie": "电池",
  "visite_etape": "第 {n} 步，共 {total} 步",
  "visite_solaire": "太阳能板：此刻的发电功率。",
  "visite_reseau": "电网：家中购入的电，或阳光过多时回送的电。",
  "visite_batterie": "UHome 电池：电量及其充入或供出的电。点按打开电池页面。",
  "visite_maison": "家庭：此刻的用电。",
  "visite_borne": "充电桩：汽车充电。",
  "visite_suivant": "下一步",
  "visite_fin": "完成",
  "carte_commandes_nom": "UCANESS 控制",
  "carte_commandes_desc": "受控设备：状态、优先级、模式、原因、下一步动作，以及 2、4 或 10 小时的临时干预。",
  "commandes_titre": "控制",
  "commandes_simulation": "模拟：不会实际控制任何设备",
  "commandes_vide": "没有受控设备。请在 Ucan 选项中声明。",
  "cmd_marche": "运行中",
  "cmd_arret": "已停止",
  "cmd_priorite": "优先级 {n}",
  "cmd_mode_surplus": "剩余电力",
  "cmd_mode_programme": "定时",
  "cmd_mode_manuel": "手动",
  "cmd_mode_arret": "关闭",
  "cmd_vehicule": "车辆",
  "cmd_derogation_marche": "强制开启 · 剩余 {reste}",
  "cmd_derogation_arret": "强制关闭 · 剩余 {reste}",
  "cmd_lever": "恢复模式",
  "cmd_forcer_marche": "强制开启",
  "cmd_forcer_arret": "强制关闭",
  "cmd_recharger": "立即充电",
  "cmd_suspendre": "暂停充电",
  "cmd_duree": "时长",
  "cmd_heures": "{n} 小时",
  "cmd_reste": "{h} 小时 {m} 分",
  "cmd_prochaine": "接下来：{action}",
  "cmd_erreur": "操作被拒绝：{message}",
  "cmd_capacites": "Ucan 可以控制的设备",
  "cmd_active": "已启用",
  "cmd_non_active": "未启用",
  "cmd_il_manque": "缺少：{liste}",
  "cmd_activer": "启用",
  "act_fermer": "关闭",
  "act_avance": "集成的高级设置",
  "act_il_faut": "需要先安装：",
  "act_suite": "随后 Ucan 会询问几个关于您设备的问题。前 7 天全部为模拟：未经您同意不会控制任何设备。",
  "act_installateur": "此功能需要安装商进行接线。一旦检测到设备，Ucan 将自动启用。",
  "act_en_service": "已检测到设备：此功能正在运行。Ucan 会负责处理，此处无需设置。",
  "act_detectee_attente": "已检测到设备。相关自动化运行后，此功能即会启动。",
  "act_commencer": "开始",
  "act_plus_tard": "稍后",
  "act_chargement": "正在打开问卷…",
  "act_introuvable": "未找到 UCANESS 集成。",
  "act_erreur": "问卷无法继续：{message}",
  "act_fini": "已保存。Ucan 会先模拟控制 7 天，之后才会下达指令；可在本页查看。",
  "act_annuler": "取消",
  "act_valider": "继续",
  "act_chauffe_eau": "Ucan 用太阳能剩余电力加热热水，而不是从电网购电，并为您保留所需的热水。",
  "act_piscine": "当太阳能发电超过家庭用电时，Ucan 启动泳池水泵。",
  "act_pac": "在您的舒适范围内，Ucan 将热泵运行移到有阳光的时段。",
  "act_recharge_ve": "Ucan 先用太阳能为汽车充电，必要时再用谷电，确保出发时已充好。",
  "act_limite_phase": "Ucan 逐相调节充电桩功率，确保绝不超过您的签约容量。",
  "act_pilotage_nuit": "当明天的阳光不够时，Ucan 在夜间以最优价格为电池充电。",
  "act_mode_alerte": "在预告停电之前，Ucan 会充满电池，让家里保持供电。",
  "prov_mesure": "实测",
  "prov_estime": "估算",
  "prov_simule": "模拟",
  "prov_legende": "≈：估算",
  "t_r_derogation": "用户临时干预至 {fin}",
  "t_r_mode_arret": "关闭模式",
  "t_r_mode_manuel": "手动模式：状态由用户决定",
  "t_r_programme_dans": "在定时计划内",
  "t_r_programme_hors": "不在定时计划内",
  "t_r_complement_chaud": "补热：水箱已热（恒温器已断开）",
  "t_r_complement_objectif": "谷电补热：已加热 {fait} 小时，目标 {vise} 小时",
  "t_r_complement_besoin": "谷电补热：预计热水不足以满足接下来的需求",
  "t_r_complement_couvert": "无需补热：预计热水足以满足接下来的需求",
  "t_r_complement_atteint": "无需补热：已达到加热目标",
  "t_r_hors_creneau": "不在允许时段 {debut}–{fin} 内",
  "t_r_mesure_absente": "并网点测量不可用或已过期：进入保护模式，负载关闭",
  "t_r_marche_min": "未达到最短运行时间 {min} 分钟",
  "t_r_arret_min": "未达到最短停机时间 {min} 分钟",
  "t_r_bascules": "本小时已切换 {n} 次：保持当前状态",
  "t_r_thermostat": "水箱已热（恒温器已断开）：剩余电力让给后续负载",
  "t_r_surplus_ok": "可用剩余电力 {dispo} W，需求 {besoin} W（优先级 {priorite}）",
  "t_r_surplus_insuffisant": "可用剩余电力 {dispo} W，不足 {besoin} W（优先级 {priorite}）",
  "t_p_fin_derogation": "临时干预于 {fin} 结束，恢复常规模式",
  "t_p_programme": "定时计划：{heure} 切换",
  "t_p_complement": "如有需要，{heure} 谷电补热",
  "t_p_creneau": "允许时段从 {heure} 开始",
  "t_p_surplus": "跟随太阳能剩余电力",
  "t_v_observer": "仅观察充电：无可控制设备",
  "t_v_debranche": "车辆未插枪",
  "t_v_cible": "已达到目标 {cible}%",
  "t_v_arret_utilisateur": "用户已停止充电，至 {fin}",
  "t_v_immediate_impossible": "已请求立即充电：在取电上限内无法进行",
  "t_v_immediate": "已请求立即充电至 {fin}：{p} W",
  "t_v_depart_impossible": "{depart} 出发：在取电上限内无法充电",
  "t_v_depart": "{depart} 出发：需充入 {kwh} kWh，以 {p} W 充电",
  "t_v_creuses_impossible": "谷电时段：在取电上限内无可用功率",
  "t_v_creuses": "谷电时段：以 {p} W 充电",
  "t_v_hors_creuses": "非谷电时段：等待",
  "t_v_mesure_absente": "并网点测量不可用：不进行太阳能充电",
  "t_v_surplus_a": "剩余电力 {surplus} W：以 {a} A 充电",
  "t_v_surplus_w": "剩余电力 {surplus} W：以 {p} W 充电",
  "t_v_surplus_w_lent": "剩余电力 {surplus} W：以 {p} W 充电（电池钳形表：慢速负载）",
  "t_v_surplus_insuffisant": "剩余电力 {surplus} W，不足 {besoin} W",
  "t_v_strategie_inconnue": "未知策略：不执行",
  "t_vp_fin_derogation": "临时干预于 {fin} 结束，恢复策略",
  "t_vp_creuses": "{heure} 进入谷电",
  "t_vp_creuses_depart": "{heure} 进入谷电，{depart} 出发",
  "t_vp_depart": "计划 {depart} 出发",
  "t_fonction_suivi": "电池监控",
  "t_fonction_mise_en_service": "扫码调试",
  "t_fonction_pilotage_nuit": "夜间充电",
  "t_fonction_surplus": "剩余电力测量",
  "t_fonction_chauffe_eau": "热水器使用剩余电力",
  "t_fonction_eau_chaude_mesuree": "按您的习惯供应热水",
  "t_fonction_piscine": "泳池使用剩余电力",
  "t_fonction_pac": "热泵使用剩余电力",
  "t_fonction_solaire_ac": "微型逆变器光伏",
  "t_fonction_recharge_ve": "车辆使用剩余电力充电",
  "t_fonction_limite_phase": "按相限流充电",
  "t_fonction_mode_alerte": "停电前预警模式",
  "t_apport_mesure_uhome": "UHome 遥测数据",
  "t_apport_mesure_reseau": "并网点电表",
  "t_apport_mesure_par_phase": "分相测量",
  "t_apport_relais_chauffe_eau": "热水器继电器",
  "t_apport_relais_piscine": "泳池水泵继电器",
  "t_apport_commande_pac": "兼容的热泵控制接口",
  "t_apport_sonde_eau_chaude": "热水传感器（水箱温度探头或热水表）",
  "t_apport_borne_modulable": "可控充电桩",
  "t_apport_prise_pilotee": "受控加强型插座",
  "t_apport_passerelle_pv": "光伏网关（微型逆变器）",
  "t_apport_sortie_secours": "备用输出接线",
  "t_apport_prevision_solaire": "太阳能发电预测",
  "t_apport_tarif": "电力合同",
  "t_ou": "{a}或{b}",
  "t_en_attente": "{titre} · 等待：{liste}",
  "t_b_titre_inconnu": "配置前先确认水箱类型",
  "t_b_titre_thermo": "热泵热水器：通过光伏输入端控制",
  "t_b_titre_resistif": "电热水器：继电器控制接触器",
  "t_b_section_materiel": "设备",
  "t_b_section_cablage": "接线",
  "t_b_section_reglages": "设置",
  "t_b_section_valider": "需确认",
  "t_b_section_plus_loin": "进一步",
  "t_b_section_completer": "待补充",
  "t_b_plaque": "查看铭牌：若标有制冷剂（R134a、R290、R513A……）或热泵功率，则为热泵热水器；若只有一个电热管功率（1500 至 3000 W），则为电热水器。",
  "t_b_revenir": "确认类型后再回到此步骤。",
  "t_b_manque_technologie": "水箱类型",
  "t_b_manque_puissance_pac": "热泵功率（铭牌）",
  "t_b_manque_puissance_resistance": "电热管功率（铭牌）",
  "t_b_manque_commande": "当前控制方式（谷电接触器或持续供电）",
  "t_b_plus_loin_capteur": "热水传感器（水箱温度探头或热水出口水表）：Ucan 在 14 天内学习家庭的用热水时段，谷电时只补足接下来所缺的部分，并保留舒适余量。",
  "t_b_valider_electricien": "由合格电工按现行电气规范接线。",
  "t_b_valider_simulation": "Ucan 先模拟运行 7 天；未经您同意不会控制任何继电器。",
  "t_b_reg_pince": "没有并网点电表时，Ucan 使用电池钳形表（每 15 秒读取一次）：最短运行与停机时间为 {min} 分钟。",
  "t_b_reg_local": "已有本地电表：最短运行与停机时间为 {min} 分钟。",
  "t_b_thermo_materiel": "一个可由 Home Assistant 控制的干接点（无电压）继电器。",
  "t_b_thermo_cablage_pv": "按说明书将继电器干接点接到水箱的光伏（PV）输入端。",
  "t_b_thermo_cablage_alim": "切勿切断水箱电源：压缩机必须保持自身调节。",
  "t_b_thermo_reg_pv": "启用水箱的 PV 模式（安装人员菜单），并设定太阳能模式下的目标温度。",
  "t_b_thermo_reg_puissance": "申报功率：热泵功率，不含电辅热。",
  "t_b_thermo_valider_borne": "PV 端子与太阳能设定温度：请查阅厂家说明书；若该端子与谷电信号共用，由电工决定接线方式。",
  "t_b_res_materiel_relais": "一个可由 Home Assistant 控制的干接点继电器，接在接触器线圈上。",
  "t_b_res_materiel_mesure": "可选：水箱功率测量（计量模块或钳形表）。这样 Ucan 能看到恒温器何时断开，并把剩余电力让给后续负载。",
  "t_b_res_reg_part": "太阳能占比 100%：只有剩余电力覆盖其全部功率时水箱才启动。占比更低会更早启动，其余从电网取电。",
  "t_b_res_valider_contacteur": "接触器按水箱功率选型：继电器本身绝不承载功率。",
  "t_b_res_valider_hygiene": "水质卫生：电热水器需定期升温至 55-60 °C；请检查恒温器设定。",
  "t_b_hc_parallele": "继电器与谷电触点并联，接在日/夜接触器线圈上。",
  "t_b_hc_ouvert": "继电器断开：水箱像现在一样夜间加热（模拟期间即为此状态）。继电器闭合：白天也用剩余电力加热。",
  "t_b_hc_auto": "接触器保持在“自动”档；若阳光不足，夜间加热仍作为保障。",
  "t_b_perm_serie": "继电器串接在为水箱供电的功率接触器线圈上。",
  "t_b_perm_simulation": "模拟期间保持继电器闭合：水箱像现在一样供电。",
  "t_b_perm_complement": "若白天的剩余电力未达到 {h} 小时加热，Ucan 会在谷电时段重新开启水箱。",
  "t_e_pas_de_complement": "可用热水 {dispo} kWh，至 {fenetre} 点需求 {besoin} kWh + 余量 {reserve} kWh：无需补热",
  "t_e_complement": "补热 {complement} kWh：可用 {dispo} kWh，至 {fenetre} 点需求 {besoin} kWh + 余量 {reserve} kWh",
  "t_rc_titre_observer": "观察充电并学习您的习惯",
  "t_rc_titre_surplus_seul": "用太阳能充电，出发前安全补充",
  "t_rc_titre_surplus_puis_creuses": "先用太阳能，再用谷电补充",
  "t_rc_titre_heures_creuses": "谷电充电",
  "t_rc_titre_surplus_puis_programme": "先用太阳能，出发前定时补充",
  "t_rc_resume_aucun": "家中未声明充电设备：Ucan 目前无可控制对象。",
  "t_rc_resume_suivi": "充电可测量但不可控制：Ucan 会观察并学习您的习惯，并估算控制后的收益。",
  "t_rc_conseil_rendre_pilotable": "使用受控插座或可控充电桩，即可用太阳能剩余电力充电。",
  "t_rc_motif_mono": "车辆仅单相充电：三相充电桩以单相工作，启动门槛更低（有利于利用剩余电力）。",
  "t_rc_conseil_1p3p": "三相时，剩余电力达到 {seuil} kW 才会开始充电。若充电桩可切换为单相，门槛降至 {seuil_mono} kW。",
  "t_rc_manque_puissance_vehicule": "车辆充电功率",
  "t_rc_motif_plafond": "充电功率将限制在 {plafond} kW，以免超过签约容量。",
  "t_rc_manque_puissance_souscrite": "签约容量",
  "t_rc_hyp_conso": "假设车辆能耗为 {conso} kWh/100 km",
  "t_rc_manque_km": "每日行驶公里数",
  "t_rc_manque_presence": "白天车辆是否在家",
  "t_rc_hyp_captation": "启动门槛 {seuil} kW 时可利用的剩余电力比例：{pct}%",
  "t_rc_hyp_surplus": "{jours} 天内实测剩余电力 {surplus} kWh/天（家用电池之后），未做季节修正",
  "t_rc_manque_14j": "14 天的剩余电力测量数据",
  "t_rc_motif_couverture": "太阳能剩余电力约可满足您每日需求的 {pct}%。",
  "t_rc_motif_soleil_creuses": "太阳能约满足需求的 {pct}%；其余在谷电时段补充。",
  "t_rc_motif_soleil_programme": "太阳能约满足需求的 {pct}%；其余在出发前最便宜的时段补充。",
  "t_rc_motif_creuses_faible": "车辆在家时可用的剩余电力很少：谷电是最便宜的来源。",
  "t_rc_motif_creuses_attente": "在测量数据足够之前，谷电是最稳妥的选择。",
  "t_rc_motif_sans_creuses": "没有谷电时，Ucan 有剩余电力就用，出发前再补充。",
  "t_rc_conseil_puissance": "谷电时段内设备最多充入 {hc} kWh，而每日需求为 {besoin} kWh：加强型插座或更大功率的充电桩会有帮助。",
  "t_rc_conseil_prise_classique": "普通插座不适合长时间反复充电：加强型插座或充电桩更安全（请咨询电工）。",
  "t_rc_motif_tout_ou_rien": "插座以 {p} kW 开关式充电：只有剩余电力持续数分钟覆盖该功率时，Ucan 才会启动。",
  "t_rc_conseil_reprise": "请确认断电后车辆能自动恢复充电：否则通过插座控制可能导致车辆未充上电。",
  "t_rc_conseil_mesure": "测量充电功率可以核实每条指令，并更快学习您的习惯。",
  "t_rc_motif_batterie": "家用电池不会为车辆放电：晚上留给家里使用。",
  "t_rc_hyp_gain": "收益：充入车辆的太阳能 kWh ×（避免的电价 − 上网电价），车辆不在家的日子按 70% 计下限",
  "t_rc_pour_surplus_seul": "成本最低",
  "t_rc_contre_surplus_seul": "无阳光的日子充电不确定",
  "t_rc_pour_surplus_puis_creuses": "成本与可靠性兼顾",
  "t_rc_contre_surplus_puis_creuses": "部分电量从电网购买",
  "t_rc_pour_heures_creuses": "每天早上保证充好",
  "t_rc_contre_heures_creuses": "太阳能剩余电力送入电网",
  "t_rc_pour_surplus_puis_programme": "无谷电时先用太阳能",
  "t_rc_contre_surplus_puis_programme": "补充电量按全价计",
  "t_rc_manque_depart": "通常出发时间",
  "t_rc_resume_simple": "{titre}。",
  "t_rc_resume": "{titre}：每天约 {kwh} kWh，出发时目标电量 {cible}%。",
  "t_rc_resume_soleil": "{titre}：每天约 {kwh} kWh，其中 {pct}% 来自太阳能，出发时目标电量 {cible}%。",
  "t_rc_resume_depart": "{titre}：每天约 {kwh} kWh，{depart} 出发时目标电量 {cible}%。",
  "t_rc_resume_soleil_depart": "{titre}：每天约 {kwh} kWh，其中 {pct}% 来自太阳能，{depart} 出发时目标电量 {cible}%。",
  "t_s_module_chauffe_eau": "热水器继电器",
  "t_s_module_recharge": "受控加强型插座或可控充电桩",
  "t_s_module_secours": "UHome 备用输出（LOAD）接线",
  "t_s_techno_resistif": "电热",
  "t_s_techno_thermodynamique": "热泵",
  "t_s_techno_inconnu": "未声明水箱类型",
  "t_s_hyp_ballon": "实测上网电量改供水箱，每天上限 {max} kWh（{technologie}）",
  "t_s_hyp_ballon_fourchette": "实测上网电量改供水箱，每天上限 {min} 至 {max} kWh（{technologie}）",
  "t_s_hyp_ecart_detail": "电价差 {ecart} €/kWh（避免的电价 {evite}，上网电价 {revente}）",
  "t_s_hyp_ecart": "电价差 {ecart} €/kWh",
  "t_s_hyp_extrapolation": "按全年外推，未做季节修正",
  "t_s_hyp_recharge": "每天 {kwh} kWh 充电可移至剩余电力时段（车辆在家）",
  "t_s_hyp_batterie_pleine": "电池充满，可用 {kwh} kWh",
  "t_s_hyp_conso_moyenne": "家庭平均用电 {kw} kW，不计太阳能",
  "t_s_hyp_circuits": "备用回路需与安装商确定：实际续航取决于所接负载",
  "t_b_section_titre": "**{titre}**：",
  "t_prov_detail_grid_power": "计算值：家庭 + 电池 − 太阳能。本系统在并网点没有测量。",
  "t_prov_detail_portail": "UCanPower 平台估算值，每 5 分钟更新：并网点没有最新测量。",
  "t_rg_hyp_prix": "所用价格：峰时 {hp} €/kWh，补充用电 {hc} €/kWh，余电售价 {injection} €/kWh",
  "t_rg_hyp_reference": "收益：同样电量按补充用电价格从电网购买，减去不再出售的余电",
  "t_rg_lim_horaire": "按小时计算：一小时内余电视为均匀。",
  "t_rg_lim_apres_batterie": "实际送入电网的余电（家用电池之后）：规则不占用电池电量。",
  "t_rg_lim_passe": "回放过去的日子：未来的天气和习惯可能不同。",
  "t_rg_lim_tout_ou_rien": "开/关型：只有余电覆盖其功率的 {part} % 时设备才启动。",
  "t_rg_lim_peu_de_jours": "只有 {n} 个完整天（建议至少 {mini} 天）：结果代表性不足。",
  "t_s_hyp_suivi_mesure": "实测收益：模块加装后 30 天内从余电中取用的电量，乘以电价差",
  "t_pv_nom_champ": "第 {n} 组串",
  "t_pv_champ_arrete": "{champ}的光伏板自 {heure} 起不再发电，而另一组串输出 {kw} kW：请检查断路器或电缆",
  "t_pv_ecart": "在最近 5 个晴天中有 {jours} 天，{champ}的发电量比另一组串少 {pct} %，低于平时：可能有新的遮挡或积灰",
  "t_pv_rendement": "晴天时，光伏板发电量比平时少 {pct} %：可能积灰或有新的遮挡",
  "t_pv_rendement_perte": "晴天时，光伏板发电量比平时少 {pct} %：可能积灰或有新的遮挡。清洗后每月约可多发 {kwh} kWh",
  "carte_bilan_periode_nom": "UCANESS 分时段能量总结",
  "carte_bilan_periode_desc": "当天、本周、本月或自选时段的能量总结：自给率、自用率、太阳能、购电、上网、电池。",
  "bp_titre": "总结时段",
  "bp_jour": "日",
  "bp_semaine": "周",
  "bp_mois": "月",
  "bp_periode": "时段",
  "bp_du": "从",
  "bp_au": "到",
  "bp_precedent": "上一时段",
  "bp_suivant": "下一时段",
  "bp_sans_entite": "未找到 UHome 电能计数器。",
  "bp_erreur": "无法生成总结：{message}",
  "bp_chargement": "正在计算总结…",
  "bp_graphique": "太阳能与电网购电，逐时段",
  "bp_autoproduction": "自给率",
  "bp_autoproduction_aide": "无需从电网购电即可覆盖的家庭用电比例",
  "bp_autoconsommation": "自用率",
  "bp_autoconsommation_aide": "太阳能在本地使用的比例",
  "bp_solaire": "太阳能",
  "bp_maison": "家庭",
  "bp_achat": "电网购电",
  "bp_revente": "上网",
  "bp_charge": "电池充电",
  "bp_dont_reseau": "其中电网 {kwh}",
  "bp_decharge": "电池放电",
  "bp_boucle": "能量平衡误差 {pct}% 以内（转换损耗）。",
  "bp_boucle_ecart": "能量平衡偏差 {pct}%：该时段计数器数据不完整？"
 },
 "de": {
  "meteo": "Wetter: {etat}",
  "vues": "Ansichten",
  "alertes_en_cours": "{n} aktive Warnung(en)",
  "aucune_alerte": "Keine Warnungen",
  "cloud_en_ligne": "Cloud-Verbindung online",
  "cloud_perdu": "Cloud-Verbindung verloren",
  "deplier": "Aufklappen",
  "reduire": "Einklappen",
  "afficher": "{titre} anzeigen",
  "lire_la_suite": "Weiterlesen",
  "navigation": "Navigation",
  "fermer": "Schließen",
  "replacer": "Zurücksetzen",
  "flux_direct": "Energiefluss live",
  "solaire": "Solar",
  "reseau": "Netz",
  "batterie": "Batterie",
  "maison": "Haus",
  "onduleur": "Wechselrichter",
  "panneaux_solaires": "Solarmodule",
  "recharge": "Laden",
  "borne": "Wallbox",
  "injection": "Einspeisung",
  "bat_chargement": "Lädt",
  "bat_decharge": "Entlädt",
  "bat_veille": "Standby",
  "en_charge": "lädt",
  "en_decharge": "entlädt",
  "au_repos": "im Ruhezustand",
  "batterie_a": "Batterie bei {soc} %, {etat}",
  "uhome_batterie_a": "UHome: Batterie bei {soc} %, {etat}",
  "ouvrir_page_batterie": "Batterieseite öffnen",
  "en_attente_mesures": "warte auf Messwerte",
  "en_direct": "live · vor {age} gelesen",
  "batterie_deux_points": "Batterie: ",
  "onduleur_mode": "Wechselrichter: {mode}",
  "scene_soleil": "Die Sonne erzeugt {kw} kW.",
  "scene_batterie": "Die Batterie {etat}.",
  "scene_batterie_soc": "Die Batterie {etat}, Ladestand {soc} %.",
  "scene_maison": "Das Haus verbraucht {kw} kW.",
  "scene_achat": "Bezug aus dem Netz.",
  "scene_injection": "Einspeisung ins Netz.",
  "scene_voiture": "Auto wird geladen.",
  "scene_mode_autoconsommation": "Eigenverbrauch",
  "scene_mode_arbitrage": "Zeitarbitrage",
  "scene_mode_secours": "Notstrom",
  "mode_autoconsommation": "Eigenverbrauch",
  "mode_arbitrage": "Zeitarbitrage",
  "mode_secours": "Notstrom",
  "borne_en_charge": "lädt",
  "borne_libre": "frei",
  "borne_en_pause": "pausiert",
  "borne_programmee": "geplant",
  "borne_branchee": "angesteckt",
  "borne_hors_ligne": "offline",
  "borne_en_defaut": "Fehler",
  "borne_indisponible": "nicht verfügbar",
  "borne_inconnue": "unbekannt",
  "charge_de_la_batterie": "Batterieladestand: {v}",
  "indisponible": "nicht verfügbar",
  "charge_majuscules": "LADUNG",
  "stockee": "Gespeichert",
  "avant_plancher": "Über Untergrenze",
  "batterie_etat": "Batterie: {v}",
  "charge_indisponible": "Ladestand nicht verfügbar",
  "simulation": "Simulation",
  "en_reserve": "In Reserve",
  "utilisable_avant_plancher": "Nutzbar über der Untergrenze",
  "plancher": "Untergrenze {v} %",
  "tout_va_bien": "Alles in Ordnung",
  "n_alertes": "{n} Warnungen: ",
  "pourquoi": "Warum?",
  "chargement": "Wird geladen…",
  "journal_indisponible": "Logbuch nicht verfügbar.",
  "journal_vide": "Keine Einträge in diesem Zeitraum.",
  "journal_simulation": "Simulation",
  "historique_indisponible": "Verlauf nicht verfügbar",
  "pas_de_mesure": "Heute noch keine Messwerte",
  "prevu": "Prognose",
  "de_a": "{nom}: von {min} bis {max}",
  "heure_en_cours": "blasser Balken: aktuelle Stunde",
  "pointilles_prevision": "gepunktet: Prognose",
  "graphique_heures": "Stundendiagramm",
  "nom_heures": "{nom} Stunde für Stunde",
  "un_conseil": "Ein Tipp",
  "je_le_fais": "Mache ich",
  "pas_maintenant": "Nicht jetzt",
  "ne_plus_proposer": "Nicht mehr vorschlagen",
  "alerte_conseils_attendront": "Eine Warnung ist aktiv: {noms}. Die Tipps warten.",
  "ucan_tout_va_bien": "Alles in Ordnung. Ich melde mich, wenn sich etwas lohnt.",
  "calcul_en_cours": "Ich rechne mit deinen Messwerten…",
  "calcul_impossible": "Berechnung nicht möglich: {erreur}",
  "sur_vos_jours": "Über deine letzten {jours} Messtage (Schätzung {fiabilite}):",
  "fiab_fiable": "zuverlässig",
  "fiab_indicatif": "Richtwert",
  "fiab_insuffisant": "unzureichend",
  "contrat_actuel_par_an": "Aktueller Vertrag: {montant} pro Jahr.",
  "offre_par_an": "{nom}: {montant} pro Jahr",
  "prix_a_verifier": "Preise vor einem Wechsel beim Anbieter prüfen.",
  "puissance_garder": "Spitzenbezug aus dem Netz: {pointe} kVA in {jours} Tagen. Deine {actuelle} kVA passen: {reco} kVA würden mit {marge} % Reserve reichen.",
  "puissance_baisser": "Spitzenbezug aus dem Netz: {pointe} kVA in {jours} Tagen. Deine {actuelle} kVA könnten sinken: {reco} kVA würden mit {marge} % Reserve reichen.",
  "puissance_augmenter": "Spitzenbezug aus dem Netz: {pointe} kVA in {jours} Tagen. Deine {actuelle} kVA sind zu knapp: {reco} kVA würden mit {marge} % Reserve reichen.",
  "et_si": "Was wäre, wenn…",
  "q_contrat": "ich den Vertrag wechsle?",
  "q_puissance": "ich die Leistung ändere?",
  "erreur_inconnue": "unbekannter Fehler",
  "ucan_conseil_attend": "Ucan: Ein Tipp wartet auf dich",
  "ucan_alerte": "Ucan: Eine Warnung ist aktiv",
  "err_layout": "ucaness-layout-card: „columns“ ist erforderlich (Liste von Spalten mit „cards“).",
  "err_panel": "ucaness-panel-card: „cards“ oder „slides“ angeben.",
  "err_note": "ucaness-note-card: „content“ (Markdown-Text) oder „card“ angeben.",
  "err_app": "ucaness-app-card: „cards“ ist erforderlich.",
  "err_stats": "ucaness-stats-card: „items“ ist erforderlich.",
  "err_info": "ucaness-info-card: „template“ oder „text“ angeben.",
  "err_shortcuts": "ucaness-shortcuts-card: „items“ ist erforderlich.",
  "err_detail": "ucaness-detail-card: „headline“ oder „headline_template“ angeben.",
  "err_hours_tabs": "ucaness-hours-card: „tabs“ ist erforderlich.",
  "err_hours_stat": "ucaness-hours-card: Jeder Tab braucht „statistic“.",
  "carte_layout_nom": "UCANESS: Layout",
  "carte_layout_desc": "Kopfzeile und Spalten des Dashboards UCANESS HOME ASSISTANT.",
  "carte_header_nom": "UCANESS: Kopfzeile",
  "carte_header_desc": "Titelleiste, Tabs, Uhrzeit, Verbindung und Warnungen.",
  "carte_panel_nom": "UCANESS: Panel",
  "carte_panel_desc": "Panel mit Titel im UCANESS-Stil, optional mit Karussell oder Tabs.",
  "carte_flow_nom": "UCANESS: Haus live",
  "carte_flow_desc": "Solar-, Netz-, Batterie- und Hausflüsse auf dem Bild deines Hauses.",
  "carte_note_nom": "UCANESS: einklappbarer Text",
  "carte_note_desc": "Auf wenige Zeilen gekürzter Text, per Antippen aufklappbar.",
  "carte_soc_nom": "UCANESS: Batterieladestand",
  "carte_soc_desc": "Ladering, gespeicherte Energie und Reserve über der Untergrenze.",
  "carte_app_nom": "UCANESS: Handybildschirm",
  "carte_app_desc": "Kompakte Kopfzeile, Karten in einer Spalte, Navigation unten.",
  "carte_status_nom": "UCANESS: Statusleiste",
  "carte_status_desc": "„Alles in Ordnung“ oder die aktiven Warnungen.",
  "carte_stats_nom": "UCANESS: Kennzahlen",
  "carte_stats_desc": "Zwei bis vier Zahlen nebeneinander.",
  "carte_info_nom": "UCANESS: Infozeile",
  "carte_info_desc": "Ein von einer Vorlage berechneter Satz, optional mit Link.",
  "carte_shortcuts_nom": "UCANESS: Verknüpfungen",
  "carte_shortcuts_desc": "Kacheln mit Symbol und Name zu einer Seite oder Detailansicht.",
  "carte_detail_nom": "UCANESS: erklärte Entscheidung",
  "carte_detail_desc": "Eine Entscheidung in klaren Worten, die Erklärung auf Wunsch.",
  "carte_ucan_nom": "UCANESS: Ucan",
  "carte_ucan_desc": "Ucan, die Batterie, die berät: ihr Ausdruck und der aktuelle Tipp.",
  "carte_hours_nom": "UCANESS: Stunde für Stunde",
  "carte_hours_desc": "Stundendiagramm des Tages, mit Auswahl oben.",
  "veh_titre": "Fahrzeug",
  "bcl_vue_liste": "Liste",
  "bcl_vue_carte": "Karte",
  "bcl_carte_aide": "Tippen Sie auf eine Markierung, um die Gemeinschaft zu sehen.",
  "bcl_carte_sans_centre": "Position der Gemeinde unbekannt: Karte nicht verfügbar.",
  "bcl_sans_position": "{n} ohne Position",
  "bcl_titre": "Geteilter Strom",
  "bcl_note": "Von Partnerplattformen veröffentlichte Gemeinschaften der Eigenversorgung rund um Ihre Gemeinde. Der Beitritt erfolgt auf der Plattform.",
  "bcl_commune": "Gemeinde",
  "bcl_commune_aide": "Name oder INSEE-Code",
  "bcl_rayon": "Radius",
  "bcl_km": "{km} km",
  "bcl_filtre_recrute": "Nimmt Haushalte auf",
  "bcl_chercher": "Suchen",
  "bcl_recherche": "Suche läuft…",
  "bcl_erreur": "Die Suche ist fehlgeschlagen: {message}",
  "bcl_commune_introuvable": "Gemeinde nicht gefunden. Prüfen Sie Name oder INSEE-Code.",
  "bcl_autour": "Rund um {commune}, {km} km",
  "bcl_aucune_plateforme": "keine Plattform angebunden",
  "bcl_demonstration": "Demonstration: Als „Beispiel“ markierte Gemeinschaften sind fiktiv.",
  "bcl_cache": "{nom} antwortet nicht: letzte bekannte Antwort angezeigt.",
  "bcl_muette": "{nom} antwortet nicht.",
  "bcl_aucune": "Für diese Gemeinde ist keine Gemeinschaft erfasst.",
  "bcl_ailleurs": "Auch suchen auf:",
  "bcl_recrute": "Nimmt Haushalte auf",
  "bcl_a_confirmer": "Zu bestätigen",
  "bcl_ne_recrute_pas": "Nimmt niemanden auf",
  "bcl_distance": "{km} km · {commune}",
  "bcl_etat_en_projet": "in Planung",
  "bcl_etat_en_service": "in Betrieb",
  "bcl_etat_complete": "voll",
  "bcl_etat_terminee": "beendet",
  "bcl_puissance": "{kwc} kWp",
  "bcl_pmo": "Organisator: {nom}",
  "bcl_tarif": "{prix} € je geteilter kWh",
  "bcl_ecart_hp": "{pct} % gegenüber Ihrem Hochtarif",
  "bcl_tarif_a_demander": "Preis auf Anfrage",
  "bcl_eligibilite": "Teilnahmeberechtigung beim Organisator prüfen.",
  "bcl_source": "Quelle: {plateformes}, aktualisiert am {date}",
  "bcl_rejoindre": "Beitreten",
  "carte_boucles_nom": "UCANESS geteilter Strom",
  "carte_boucles_desc": "Von Plattformen veröffentlichte Gemeinschaften der Eigenversorgung rund um eine Gemeinde.",
  "sv_titre": "Vorher geschätzt, nachher gemessen",
  "sv_en_cours": "Vergleich mit der Schätzung: Tag {n} von {total}",
  "sv_estime": "Geschätzt: {bas} bis {haut} € pro Jahr",
  "sv_mesure": "Gemessen: {euros} € pro Jahr ({kwh} kWh pro Jahr)",
  "sv_dans": "Innerhalb der geschätzten Spanne",
  "sv_en_dessous": "Unter der Schätzung ({pct} %)",
  "sv_au_dessus": "Über der Schätzung (+{pct} %)",
  "sv_sans_estimation": "Keine Schätzung vor dem Einbau (Verlauf zu kurz)",
  "sv_insuffisant": "Vergleich nicht möglich: gemessene Tage oder Preise fehlen",
  "sup_titre": "Verlauf je Gerät",
  "sup_aria": "Leistung jedes Geräts gegenüber der Sonne, über den Tag",
  "sup_aujourdhui": "Heute",
  "sup_hier": "Gestern",
  "sup_precedent": "Vorheriger Tag",
  "sup_suivant": "Nächster Tag",
  "sup_solaire": "Solar",
  "sup_maison": "Haus",
  "sup_chargement": "Verlauf wird geladen…",
  "sup_erreur": "Verlauf nicht verfügbar: {message}",
  "sup_aucun": "Kein Gerät anzuzeigen: in der Kartenoption „appareils“ hinzufügen.",
  "sup_energie": "{e} kWh",
  "sup_marche": "{h} h {m} in Betrieb",
  "carte_superpose_nom": "UCANESS Verlauf je Gerät",
  "carte_superpose_desc": "Leistung jedes Geräts über Solar und Haus gelegt, Tag für Tag.",
  "rg_titre": "Nutzungsziel · Simulator",
  "rg_note": "Wähle ein Gerät und sein Tagesziel: Ucan spielt die Regel Stunde für Stunde auf dem Überschuss vergangener Tage nach. Nur Berechnung, es wird nichts gesteuert.",
  "rg_appareil": "Gerät",
  "rg_autre": "Anderes Gerät",
  "rg_vehicule": "Fahrzeugladung",
  "rg_puissance": "Leistung (kW)",
  "rg_besoin": "Ziel (kWh pro Tag)",
  "rg_avant": "Vor",
  "rg_mode": "Modus",
  "rg_mode_surplus": "Nur Sonne",
  "rg_mode_surplus_puis_creuses": "Sonne, dann Niedertarif",
  "rg_mode_creuses": "Niedertarif",
  "rg_mode_programme": "Zeitfenster",
  "rg_part": "Solaranteil zum Start (%)",
  "rg_jours": "Nachgespielte Tage",
  "rg_n_jours": "{n} Tage",
  "rg_modulable": "Folgt dem Überschuss (regelbar)",
  "rg_simuler": "Simulieren",
  "rg_calcul": "Berechnung läuft…",
  "rg_tenu": "Ziel an {a} von {n} Tagen erreicht",
  "rg_soleil": "{p} % aus Sonne",
  "rg_energie": "Sonne {s} kWh · Netz {g} kWh",
  "rg_cout": "Kosten {c}",
  "rg_gain": "geschätzte Ersparnis {g}",
  "rg_gain_an": "etwa {g} € pro Jahr",
  "rg_legende": "Energie pro Tag, Sonne und Netz",
  "rg_legende_solaire": "Sonne",
  "rg_legende_reseau": "Netz",
  "rg_manque": "Ziel verfehlt",
  "rg_details": "Annahmen und Grenzen",
  "rg_hypotheses": "Annahmen",
  "rg_limites": "Grenzen",
  "rg_erreur": "Simulation nicht möglich: {message}",
  "carte_regle_nom": "UCANESS Nutzungsziel",
  "carte_regle_desc": "Nutzungsziel eines Geräts und Simulator der Regel über vergangene Tage (nur Berechnung).",
  "veh_pilotage": "Ladesteuerung",
  "veh_niv_non": "Nicht aktiviert",
  "veh_niv_non_txt": "Ucan steuert das Laden noch nicht. Aktivieren Sie es, damit Ucan eine Strategie vorschlägt und simuliert.",
  "veh_niv_observation": "Beobachtung",
  "veh_niv_observation_txt": "Ucan misst das Laden und lernt Ihre Gewohnheiten: Es wird nichts gesteuert.",
  "veh_niv_simulation": "Simulation",
  "veh_niv_simulation_txt": "Simulationstag {j} von {n}: Ucan entscheidet, steuert aber nichts.",
  "veh_seuil_demarrage": "Start ab {v} kW Solarüberschuss",
  "veh_seuil_max": "Leistung begrenzt auf {v} kW",
  "veh_seuil_cible": "{v} % bei Abfahrt angestrebt",
  "veh_seuil_cible_depart": "{v} % bei Abfahrt um {h} angestrebt",
  "veh_seuil_besoin": "Geschätzter Bedarf: {v} kWh pro Tag",
  "veh_seuil_soleil": "Solaranteil: etwa {v} %",
  "veh_gain": "Geschätzte Ersparnis: {bas} bis {haut} € pro Jahr",
  "veh_pourquoi": "Warum diese Wahl",
  "veh_hypotheses": "Annahmen",
  "veh_alternatives": "Andere mögliche Strategien",
  "veh_immediate": "Sofort laden",
  "veh_immediate_sim": "Simulation: Ucan speichert die Entscheidung, die Wallbox wird nicht gesteuert.",
  "veh_decision": "Entscheidung: {m}",
  "veh_absent": "Kein Fahrzeug: Einstellungen > Geräte & Dienste > UCANESS > Konfigurieren, dann „Ihr Elektrofahrzeug einrichten“.",
  "veh_soc_inconnu": "Ladestand unbekannt",
  "veh_cible": "Ziel {v} %",
  "veh_batterie": "{v} kWh nutzbar",
  "veh_recharge": "Laden mit {v} kW",
  "veh_planifier": "Laden planen",
  "veh_saisir_soc": "Aktueller Ladestand (%)",
  "veh_plan_titre": "Ladeplan (nur Berechnung)",
  "veh_depart": "Abfahrt {h}",
  "veh_plan_total": "{e} kWh · {c} · {s} % Solar",
  "veh_plan_incomplet": "Bei der Abfahrt fehlen {e} kWh.",
  "veh_plage_solaire": "Sonne",
  "veh_plage_reseau": "Netz, Hausbatterie gehalten",
  "veh_rien": "Bereits geladen: nichts zu tun.",
  "veh_photo": "Mein Foto",
  "veh_dessin": "Zurück zur Zeichnung",
  "veh_detourage": "Hintergrund wird entfernt… Das Foto bleibt in diesem Browser.",
  "veh_detourage_simple": "Einfaches Freistellen (einfarbiger Hintergrund): Toleranz einstellen.",
  "veh_tolerance": "Toleranz",
  "veh_utiliser": "Dieses Bild verwenden",
  "veh_annuler": "Abbrechen",
  "veh_envoi": "Wird gespeichert…",
  "veh_erreur": "Fehlgeschlagen: {e}",
  "carte_vehicle_nom": "UCANESS: Fahrzeug",
  "carte_vehicle_desc": "Ihr Elektroauto, sein Ladestand und der Ladeplan.",
  "veh_photo_ajouter": "Foto meines Autos hinzufügen",
  "ban_charge": "Die Batterie lädt",
  "ban_decharge": "Die Batterie versorgt das Haus",
  "ban_veille": "Batterie im Ruhezustand",
  "ban_achat": "Bezug aus dem Netz",
  "ban_injection": "Überschuss ins Netz eingespeist",
  "ban_fin_reseau": "Kein Netzbezug mehr",
  "ban_voiture": "Laden des Autos gestartet",
  "ban_voiture_fin": "Laden des Autos beendet",
  "ban_soleil": "Die Module produzieren",
  "ucan_nuit": "Zzz… gute Nacht!",
  "ucan_charge_soleil": "Ich tanke Sonne",
  "ucan_charge": "Ich lade mich auf",
  "ucan_tient": "Bei diesem Tempo halte ich bis {h} (≈ {n} h)",
  "ucan_tient_long": "Bei diesem Tempo halte ich über 24 h",
  "ucan_repos": "Alles läuft",
  "autonome": "100 % autark",
  "seuil_reseau": "Netzgrenze {v} kW",
  "carte_appareil_nom": "UCANESS Gerät (nur Anzeige)",
  "carte_appareil_desc": "Gerätekarte ohne Bedienknöpfe: Tippe, um die Details zu öffnen.",
  "appareils_titre": "Geräte",
  "appareils_sans_piece": "Weitere Geräte",
  "appareils_ouvrir": "Details von {nom} öffnen",
  "appareils_vide": "Kein Gerät erkannt.",
  "carte_appareils_nom": "UCANESS Geräte (automatische Liste)",
  "carte_appareils_desc": "Alle Geräte im Haus, ein Bereich pro Raum, nur zur Anzeige.",
  "carte_bilan_nom": "UCANESS Tagesbilanz",
  "carte_bilan_desc": "Autarkie, Sonne, Haus, Netz und Ersparnis des Tages.",
  "carte_forecast_nom": "UCANESS 5-Tage-Wetter",
  "carte_forecast_desc": "Das Wetter der nächsten Tage mit der erwarteten Sonne.",
  "bilan_autonomie": "Autarkie",
  "bilan_soleil": "Sonne",
  "bilan_maison": "Haus",
  "bilan_reseau": "Netz",
  "bilan_economie": "Ersparnis",
  "bilan_utilise": "{pct} % genutzt",
  "bilan_estimee": "geschätzt",
  "bilan_phrase": "Das Haus hat heute {pct} % seines Bedarfs gedeckt, mit {soleil} kWh Sonne.",
  "bilan_phrase_100": "Tag zu 100 % autark: {soleil} kWh Sonne, nichts aus dem Netz.",
  "aujourdhui": "Heute",
  "meteo_5_jours": "Wetter der nächsten 5 Tage",
  "meteo_attente": "Vorhersage folgt…",
  "resume_titre": "Mein Tag",
  "resume_soir": "Heute {soleil} kWh Sonne: Das Haus lief zu {pct} % ohne Netz, etwa {eco} € gespart. Schönen Abend!",
  "resume_soir_sans_eco": "Heute {soleil} kWh Sonne: Das Haus lief zu {pct} % ohne Netz. Schönen Abend!",
  "carte_gauge_nom": "UCANESS Zeigerinstrument",
  "carte_gauge_desc": "Zeigerinstrument für einen Messwert (Erzeugung, Eigenverbrauch…).",
  "outil_infos": "Infos des Tages",
  "outil_visite": "Rundgang",
  "outil_animations": "Animationen",
  "outil_cinema": "Kinomodus",
  "ucan_parler": "Mit Ucan sprechen",
  "outil_replay": "Tagesrückblick",
  "replay_charge": "Tag wird geladen…",
  "replay_vide": "Heute noch keine Messwerte.",
  "replay_arreter": "Rückblick beenden",
  "replay_titre": "Rückblick · {heure}",
  "carte_trophees_nom": "UCANESS Trophäen",
  "carte_trophees_desc": "Erzeugungsrekord und Tage mit 100 % Autarkie, aus dem Verlauf berechnet.",
  "trophee_record": "Erzeugungsrekord",
  "trophee_record_le": "am {date}",
  "trophee_record_battu": "Rekord heute gebrochen!",
  "trophee_autonomes": "Tage mit 100 % Autarkie",
  "trophee_derniere": "zuletzt am {date}",
  "trophee_aucune": "noch keine",
  "trophee_calcul": "Wird berechnet…",
  "trophee_indispo": "Verlauf nicht verfügbar",
  "anim_ucan": "Ucan in der Szene",
  "anim_ciel": "Bewegter Himmel (Vögel, Sterne, Schnee)",
  "anim_bandeau": "Ereignisbanner",
  "anim_reflet": "Spiegelung bei Regen",
  "infos_lever": "Sonnenaufgang",
  "infos_coucher": "Sonnenuntergang",
  "infos_meteo": "Wetter",
  "infos_batterie": "Batterie",
  "visite_etape": "Schritt {n} von {total}",
  "visite_solaire": "Die Solarmodule: die gerade erzeugte Leistung.",
  "visite_reseau": "Das Netz: was das Haus kauft oder bei zu viel Sonne zurückgibt.",
  "visite_batterie": "Die UHome-Batterie: ihr Ladestand und was sie aufnimmt oder abgibt. Tippe, um die Batterieseite zu öffnen.",
  "visite_maison": "Das Haus: was es gerade verbraucht.",
  "visite_borne": "Die Ladestation: das Laden des Autos.",
  "visite_suivant": "Weiter",
  "visite_fin": "Fertig",
  "carte_commandes_nom": "UCANESS Steuerung",
  "carte_commandes_desc": "Gesteuerte Geräte: Zustand, Priorität, Modus, Grund, nächste Aktion und Übersteuerung für 2, 4 oder 10 h.",
  "commandes_titre": "Steuerung",
  "commandes_simulation": "Simulation: nichts wird geschaltet",
  "commandes_vide": "Kein gesteuertes Gerät. Legen Sie eines in den Ucan-Optionen an.",
  "cmd_marche": "Ein",
  "cmd_arret": "Aus",
  "cmd_priorite": "Priorität {n}",
  "cmd_mode_surplus": "Überschuss",
  "cmd_mode_programme": "Zeitplan",
  "cmd_mode_manuel": "Manuell",
  "cmd_mode_arret": "Aus",
  "cmd_vehicule": "Fahrzeug",
  "cmd_derogation_marche": "Erzwungen ein · noch {reste}",
  "cmd_derogation_arret": "Erzwungen aus · noch {reste}",
  "cmd_lever": "Modus fortsetzen",
  "cmd_forcer_marche": "Einschalten erzwingen",
  "cmd_forcer_arret": "Ausschalten erzwingen",
  "cmd_recharger": "Jetzt laden",
  "cmd_suspendre": "Laden pausieren",
  "cmd_duree": "Dauer",
  "cmd_heures": "{n} h",
  "cmd_reste": "{h} h {m} min",
  "cmd_prochaine": "Danach: {action}",
  "cmd_erreur": "Aktion abgelehnt: {message}",
  "cmd_capacites": "Was Ucan steuern kann",
  "cmd_active": "Aktiviert",
  "cmd_non_active": "Nicht aktiviert",
  "cmd_il_manque": "Es fehlt: {liste}",
  "cmd_activer": "Aktivieren",
  "act_fermer": "Schließen",
  "act_avance": "Erweiterte Einstellungen der Integration",
  "act_il_faut": "Zuerst installieren:",
  "act_suite": "Ucan stellt dann einige Fragen zu Ihrer Ausstattung. Alles bleibt 7 Tage in der Simulation: ohne Ihre Zustimmung wird nichts geschaltet.",
  "act_installateur": "Diese Funktion erfordert einen Anschluss durch Ihren Installateur. Ucan aktiviert sie, sobald das Gerät erkannt wird.",
  "act_en_service": "Gerät erkannt: Die Funktion ist in Betrieb. Ucan kümmert sich darum, hier ist nichts einzustellen.",
  "act_detectee_attente": "Gerät erkannt. Die Funktion startet, sobald ihre Automatisierungen in Betrieb sind.",
  "act_commencer": "Starten",
  "act_plus_tard": "Später",
  "act_chargement": "Fragebogen wird geöffnet…",
  "act_introuvable": "UCANESS-Integration nicht gefunden.",
  "act_erreur": "Der Fragebogen konnte nicht fortgesetzt werden: {message}",
  "act_fini": "Gespeichert. Ucan simuliert die Steuerung 7 Tage lang vor jedem Befehl; verfolgen Sie sie auf dieser Seite.",
  "act_annuler": "Abbrechen",
  "act_valider": "Weiter",
  "act_chauffe_eau": "Ucan erwärmt das Wasser mit dem Solarüberschuss statt mit Netzstrom und hält Warmwasser für Ihren Bedarf bereit.",
  "act_piscine": "Ucan lässt die Poolpumpe laufen, wenn die Sonne mehr erzeugt, als das Haus verbraucht.",
  "act_pac": "Ucan verschiebt die Wärmepumpe in sonnige Stunden, innerhalb Ihrer Komfortgrenzen.",
  "act_recharge_ve": "Ucan lädt das Auto zuerst mit Sonne, dann bei Bedarf im Niedertarif, damit es zur Abfahrt bereit ist.",
  "act_limite_phase": "Ucan regelt die Ladeleistung pro Phase, damit Ihr Anschluss nie überschritten wird.",
  "act_pilotage_nuit": "Ucan lädt die Batterie nachts zum besten Preis, wenn die Sonne morgen nicht reicht.",
  "act_mode_alerte": "Vor einem angekündigten Ausfall füllt Ucan die Batterie, damit das Haus versorgt bleibt.",
  "prov_mesure": "Gemessen",
  "prov_estime": "Geschätzt",
  "prov_simule": "Simuliert",
  "prov_legende": "≈: geschätzt",
  "t_r_derogation": "Übersteuerung durch den Nutzer bis {fin}",
  "t_r_mode_arret": "Modus Aus",
  "t_r_mode_manuel": "Modus Manuell: Zustand bleibt dem Nutzer überlassen",
  "t_r_programme_dans": "Im Zeitplan",
  "t_r_programme_hors": "Außerhalb des Zeitplans",
  "t_r_complement_chaud": "Nachheizen: Speicher warm (Thermostat aus)",
  "t_r_complement_objectif": "Nachheizen im Niedertarif: {fait} h Heizen von {vise} h angestrebt",
  "t_r_complement_besoin": "Nachheizen im Niedertarif: das erwartete Warmwasser deckt den kommenden Bedarf nicht",
  "t_r_complement_couvert": "Kein Nachheizen: das erwartete Warmwasser deckt den kommenden Bedarf",
  "t_r_complement_atteint": "Kein Nachheizen: Heizziel erreicht",
  "t_r_hors_creneau": "Außerhalb des erlaubten Zeitfensters {debut}–{fin}",
  "t_r_mesure_absente": "Messung am Netzanschluss nicht verfügbar oder veraltet: Rückfall, Last aus",
  "t_r_marche_min": "Mindestlaufzeit von {min} min nicht erreicht",
  "t_r_arret_min": "Mindestpause von {min} min nicht erreicht",
  "t_r_bascules": "{n} Schaltvorgänge in dieser Stunde: Zustand bleibt",
  "t_r_thermostat": "Speicher warm (Thermostat aus): Überschuss geht an die nächsten Lasten",
  "t_r_surplus_ok": "Verfügbarer Überschuss {dispo} W, Bedarf {besoin} W (Priorität {priorite})",
  "t_r_surplus_insuffisant": "Verfügbarer Überschuss {dispo} W reicht nicht für {besoin} W (Priorität {priorite})",
  "t_p_fin_derogation": "Übersteuerung endet um {fin}, zurück zum üblichen Modus",
  "t_p_programme": "Zeitplan: Wechsel um {heure}",
  "t_p_complement": "Nachheizen im Niedertarif um {heure} bei Bedarf",
  "t_p_creneau": "Erlaubtes Zeitfenster ab {heure}",
  "t_p_surplus": "Folgt dem Solarüberschuss",
  "t_v_observer": "Ladung wird nur beobachtet: nichts zu steuern",
  "t_v_debranche": "Fahrzeug nicht angeschlossen",
  "t_v_cible": "Ziel von {cible} % erreicht",
  "t_v_arret_utilisateur": "Ladung vom Nutzer gestoppt bis {fin}",
  "t_v_immediate_impossible": "Sofortladung angefordert: unter der Bezugsgrenze nicht möglich",
  "t_v_immediate": "Sofortladung angefordert bis {fin}: {p} W",
  "t_v_depart_impossible": "Abfahrt um {depart}: Ladung unter der Bezugsgrenze nicht möglich",
  "t_v_depart": "Abfahrt um {depart}: {kwh} kWh zu laden, Ladung mit {p} W",
  "t_v_creuses_impossible": "Niedertarif: keine Leistung unter der Bezugsgrenze verfügbar",
  "t_v_creuses": "Niedertarif: Ladung mit {p} W",
  "t_v_hors_creuses": "Außerhalb des Niedertarifs: Warten",
  "t_v_mesure_absente": "Messung am Netzanschluss nicht verfügbar: keine Solarladung",
  "t_v_surplus_a": "Überschuss {surplus} W: Ladung mit {a} A",
  "t_v_surplus_w": "Überschuss {surplus} W: Ladung mit {p} W",
  "t_v_surplus_w_lent": "Überschuss {surplus} W: Ladung mit {p} W (Batteriezange: langsame Last)",
  "t_v_surplus_insuffisant": "Überschuss {surplus} W reicht nicht für {besoin} W",
  "t_v_strategie_inconnue": "Unbekannte Strategie: nichts",
  "t_vp_fin_derogation": "Übersteuerung endet um {fin}, zurück zur Strategie",
  "t_vp_creuses": "Niedertarif um {heure}",
  "t_vp_creuses_depart": "Niedertarif um {heure}, Abfahrt um {depart}",
  "t_vp_depart": "Abfahrt geplant um {depart}",
  "t_fonction_suivi": "Batterieüberwachung",
  "t_fonction_mise_en_service": "Inbetriebnahme per QR-Code",
  "t_fonction_pilotage_nuit": "Nachtladung",
  "t_fonction_surplus": "Überschussmessung",
  "t_fonction_chauffe_eau": "Warmwasser mit Überschuss",
  "t_fonction_eau_chaude_mesuree": "Warmwasser nach Ihren Gewohnheiten",
  "t_fonction_piscine": "Pool mit Überschuss",
  "t_fonction_pac": "Wärmepumpe mit Überschuss",
  "t_fonction_solaire_ac": "Solar der Mikrowechselrichter",
  "t_fonction_recharge_ve": "Fahrzeugladung mit Überschuss",
  "t_fonction_limite_phase": "Ladung mit Phasenbegrenzung",
  "t_fonction_mode_alerte": "Alarmmodus vor einem Stromausfall",
  "t_apport_mesure_uhome": "die Telemetrie des UHome",
  "t_apport_mesure_reseau": "ein Zähler am Netzanschluss",
  "t_apport_mesure_par_phase": "eine Messung pro Phase",
  "t_apport_relais_chauffe_eau": "ein Relais am Warmwasserspeicher",
  "t_apport_relais_piscine": "ein Relais an der Poolpumpe",
  "t_apport_commande_pac": "eine kompatible Steuerung der Wärmepumpe",
  "t_apport_sonde_eau_chaude": "ein Warmwassersensor (Temperaturfühler des Speichers oder Warmwasserzähler)",
  "t_apport_borne_modulable": "eine steuerbare Wallbox",
  "t_apport_prise_pilotee": "eine gesteuerte verstärkte Steckdose",
  "t_apport_passerelle_pv": "ein Solar-Gateway (Mikrowechselrichter)",
  "t_apport_sortie_secours": "der Anschluss des Notstromausgangs",
  "t_apport_prevision_solaire": "eine Solarertragsprognose",
  "t_apport_tarif": "der Stromvertrag",
  "t_ou": "{a} oder {b}",
  "t_en_attente": "{titre} · wartet auf: {liste}",
  "t_b_titre_inconnu": "Speicher vor der Einrichtung bestimmen",
  "t_b_titre_thermo": "Wärmepumpen-Speicher: Steuerung über den Photovoltaik-Eingang",
  "t_b_titre_resistif": "Elektrischer Speicher: Relais an der Schützsteuerung",
  "t_b_section_materiel": "Material",
  "t_b_section_cablage": "Verkabelung",
  "t_b_section_reglages": "Einstellungen",
  "t_b_section_valider": "Zu prüfen",
  "t_b_section_plus_loin": "Weiterführend",
  "t_b_section_completer": "Zu ergänzen",
  "t_b_plaque": "Sehen Sie auf das Typenschild: ein Kältemittel (R134a, R290, R513A…) oder eine Wärmepumpenleistung bedeutet einen Wärmepumpenspeicher; eine einzige Heizstableistung (1.500 bis 3.000 W) bedeutet einen elektrischen Speicher.",
  "t_b_revenir": "Kommen Sie dann mit der Technik zu diesem Schritt zurück.",
  "t_b_manque_technologie": "Speichertechnik",
  "t_b_manque_puissance_pac": "Leistung der Wärmepumpe (Typenschild)",
  "t_b_manque_puissance_resistance": "Leistung des Heizstabs (Typenschild)",
  "t_b_manque_commande": "aktuelle Ansteuerung (Niedertarif-Schütz oder Dauerversorgung)",
  "t_b_plus_loin_capteur": "Ein Warmwassersensor (Temperaturfühler des Speichers oder Zähler am Warmwasserausgang): Ucan lernt in 14 Tagen, wann der Haushalt Warmwasser zapft, und heizt im Niedertarif nur, was für den kommenden Bedarf fehlt, mit einer Komfortreserve.",
  "t_b_valider_electricien": "Verkabelung durch eine qualifizierte Elektrofachkraft nach den geltenden Normen.",
  "t_b_valider_simulation": "Ucan bleibt 7 Tage in der Simulation; kein Relais wird ohne Ihre Zustimmung geschaltet.",
  "t_b_reg_pince": "Ohne Zähler am Netzanschluss nutzt Ucan die Batteriezange (alle 15 s gelesen): Mindestlauf- und Pausenzeit von {min} min.",
  "t_b_reg_local": "Lokaler Zähler vorhanden: Mindestlauf- und Pausenzeit von {min} min.",
  "t_b_thermo_materiel": "Ein potenzialfreies Relais, steuerbar durch Home Assistant.",
  "t_b_thermo_cablage_pv": "Potenzialfreier Kontakt des Relais am Photovoltaik-Eingang (PV) des Speichers, laut Anleitung.",
  "t_b_thermo_cablage_alim": "Niemals die Stromversorgung des Speichers trennen: der Verdichter muss seine Regelung behalten.",
  "t_b_thermo_reg_pv": "PV-Modus des Speichers aktivieren (Installateurmenü) und die Solltemperatur im Solarmodus wählen.",
  "t_b_thermo_reg_puissance": "Anzugebende Leistung: die der Wärmepumpe, ohne elektrische Zusatzheizung.",
  "t_b_thermo_valider_borne": "PV-Klemme und Solarsollwert: in der Herstelleranleitung prüfen; teilt sich die Klemme das Niedertarif-Signal, entscheidet die Elektrofachkraft über den Anschluss.",
  "t_b_res_materiel_relais": "Ein potenzialfreies Relais, steuerbar durch Home Assistant, an der Schützspule.",
  "t_b_res_materiel_mesure": "Optional: eine Leistungsmessung des Speichers (Messmodul oder Zange). Ucan sieht dann, wann der Thermostat abgeschaltet hat, und gibt den Überschuss an die nächsten Lasten.",
  "t_b_res_reg_part": "Solaranteil 100 %: der Speicher startet nur, wenn der Überschuss seine volle Leistung deckt. Ein geringerer Anteil lässt ihn früher starten und nimmt den Rest aus dem Netz.",
  "t_b_res_valider_contacteur": "Schütz passend zur Speicherleistung: das Relais trägt nie selbst die Leistung.",
  "t_b_res_valider_hygiene": "Wasserhygiene: ein elektrischer Speicher muss regelmäßig 55-60 °C erreichen; Thermostateinstellung prüfen.",
  "t_b_hc_parallele": "Relais PARALLEL zum Niedertarif-Kontakt an der Spule des Tag/Nacht-Schützes.",
  "t_b_hc_ouvert": "Relais offen: der Speicher heizt nachts wie heute (Zustand während der Simulation). Relais geschlossen: er heizt auch tagsüber mit Überschuss.",
  "t_b_hc_auto": "Der Schütz bleibt auf „Auto“; die Nacht bleibt die Reserve, wenn die Sonne nicht gereicht hat.",
  "t_b_perm_serie": "Relais in Reihe an der Spule eines Leistungsschützes, das den Speicher versorgt.",
  "t_b_perm_simulation": "Während der Simulation das Relais geschlossen lassen: der Speicher bleibt wie heute versorgt.",
  "t_b_perm_complement": "Ucan schaltet den Speicher im Niedertarif wieder ein, wenn der Überschuss des Tages keine {h} h Heizen ergeben hat.",
  "t_e_pas_de_complement": "Verfügbares Warmwasser {dispo} kWh, Bedarf bis {fenetre} Uhr {besoin} kWh + Reserve {reserve} kWh: kein Nachheizen",
  "t_e_complement": "Nachheizen von {complement} kWh: verfügbar {dispo} kWh, Bedarf bis {fenetre} Uhr {besoin} kWh + Reserve {reserve} kWh",
  "t_rc_titre_observer": "Ladung beobachten und Ihre Gewohnheiten lernen",
  "t_rc_titre_surplus_seul": "Mit Sonne laden, mit Sicherheitsnachladung vor der Abfahrt",
  "t_rc_titre_surplus_puis_creuses": "Zuerst Sonne, Nachladung im Niedertarif",
  "t_rc_titre_heures_creuses": "Im Niedertarif laden",
  "t_rc_titre_surplus_puis_programme": "Zuerst Sonne, geplante Nachladung vor der Abfahrt",
  "t_rc_resume_aucun": "Keine Ladung zu Hause angegeben: Ucan hat vorerst nichts zu steuern.",
  "t_rc_resume_suivi": "Die Ladung wird gemessen, ist aber nicht steuerbar: Ucan beobachtet sie, lernt Ihre Gewohnheiten und beziffert, was eine Steuerung bringen würde.",
  "t_rc_conseil_rendre_pilotable": "Eine geschaltete Steckdose oder eine steuerbare Wallbox würde das Laden mit Solarüberschuss ermöglichen.",
  "t_rc_motif_mono": "Das Auto lädt nur einphasig: die dreiphasige Wallbox arbeitet einphasig, was die Startschwelle senkt (gut für den Überschuss).",
  "t_rc_conseil_1p3p": "Dreiphasig startet die Ladung erst ab {seuil} kW Überschuss. Kann die Wallbox auf einphasig umschalten, sinkt die Schwelle auf {seuil_mono} kW.",
  "t_rc_manque_puissance_vehicule": "Ladeleistung des Fahrzeugs",
  "t_rc_motif_plafond": "Die Ladung wird auf {plafond} kW begrenzt, um den Anschlusswert nicht zu überschreiten.",
  "t_rc_manque_puissance_souscrite": "Anschlussleistung",
  "t_rc_hyp_conso": "Verbrauch des Fahrzeugs angenommen mit {conso} kWh/100 km",
  "t_rc_manque_km": "Kilometer pro Tag",
  "t_rc_manque_presence": "Auto tagsüber zu Hause",
  "t_rc_hyp_captation": "Genutzter Anteil des Überschusses bei einer Startschwelle von {seuil} kW: {pct} %",
  "t_rc_hyp_surplus": "Gemessener Überschuss {surplus} kWh/Tag über {jours} Tage (nach der Hausbatterie), ohne saisonale Korrektur",
  "t_rc_manque_14j": "14 Tage Überschussmessungen",
  "t_rc_motif_couverture": "Der Solarüberschuss deckt etwa {pct} % Ihres täglichen Bedarfs.",
  "t_rc_motif_soleil_creuses": "Die Sonne deckt etwa {pct} % des Bedarfs; der Rest wird im Niedertarif ergänzt.",
  "t_rc_motif_soleil_programme": "Die Sonne deckt etwa {pct} % des Bedarfs; der Rest wird vor der Abfahrt zum günstigsten Zeitpunkt ergänzt.",
  "t_rc_motif_creuses_faible": "Der verfügbare Überschuss, wenn das Auto da ist, ist gering: der Niedertarif ist die günstigste Quelle.",
  "t_rc_motif_creuses_attente": "Bis genügend Messungen vorliegen, ist der Niedertarif die sicherste Wahl.",
  "t_rc_motif_sans_creuses": "Ohne Niedertarif nimmt Ucan den Überschuss, wenn es welchen gibt, und ergänzt vor der Abfahrt.",
  "t_rc_conseil_puissance": "Im Niedertarif lädt die Ausstattung höchstens {hc} kWh bei einem Bedarf von {besoin} kWh pro Tag: eine verstärkte Steckdose oder eine stärkere Wallbox wäre hilfreich.",
  "t_rc_conseil_prise_classique": "Eine normale Steckdose ist nicht für lange, wiederholte Ladungen gemacht: eine verstärkte Steckdose oder eine Wallbox ist sicherer (Rat einer Elektrofachkraft).",
  "t_rc_motif_tout_ou_rien": "Die Steckdose lädt im Ein/Aus-Betrieb mit {p} kW: Ucan startet sie nur, wenn der Überschuss diese Leistung einige Minuten deckt.",
  "t_rc_conseil_reprise": "Prüfen Sie, ob das Auto nach einer Unterbrechung selbst weiterlädt: sonst kann die Steuerung über die Steckdose das Auto ungeladen lassen.",
  "t_rc_conseil_mesure": "Eine Messung der Ladeleistung würde jeden Befehl überprüfbar machen und Ihre Gewohnheiten schneller lernen lassen.",
  "t_rc_motif_batterie": "Die Hausbatterie wird nicht ins Auto entleert: sie bleibt abends für das Haus.",
  "t_rc_hyp_gain": "Ersparnis: Solar-kWh im Auto × (vermiedener Preis − Einspeisevergütung), untere Spanne bei 70 % für Tage, an denen das Auto weg ist",
  "t_rc_pour_surplus_seul": "Niedrigste Kosten",
  "t_rc_contre_surplus_seul": "Ladung an Tagen ohne Sonne unsicher",
  "t_rc_pour_surplus_puis_creuses": "Guter Kompromiss aus Kosten und Sicherheit",
  "t_rc_contre_surplus_puis_creuses": "Ein Teil wird aus dem Netz gekauft",
  "t_rc_pour_heures_creuses": "Ladung jeden Morgen garantiert",
  "t_rc_contre_heures_creuses": "Der Solarüberschuss geht ins Netz",
  "t_rc_pour_surplus_puis_programme": "Zuerst Sonne, ohne Niedertarif",
  "t_rc_contre_surplus_puis_programme": "Nachladung zum vollen Preis",
  "t_rc_manque_depart": "übliche Abfahrtszeit",
  "t_rc_resume_simple": "{titre}.",
  "t_rc_resume": "{titre}: etwa {kwh} kWh pro Tag, {cible} % bei Abfahrt angestrebt.",
  "t_rc_resume_soleil": "{titre}: etwa {kwh} kWh pro Tag, davon {pct} % aus Sonne, {cible} % bei Abfahrt angestrebt.",
  "t_rc_resume_depart": "{titre}: etwa {kwh} kWh pro Tag, {cible} % bei der Abfahrt um {depart} angestrebt.",
  "t_rc_resume_soleil_depart": "{titre}: etwa {kwh} kWh pro Tag, davon {pct} % aus Sonne, {cible} % bei der Abfahrt um {depart} angestrebt.",
  "t_s_module_chauffe_eau": "ein Relais am Warmwasserspeicher",
  "t_s_module_recharge": "eine gesteuerte verstärkte Steckdose oder eine steuerbare Wallbox",
  "t_s_module_secours": "der Anschluss des Notstromausgangs (LOAD) des UHome",
  "t_s_techno_resistif": "elektrisch",
  "t_s_techno_thermodynamique": "Wärmepumpe",
  "t_s_techno_inconnu": "Speichertyp nicht angegeben",
  "t_s_hyp_ballon": "Gemessene Einspeisung in den Speicher umgeleitet, begrenzt auf {max} kWh pro Tag ({technologie})",
  "t_s_hyp_ballon_fourchette": "Gemessene Einspeisung in den Speicher umgeleitet, begrenzt auf {min} bis {max} kWh pro Tag ({technologie})",
  "t_s_hyp_ecart_detail": "Preisdifferenz {ecart} €/kWh (vermiedener Strom {evite}, Einspeisung {revente})",
  "t_s_hyp_ecart": "Preisdifferenz {ecart} €/kWh",
  "t_s_hyp_extrapolation": "Hochrechnung aufs Jahr ohne saisonale Korrektur",
  "t_s_hyp_recharge": "Ladung von {kwh} kWh pro Tag in den Überschuss verschiebbar (Auto zu Hause)",
  "t_s_hyp_batterie_pleine": "Batterie voll, {kwh} kWh nutzbar",
  "t_s_hyp_conso_moyenne": "Durchschnittsverbrauch des Hauses {kw} kW, ohne Solar",
  "t_s_hyp_circuits": "Notstromkreise mit dem Installateur festzulegen: die tatsächliche Autonomie hängt davon ab, was angeschlossen ist",
  "t_b_section_titre": "**{titre}**:",
  "t_prov_detail_grid_power": "Berechnet: Haus + Batterie − Solar. Die Anlage hat keine Messung am Netzanschluss.",
  "t_prov_detail_portail": "Schätzung des UCanPower-Portals, alle 5 Minuten aktualisiert: keine aktuelle Messung am Netzanschluss.",
  "t_rg_hyp_prix": "Verwendete Preise: Hochtarif {hp} €/kWh, Ergänzung {hc} €/kWh, Einspeisevergütung {injection} €/kWh",
  "t_rg_hyp_reference": "Ersparnis: dieselbe Energie aus dem Netz zum Ergänzungspreis, abzüglich des nicht mehr verkauften Überschusses",
  "t_rg_lim_horaire": "Stundenraster: innerhalb einer Stunde gilt der Überschuss als gleichmäßig.",
  "t_rg_lim_apres_batterie": "Tatsächlich eingespeister Überschuss, nach dem Hausspeicher: Die Regel nimmt dem Speicher nichts weg.",
  "t_rg_lim_passe": "Nachspielen vergangener Tage: Wetter und Gewohnheiten können künftig abweichen.",
  "t_rg_lim_tout_ou_rien": "Ein/Aus: Das Gerät startet nur, wenn der Überschuss {part} % seiner Leistung deckt.",
  "t_rg_lim_peu_de_jours": "Nur {n} vollständige Tage (empfohlenes Minimum: {mini}): Ergebnis wenig aussagekräftig.",
  "t_s_hyp_suivi_mesure": "Gemessener Gewinn: Energie, die das Modul in den 30 Tagen nach seiner Installation aus dem Überschuss bezogen hat, multipliziert mit der Preisdifferenz",
  "t_pv_nom_champ": "Strang {n}",
  "t_pv_champ_arrete": "Die Module von {champ} erzeugen seit {heure} nichts mehr, während der andere Strang {kw} kW liefert: Schutzschalter oder Kabel prüfen",
  "t_pv_ecart": "Die Module von {champ} erzeugen im Vergleich zum anderen Strang {pct} % weniger als üblich, an {jours} der letzten 5 sonnigen Tage: neue Verschattung oder Verschmutzung",
  "t_pv_rendement": "Bei klarem Himmel erzeugen die Module {pct} % weniger als üblich: Verschmutzung oder neue Verschattung",
  "t_pv_rendement_perte": "Bei klarem Himmel erzeugen die Module {pct} % weniger als üblich: Verschmutzung oder neue Verschattung. Eine Reinigung brächte etwa {kwh} kWh pro Monat zurück",
  "carte_bilan_periode_nom": "UCANESS Bilanz nach Zeitraum",
  "carte_bilan_periode_desc": "Energiebilanz für Tag, Woche, Monat oder einen gewählten Zeitraum: Autarkie, Eigenverbrauch, Solar, Bezug, Einspeisung, Batterie.",
  "bp_titre": "Bilanzzeitraum",
  "bp_jour": "Tag",
  "bp_semaine": "Woche",
  "bp_mois": "Monat",
  "bp_periode": "Zeitraum",
  "bp_du": "Vom",
  "bp_au": "bis",
  "bp_precedent": "Vorheriger Zeitraum",
  "bp_suivant": "Nächster Zeitraum",
  "bp_sans_entite": "Energiezähler des UHome nicht gefunden.",
  "bp_erreur": "Bilanz nicht verfügbar: {message}",
  "bp_chargement": "Bilanz wird berechnet…",
  "bp_graphique": "Solar und Netzbezug, Schritt für Schritt",
  "bp_autoproduction": "Autarkie",
  "bp_autoproduction_aide": "Anteil des Hauses ohne Netzbezug gedeckt",
  "bp_autoconsommation": "Eigenverbrauch",
  "bp_autoconsommation_aide": "Anteil des Solarstroms vor Ort genutzt",
  "bp_solaire": "Solar",
  "bp_maison": "Haus",
  "bp_achat": "Netzbezug",
  "bp_revente": "Einspeisung",
  "bp_charge": "Batterie geladen",
  "bp_dont_reseau": "davon Netz {kwh}",
  "bp_decharge": "Batterie entladen",
  "bp_boucle": "Bilanz auf {pct} % genau ausgeglichen (Umwandlungsverluste).",
  "bp_boucle_ecart": "Bilanzabweichung von {pct} %: Zähler im Zeitraum unvollständig?"
 },
 "it": {
  "meteo": "Meteo: {etat}",
  "vues": "Viste",
  "alertes_en_cours": "{n} avviso/i attivo/i",
  "aucune_alerte": "Nessun avviso",
  "cloud_en_ligne": "Collegamento al cloud attivo",
  "cloud_perdu": "Collegamento al cloud perso",
  "deplier": "Espandi",
  "reduire": "Riduci",
  "afficher": "Mostra {titre}",
  "lire_la_suite": "Leggi tutto",
  "navigation": "Navigazione",
  "fermer": "Chiudi",
  "replacer": "Riposiziona",
  "flux_direct": "Flusso di energia in tempo reale",
  "solaire": "Solare",
  "reseau": "Rete",
  "batterie": "Batteria",
  "maison": "Casa",
  "onduleur": "Inverter",
  "panneaux_solaires": "Pannelli solari",
  "recharge": "Ricarica",
  "borne": "Colonnina",
  "injection": "immissione",
  "bat_chargement": "In carica",
  "bat_decharge": "In scarica",
  "bat_veille": "Standby",
  "en_charge": "in carica",
  "en_decharge": "in scarica",
  "au_repos": "a riposo",
  "batterie_a": "Batteria al {soc} %, {etat}",
  "uhome_batterie_a": "UHome: batteria al {soc} %, {etat}",
  "ouvrir_page_batterie": "Apri la pagina della batteria",
  "en_attente_mesures": "in attesa delle misure",
  "en_direct": "in tempo reale · letto {age} fa",
  "batterie_deux_points": "Batteria: ",
  "onduleur_mode": "Inverter: {mode}",
  "scene_soleil": "Il sole produce {kw} kW.",
  "scene_batterie": "La batteria è {etat}.",
  "scene_batterie_soc": "La batteria è {etat} al {soc} %.",
  "scene_maison": "La casa consuma {kw} kW.",
  "scene_achat": "Prelievo dalla rete.",
  "scene_injection": "Immissione in rete.",
  "scene_voiture": "Auto in carica.",
  "scene_mode_autoconsommation": "autoconsumo",
  "scene_mode_arbitrage": "arbitraggio orario",
  "scene_mode_secours": "emergenza",
  "mode_autoconsommation": "Autoconsumo",
  "mode_arbitrage": "Arbitraggio orario",
  "mode_secours": "Emergenza",
  "borne_en_charge": "in carica",
  "borne_libre": "libera",
  "borne_en_pause": "in pausa",
  "borne_programmee": "programmata",
  "borne_branchee": "collegata",
  "borne_hors_ligne": "offline",
  "borne_en_defaut": "in errore",
  "borne_indisponible": "non disponibile",
  "borne_inconnue": "sconosciuto",
  "charge_de_la_batterie": "Carica della batteria: {v}",
  "indisponible": "non disponibile",
  "charge_majuscules": "CARICA",
  "stockee": "Accumulata",
  "avant_plancher": "Sopra il minimo",
  "batterie_etat": "Batteria: {v}",
  "charge_indisponible": "carica non disponibile",
  "simulation": "Simulazione",
  "en_reserve": "In riserva",
  "utilisable_avant_plancher": "Utilizzabile sopra il minimo",
  "plancher": "Minimo {v} %",
  "tout_va_bien": "Tutto bene",
  "n_alertes": "{n} avvisi: ",
  "pourquoi": "Perché?",
  "chargement": "Caricamento…",
  "journal_indisponible": "Registro non disponibile.",
  "journal_vide": "Nessuna voce nel periodo.",
  "journal_simulation": "simulazione",
  "historique_indisponible": "Cronologia non disponibile",
  "pas_de_mesure": "Ancora nessuna misura oggi",
  "prevu": "previsto",
  "de_a": "{nom}: da {min} a {max}",
  "heure_en_cours": "barra sfumata: ora in corso",
  "pointilles_prevision": "tratteggio: previsione",
  "graphique_heures": "Grafico ora per ora",
  "nom_heures": "{nom} ora per ora",
  "un_conseil": "Un consiglio",
  "je_le_fais": "Lo faccio",
  "pas_maintenant": "Non ora",
  "ne_plus_proposer": "Non proporlo più",
  "alerte_conseils_attendront": "C'è un avviso in corso: {noms}. I consigli aspetteranno.",
  "ucan_tout_va_bien": "Tutto bene. Ti avviserò quando un gesto ne varrà la pena.",
  "calcul_en_cours": "Sto calcolando con le tue misure…",
  "calcul_impossible": "Calcolo impossibile: {erreur}",
  "sur_vos_jours": "Sugli ultimi {jours} giorni di misure (stima {fiabilite}):",
  "fiab_fiable": "affidabile",
  "fiab_indicatif": "indicativa",
  "fiab_insuffisant": "insufficiente",
  "contrat_actuel_par_an": "Contratto attuale: {montant} all'anno.",
  "offre_par_an": "{nom}: {montant} all'anno",
  "prix_a_verifier": "Verifica i prezzi con il fornitore prima di cambiare.",
  "puissance_garder": "Picco prelevato dalla rete: {pointe} kVA in {jours} giorni. La tua potenza di {actuelle} kVA è adeguata: {reco} kVA basterebbero con il {marge} % di margine.",
  "puissance_baisser": "Picco prelevato dalla rete: {pointe} kVA in {jours} giorni. La tua potenza di {actuelle} kVA potrebbe scendere: {reco} kVA basterebbero con il {marge} % di margine.",
  "puissance_augmenter": "Picco prelevato dalla rete: {pointe} kVA in {jours} giorni. La tua potenza di {actuelle} kVA è troppo bassa: servirebbero {reco} kVA con il {marge} % di margine.",
  "et_si": "E se…",
  "q_contrat": "cambiassi contratto?",
  "q_puissance": "cambiassi potenza?",
  "erreur_inconnue": "errore sconosciuto",
  "ucan_conseil_attend": "Ucan: ti aspetta un consiglio",
  "ucan_alerte": "Ucan: c'è un avviso in corso",
  "err_layout": "ucaness-layout-card: «columns» è obbligatorio (elenco di colonne con «cards»).",
  "err_panel": "ucaness-panel-card: indica «cards» o «slides».",
  "err_note": "ucaness-note-card: indica «content» (testo markdown) o «card».",
  "err_app": "ucaness-app-card: «cards» è obbligatorio.",
  "err_stats": "ucaness-stats-card: «items» è obbligatorio.",
  "err_info": "ucaness-info-card: indica «template» o «text».",
  "err_shortcuts": "ucaness-shortcuts-card: «items» è obbligatorio.",
  "err_detail": "ucaness-detail-card: indica «headline» o «headline_template».",
  "err_hours_tabs": "ucaness-hours-card: «tabs» è obbligatorio.",
  "err_hours_stat": "ucaness-hours-card: ogni scheda richiede «statistic».",
  "carte_layout_nom": "UCANESS: layout",
  "carte_layout_desc": "Intestazione e colonne della dashboard UCANESS HOME ASSISTANT.",
  "carte_header_nom": "UCANESS: intestazione",
  "carte_header_desc": "Barra del titolo, schede, ora, collegamento e avvisi.",
  "carte_panel_nom": "UCANESS: pannello",
  "carte_panel_desc": "Pannello con titolo in stile UCANESS, con carosello o schede facoltativi.",
  "carte_flow_nom": "UCANESS: casa in tempo reale",
  "carte_flow_desc": "Flussi solare, rete, batteria e casa sull'immagine della tua casa.",
  "carte_note_nom": "UCANESS: testo comprimibile",
  "carte_note_desc": "Testo ridotto a poche righe, espanso con un tocco.",
  "carte_soc_nom": "UCANESS: carica batteria",
  "carte_soc_desc": "Anello di carica, energia accumulata e riserva sopra il minimo.",
  "carte_app_nom": "UCANESS: schermo del telefono",
  "carte_app_desc": "Intestazione compatta, schede in una colonna, navigazione in basso.",
  "carte_status_nom": "UCANESS: barra di stato",
  "carte_status_desc": "«Tutto bene» o gli avvisi in corso.",
  "carte_stats_nom": "UCANESS: cifre chiave",
  "carte_stats_desc": "Da due a quattro cifre affiancate.",
  "carte_info_nom": "UCANESS: riga informativa",
  "carte_info_desc": "Una frase calcolata da un modello, con link facoltativo.",
  "carte_shortcuts_nom": "UCANESS: scorciatoie",
  "carte_shortcuts_desc": "Riquadri con icona e nome verso una pagina o una scheda.",
  "carte_detail_nom": "UCANESS: decisione spiegata",
  "carte_detail_desc": "Una decisione in parole semplici, la spiegazione su richiesta.",
  "carte_ucan_nom": "UCANESS: Ucan",
  "carte_ucan_desc": "Ucan, la batteria che consiglia: la sua espressione e il consiglio del momento.",
  "carte_hours_nom": "UCANESS: ora per ora",
  "carte_hours_desc": "Grafico della giornata ora per ora, con una scelta in alto.",
  "veh_titre": "Veicolo",
  "bcl_vue_liste": "Elenco",
  "bcl_vue_carte": "Mappa",
  "bcl_carte_aide": "Toccate un segnaposto per vedere la comunità.",
  "bcl_carte_sans_centre": "Posizione del comune sconosciuta: mappa non disponibile.",
  "bcl_sans_position": "{n} senza posizione",
  "bcl_titre": "Elettricità condivisa",
  "bcl_note": "Comunità di autoconsumo collettivo pubblicate dalle piattaforme partner attorno al vostro comune. L'adesione avviene sulla piattaforma.",
  "bcl_commune": "Comune",
  "bcl_commune_aide": "Nome o codice INSEE",
  "bcl_rayon": "Raggio",
  "bcl_km": "{km} km",
  "bcl_filtre_recrute": "Recluta famiglie",
  "bcl_chercher": "Cerca",
  "bcl_recherche": "Ricerca in corso…",
  "bcl_erreur": "La ricerca non è riuscita: {message}",
  "bcl_commune_introuvable": "Comune non trovato. Verificate il nome o il codice INSEE.",
  "bcl_autour": "Attorno a {commune}, {km} km",
  "bcl_aucune_plateforme": "nessuna piattaforma collegata",
  "bcl_demonstration": "Dimostrazione: le comunità segnate «esempio» sono fittizie.",
  "bcl_cache": "{nom} non risponde: mostrata l'ultima risposta nota.",
  "bcl_muette": "{nom} non risponde.",
  "bcl_aucune": "Nessuna comunità censita per questo comune.",
  "bcl_ailleurs": "Cercate anche su:",
  "bcl_recrute": "Recluta famiglie",
  "bcl_a_confirmer": "Da confermare",
  "bcl_ne_recrute_pas": "Non recluta",
  "bcl_distance": "{km} km · {commune}",
  "bcl_etat_en_projet": "in progetto",
  "bcl_etat_en_service": "in funzione",
  "bcl_etat_complete": "al completo",
  "bcl_etat_terminee": "conclusa",
  "bcl_puissance": "{kwc} kWp",
  "bcl_pmo": "Organizzatore: {nom}",
  "bcl_tarif": "{prix} € per kWh condiviso",
  "bcl_ecart_hp": "{pct} % rispetto alla vostra fascia di punta",
  "bcl_tarif_a_demander": "Prezzo su richiesta",
  "bcl_eligibilite": "Idoneità da verificare con l'organizzatore.",
  "bcl_source": "Fonte: {plateformes}, aggiornato il {date}",
  "bcl_rejoindre": "Aderire",
  "carte_boucles_nom": "UCANESS elettricità condivisa",
  "carte_boucles_desc": "Comunità di autoconsumo collettivo pubblicate dalle piattaforme attorno a un comune.",
  "sv_titre": "Stimato prima, misurato dopo",
  "sv_en_cours": "Confronto con la stima: giorno {n} di {total}",
  "sv_estime": "Stimato: da {bas} a {haut} € all'anno",
  "sv_mesure": "Misurato: {euros} € all'anno ({kwh} kWh all'anno)",
  "sv_dans": "Entro l'intervallo stimato",
  "sv_en_dessous": "Sotto la stima ({pct} %)",
  "sv_au_dessus": "Sopra la stima (+{pct} %)",
  "sv_sans_estimation": "Nessuna stima prima dell'aggiunta (storico troppo breve)",
  "sv_insuffisant": "Confronto impossibile: giorni misurati o prezzi mancanti",
  "sup_titre": "Storico per apparecchio",
  "sup_aria": "Potenza di ogni apparecchio rispetto al sole, nella giornata",
  "sup_aujourdhui": "Oggi",
  "sup_hier": "Ieri",
  "sup_precedent": "Giorno precedente",
  "sup_suivant": "Giorno successivo",
  "sup_solaire": "Solare",
  "sup_maison": "Casa",
  "sup_chargement": "Caricamento dello storico…",
  "sup_erreur": "Storico non disponibile: {message}",
  "sup_aucun": "Nessun apparecchio da mostrare: aggiungili nell'opzione «appareils» della scheda.",
  "sup_energie": "{e} kWh",
  "sup_marche": "{h} h {m} in funzione",
  "carte_superpose_nom": "UCANESS storico per apparecchio",
  "carte_superpose_desc": "Potenza di ogni apparecchio sovrapposta al solare e alla casa, giorno per giorno.",
  "rg_titre": "Obiettivo d'uso · simulatore",
  "rg_note": "Scegli un apparecchio e il suo obiettivo giornaliero: Ucan riproduce la regola ora per ora sul surplus dei giorni passati. Solo calcolo, nessun comando inviato.",
  "rg_appareil": "Apparecchio",
  "rg_autre": "Altro apparecchio",
  "rg_vehicule": "Ricarica del veicolo",
  "rg_puissance": "Potenza (kW)",
  "rg_besoin": "Obiettivo (kWh al giorno)",
  "rg_avant": "Prima delle",
  "rg_mode": "Modalità",
  "rg_mode_surplus": "Solo sole",
  "rg_mode_surplus_puis_creuses": "Sole poi fascia economica",
  "rg_mode_creuses": "Fascia economica",
  "rg_mode_programme": "Fascia programmata",
  "rg_part": "Quota solare per partire (%)",
  "rg_jours": "Giorni riprodotti",
  "rg_n_jours": "{n} giorni",
  "rg_modulable": "Segue il surplus (regolabile)",
  "rg_simuler": "Simula",
  "rg_calcul": "Calcolo in corso…",
  "rg_tenu": "Obiettivo raggiunto {a} giorni su {n}",
  "rg_soleil": "{p} % dal sole",
  "rg_energie": "Sole {s} kWh · rete {g} kWh",
  "rg_cout": "Costo {c}",
  "rg_gain": "risparmio stimato {g}",
  "rg_gain_an": "circa {g} € all'anno",
  "rg_legende": "Energia al giorno, sole e rete",
  "rg_legende_solaire": "Sole",
  "rg_legende_reseau": "Rete",
  "rg_manque": "Obiettivo mancato",
  "rg_details": "Ipotesi e limiti",
  "rg_hypotheses": "Ipotesi",
  "rg_limites": "Limiti",
  "rg_erreur": "Simulazione impossibile: {message}",
  "carte_regle_nom": "UCANESS obiettivo d'uso",
  "carte_regle_desc": "Obiettivo d'uso di un apparecchio e simulatore della regola sui giorni passati (solo calcolo).",
  "veh_pilotage": "Gestione della ricarica",
  "veh_niv_non": "Non attivato",
  "veh_niv_non_txt": "Ucan non gestisce ancora la ricarica. Attivala perché Ucan proponga una strategia e la simuli.",
  "veh_niv_observation": "Osservazione",
  "veh_niv_observation_txt": "Ucan misura la ricarica e impara le tue abitudini: nessun comando viene inviato.",
  "veh_niv_simulation": "Simulazione",
  "veh_niv_simulation_txt": "Giorno {j} di {n} di simulazione: Ucan decide, ma nessun comando viene inviato.",
  "veh_seuil_demarrage": "Avvio da {v} kW di surplus solare",
  "veh_seuil_max": "Potenza limitata a {v} kW",
  "veh_seuil_cible": "{v} % previsti alla partenza",
  "veh_seuil_cible_depart": "{v} % previsti alla partenza delle {h}",
  "veh_seuil_besoin": "Fabbisogno stimato: {v} kWh al giorno",
  "veh_seuil_soleil": "Quota coperta dal sole: circa {v} %",
  "veh_gain": "Risparmio stimato: da {bas} a {haut} € all'anno",
  "veh_pourquoi": "Perché questa scelta",
  "veh_hypotheses": "Ipotesi",
  "veh_alternatives": "Altre strategie possibili",
  "veh_immediate": "Ricarica immediata",
  "veh_immediate_sim": "In simulazione: Ucan registra la decisione, la wallbox non viene comandata.",
  "veh_decision": "Decisione: {m}",
  "veh_absent": "Nessun veicolo: Impostazioni > Dispositivi e servizi > UCANESS > Configura, poi «Configura il tuo veicolo elettrico».",
  "veh_soc_inconnu": "Carica sconosciuta",
  "veh_cible": "Obiettivo {v} %",
  "veh_batterie": "{v} kWh utili",
  "veh_recharge": "Ricarica {v} kW",
  "veh_planifier": "Pianifica la ricarica",
  "veh_saisir_soc": "Carica attuale (%)",
  "veh_plan_titre": "Piano di ricarica (solo calcolo)",
  "veh_depart": "partenza {h}",
  "veh_plan_total": "{e} kWh · {c} · {s} % solare",
  "veh_plan_incomplet": "Alla partenza mancheranno {e} kWh.",
  "veh_plage_solaire": "sole",
  "veh_plage_reseau": "rete, batteria di casa tenuta",
  "veh_rien": "Già carica: niente da fare.",
  "veh_photo": "La mia foto",
  "veh_dessin": "Torna al disegno",
  "veh_detourage": "Scontorno in corso… La foto resta in questo browser.",
  "veh_detourage_simple": "Scontorno semplice (sfondo uniforme): regola la tolleranza.",
  "veh_tolerance": "Tolleranza",
  "veh_utiliser": "Usa questa immagine",
  "veh_annuler": "Annulla",
  "veh_envoi": "Salvataggio…",
  "veh_erreur": "Errore: {e}",
  "carte_vehicle_nom": "UCANESS: veicolo",
  "carte_vehicle_desc": "La tua auto elettrica, la sua carica e il piano di ricarica.",
  "veh_photo_ajouter": "Aggiungi la foto della mia auto",
  "ban_charge": "La batteria si ricarica",
  "ban_decharge": "La batteria alimenta la casa",
  "ban_veille": "Batteria in standby",
  "ban_achat": "Acquisto dalla rete",
  "ban_injection": "Surplus immesso in rete",
  "ban_fin_reseau": "Nessun prelievo dalla rete",
  "ban_voiture": "Ricarica dell'auto avviata",
  "ban_voiture_fin": "Ricarica dell'auto terminata",
  "ban_soleil": "I pannelli producono",
  "ucan_nuit": "Zzz… buonanotte!",
  "ucan_charge_soleil": "Faccio il pieno di sole",
  "ucan_charge": "Mi ricarico",
  "ucan_tient": "A questo ritmo reggo fino alle {h} (≈ {n} h)",
  "ucan_tient_long": "A questo ritmo reggo più di 24 h",
  "ucan_repos": "Tutto bene",
  "autonome": "100 % autonoma",
  "seuil_reseau": "Soglia rete {v} kW",
  "carte_appareil_nom": "UCANESS dispositivo (sola lettura)",
  "carte_appareil_desc": "Scheda di un dispositivo senza pulsanti di comando: tocca per aprirne i dettagli.",
  "appareils_titre": "Dispositivi",
  "appareils_sans_piece": "Altri dispositivi",
  "appareils_ouvrir": "Apri i dettagli di {nom}",
  "appareils_vide": "Nessun dispositivo riconosciuto.",
  "carte_appareils_nom": "UCANESS dispositivi (elenco automatico)",
  "carte_appareils_desc": "Tutti i dispositivi della casa, un pannello per stanza, in sola lettura.",
  "carte_bilan_nom": "UCANESS bilancio del giorno",
  "carte_bilan_desc": "Autonomia, sole, casa, rete e risparmio della giornata.",
  "carte_forecast_nom": "UCANESS meteo 5 giorni",
  "carte_forecast_desc": "Il meteo dei prossimi giorni, con il sole previsto.",
  "bilan_autonomie": "Autonomia",
  "bilan_soleil": "Sole",
  "bilan_maison": "Casa",
  "bilan_reseau": "Rete",
  "bilan_economie": "Risparmio",
  "bilan_utilise": "{pct} % usato",
  "bilan_estimee": "stimato",
  "bilan_phrase": "Oggi la casa ha coperto il {pct} % del fabbisogno, con {soleil} kWh di sole.",
  "bilan_phrase_100": "Giornata autonoma al 100 %: {soleil} kWh di sole, niente dalla rete.",
  "aujourdhui": "Oggi",
  "meteo_5_jours": "Meteo dei prossimi 5 giorni",
  "meteo_attente": "Previsione in arrivo…",
  "resume_titre": "La mia giornata",
  "resume_soir": "Oggi {soleil} kWh di sole: la casa è andata al {pct} % senza rete, circa {eco} € risparmiati. Buona serata!",
  "resume_soir_sans_eco": "Oggi {soleil} kWh di sole: la casa è andata al {pct} % senza rete. Buona serata!",
  "carte_gauge_nom": "UCANESS quadrante",
  "carte_gauge_desc": "Quadrante a lancetta per una misura (produzione, autoconsumo…).",
  "outil_infos": "Info del giorno",
  "outil_visite": "Visita guidata",
  "outil_animations": "Animazioni",
  "outil_cinema": "Modalità cinema",
  "ucan_parler": "Parla con Ucan",
  "outil_replay": "Replay della giornata",
  "replay_charge": "Caricamento della giornata…",
  "replay_vide": "Ancora nessuna misura oggi.",
  "replay_arreter": "Ferma il replay",
  "replay_titre": "Replay · {heure}",
  "carte_trophees_nom": "UCANESS trofei",
  "carte_trophees_desc": "Record di produzione e giornate autonome al 100 %, calcolati dallo storico.",
  "trophee_record": "Record di produzione",
  "trophee_record_le": "il {date}",
  "trophee_record_battu": "Record battuto oggi!",
  "trophee_autonomes": "Giornate autonome al 100 %",
  "trophee_derniere": "ultima il {date}",
  "trophee_aucune": "non ancora",
  "trophee_calcul": "Calcolo in corso…",
  "trophee_indispo": "Storico non disponibile",
  "anim_ucan": "Ucan nella scena",
  "anim_ciel": "Cielo animato (uccelli, stelle, neve)",
  "anim_bandeau": "Banner degli eventi",
  "anim_reflet": "Riflesso sotto la pioggia",
  "infos_lever": "Alba",
  "infos_coucher": "Tramonto",
  "infos_meteo": "Meteo",
  "infos_batterie": "Batteria",
  "visite_etape": "Passo {n} di {total}",
  "visite_solaire": "I pannelli solari: la potenza prodotta in questo momento.",
  "visite_reseau": "La rete: ciò che la casa compra, o restituisce quando c'è troppo sole.",
  "visite_batterie": "La batteria UHome: la sua carica e ciò che riceve o fornisce. Tocca per aprire la pagina Batteria.",
  "visite_maison": "La casa: ciò che consuma in questo momento.",
  "visite_borne": "La colonnina: la ricarica dell'auto.",
  "visite_suivant": "Avanti",
  "visite_fin": "Fine",
  "carte_commandes_nom": "UCANESS comandi",
  "carte_commandes_desc": "Apparecchi pilotati: stato, priorità, modalità, motivo, prossima azione e forzature di 2, 4 o 10 h.",
  "commandes_titre": "Comandi",
  "commandes_simulation": "Simulazione: nulla viene comandato",
  "commandes_vide": "Nessun apparecchio pilotato. Dichiaratene uno nelle opzioni di Ucan.",
  "cmd_marche": "Acceso",
  "cmd_arret": "Spento",
  "cmd_priorite": "Priorità {n}",
  "cmd_mode_surplus": "Surplus",
  "cmd_mode_programme": "Programmato",
  "cmd_mode_manuel": "Manuale",
  "cmd_mode_arret": "Spento",
  "cmd_vehicule": "Veicolo",
  "cmd_derogation_marche": "Acceso forzato · restano {reste}",
  "cmd_derogation_arret": "Spento forzato · restano {reste}",
  "cmd_lever": "Riprendi la modalità",
  "cmd_forcer_marche": "Forza acceso",
  "cmd_forcer_arret": "Forza spento",
  "cmd_recharger": "Ricarica ora",
  "cmd_suspendre": "Sospendi la ricarica",
  "cmd_duree": "Durata",
  "cmd_heures": "{n} h",
  "cmd_reste": "{h} h {m} min",
  "cmd_prochaine": "Poi: {action}",
  "cmd_erreur": "Azione rifiutata: {message}",
  "cmd_capacites": "Cosa può pilotare Ucan",
  "cmd_active": "Attivato",
  "cmd_non_active": "Non attivato",
  "cmd_il_manque": "Manca: {liste}",
  "cmd_activer": "Attiva",
  "act_fermer": "Chiudi",
  "act_avance": "Impostazioni avanzate dell'integrazione",
  "act_il_faut": "Prima occorre installare:",
  "act_suite": "Ucan le farà poi alcune domande sulla sua attrezzatura. Tutto resta in simulazione per 7 giorni: nulla viene comandato senza il suo consenso.",
  "act_installateur": "Questa funzione richiede un collegamento da parte del suo installatore. Ucan la attiverà appena rileva l'apparecchio.",
  "act_en_service": "Apparecchio rilevato: la funzione è in servizio. Se ne occupa Ucan, qui non c'è nulla da regolare.",
  "act_detectee_attente": "Apparecchio rilevato. La funzione partirà appena le sue automazioni saranno in servizio.",
  "act_commencer": "Inizia",
  "act_plus_tard": "Più tardi",
  "act_chargement": "Apertura del questionario…",
  "act_introuvable": "Integrazione UCANESS non trovata.",
  "act_erreur": "Il questionario non è potuto proseguire: {message}",
  "act_fini": "Salvato. Ucan simula il pilotaggio per 7 giorni prima di ogni comando; lo segua in questa pagina.",
  "act_annuler": "Annulla",
  "act_valider": "Continua",
  "act_chauffe_eau": "Ucan scalda l'acqua con il surplus solare invece di comprarla dalla rete, e tiene acqua calda per le sue esigenze.",
  "act_piscine": "Ucan fa girare la pompa della piscina quando il sole produce più di quanto consuma la casa.",
  "act_pac": "Ucan sposta la pompa di calore nelle ore di sole, nei limiti del suo comfort.",
  "act_recharge_ve": "Ucan ricarica l'auto prima con il sole, poi nelle ore a basso costo se serve, perché sia pronta alla partenza.",
  "act_limite_phase": "Ucan regola la potenza della colonnina fase per fase per non superare mai il suo contratto.",
  "act_pilotage_nuit": "Ucan ricarica la batteria di notte al prezzo migliore quando il sole di domani non basterà.",
  "act_mode_alerte": "Prima di un'interruzione annunciata, Ucan riempie la batteria perché la casa resti alimentata.",
  "prov_mesure": "Misurato",
  "prov_estime": "Stimato",
  "prov_simule": "Simulato",
  "prov_legende": "≈: stimato",
  "t_r_derogation": "Forzatura dell'utente fino alle {fin}",
  "t_r_mode_arret": "Modalità Spento",
  "t_r_mode_manuel": "Modalità Manuale: stato lasciato all'utente",
  "t_r_programme_dans": "Nel programma orario",
  "t_r_programme_hors": "Fuori dal programma orario",
  "t_r_complement_chaud": "Integrazione: bollitore caldo (termostato spento)",
  "t_r_complement_objectif": "Integrazione in fascia economica: {fait} h di riscaldamento su {vise} h previste",
  "t_r_complement_besoin": "Integrazione in fascia economica: l'acqua calda prevista non copre i fabbisogni futuri",
  "t_r_complement_couvert": "Nessuna integrazione: l'acqua calda prevista copre i fabbisogni futuri",
  "t_r_complement_atteint": "Nessuna integrazione: obiettivo di riscaldamento raggiunto",
  "t_r_hors_creneau": "Fuori dalla fascia consentita {debut}–{fin}",
  "t_r_mesure_absente": "Misura al punto di connessione non disponibile o scaduta: ripiego, carico spento",
  "t_r_marche_min": "Funzionamento minimo di {min} min non raggiunto",
  "t_r_arret_min": "Arresto minimo di {min} min non raggiunto",
  "t_r_bascules": "{n} commutazioni nell'ora: stato mantenuto",
  "t_r_thermostat": "Bollitore caldo (termostato spento): surplus lasciato ai carichi successivi",
  "t_r_surplus_ok": "Surplus disponibile {dispo} W, fabbisogno {besoin} W (priorità {priorite})",
  "t_r_surplus_insuffisant": "Surplus disponibile {dispo} W insufficiente per {besoin} W (priorità {priorite})",
  "t_p_fin_derogation": "Fine della forzatura alle {fin}, ritorno alla modalità abituale",
  "t_p_programme": "Programma: cambio alle {heure}",
  "t_p_complement": "Integrazione in fascia economica alle {heure} se necessario",
  "t_p_creneau": "Fascia consentita dalle {heure}",
  "t_p_surplus": "Segue il surplus solare",
  "t_v_observer": "Ricarica solo osservata: niente da pilotare",
  "t_v_debranche": "Veicolo scollegato",
  "t_v_cible": "Obiettivo del {cible} % raggiunto",
  "t_v_arret_utilisateur": "Ricarica fermata dall'utente fino alle {fin}",
  "t_v_immediate_impossible": "Ricarica immediata richiesta: impossibile sotto il limite di prelievo",
  "t_v_immediate": "Ricarica immediata richiesta fino alle {fin}: {p} W",
  "t_v_depart_impossible": "Partenza alle {depart}: ricarica impossibile sotto il limite di prelievo",
  "t_v_depart": "Partenza alle {depart}: {kwh} kWh da caricare, ricarica a {p} W",
  "t_v_creuses_impossible": "Fascia economica: potenza non disponibile sotto il limite di prelievo",
  "t_v_creuses": "Fascia economica: ricarica a {p} W",
  "t_v_hors_creuses": "Fuori fascia economica: attesa",
  "t_v_mesure_absente": "Misura al punto di connessione non disponibile: nessuna ricarica solare",
  "t_v_surplus_a": "Surplus {surplus} W: ricarica a {a} A",
  "t_v_surplus_w": "Surplus {surplus} W: ricarica a {p} W",
  "t_v_surplus_w_lent": "Surplus {surplus} W: ricarica a {p} W (pinza della batteria: carico lento)",
  "t_v_surplus_insuffisant": "Surplus {surplus} W insufficiente per {besoin} W",
  "t_v_strategie_inconnue": "Strategia sconosciuta: niente",
  "t_vp_fin_derogation": "Fine della forzatura alle {fin}, ritorno alla strategia",
  "t_vp_creuses": "Fascia economica alle {heure}",
  "t_vp_creuses_depart": "Fascia economica alle {heure}, partenza alle {depart}",
  "t_vp_depart": "Partenza prevista alle {depart}",
  "t_fonction_suivi": "Monitoraggio della batteria",
  "t_fonction_mise_en_service": "Messa in servizio con codice QR",
  "t_fonction_pilotage_nuit": "Ricarica notturna",
  "t_fonction_surplus": "Misura del surplus",
  "t_fonction_chauffe_eau": "Scaldacqua con surplus",
  "t_fonction_eau_chaude_mesuree": "Acqua calda secondo le vostre abitudini",
  "t_fonction_piscine": "Piscina con surplus",
  "t_fonction_pac": "Pompa di calore con surplus",
  "t_fonction_solaire_ac": "Solare dei microinverter",
  "t_fonction_recharge_ve": "Ricarica del veicolo con surplus",
  "t_fonction_limite_phase": "Ricarica limitata per fase",
  "t_fonction_mode_alerte": "Modalità allerta prima di un'interruzione",
  "t_apport_mesure_uhome": "la telemetria dell'UHome",
  "t_apport_mesure_reseau": "un contatore al punto di connessione",
  "t_apport_mesure_par_phase": "una misura per fase",
  "t_apport_relais_chauffe_eau": "un relè sullo scaldacqua",
  "t_apport_relais_piscine": "un relè sulla pompa della piscina",
  "t_apport_commande_pac": "un comando compatibile della pompa di calore",
  "t_apport_sonde_eau_chaude": "un sensore di acqua calda (sonda di temperatura del bollitore o contatore di acqua calda)",
  "t_apport_borne_modulable": "una colonnina di ricarica pilotabile",
  "t_apport_prise_pilotee": "una presa rinforzata pilotata",
  "t_apport_passerelle_pv": "un gateway solare (microinverter)",
  "t_apport_sortie_secours": "il collegamento dell'uscita di emergenza",
  "t_apport_prevision_solaire": "una previsione di produzione solare",
  "t_apport_tarif": "il contratto di fornitura elettrica",
  "t_ou": "{a} o {b}",
  "t_en_attente": "{titre} · in attesa di: {liste}",
  "t_b_titre_inconnu": "Identificare il bollitore prima di configurarlo",
  "t_b_titre_thermo": "Scaldacqua a pompa di calore: comando tramite l'ingresso fotovoltaico",
  "t_b_titre_resistif": "Scaldacqua elettrico: relè sul comando del contattore",
  "t_b_section_materiel": "Materiale",
  "t_b_section_cablage": "Cablaggio",
  "t_b_section_reglages": "Impostazioni",
  "t_b_section_valider": "Da far verificare",
  "t_b_section_plus_loin": "Per andare oltre",
  "t_b_section_completer": "Da completare",
  "t_b_plaque": "Guardate la targhetta: un refrigerante (R134a, R290, R513A…) o una potenza di pompa di calore indica uno scaldacqua a pompa di calore; una sola potenza di resistenza (da 1.500 a 3.000 W) indica uno scaldacqua elettrico.",
  "t_b_revenir": "Tornate poi a questo passaggio con la tecnologia.",
  "t_b_manque_technologie": "tecnologia del bollitore",
  "t_b_manque_puissance_pac": "potenza della pompa di calore (targhetta)",
  "t_b_manque_puissance_resistance": "potenza della resistenza (targhetta)",
  "t_b_manque_commande": "comando attuale (contattore fascia notturna o alimentazione permanente)",
  "t_b_plus_loin_capteur": "Un sensore di acqua calda (sonda di temperatura del bollitore o contatore sull'uscita dell'acqua calda): in 14 giorni Ucan impara quando la famiglia preleva acqua calda e scalda in fascia economica solo ciò che manca per i fabbisogni futuri, mantenendo una riserva di comfort.",
  "t_b_valider_electricien": "Cablaggio a cura di un elettricista qualificato, secondo le norme elettriche vigenti.",
  "t_b_valider_simulation": "Ucan resta in simulazione per 7 giorni; nessun relè viene comandato senza il vostro consenso.",
  "t_b_reg_pince": "Senza contatore al punto di connessione, Ucan usa la pinza della batteria (letta ogni 15 s): funzionamento e arresto minimi di {min} min.",
  "t_b_reg_local": "Contatore locale presente: funzionamento e arresto minimi di {min} min.",
  "t_b_thermo_materiel": "Un relè a contatto pulito (senza tensione) pilotabile da Home Assistant.",
  "t_b_thermo_cablage_pv": "Contatto pulito del relè sull'ingresso fotovoltaico (PV) del bollitore, secondo il manuale.",
  "t_b_thermo_cablage_alim": "Non togliere mai l'alimentazione al bollitore: il compressore deve mantenere la propria regolazione.",
  "t_b_thermo_reg_pv": "Attivare la modalità PV del bollitore (menu installatore) e scegliere la temperatura impostata in modalità solare.",
  "t_b_thermo_reg_puissance": "Potenza da dichiarare: quella della pompa di calore, senza la resistenza integrativa.",
  "t_b_thermo_valider_borne": "Morsetto PV e temperatura solare: verificare nel manuale del costruttore; se il morsetto è condiviso con il segnale di fascia economica, l'elettricista sceglie il collegamento.",
  "t_b_res_materiel_relais": "Un relè a contatto pulito pilotabile da Home Assistant, sulla bobina del contattore.",
  "t_b_res_materiel_mesure": "Facoltativo: una misura della potenza del bollitore (modulo con misura o pinza). Ucan vede così quando il termostato ha staccato e cede il surplus ai carichi successivi.",
  "t_b_res_reg_part": "Quota solare 100 %: il bollitore parte solo se il surplus copre tutta la sua potenza. Una quota più bassa lo fa partire prima, prendendo il resto dalla rete.",
  "t_b_res_valider_contacteur": "Contattore dimensionato per la potenza del bollitore: il relè non porta mai la potenza da solo.",
  "t_b_res_valider_hygiene": "Igiene dell'acqua: uno scaldacqua elettrico deve salire regolarmente a 55-60 °C; verificare l'impostazione del termostato.",
  "t_b_hc_parallele": "Relè IN PARALLELO al contatto della fascia notturna sulla bobina del contattore giorno/notte.",
  "t_b_hc_ouvert": "Relè aperto: il bollitore scalda di notte come oggi (è lo stato durante la simulazione). Relè chiuso: scalda anche di giorno con il surplus.",
  "t_b_hc_auto": "Il contattore resta su «Auto»; la notte resta la riserva se il sole non è bastato.",
  "t_b_perm_serie": "Relè in serie sulla bobina di un contattore di potenza che alimenta il bollitore.",
  "t_b_perm_simulation": "Durante la simulazione, lasciare il relè chiuso: il bollitore resta alimentato come oggi.",
  "t_b_perm_complement": "Ucan riaccende il bollitore in fascia economica se il surplus della giornata non ha dato {h} h di riscaldamento.",
  "t_e_pas_de_complement": "Acqua calda disponibile {dispo} kWh, fabbisogno fino alle {fenetre} {besoin} kWh + riserva {reserve} kWh: nessuna integrazione",
  "t_e_complement": "Integrazione di {complement} kWh: disponibile {dispo} kWh, fabbisogno fino alle {fenetre} {besoin} kWh + riserva {reserve} kWh",
  "t_rc_titre_observer": "Osservare la ricarica e imparare le vostre abitudini",
  "t_rc_titre_surplus_seul": "Ricaricare con il sole, con un'integrazione di sicurezza prima della partenza",
  "t_rc_titre_surplus_puis_creuses": "Prima il sole, integrazione in fascia economica",
  "t_rc_titre_heures_creuses": "Ricaricare in fascia economica",
  "t_rc_titre_surplus_puis_programme": "Prima il sole, integrazione programmata prima della partenza",
  "t_rc_resume_aucun": "Nessuna ricarica dichiarata in casa: per ora Ucan non ha nulla da pilotare.",
  "t_rc_resume_suivi": "La ricarica è misurata ma non comandabile: Ucan la osserva, impara le vostre abitudini e calcola quanto renderebbe pilotarla.",
  "t_rc_conseil_rendre_pilotable": "Una presa comandata o una colonnina pilotabile permetterebbe di ricaricare con il surplus solare.",
  "t_rc_motif_mono": "L'auto ricarica su una sola fase: la colonnina trifase lavora in monofase, il che abbassa la soglia di avvio (bene per il surplus).",
  "t_rc_conseil_1p3p": "In trifase, la ricarica parte solo da {seuil} kW di surplus. Se la colonnina può passare in monofase, la soglia scende a {seuil_mono} kW.",
  "t_rc_manque_puissance_vehicule": "potenza di ricarica del veicolo",
  "t_rc_motif_plafond": "La ricarica sarà limitata a {plafond} kW per non superare la potenza impegnata.",
  "t_rc_manque_puissance_souscrite": "potenza impegnata",
  "t_rc_hyp_conso": "Consumo del veicolo ipotizzato a {conso} kWh/100 km",
  "t_rc_manque_km": "chilometri al giorno",
  "t_rc_manque_presence": "auto a casa durante il giorno",
  "t_rc_hyp_captation": "Quota del surplus catturata con una soglia di avvio di {seuil} kW: {pct} %",
  "t_rc_hyp_surplus": "Surplus misurato {surplus} kWh/giorno su {jours} giorni (dopo la batteria di casa), senza correzione stagionale",
  "t_rc_manque_14j": "14 giorni di misure del surplus",
  "t_rc_motif_couverture": "Il surplus solare copre circa il {pct} % del vostro fabbisogno giornaliero.",
  "t_rc_motif_soleil_creuses": "Il sole copre circa il {pct} % del fabbisogno; il resto è integrato in fascia economica.",
  "t_rc_motif_soleil_programme": "Il sole copre circa il {pct} % del fabbisogno; il resto è integrato prima della partenza, nel momento più economico.",
  "t_rc_motif_creuses_faible": "Il surplus disponibile quando l'auto è a casa è basso: la fascia economica è la fonte meno cara.",
  "t_rc_motif_creuses_attente": "In attesa di misure sufficienti, la fascia economica è la scelta più sicura.",
  "t_rc_motif_sans_creuses": "Senza fascia economica, Ucan prende il surplus quando c'è e integra prima della partenza.",
  "t_rc_conseil_puissance": "In fascia economica, l'apparecchio ricarica al massimo {hc} kWh per un fabbisogno di {besoin} kWh al giorno: una presa rinforzata o una colonnina più potente sarebbe utile.",
  "t_rc_conseil_prise_classique": "Una presa normale non è fatta per ricariche lunghe e ripetute: una presa rinforzata o una colonnina è più sicura (parere di un elettricista).",
  "t_rc_motif_tout_ou_rien": "La presa ricarica in modo acceso/spento a {p} kW: Ucan la avvia solo se il surplus copre questa potenza per alcuni minuti.",
  "t_rc_conseil_reprise": "Verificate che l'auto riprenda da sola la ricarica dopo un'interruzione: altrimenti il pilotaggio tramite la presa può lasciarla scarica.",
  "t_rc_conseil_mesure": "Una misura della potenza di ricarica permetterebbe di verificare ogni comando e di imparare più in fretta le vostre abitudini.",
  "t_rc_motif_batterie": "La batteria di casa non viene svuotata nell'auto: resta per la casa la sera.",
  "t_rc_hyp_gain": "Guadagno: kWh solari messi nell'auto × (prezzo evitato − prezzo di cessione), minimo al 70 % per i giorni in cui l'auto è assente",
  "t_rc_pour_surplus_seul": "Costo più basso",
  "t_rc_contre_surplus_seul": "Ricarica incerta nei giorni senza sole",
  "t_rc_pour_surplus_puis_creuses": "Buon compromesso tra costo e sicurezza",
  "t_rc_contre_surplus_puis_creuses": "Una parte acquistata dalla rete",
  "t_rc_pour_heures_creuses": "Ricarica garantita ogni mattina",
  "t_rc_contre_heures_creuses": "Il surplus solare va in rete",
  "t_rc_pour_surplus_puis_programme": "Prima il sole senza fascia economica",
  "t_rc_contre_surplus_puis_programme": "Integrazione a prezzo pieno",
  "t_rc_manque_depart": "orario abituale di partenza",
  "t_rc_resume_simple": "{titre}.",
  "t_rc_resume": "{titre}: circa {kwh} kWh al giorno, {cible} % previsto alla partenza.",
  "t_rc_resume_soleil": "{titre}: circa {kwh} kWh al giorno, di cui il {pct} % dal sole, {cible} % previsto alla partenza.",
  "t_rc_resume_depart": "{titre}: circa {kwh} kWh al giorno, {cible} % previsto alla partenza delle {depart}.",
  "t_rc_resume_soleil_depart": "{titre}: circa {kwh} kWh al giorno, di cui il {pct} % dal sole, {cible} % previsto alla partenza delle {depart}.",
  "t_s_module_chauffe_eau": "un relè sullo scaldacqua",
  "t_s_module_recharge": "una presa rinforzata pilotata o una colonnina pilotabile",
  "t_s_module_secours": "il collegamento dell'uscita di emergenza (LOAD) dell'UHome",
  "t_s_techno_resistif": "elettrico",
  "t_s_techno_thermodynamique": "a pompa di calore",
  "t_s_techno_inconnu": "tipo di bollitore non dichiarato",
  "t_s_hyp_ballon": "Immissione misurata riassegnata al bollitore, limitata a {max} kWh al giorno ({technologie})",
  "t_s_hyp_ballon_fourchette": "Immissione misurata riassegnata al bollitore, limitata da {min} a {max} kWh al giorno ({technologie})",
  "t_s_hyp_ecart_detail": "Differenza di prezzo {ecart} €/kWh (elettricità evitata {evite}, cessione {revente})",
  "t_s_hyp_ecart": "Differenza di prezzo {ecart} €/kWh",
  "t_s_hyp_extrapolation": "Estrapolazione all'anno senza correzione stagionale",
  "t_s_hyp_recharge": "Ricarica di {kwh} kWh al giorno spostabile sul surplus (auto a casa)",
  "t_s_hyp_batterie_pleine": "Batteria piena, {kwh} kWh utili",
  "t_s_hyp_conso_moyenne": "Consumo medio della casa {kw} kW, senza solare",
  "t_s_hyp_circuits": "Circuiti di emergenza da definire con l'installatore: l'autonomia reale dipende da ciò che vi è collegato",
  "t_b_section_titre": "**{titre}**:",
  "t_prov_detail_grid_power": "Calcolato: casa + batteria − solare. L'impianto non ha una misura al punto di connessione.",
  "t_prov_detail_portail": "Stima del portale UCanPower, aggiornata ogni 5 minuti: nessuna misura recente al punto di connessione.",
  "t_rg_hyp_prix": "Prezzi usati: fascia di punta {hp} €/kWh, integrazione {hc} €/kWh, vendita del surplus {injection} €/kWh",
  "t_rg_hyp_reference": "Risparmio: la stessa energia presa dalla rete al prezzo dell'integrazione, meno il surplus non più venduto",
  "t_rg_lim_horaire": "Passo orario: all'interno di un'ora, il surplus è considerato costante.",
  "t_rg_lim_apres_batterie": "Surplus effettivamente immesso, dopo la batteria di casa: la regola non prende nulla dalla batteria.",
  "t_rg_lim_passe": "Riproduzione dei giorni passati: meteo e abitudini future possono essere diverse.",
  "t_rg_lim_tout_ou_rien": "Acceso/spento: l'apparecchio parte solo se il surplus copre il {part} % della sua potenza.",
  "t_rg_lim_peu_de_jours": "Solo {n} giorni completi (minimo consigliato: {mini}): risultato poco rappresentativo.",
  "t_s_hyp_suivi_mesure": "Guadagno misurato: energia prelevata dal surplus dal modulo nei 30 giorni successivi alla sua aggiunta, moltiplicata per la differenza di prezzo",
  "t_pv_nom_champ": "stringa {n}",
  "t_pv_champ_arrete": "I pannelli della {champ} non producono più dalle {heure} mentre l'altra stringa fornisce {kw} kW: controllare interruttore o cavo",
  "t_pv_ecart": "I pannelli della {champ} producono il {pct} % in meno del solito rispetto all'altra stringa, in {jours} degli ultimi 5 giorni di sole: nuova ombra o sporcizia",
  "t_pv_rendement": "Con cielo sereno, i pannelli producono il {pct} % in meno del solito: sporcizia o nuova ombra",
  "t_pv_rendement_perte": "Con cielo sereno, i pannelli producono il {pct} % in meno del solito: sporcizia o nuova ombra. Una pulizia recupererebbe circa {kwh} kWh al mese",
  "carte_bilan_periode_nom": "UCANESS bilancio per periodo",
  "carte_bilan_periode_desc": "Bilancio energetico del giorno, della settimana, del mese o di un periodo scelto: autosufficienza, autoconsumo, solare, acquisto, cessione, batteria.",
  "bp_titre": "Periodo del bilancio",
  "bp_jour": "Giorno",
  "bp_semaine": "Settimana",
  "bp_mois": "Mese",
  "bp_periode": "Periodo",
  "bp_du": "Dal",
  "bp_au": "al",
  "bp_precedent": "Periodo precedente",
  "bp_suivant": "Periodo successivo",
  "bp_sans_entite": "Contatori di energia dell'UHome non trovati.",
  "bp_erreur": "Bilancio non disponibile: {message}",
  "bp_chargement": "Calcolo del bilancio…",
  "bp_graphique": "Solare e acquisto dalla rete, passo per passo",
  "bp_autoproduction": "Autosufficienza",
  "bp_autoproduction_aide": "quota della casa coperta senza acquistare dalla rete",
  "bp_autoconsommation": "Autoconsumo",
  "bp_autoconsommation_aide": "quota del solare usata in casa",
  "bp_solaire": "Solare",
  "bp_maison": "Casa",
  "bp_achat": "Acquisto dalla rete",
  "bp_revente": "Cessione",
  "bp_charge": "Batteria caricata",
  "bp_dont_reseau": "di cui rete {kwh}",
  "bp_decharge": "Batteria scaricata",
  "bp_boucle": "Bilancio chiuso entro il {pct} % (perdite di conversione).",
  "bp_boucle_ecart": "Scarto di bilancio del {pct} %: contatori incompleti nel periodo?"
 },
 "es": {
  "meteo": "Tiempo: {etat}",
  "vues": "Vistas",
  "alertes_en_cours": "{n} alerta(s) activa(s)",
  "aucune_alerte": "Ninguna alerta",
  "cloud_en_ligne": "Conexión a la nube activa",
  "cloud_perdu": "Conexión a la nube perdida",
  "deplier": "Desplegar",
  "reduire": "Contraer",
  "afficher": "Mostrar {titre}",
  "lire_la_suite": "Leer más",
  "navigation": "Navegación",
  "fermer": "Cerrar",
  "replacer": "Recolocar",
  "flux_direct": "Flujo de energía en directo",
  "solaire": "Solar",
  "reseau": "Red",
  "batterie": "Batería",
  "maison": "Casa",
  "onduleur": "Inversor",
  "panneaux_solaires": "Placas solares",
  "recharge": "Recarga",
  "borne": "Cargador",
  "injection": "vertido",
  "bat_chargement": "Cargando",
  "bat_decharge": "Descargando",
  "bat_veille": "En espera",
  "en_charge": "cargando",
  "en_decharge": "descargando",
  "au_repos": "en reposo",
  "batterie_a": "Batería al {soc} %, {etat}",
  "uhome_batterie_a": "UHome: batería al {soc} %, {etat}",
  "ouvrir_page_batterie": "Abrir la página de la batería",
  "en_attente_mesures": "esperando las medidas",
  "en_direct": "en directo · leído hace {age}",
  "batterie_deux_points": "Batería: ",
  "onduleur_mode": "Inversor: {mode}",
  "scene_soleil": "El sol produce {kw} kW.",
  "scene_batterie": "La batería está {etat}.",
  "scene_batterie_soc": "La batería está {etat} al {soc} %.",
  "scene_maison": "La casa consume {kw} kW.",
  "scene_achat": "Compra a la red.",
  "scene_injection": "Vertido a la red.",
  "scene_voiture": "Coche cargando.",
  "scene_mode_autoconsommation": "autoconsumo",
  "scene_mode_arbitrage": "arbitraje horario",
  "scene_mode_secours": "respaldo",
  "mode_autoconsommation": "Autoconsumo",
  "mode_arbitrage": "Arbitraje horario",
  "mode_secours": "Respaldo",
  "borne_en_charge": "cargando",
  "borne_libre": "libre",
  "borne_en_pause": "en pausa",
  "borne_programmee": "programada",
  "borne_branchee": "conectada",
  "borne_hors_ligne": "sin conexión",
  "borne_en_defaut": "con fallo",
  "borne_indisponible": "no disponible",
  "borne_inconnue": "desconocido",
  "charge_de_la_batterie": "Carga de la batería: {v}",
  "indisponible": "no disponible",
  "charge_majuscules": "CARGA",
  "stockee": "Almacenada",
  "avant_plancher": "Sobre el mínimo",
  "batterie_etat": "Batería: {v}",
  "charge_indisponible": "carga no disponible",
  "simulation": "Simulación",
  "en_reserve": "En reserva",
  "utilisable_avant_plancher": "Utilizable sobre el mínimo",
  "plancher": "Mínimo {v} %",
  "tout_va_bien": "Todo bien",
  "n_alertes": "{n} alertas: ",
  "pourquoi": "¿Por qué?",
  "chargement": "Cargando…",
  "journal_indisponible": "Registro no disponible.",
  "journal_vide": "No hay entradas en este periodo.",
  "journal_simulation": "simulación",
  "historique_indisponible": "Historial no disponible",
  "pas_de_mesure": "Aún no hay medidas hoy",
  "prevu": "previsto",
  "de_a": "{nom}: de {min} a {max}",
  "heure_en_cours": "barra atenuada: hora actual",
  "pointilles_prevision": "punteado: previsión",
  "graphique_heures": "Gráfico hora a hora",
  "nom_heures": "{nom} hora a hora",
  "un_conseil": "Un consejo",
  "je_le_fais": "Lo hago",
  "pas_maintenant": "Ahora no",
  "ne_plus_proposer": "No volver a proponer",
  "alerte_conseils_attendront": "Hay una alerta activa: {noms}. Los consejos esperarán.",
  "ucan_tout_va_bien": "Todo bien. Te avisaré cuando valga la pena hacer algo.",
  "calcul_en_cours": "Estoy calculando con tus medidas…",
  "calcul_impossible": "Cálculo imposible: {erreur}",
  "sur_vos_jours": "En tus últimos {jours} días de medidas (estimación {fiabilite}):",
  "fiab_fiable": "fiable",
  "fiab_indicatif": "orientativa",
  "fiab_insuffisant": "insuficiente",
  "contrat_actuel_par_an": "Contrato actual: {montant} al año.",
  "offre_par_an": "{nom}: {montant} al año",
  "prix_a_verifier": "Comprueba los precios con la comercializadora antes de cambiar.",
  "puissance_garder": "Pico tomado de la red: {pointe} kVA en {jours} días. Tu potencia de {actuelle} kVA es adecuada: {reco} kVA bastarían con un {marge} % de margen.",
  "puissance_baisser": "Pico tomado de la red: {pointe} kVA en {jours} días. Tu potencia de {actuelle} kVA podría bajar: {reco} kVA bastarían con un {marge} % de margen.",
  "puissance_augmenter": "Pico tomado de la red: {pointe} kVA en {jours} días. Tu potencia de {actuelle} kVA se queda corta: harían falta {reco} kVA con un {marge} % de margen.",
  "et_si": "¿Y si…",
  "q_contrat": "cambiara de contrato?",
  "q_puissance": "cambiara de potencia?",
  "erreur_inconnue": "error desconocido",
  "ucan_conseil_attend": "Ucan: tienes un consejo esperando",
  "ucan_alerte": "Ucan: hay una alerta activa",
  "err_layout": "ucaness-layout-card: «columns» es obligatorio (lista de columnas con «cards»).",
  "err_panel": "ucaness-panel-card: indica «cards» o «slides».",
  "err_note": "ucaness-note-card: indica «content» (texto markdown) o «card».",
  "err_app": "ucaness-app-card: «cards» es obligatorio.",
  "err_stats": "ucaness-stats-card: «items» es obligatorio.",
  "err_info": "ucaness-info-card: indica «template» o «text».",
  "err_shortcuts": "ucaness-shortcuts-card: «items» es obligatorio.",
  "err_detail": "ucaness-detail-card: indica «headline» o «headline_template».",
  "err_hours_tabs": "ucaness-hours-card: «tabs» es obligatorio.",
  "err_hours_stat": "ucaness-hours-card: cada pestaña necesita «statistic».",
  "carte_layout_nom": "UCANESS: diseño",
  "carte_layout_desc": "Cabecera y columnas del panel UCANESS HOME ASSISTANT.",
  "carte_header_nom": "UCANESS: cabecera",
  "carte_header_desc": "Barra de título, pestañas, hora, conexión y alertas.",
  "carte_panel_nom": "UCANESS: panel",
  "carte_panel_desc": "Panel con título al estilo UCANESS, con carrusel o pestañas opcionales.",
  "carte_flow_nom": "UCANESS: casa en directo",
  "carte_flow_desc": "Flujos solar, red, batería y casa sobre la imagen de tu casa.",
  "carte_note_nom": "UCANESS: texto plegable",
  "carte_note_desc": "Texto reducido a unas líneas, desplegado con un toque.",
  "carte_soc_nom": "UCANESS: carga de la batería",
  "carte_soc_desc": "Anillo de carga, energía almacenada y reserva sobre el mínimo.",
  "carte_app_nom": "UCANESS: pantalla del móvil",
  "carte_app_desc": "Cabecera compacta, tarjetas en una columna, navegación abajo.",
  "carte_status_nom": "UCANESS: barra de estado",
  "carte_status_desc": "«Todo bien» o las alertas activas.",
  "carte_stats_nom": "UCANESS: cifras clave",
  "carte_stats_desc": "De dos a cuatro cifras una al lado de otra.",
  "carte_info_nom": "UCANESS: línea de información",
  "carte_info_desc": "Una frase calculada por una plantilla, con enlace opcional.",
  "carte_shortcuts_nom": "UCANESS: accesos directos",
  "carte_shortcuts_desc": "Mosaicos con icono y nombre hacia una página o una ficha.",
  "carte_detail_nom": "UCANESS: decisión explicada",
  "carte_detail_desc": "Una decisión en lenguaje claro, la explicación a petición.",
  "carte_ucan_nom": "UCANESS: Ucan",
  "carte_ucan_desc": "Ucan, la batería que aconseja: su expresión y el consejo del momento.",
  "carte_hours_nom": "UCANESS: hora a hora",
  "carte_hours_desc": "Gráfico del día hora a hora, con un selector arriba.",
  "veh_titre": "Vehículo",
  "bcl_vue_liste": "Lista",
  "bcl_vue_carte": "Mapa",
  "bcl_carte_aide": "Toque un marcador para ver la comunidad.",
  "bcl_carte_sans_centre": "Posición del municipio desconocida: mapa no disponible.",
  "bcl_sans_position": "{n} sin posición",
  "bcl_titre": "Electricidad compartida",
  "bcl_note": "Comunidades de autoconsumo colectivo publicadas por las plataformas asociadas alrededor de su municipio. La adhesión se hace en la plataforma.",
  "bcl_commune": "Municipio",
  "bcl_commune_aide": "Nombre o código INSEE",
  "bcl_rayon": "Radio",
  "bcl_km": "{km} km",
  "bcl_filtre_recrute": "Busca hogares",
  "bcl_chercher": "Buscar",
  "bcl_recherche": "Buscando…",
  "bcl_erreur": "La búsqueda ha fallado: {message}",
  "bcl_commune_introuvable": "Municipio no encontrado. Compruebe el nombre o el código INSEE.",
  "bcl_autour": "Alrededor de {commune}, {km} km",
  "bcl_aucune_plateforme": "ninguna plataforma conectada",
  "bcl_demonstration": "Demostración: las comunidades marcadas «ejemplo» son ficticias.",
  "bcl_cache": "{nom} no responde: se muestra la última respuesta conocida.",
  "bcl_muette": "{nom} no responde.",
  "bcl_aucune": "Ninguna comunidad registrada para este municipio.",
  "bcl_ailleurs": "Busque también en:",
  "bcl_recrute": "Busca hogares",
  "bcl_a_confirmer": "Por confirmar",
  "bcl_ne_recrute_pas": "No busca",
  "bcl_distance": "{km} km · {commune}",
  "bcl_etat_en_projet": "en proyecto",
  "bcl_etat_en_service": "en servicio",
  "bcl_etat_complete": "completa",
  "bcl_etat_terminee": "terminada",
  "bcl_puissance": "{kwc} kWp",
  "bcl_pmo": "Organizador: {nom}",
  "bcl_tarif": "{prix} € el kWh compartido",
  "bcl_ecart_hp": "{pct} % frente a su precio de punta",
  "bcl_tarif_a_demander": "Precio a consultar",
  "bcl_eligibilite": "Elegibilidad a comprobar con el organizador.",
  "bcl_source": "Fuente: {plateformes}, actualizado el {date}",
  "bcl_rejoindre": "Unirse",
  "carte_boucles_nom": "UCANESS electricidad compartida",
  "carte_boucles_desc": "Comunidades de autoconsumo colectivo publicadas por las plataformas alrededor de un municipio.",
  "sv_titre": "Estimado antes, medido después",
  "sv_en_cours": "Comparación con la estimación: día {n} de {total}",
  "sv_estime": "Estimado: de {bas} a {haut} € al año",
  "sv_mesure": "Medido: {euros} € al año ({kwh} kWh al año)",
  "sv_dans": "Dentro del rango estimado",
  "sv_en_dessous": "Por debajo de la estimación ({pct} %)",
  "sv_au_dessus": "Por encima de la estimación (+{pct} %)",
  "sv_sans_estimation": "Sin estimación antes de la instalación (historial demasiado corto)",
  "sv_insuffisant": "Comparación imposible: faltan días medidos o precios",
  "sup_titre": "Historial por aparato",
  "sup_aria": "Potencia de cada aparato frente al sol, durante el día",
  "sup_aujourdhui": "Hoy",
  "sup_hier": "Ayer",
  "sup_precedent": "Día anterior",
  "sup_suivant": "Día siguiente",
  "sup_solaire": "Solar",
  "sup_maison": "Casa",
  "sup_chargement": "Cargando el historial…",
  "sup_erreur": "Historial no disponible: {message}",
  "sup_aucun": "Ningún aparato que mostrar: añádalos en la opción «appareils» de la tarjeta.",
  "sup_energie": "{e} kWh",
  "sup_marche": "{h} h {m} en marcha",
  "carte_superpose_nom": "UCANESS historial por aparato",
  "carte_superpose_desc": "Potencia de cada aparato superpuesta al solar y a la casa, día a día.",
  "rg_titre": "Objetivo de uso · simulador",
  "rg_note": "Elija un aparato y su objetivo diario: Ucan repite la regla hora por hora sobre el excedente de los días pasados. Solo cálculo, no se envía ninguna orden.",
  "rg_appareil": "Aparato",
  "rg_autre": "Otro aparato",
  "rg_vehicule": "Recarga del vehículo",
  "rg_puissance": "Potencia (kW)",
  "rg_besoin": "Objetivo (kWh al día)",
  "rg_avant": "Antes de",
  "rg_mode": "Modo",
  "rg_mode_surplus": "Solo sol",
  "rg_mode_surplus_puis_creuses": "Sol y luego valle",
  "rg_mode_creuses": "Valle",
  "rg_mode_programme": "Franja programada",
  "rg_part": "Parte solar para arrancar (%)",
  "rg_jours": "Días repetidos",
  "rg_n_jours": "{n} días",
  "rg_modulable": "Sigue el excedente (regulable)",
  "rg_simuler": "Simular",
  "rg_calcul": "Calculando…",
  "rg_tenu": "Objetivo cumplido {a} días de {n}",
  "rg_soleil": "{p} % del sol",
  "rg_energie": "Sol {s} kWh · red {g} kWh",
  "rg_cout": "Coste {c}",
  "rg_gain": "ahorro estimado {g}",
  "rg_gain_an": "unos {g} € al año",
  "rg_legende": "Energía por día, sol y red",
  "rg_legende_solaire": "Sol",
  "rg_legende_reseau": "Red",
  "rg_manque": "Objetivo no cumplido",
  "rg_details": "Hipótesis y límites",
  "rg_hypotheses": "Hipótesis",
  "rg_limites": "Límites",
  "rg_erreur": "Simulación imposible: {message}",
  "carte_regle_nom": "UCANESS objetivo de uso",
  "carte_regle_desc": "Objetivo de uso de un aparato y simulador de la regla sobre los días pasados (solo cálculo).",
  "veh_pilotage": "Gestión de la recarga",
  "veh_niv_non": "No activado",
  "veh_niv_non_txt": "Ucan aún no gestiona la recarga. Actívela para que Ucan proponga una estrategia y la simule.",
  "veh_niv_observation": "Observación",
  "veh_niv_observation_txt": "Ucan mide la recarga y aprende sus hábitos: no se envía ninguna orden.",
  "veh_niv_simulation": "Simulación",
  "veh_niv_simulation_txt": "Día {j} de {n} de simulación: Ucan decide, pero no se envía ninguna orden.",
  "veh_seuil_demarrage": "Arranque desde {v} kW de excedente solar",
  "veh_seuil_max": "Potencia limitada a {v} kW",
  "veh_seuil_cible": "{v} % previstos a la salida",
  "veh_seuil_cible_depart": "{v} % previstos a la salida de las {h}",
  "veh_seuil_besoin": "Necesidad estimada: {v} kWh al día",
  "veh_seuil_soleil": "Parte cubierta por el sol: unos {v} %",
  "veh_gain": "Ahorro estimado: de {bas} a {haut} € al año",
  "veh_pourquoi": "Por qué esta elección",
  "veh_hypotheses": "Hipótesis",
  "veh_alternatives": "Otras estrategias posibles",
  "veh_immediate": "Recarga inmediata",
  "veh_immediate_sim": "En simulación: Ucan registra la decisión, el cargador no recibe órdenes.",
  "veh_decision": "Decisión: {m}",
  "veh_absent": "Ningún vehículo: Ajustes > Dispositivos y servicios > UCANESS > Configurar y luego «Configurar su vehículo eléctrico».",
  "veh_soc_inconnu": "Carga desconocida",
  "veh_cible": "Objetivo {v} %",
  "veh_batterie": "{v} kWh útiles",
  "veh_recharge": "Carga a {v} kW",
  "veh_planifier": "Planificar la carga",
  "veh_saisir_soc": "Carga actual (%)",
  "veh_plan_titre": "Plan de carga (solo cálculo)",
  "veh_depart": "salida {h}",
  "veh_plan_total": "{e} kWh · {c} · {s} % solar",
  "veh_plan_incomplet": "Faltarán {e} kWh a la salida.",
  "veh_plage_solaire": "sol",
  "veh_plage_reseau": "red, batería de casa retenida",
  "veh_rien": "Ya cargado: nada que hacer.",
  "veh_photo": "Mi foto",
  "veh_dessin": "Volver al dibujo",
  "veh_detourage": "Recortando… La foto se queda en este navegador.",
  "veh_detourage_simple": "Recorte simple (fondo uniforme): ajuste la tolerancia.",
  "veh_tolerance": "Tolerancia",
  "veh_utiliser": "Usar esta imagen",
  "veh_annuler": "Cancelar",
  "veh_envoi": "Guardando…",
  "veh_erreur": "Error: {e}",
  "carte_vehicle_nom": "UCANESS: vehículo",
  "carte_vehicle_desc": "Su coche eléctrico, su carga y el plan de carga.",
  "veh_photo_ajouter": "Añadir la foto de mi coche",
  "ban_charge": "La batería se está cargando",
  "ban_decharge": "La batería alimenta la casa",
  "ban_veille": "Batería en reposo",
  "ban_achat": "Compra a la red",
  "ban_injection": "Excedente enviado a la red",
  "ban_fin_reseau": "Ya no se toma nada de la red",
  "ban_voiture": "Carga del coche iniciada",
  "ban_voiture_fin": "Carga del coche terminada",
  "ban_soleil": "Los paneles producen",
  "ucan_nuit": "Zzz… ¡buenas noches!",
  "ucan_charge_soleil": "Me lleno de sol",
  "ucan_charge": "Me estoy cargando",
  "ucan_tient": "A este ritmo aguanto hasta las {h} (≈ {n} h)",
  "ucan_tient_long": "A este ritmo aguanto más de 24 h",
  "ucan_repos": "Todo en orden",
  "autonome": "100 % autónoma",
  "seuil_reseau": "Límite de red {v} kW",
  "carte_appareil_nom": "UCANESS aparato (solo lectura)",
  "carte_appareil_desc": "Tarjeta de un aparato sin botones de acción: toca para abrir su ficha.",
  "appareils_titre": "Aparatos",
  "appareils_sans_piece": "Otros aparatos",
  "appareils_ouvrir": "Abrir la ficha de {nom}",
  "appareils_vide": "Ningún aparato reconocido.",
  "carte_appareils_nom": "UCANESS aparatos (lista automática)",
  "carte_appareils_desc": "Todos los aparatos de la casa, un panel por habitación, solo lectura.",
  "carte_bilan_nom": "UCANESS balance del día",
  "carte_bilan_desc": "Autonomía, sol, casa, red y ahorro del día.",
  "carte_forecast_nom": "UCANESS tiempo a 5 días",
  "carte_forecast_desc": "El tiempo de los próximos días, con el sol previsto.",
  "bilan_autonomie": "Autonomía",
  "bilan_soleil": "Sol",
  "bilan_maison": "Casa",
  "bilan_reseau": "Red",
  "bilan_economie": "Ahorro",
  "bilan_utilise": "{pct} % aprovechado",
  "bilan_estimee": "estimado",
  "bilan_phrase": "Hoy la casa cubrió el {pct} % de sus necesidades, con {soleil} kWh de sol.",
  "bilan_phrase_100": "Día 100 % autónomo: {soleil} kWh de sol, nada de la red.",
  "aujourdhui": "Hoy",
  "meteo_5_jours": "Tiempo de los próximos 5 días",
  "meteo_attente": "Previsión pendiente…",
  "resume_titre": "Mi día",
  "resume_soir": "Hoy, {soleil} kWh de sol: la casa funcionó al {pct} % sin la red, unos {eco} € ahorrados. ¡Buenas noches!",
  "resume_soir_sans_eco": "Hoy, {soleil} kWh de sol: la casa funcionó al {pct} % sin la red. ¡Buenas noches!",
  "carte_gauge_nom": "UCANESS indicador",
  "carte_gauge_desc": "Indicador de aguja para una medida (producción, autoconsumo…).",
  "outil_infos": "Datos del día",
  "outil_visite": "Visita guiada",
  "outil_animations": "Animaciones",
  "outil_cinema": "Modo cine",
  "ucan_parler": "Hablar con Ucan",
  "outil_replay": "Repetición del día",
  "replay_charge": "Cargando el día…",
  "replay_vide": "Todavía no hay medidas hoy.",
  "replay_arreter": "Detener la repetición",
  "replay_titre": "Repetición · {heure}",
  "carte_trophees_nom": "UCANESS trofeos",
  "carte_trophees_desc": "Récord de producción y días 100 % autónomos, calculados a partir del historial.",
  "trophee_record": "Récord de producción",
  "trophee_record_le": "el {date}",
  "trophee_record_battu": "¡Récord batido hoy!",
  "trophee_autonomes": "Días 100 % autónomos",
  "trophee_derniere": "último el {date}",
  "trophee_aucune": "todavía no",
  "trophee_calcul": "Calculando…",
  "trophee_indispo": "Historial no disponible",
  "anim_ucan": "Ucan en la escena",
  "anim_ciel": "Cielo animado (pájaros, estrellas, nieve)",
  "anim_bandeau": "Banner de eventos",
  "anim_reflet": "Reflejo bajo la lluvia",
  "infos_lever": "Salida del sol",
  "infos_coucher": "Puesta del sol",
  "infos_meteo": "Tiempo",
  "infos_batterie": "Batería",
  "visite_etape": "Paso {n} de {total}",
  "visite_solaire": "Los paneles solares: la potencia producida ahora mismo.",
  "visite_reseau": "La red: lo que la casa compra, o devuelve cuando hay demasiado sol.",
  "visite_batterie": "La batería UHome: su carga y lo que recibe o entrega. Toca para abrir la página Batería.",
  "visite_maison": "La casa: lo que consume ahora mismo.",
  "visite_borne": "El cargador: la carga del coche.",
  "visite_suivant": "Siguiente",
  "visite_fin": "Terminar",
  "carte_commandes_nom": "UCANESS mandos",
  "carte_commandes_desc": "Aparatos controlados: estado, prioridad, modo, motivo, próxima acción e imposiciones de 2, 4 o 10 h.",
  "commandes_titre": "Mandos",
  "commandes_simulation": "Simulación: no se acciona nada",
  "commandes_vide": "Ningún aparato controlado. Declare uno en las opciones de Ucan.",
  "cmd_marche": "Encendido",
  "cmd_arret": "Apagado",
  "cmd_priorite": "Prioridad {n}",
  "cmd_mode_surplus": "Excedente",
  "cmd_mode_programme": "Programado",
  "cmd_mode_manuel": "Manual",
  "cmd_mode_arret": "Apagado",
  "cmd_vehicule": "Vehículo",
  "cmd_derogation_marche": "Encendido impuesto · quedan {reste}",
  "cmd_derogation_arret": "Apagado impuesto · quedan {reste}",
  "cmd_lever": "Volver al modo",
  "cmd_forcer_marche": "Forzar encendido",
  "cmd_forcer_arret": "Forzar apagado",
  "cmd_recharger": "Cargar ahora",
  "cmd_suspendre": "Pausar la carga",
  "cmd_duree": "Duración",
  "cmd_heures": "{n} h",
  "cmd_reste": "{h} h {m} min",
  "cmd_prochaine": "Después: {action}",
  "cmd_erreur": "Acción rechazada: {message}",
  "cmd_capacites": "Lo que Ucan puede controlar",
  "cmd_active": "Activado",
  "cmd_non_active": "No activado",
  "cmd_il_manque": "Falta: {liste}",
  "cmd_activer": "Activar",
  "act_fermer": "Cerrar",
  "act_avance": "Ajustes avanzados de la integración",
  "act_il_faut": "Primero hay que instalar:",
  "act_suite": "Ucan le hará después algunas preguntas sobre su equipo. Todo queda en simulación 7 días: no se acciona nada sin su acuerdo.",
  "act_installateur": "Esta función requiere una conexión hecha por su instalador. Ucan la activará en cuanto detecte el equipo.",
  "act_en_service": "Equipo detectado: la función está en servicio. Ucan se encarga de ella, aquí no hay nada que ajustar.",
  "act_detectee_attente": "Equipo detectado. La función se pondrá en marcha en cuanto sus automatizaciones estén en servicio.",
  "act_commencer": "Empezar",
  "act_plus_tard": "Más tarde",
  "act_chargement": "Abriendo el cuestionario…",
  "act_introuvable": "Integración UCANESS no encontrada.",
  "act_erreur": "El cuestionario no pudo continuar: {message}",
  "act_fini": "Guardado. Ucan simula el control durante 7 días antes de cualquier orden; sígalo en esta página.",
  "act_annuler": "Cancelar",
  "act_valider": "Continuar",
  "act_chauffe_eau": "Ucan calienta el agua con el excedente solar en lugar de comprarla a la red, y guarda agua caliente para sus necesidades.",
  "act_piscine": "Ucan pone en marcha la bomba de la piscina cuando el sol produce más de lo que consume la casa.",
  "act_pac": "Ucan desplaza la bomba de calor a las horas de sol, dentro de sus límites de confort.",
  "act_recharge_ve": "Ucan carga el coche primero con sol y después en horas valle si hace falta, para que esté listo al salir.",
  "act_limite_phase": "Ucan ajusta la potencia del cargador fase por fase para no superar nunca su contrato.",
  "act_pilotage_nuit": "Ucan carga la batería de noche al mejor precio cuando el sol de mañana no bastará.",
  "act_mode_alerte": "Antes de un corte anunciado, Ucan llena la batería para que la casa siga alimentada.",
  "prov_mesure": "Medido",
  "prov_estime": "Estimado",
  "prov_simule": "Simulado",
  "prov_legende": "≈: estimado",
  "t_r_derogation": "Imposición del usuario hasta las {fin}",
  "t_r_mode_arret": "Modo Apagado",
  "t_r_mode_manuel": "Modo Manual: estado dejado al usuario",
  "t_r_programme_dans": "Dentro del horario programado",
  "t_r_programme_hors": "Fuera del horario programado",
  "t_r_complement_chaud": "Complemento: acumulador caliente (termostato cortado)",
  "t_r_complement_objectif": "Complemento en horas valle: {fait} h de calentamiento de {vise} h previstas",
  "t_r_complement_besoin": "Complemento en horas valle: el agua caliente prevista no cubre las necesidades próximas",
  "t_r_complement_couvert": "Sin complemento: el agua caliente prevista cubre las necesidades próximas",
  "t_r_complement_atteint": "Sin complemento: objetivo de calentamiento alcanzado",
  "t_r_hors_creneau": "Fuera de la franja permitida {debut}–{fin}",
  "t_r_mesure_absente": "Medición en el punto de conexión no disponible o caducada: modo seguro, carga apagada",
  "t_r_marche_min": "Tiempo mínimo de funcionamiento de {min} min no alcanzado",
  "t_r_arret_min": "Tiempo mínimo de parada de {min} min no alcanzado",
  "t_r_bascules": "{n} conmutaciones en la hora: estado mantenido",
  "t_r_thermostat": "Acumulador caliente (termostato cortado): excedente cedido a las siguientes cargas",
  "t_r_surplus_ok": "Excedente disponible {dispo} W, necesidad {besoin} W (prioridad {priorite})",
  "t_r_surplus_insuffisant": "Excedente disponible {dispo} W insuficiente para {besoin} W (prioridad {priorite})",
  "t_p_fin_derogation": "Fin de la imposición a las {fin}, vuelta al modo habitual",
  "t_p_programme": "Horario: cambio a las {heure}",
  "t_p_complement": "Complemento en horas valle a las {heure} si hace falta",
  "t_p_creneau": "Franja permitida a partir de las {heure}",
  "t_p_surplus": "Sigue el excedente solar",
  "t_v_observer": "Recarga solo observada: nada que controlar",
  "t_v_debranche": "Vehículo desenchufado",
  "t_v_cible": "Objetivo de {cible} % alcanzado",
  "t_v_arret_utilisateur": "Recarga detenida por el usuario hasta las {fin}",
  "t_v_immediate_impossible": "Recarga inmediata solicitada: imposible bajo el límite de consumo",
  "t_v_immediate": "Recarga inmediata solicitada hasta las {fin}: {p} W",
  "t_v_depart_impossible": "Salida a las {depart}: recarga imposible bajo el límite de consumo",
  "t_v_depart": "Salida a las {depart}: {kwh} kWh por cargar, recarga a {p} W",
  "t_v_creuses_impossible": "Horas valle: potencia no disponible bajo el límite de consumo",
  "t_v_creuses": "Horas valle: recarga a {p} W",
  "t_v_hors_creuses": "Fuera de horas valle: espera",
  "t_v_mesure_absente": "Medición en el punto de conexión no disponible: sin recarga solar",
  "t_v_surplus_a": "Excedente {surplus} W: recarga a {a} A",
  "t_v_surplus_w": "Excedente {surplus} W: recarga a {p} W",
  "t_v_surplus_w_lent": "Excedente {surplus} W: recarga a {p} W (pinza de la batería: carga lenta)",
  "t_v_surplus_insuffisant": "Excedente {surplus} W insuficiente para {besoin} W",
  "t_v_strategie_inconnue": "Estrategia desconocida: nada",
  "t_vp_fin_derogation": "Fin de la imposición a las {fin}, vuelta a la estrategia",
  "t_vp_creuses": "Horas valle a las {heure}",
  "t_vp_creuses_depart": "Horas valle a las {heure}, salida a las {depart}",
  "t_vp_depart": "Salida prevista a las {depart}",
  "t_fonction_suivi": "Seguimiento de la batería",
  "t_fonction_mise_en_service": "Puesta en marcha con código QR",
  "t_fonction_pilotage_nuit": "Recarga nocturna",
  "t_fonction_surplus": "Medición del excedente",
  "t_fonction_chauffe_eau": "Termo con excedente",
  "t_fonction_eau_chaude_mesuree": "Agua caliente según sus hábitos",
  "t_fonction_piscine": "Piscina con excedente",
  "t_fonction_pac": "Bomba de calor con excedente",
  "t_fonction_solaire_ac": "Solar de los microinversores",
  "t_fonction_recharge_ve": "Recarga del vehículo con excedente",
  "t_fonction_limite_phase": "Recarga limitada por fase",
  "t_fonction_mode_alerte": "Modo alerta antes de un corte",
  "t_apport_mesure_uhome": "la telemetría del UHome",
  "t_apport_mesure_reseau": "un contador en el punto de conexión",
  "t_apport_mesure_par_phase": "una medición por fase",
  "t_apport_relais_chauffe_eau": "un relé en el termo",
  "t_apport_relais_piscine": "un relé en la bomba de la piscina",
  "t_apport_commande_pac": "un mando compatible de la bomba de calor",
  "t_apport_sonde_eau_chaude": "un sensor de agua caliente (sonda de temperatura del acumulador o contador de agua caliente)",
  "t_apport_borne_modulable": "un cargador controlable",
  "t_apport_prise_pilotee": "una toma reforzada controlada",
  "t_apport_passerelle_pv": "una pasarela solar (microinversores)",
  "t_apport_sortie_secours": "la conexión de la salida de respaldo",
  "t_apport_prevision_solaire": "una previsión de producción solar",
  "t_apport_tarif": "el contrato de electricidad",
  "t_ou": "{a} o {b}",
  "t_en_attente": "{titre} · a la espera de: {liste}",
  "t_b_titre_inconnu": "Identificar el acumulador antes de configurarlo",
  "t_b_titre_thermo": "Termo termodinámico: mando por la entrada fotovoltaica",
  "t_b_titre_resistif": "Termo eléctrico: relé en el mando del contactor",
  "t_b_section_materiel": "Material",
  "t_b_section_cablage": "Cableado",
  "t_b_section_reglages": "Ajustes",
  "t_b_section_valider": "A validar",
  "t_b_section_plus_loin": "Para ir más lejos",
  "t_b_section_completer": "A completar",
  "t_b_plaque": "Mire la placa de características: un refrigerante (R134a, R290, R513A…) o una potencia de bomba de calor indica un termo termodinámico; una sola potencia de resistencia (1.500 a 3.000 W) indica un termo eléctrico.",
  "t_b_revenir": "Vuelva después a este paso con la tecnología.",
  "t_b_manque_technologie": "tecnología del acumulador",
  "t_b_manque_puissance_pac": "potencia de la bomba de calor (placa de características)",
  "t_b_manque_puissance_resistance": "potencia de la resistencia (placa de características)",
  "t_b_manque_commande": "mando actual (contactor de horas valle o alimentación permanente)",
  "t_b_plus_loin_capteur": "Un sensor de agua caliente (sonda de temperatura del acumulador o contador en la salida de agua caliente): en 14 días Ucan aprende cuándo el hogar consume agua caliente y solo calienta en horas valle lo que falta para las necesidades próximas, con una reserva de confort.",
  "t_b_valider_electricien": "Cableado por un electricista cualificado, según la normativa eléctrica vigente.",
  "t_b_valider_simulation": "Ucan permanece en simulación 7 días; ningún relé se acciona sin su acuerdo.",
  "t_b_reg_pince": "Sin contador en el punto de conexión, Ucan usa la pinza de la batería (leída cada 15 s): funcionamiento y parada mínimos de {min} min.",
  "t_b_reg_local": "Contador local presente: funcionamiento y parada mínimos de {min} min.",
  "t_b_thermo_materiel": "Un relé de contacto seco (libre de tensión) controlable por Home Assistant.",
  "t_b_thermo_cablage_pv": "Contacto seco del relé en la entrada fotovoltaica (PV) del acumulador, según su manual.",
  "t_b_thermo_cablage_alim": "No cortar nunca la alimentación del acumulador: el compresor debe mantener su regulación.",
  "t_b_thermo_reg_pv": "Activar el modo PV del acumulador (menú instalador) y elegir la consigna de temperatura en modo solar.",
  "t_b_thermo_reg_puissance": "Potencia a declarar: la de la bomba de calor, sin el apoyo eléctrico.",
  "t_b_thermo_valider_borne": "Borne PV y consigna solar: comprobar en el manual del fabricante; si la borne se comparte con la señal de horas valle, el electricista decide la conexión.",
  "t_b_res_materiel_relais": "Un relé de contacto seco controlable por Home Assistant, en la bobina del contactor.",
  "t_b_res_materiel_mesure": "Opcional: una medición de la potencia del acumulador (módulo con medición o pinza). Ucan ve así cuándo ha cortado el termostato y cede el excedente a las siguientes cargas.",
  "t_b_res_reg_part": "Parte solar 100 %: el acumulador solo arranca si el excedente cubre toda su potencia. Una parte menor lo hace arrancar antes, tomando el resto de la red.",
  "t_b_res_valider_contacteur": "Contactor dimensionado para la potencia del acumulador: el relé nunca soporta la potencia él mismo.",
  "t_b_res_valider_hygiene": "Higiene del agua: un termo eléctrico debe subir regularmente a 55-60 °C; comprobar el ajuste del termostato.",
  "t_b_hc_parallele": "Relé EN PARALELO con el contacto de horas valle en la bobina del contactor día/noche.",
  "t_b_hc_ouvert": "Relé abierto: el acumulador calienta de noche como hoy (es el estado durante la simulación). Relé cerrado: también calienta de día con el excedente.",
  "t_b_hc_auto": "El contactor se queda en «Auto»; la noche sigue siendo el respaldo si el sol no ha bastado.",
  "t_b_perm_serie": "Relé en serie en la bobina de un contactor de potencia que alimenta el acumulador.",
  "t_b_perm_simulation": "Durante la simulación, dejar el relé cerrado: el acumulador sigue alimentado como hoy.",
  "t_b_perm_complement": "Ucan vuelve a encender el acumulador en horas valle si el excedente del día no ha dado {h} h de calentamiento.",
  "t_e_pas_de_complement": "Agua caliente disponible {dispo} kWh, necesidades hasta las {fenetre} h {besoin} kWh + reserva {reserve} kWh: sin complemento",
  "t_e_complement": "Complemento de {complement} kWh: disponible {dispo} kWh, necesidades hasta las {fenetre} h {besoin} kWh + reserva {reserve} kWh",
  "t_rc_titre_observer": "Observar la recarga y aprender sus hábitos",
  "t_rc_titre_surplus_seul": "Cargar con el sol, con un complemento de seguridad antes de salir",
  "t_rc_titre_surplus_puis_creuses": "Primero el sol, complemento en horas valle",
  "t_rc_titre_heures_creuses": "Cargar en horas valle",
  "t_rc_titre_surplus_puis_programme": "Primero el sol, complemento programado antes de salir",
  "t_rc_resume_aucun": "No hay recarga declarada en casa: por ahora Ucan no tiene nada que controlar.",
  "t_rc_resume_suivi": "La recarga se mide pero no se puede controlar: Ucan la observa, aprende sus hábitos y calcula lo que aportaría controlarla.",
  "t_rc_conseil_rendre_pilotable": "Una toma controlada o un cargador controlable permitiría cargar con el excedente solar.",
  "t_rc_motif_mono": "El coche solo carga en una fase: el cargador trifásico trabaja en monofásico, lo que baja el umbral de arranque (bueno para el excedente).",
  "t_rc_conseil_1p3p": "En trifásico, la recarga solo arranca a partir de {seuil} kW de excedente. Si el cargador puede pasar a monofásico, el umbral baja a {seuil_mono} kW.",
  "t_rc_manque_puissance_vehicule": "potencia de carga del vehículo",
  "t_rc_motif_plafond": "La recarga se limitará a {plafond} kW para no superar la potencia contratada.",
  "t_rc_manque_puissance_souscrite": "potencia contratada",
  "t_rc_hyp_conso": "Consumo del vehículo supuesto en {conso} kWh/100 km",
  "t_rc_manque_km": "kilómetros por día",
  "t_rc_manque_presence": "coche en casa durante el día",
  "t_rc_hyp_captation": "Parte del excedente captada con un umbral de arranque de {seuil} kW: {pct} %",
  "t_rc_hyp_surplus": "Excedente medido {surplus} kWh/día durante {jours} días (después de la batería de la casa), sin corrección estacional",
  "t_rc_manque_14j": "14 días de mediciones del excedente",
  "t_rc_motif_couverture": "El excedente solar cubre aproximadamente el {pct} % de sus necesidades diarias.",
  "t_rc_motif_soleil_creuses": "El sol cubre aproximadamente el {pct} % de la necesidad; el resto se completa en horas valle.",
  "t_rc_motif_soleil_programme": "El sol cubre aproximadamente el {pct} % de la necesidad; el resto se completa antes de salir, en el momento más barato.",
  "t_rc_motif_creuses_faible": "El excedente disponible cuando el coche está en casa es bajo: las horas valle son la fuente más barata.",
  "t_rc_motif_creuses_attente": "Mientras no haya suficientes mediciones, las horas valle son la opción más segura.",
  "t_rc_motif_sans_creuses": "Sin horas valle, Ucan toma el excedente cuando lo hay y completa antes de salir.",
  "t_rc_conseil_puissance": "En horas valle, el equipo carga como mucho {hc} kWh para una necesidad de {besoin} kWh al día: una toma reforzada o un cargador más potente sería útil.",
  "t_rc_conseil_prise_classique": "Una toma normal no está hecha para recargas largas y repetidas: una toma reforzada o un cargador es más seguro (consulte a un electricista).",
  "t_rc_motif_tout_ou_rien": "La toma carga en todo o nada a {p} kW: Ucan solo la activa si el excedente cubre esa potencia durante unos minutos.",
  "t_rc_conseil_reprise": "Compruebe que el coche reanuda solo la carga tras un corte: si no, el control por la toma puede dejar el coche sin cargar.",
  "t_rc_conseil_mesure": "Una medición de la potencia de recarga permitiría comprobar cada orden y aprender sus hábitos más rápido.",
  "t_rc_motif_batterie": "La batería de la casa no se vacía en el coche: queda para la casa por la noche.",
  "t_rc_hyp_gain": "Ahorro: kWh solares puestos en el coche × (precio evitado − precio de venta), mínimo al 70 % por los días en que el coche no está",
  "t_rc_pour_surplus_seul": "Coste más bajo",
  "t_rc_contre_surplus_seul": "Carga incierta los días sin sol",
  "t_rc_pour_surplus_puis_creuses": "Buen equilibrio entre coste y seguridad",
  "t_rc_contre_surplus_puis_creuses": "Una parte comprada a la red",
  "t_rc_pour_heures_creuses": "Carga garantizada cada mañana",
  "t_rc_contre_heures_creuses": "El excedente solar va a la red",
  "t_rc_pour_surplus_puis_programme": "Primero el sol sin horas valle",
  "t_rc_contre_surplus_puis_programme": "Complemento a precio completo",
  "t_rc_manque_depart": "hora habitual de salida",
  "t_rc_resume_simple": "{titre}.",
  "t_rc_resume": "{titre}: unos {kwh} kWh al día, {cible} % previsto al salir.",
  "t_rc_resume_soleil": "{titre}: unos {kwh} kWh al día, el {pct} % con sol, {cible} % previsto al salir.",
  "t_rc_resume_depart": "{titre}: unos {kwh} kWh al día, {cible} % previsto para la salida de las {depart}.",
  "t_rc_resume_soleil_depart": "{titre}: unos {kwh} kWh al día, el {pct} % con sol, {cible} % previsto para la salida de las {depart}.",
  "t_s_module_chauffe_eau": "un relé en el termo",
  "t_s_module_recharge": "una toma reforzada controlada o un cargador controlable",
  "t_s_module_secours": "la conexión de la salida de respaldo (LOAD) del UHome",
  "t_s_techno_resistif": "eléctrico",
  "t_s_techno_thermodynamique": "termodinámico",
  "t_s_techno_inconnu": "tipo de acumulador no declarado",
  "t_s_hyp_ballon": "Inyección medida redirigida al acumulador, limitada a {max} kWh al día ({technologie})",
  "t_s_hyp_ballon_fourchette": "Inyección medida redirigida al acumulador, limitada a {min} a {max} kWh al día ({technologie})",
  "t_s_hyp_ecart_detail": "Diferencia de precio {ecart} €/kWh (electricidad evitada {evite}, venta {revente})",
  "t_s_hyp_ecart": "Diferencia de precio {ecart} €/kWh",
  "t_s_hyp_extrapolation": "Extrapolación al año sin corrección estacional",
  "t_s_hyp_recharge": "Recarga de {kwh} kWh al día desplazable al excedente (coche en casa)",
  "t_s_hyp_batterie_pleine": "Batería llena, {kwh} kWh útiles",
  "t_s_hyp_conso_moyenne": "Consumo medio de la casa {kw} kW, sin solar",
  "t_s_hyp_circuits": "Circuitos de respaldo a definir con el instalador: la autonomía real depende de lo que esté conectado",
  "t_b_section_titre": "**{titre}**:",
  "t_prov_detail_grid_power": "Calculado: casa + batería − solar. La instalación no tiene medición en el punto de conexión.",
  "t_prov_detail_portail": "Estimación del portal UCanPower, actualizada cada 5 minutos: sin medición reciente en el punto de conexión.",
  "t_rg_hyp_prix": "Precios usados: punta {hp} €/kWh, complemento {hc} €/kWh, venta del excedente {injection} €/kWh",
  "t_rg_hyp_reference": "Ahorro: la misma energía tomada de la red al precio del complemento, menos el excedente que ya no se vende",
  "t_rg_lim_horaire": "Paso horario: dentro de una hora, el excedente se supone constante.",
  "t_rg_lim_apres_batterie": "Excedente realmente inyectado, después de la batería de la casa: la regla no toma nada de la batería.",
  "t_rg_lim_passe": "Repetición de días pasados: el tiempo y los hábitos futuros pueden variar.",
  "t_rg_lim_tout_ou_rien": "Todo o nada: el aparato solo arranca si el excedente cubre el {part} % de su potencia.",
  "t_rg_lim_peu_de_jours": "Solo {n} días completos (mínimo aconsejado: {mini}): resultado poco representativo.",
  "t_s_hyp_suivi_mesure": "Ganancia medida: energía que el módulo tomó del excedente en los 30 días posteriores a su instalación, multiplicada por la diferencia de precio",
  "t_pv_nom_champ": "cadena {n}",
  "t_pv_champ_arrete": "Los paneles de la {champ} no producen desde las {heure} mientras la otra cadena da {kw} kW: revisar el interruptor o el cable",
  "t_pv_ecart": "Los paneles de la {champ} producen un {pct} % menos de lo habitual frente a la otra cadena, en {jours} de los últimos 5 días soleados: nueva sombra o suciedad",
  "t_pv_rendement": "Con cielo despejado, los paneles producen un {pct} % menos de lo habitual: suciedad o nueva sombra",
  "t_pv_rendement_perte": "Con cielo despejado, los paneles producen un {pct} % menos de lo habitual: suciedad o nueva sombra. Una limpieza recuperaría unos {kwh} kWh al mes",
  "carte_bilan_periode_nom": "UCANESS balance por periodo",
  "carte_bilan_periode_desc": "Balance de energía del día, la semana, el mes o un periodo elegido: autosuficiencia, autoconsumo, solar, compra, venta, batería.",
  "bp_titre": "Periodo del balance",
  "bp_jour": "Día",
  "bp_semaine": "Semana",
  "bp_mois": "Mes",
  "bp_periode": "Periodo",
  "bp_du": "Del",
  "bp_au": "al",
  "bp_precedent": "Periodo anterior",
  "bp_suivant": "Periodo siguiente",
  "bp_sans_entite": "No se encuentran los contadores de energía del UHome.",
  "bp_erreur": "Balance no disponible: {message}",
  "bp_chargement": "Calculando el balance…",
  "bp_graphique": "Solar y compra a la red, paso a paso",
  "bp_autoproduction": "Autosuficiencia",
  "bp_autoproduction_aide": "parte de la casa cubierta sin comprar a la red",
  "bp_autoconsommation": "Autoconsumo",
  "bp_autoconsommation_aide": "parte del solar usada en casa",
  "bp_solaire": "Solar",
  "bp_maison": "Casa",
  "bp_achat": "Compra a la red",
  "bp_revente": "Venta",
  "bp_charge": "Batería cargada",
  "bp_dont_reseau": "de ello red {kwh}",
  "bp_decharge": "Batería descargada",
  "bp_boucle": "Balance cuadrado al {pct} % (pérdidas de conversión).",
  "bp_boucle_ecart": "Desfase del balance del {pct} %: ¿contadores incompletos en el periodo?"
 },
 "pt": {
  "meteo": "Meteorologia: {etat}",
  "vues": "Vistas",
  "alertes_en_cours": "{n} alerta(s) ativa(s)",
  "aucune_alerte": "Nenhuma alerta",
  "cloud_en_ligne": "Ligação à nuvem ativa",
  "cloud_perdu": "Ligação à nuvem perdida",
  "deplier": "Expandir",
  "reduire": "Reduzir",
  "afficher": "Mostrar {titre}",
  "lire_la_suite": "Ler mais",
  "navigation": "Navegação",
  "fermer": "Fechar",
  "replacer": "Repor posição",
  "flux_direct": "Fluxo de energia em direto",
  "solaire": "Solar",
  "reseau": "Rede",
  "batterie": "Bateria",
  "maison": "Casa",
  "onduleur": "Inversor",
  "panneaux_solaires": "Painéis solares",
  "recharge": "Carregamento",
  "borne": "Carregador",
  "injection": "injeção",
  "bat_chargement": "A carregar",
  "bat_decharge": "A descarregar",
  "bat_veille": "Em espera",
  "en_charge": "a carregar",
  "en_decharge": "a descarregar",
  "au_repos": "em repouso",
  "batterie_a": "Bateria a {soc} %, {etat}",
  "uhome_batterie_a": "UHome: bateria a {soc} %, {etat}",
  "ouvrir_page_batterie": "Abrir a página da bateria",
  "en_attente_mesures": "à espera das medições",
  "en_direct": "em direto · lido há {age}",
  "batterie_deux_points": "Bateria: ",
  "onduleur_mode": "Inversor: {mode}",
  "scene_soleil": "O sol está a produzir {kw} kW.",
  "scene_batterie": "A bateria está {etat}.",
  "scene_batterie_soc": "A bateria está {etat} a {soc} %.",
  "scene_maison": "A casa consome {kw} kW.",
  "scene_achat": "Compra à rede.",
  "scene_injection": "Injeção na rede.",
  "scene_voiture": "Carro a carregar.",
  "scene_mode_autoconsommation": "autoconsumo",
  "scene_mode_arbitrage": "arbitragem horária",
  "scene_mode_secours": "reserva",
  "mode_autoconsommation": "Autoconsumo",
  "mode_arbitrage": "Arbitragem horária",
  "mode_secours": "Reserva",
  "borne_en_charge": "a carregar",
  "borne_libre": "livre",
  "borne_en_pause": "em pausa",
  "borne_programmee": "programado",
  "borne_branchee": "ligado",
  "borne_hors_ligne": "offline",
  "borne_en_defaut": "em avaria",
  "borne_indisponible": "indisponível",
  "borne_inconnue": "desconhecido",
  "charge_de_la_batterie": "Carga da bateria: {v}",
  "indisponible": "indisponível",
  "charge_majuscules": "CARGA",
  "stockee": "Armazenada",
  "avant_plancher": "Acima do mínimo",
  "batterie_etat": "Bateria: {v}",
  "charge_indisponible": "carga indisponível",
  "simulation": "Simulação",
  "en_reserve": "Em reserva",
  "utilisable_avant_plancher": "Utilizável acima do mínimo",
  "plancher": "Mínimo {v} %",
  "tout_va_bien": "Tudo bem",
  "n_alertes": "{n} alertas: ",
  "pourquoi": "Porquê?",
  "chargement": "A carregar…",
  "journal_indisponible": "Registo indisponível.",
  "journal_vide": "Sem entradas neste período.",
  "journal_simulation": "simulação",
  "historique_indisponible": "Histórico indisponível",
  "pas_de_mesure": "Ainda sem medições hoje",
  "prevu": "previsto",
  "de_a": "{nom}: de {min} a {max}",
  "heure_en_cours": "barra esbatida: hora atual",
  "pointilles_prevision": "tracejado: previsão",
  "graphique_heures": "Gráfico hora a hora",
  "nom_heures": "{nom} hora a hora",
  "un_conseil": "Um conselho",
  "je_le_fais": "Vou fazer",
  "pas_maintenant": "Agora não",
  "ne_plus_proposer": "Não voltar a sugerir",
  "alerte_conseils_attendront": "Há uma alerta ativa: {noms}. Os conselhos ficam para depois.",
  "ucan_tout_va_bien": "Tudo bem. Aviso-o quando valer a pena fazer alguma coisa.",
  "calcul_en_cours": "Estou a calcular com as suas medições…",
  "calcul_impossible": "Cálculo impossível: {erreur}",
  "sur_vos_jours": "Nos seus últimos {jours} dias de medições (estimativa {fiabilite}):",
  "fiab_fiable": "fiável",
  "fiab_indicatif": "indicativa",
  "fiab_insuffisant": "insuficiente",
  "contrat_actuel_par_an": "Contrato atual: {montant} por ano.",
  "offre_par_an": "{nom}: {montant} por ano",
  "prix_a_verifier": "Confirme os preços junto do fornecedor antes de mudar.",
  "puissance_garder": "Pico retirado da rede: {pointe} kVA em {jours} dias. A sua potência de {actuelle} kVA é adequada: {reco} kVA seriam suficientes com {marge} % de margem.",
  "puissance_baisser": "Pico retirado da rede: {pointe} kVA em {jours} dias. A sua potência de {actuelle} kVA poderia baixar: {reco} kVA seriam suficientes com {marge} % de margem.",
  "puissance_augmenter": "Pico retirado da rede: {pointe} kVA em {jours} dias. A sua potência de {actuelle} kVA é insuficiente: seriam necessários {reco} kVA com {marge} % de margem.",
  "et_si": "E se…",
  "q_contrat": "mudasse de contrato?",
  "q_puissance": "mudasse de potência?",
  "erreur_inconnue": "erro desconhecido",
  "ucan_conseil_attend": "Ucan: tem um conselho à sua espera",
  "ucan_alerte": "Ucan: há uma alerta ativa",
  "err_layout": "ucaness-layout-card: «columns» é obrigatório (lista de colunas com «cards»).",
  "err_panel": "ucaness-panel-card: indique «cards» ou «slides».",
  "err_note": "ucaness-note-card: indique «content» (texto markdown) ou «card».",
  "err_app": "ucaness-app-card: «cards» é obrigatório.",
  "err_stats": "ucaness-stats-card: «items» é obrigatório.",
  "err_info": "ucaness-info-card: indique «template» ou «text».",
  "err_shortcuts": "ucaness-shortcuts-card: «items» é obrigatório.",
  "err_detail": "ucaness-detail-card: indique «headline» ou «headline_template».",
  "err_hours_tabs": "ucaness-hours-card: «tabs» é obrigatório.",
  "err_hours_stat": "ucaness-hours-card: cada separador precisa de «statistic».",
  "carte_layout_nom": "UCANESS: esquema",
  "carte_layout_desc": "Cabeçalho e colunas do painel UCANESS HOME ASSISTANT.",
  "carte_header_nom": "UCANESS: cabeçalho",
  "carte_header_desc": "Barra de título, separadores, hora, ligação e alertas.",
  "carte_panel_nom": "UCANESS: painel",
  "carte_panel_desc": "Painel com título no estilo UCANESS, com carrossel ou separadores opcionais.",
  "carte_flow_nom": "UCANESS: casa em direto",
  "carte_flow_desc": "Fluxos solar, rede, bateria e casa sobre a imagem da sua casa.",
  "carte_note_nom": "UCANESS: texto recolhível",
  "carte_note_desc": "Texto reduzido a algumas linhas, expandido com um toque.",
  "carte_soc_nom": "UCANESS: carga da bateria",
  "carte_soc_desc": "Anel de carga, energia armazenada e reserva acima do mínimo.",
  "carte_app_nom": "UCANESS: ecrã do telemóvel",
  "carte_app_desc": "Cabeçalho compacto, cartões numa coluna, navegação em baixo.",
  "carte_status_nom": "UCANESS: barra de estado",
  "carte_status_desc": "«Tudo bem» ou as alertas ativas.",
  "carte_stats_nom": "UCANESS: números-chave",
  "carte_stats_desc": "Dois a quatro números lado a lado.",
  "carte_info_nom": "UCANESS: linha de informação",
  "carte_info_desc": "Uma frase calculada por um modelo, com ligação opcional.",
  "carte_shortcuts_nom": "UCANESS: atalhos",
  "carte_shortcuts_desc": "Mosaicos com ícone e nome para uma página ou uma ficha.",
  "carte_detail_nom": "UCANESS: decisão explicada",
  "carte_detail_desc": "Uma decisão em linguagem simples, a explicação a pedido.",
  "carte_ucan_nom": "UCANESS: Ucan",
  "carte_ucan_desc": "Ucan, a bateria que aconselha: a sua expressão e o conselho do momento.",
  "carte_hours_nom": "UCANESS: hora a hora",
  "carte_hours_desc": "Gráfico do dia hora a hora, com uma escolha no topo.",
  "veh_titre": "Veículo",
  "bcl_vue_liste": "Lista",
  "bcl_vue_carte": "Mapa",
  "bcl_carte_aide": "Toque num marcador para ver a comunidade.",
  "bcl_carte_sans_centre": "Posição do município desconhecida: mapa indisponível.",
  "bcl_sans_position": "{n} sem posição",
  "bcl_titre": "Eletricidade partilhada",
  "bcl_note": "Comunidades de autoconsumo coletivo publicadas pelas plataformas parceiras em torno do seu município. A adesão faz-se na plataforma.",
  "bcl_commune": "Município",
  "bcl_commune_aide": "Nome ou código INSEE",
  "bcl_rayon": "Raio",
  "bcl_km": "{km} km",
  "bcl_filtre_recrute": "Recruta famílias",
  "bcl_chercher": "Pesquisar",
  "bcl_recherche": "A pesquisar…",
  "bcl_erreur": "A pesquisa falhou: {message}",
  "bcl_commune_introuvable": "Município não encontrado. Verifique o nome ou o código INSEE.",
  "bcl_autour": "Em torno de {commune}, {km} km",
  "bcl_aucune_plateforme": "nenhuma plataforma ligada",
  "bcl_demonstration": "Demonstração: as comunidades marcadas «exemplo» são fictícias.",
  "bcl_cache": "{nom} não responde: mostrada a última resposta conhecida.",
  "bcl_muette": "{nom} não responde.",
  "bcl_aucune": "Nenhuma comunidade registada para este município.",
  "bcl_ailleurs": "Pesquise também em:",
  "bcl_recrute": "Recruta famílias",
  "bcl_a_confirmer": "A confirmar",
  "bcl_ne_recrute_pas": "Não recruta",
  "bcl_distance": "{km} km · {commune}",
  "bcl_etat_en_projet": "em projeto",
  "bcl_etat_en_service": "em funcionamento",
  "bcl_etat_complete": "completa",
  "bcl_etat_terminee": "terminada",
  "bcl_puissance": "{kwc} kWp",
  "bcl_pmo": "Organizador: {nom}",
  "bcl_tarif": "{prix} € por kWh partilhado",
  "bcl_ecart_hp": "{pct} % face ao seu preço de ponta",
  "bcl_tarif_a_demander": "Preço a pedir",
  "bcl_eligibilite": "Elegibilidade a verificar junto do organizador.",
  "bcl_source": "Fonte: {plateformes}, atualizado a {date}",
  "bcl_rejoindre": "Aderir",
  "carte_boucles_nom": "UCANESS eletricidade partilhada",
  "carte_boucles_desc": "Comunidades de autoconsumo coletivo publicadas pelas plataformas em torno de um município.",
  "sv_titre": "Estimado antes, medido depois",
  "sv_en_cours": "Comparação com a estimativa: dia {n} de {total}",
  "sv_estime": "Estimado: {bas} a {haut} € por ano",
  "sv_mesure": "Medido: {euros} € por ano ({kwh} kWh por ano)",
  "sv_dans": "Dentro do intervalo estimado",
  "sv_en_dessous": "Abaixo da estimativa ({pct} %)",
  "sv_au_dessus": "Acima da estimativa (+{pct} %)",
  "sv_sans_estimation": "Sem estimativa antes da instalação (histórico demasiado curto)",
  "sv_insuffisant": "Comparação impossível: faltam dias medidos ou preços",
  "sup_titre": "Histórico por aparelho",
  "sup_aria": "Potência de cada aparelho face ao sol, ao longo do dia",
  "sup_aujourdhui": "Hoje",
  "sup_hier": "Ontem",
  "sup_precedent": "Dia anterior",
  "sup_suivant": "Dia seguinte",
  "sup_solaire": "Solar",
  "sup_maison": "Casa",
  "sup_chargement": "A carregar o histórico…",
  "sup_erreur": "Histórico indisponível: {message}",
  "sup_aucun": "Nenhum aparelho para mostrar: adicione-os na opção «appareils» do cartão.",
  "sup_energie": "{e} kWh",
  "sup_marche": "{h} h {m} em funcionamento",
  "carte_superpose_nom": "UCANESS histórico por aparelho",
  "carte_superpose_desc": "Potência de cada aparelho sobreposta ao solar e à casa, dia a dia.",
  "rg_titre": "Objetivo de uso · simulador",
  "rg_note": "Escolha um aparelho e o seu objetivo diário: o Ucan repete a regra hora a hora sobre o excedente dos dias passados. Apenas cálculo, nada é comandado.",
  "rg_appareil": "Aparelho",
  "rg_autre": "Outro aparelho",
  "rg_vehicule": "Carregamento do veículo",
  "rg_puissance": "Potência (kW)",
  "rg_besoin": "Objetivo (kWh por dia)",
  "rg_avant": "Antes das",
  "rg_mode": "Modo",
  "rg_mode_surplus": "Só sol",
  "rg_mode_surplus_puis_creuses": "Sol e depois vazio",
  "rg_mode_creuses": "Vazio",
  "rg_mode_programme": "Período programado",
  "rg_part": "Parte solar para arrancar (%)",
  "rg_jours": "Dias repetidos",
  "rg_n_jours": "{n} dias",
  "rg_modulable": "Segue o excedente (regulável)",
  "rg_simuler": "Simular",
  "rg_calcul": "A calcular…",
  "rg_tenu": "Objetivo cumprido {a} dias em {n}",
  "rg_soleil": "{p} % do sol",
  "rg_energie": "Sol {s} kWh · rede {g} kWh",
  "rg_cout": "Custo {c}",
  "rg_gain": "poupança estimada {g}",
  "rg_gain_an": "cerca de {g} € por ano",
  "rg_legende": "Energia por dia, sol e rede",
  "rg_legende_solaire": "Sol",
  "rg_legende_reseau": "Rede",
  "rg_manque": "Objetivo falhado",
  "rg_details": "Hipóteses e limites",
  "rg_hypotheses": "Hipóteses",
  "rg_limites": "Limites",
  "rg_erreur": "Simulação impossível: {message}",
  "carte_regle_nom": "UCANESS objetivo de uso",
  "carte_regle_desc": "Objetivo de uso de um aparelho e simulador da regra nos dias passados (apenas cálculo).",
  "veh_pilotage": "Gestão do carregamento",
  "veh_niv_non": "Não ativado",
  "veh_niv_non_txt": "O Ucan ainda não gere o carregamento. Ative-o para que o Ucan proponha uma estratégia e a simule.",
  "veh_niv_observation": "Observação",
  "veh_niv_observation_txt": "O Ucan mede o carregamento e aprende os seus hábitos: nada é comandado.",
  "veh_niv_simulation": "Simulação",
  "veh_niv_simulation_txt": "Dia {j} de {n} de simulação: o Ucan decide, mas nada é comandado.",
  "veh_seuil_demarrage": "Arranque a partir de {v} kW de excedente solar",
  "veh_seuil_max": "Potência limitada a {v} kW",
  "veh_seuil_cible": "{v} % previstos à partida",
  "veh_seuil_cible_depart": "{v} % previstos à partida das {h}",
  "veh_seuil_besoin": "Necessidade estimada: {v} kWh por dia",
  "veh_seuil_soleil": "Parte coberta pelo sol: cerca de {v} %",
  "veh_gain": "Poupança estimada: {bas} a {haut} € por ano",
  "veh_pourquoi": "Porquê esta escolha",
  "veh_hypotheses": "Hipóteses",
  "veh_alternatives": "Outras estratégias possíveis",
  "veh_immediate": "Carregamento imediato",
  "veh_immediate_sim": "Em simulação: o Ucan regista a decisão, o carregador não é comandado.",
  "veh_decision": "Decisão: {m}",
  "veh_absent": "Nenhum veículo: Definições > Dispositivos e serviços > UCANESS > Configurar e depois «Configurar o seu veículo elétrico».",
  "veh_soc_inconnu": "Carga desconhecida",
  "veh_cible": "Objetivo {v} %",
  "veh_batterie": "{v} kWh úteis",
  "veh_recharge": "Carregamento a {v} kW",
  "veh_planifier": "Planear o carregamento",
  "veh_saisir_soc": "Carga atual (%)",
  "veh_plan_titre": "Plano de carregamento (só cálculo)",
  "veh_depart": "partida {h}",
  "veh_plan_total": "{e} kWh · {c} · {s} % solar",
  "veh_plan_incomplet": "Faltarão {e} kWh à partida.",
  "veh_plage_solaire": "sol",
  "veh_plage_reseau": "rede, bateria da casa mantida",
  "veh_rien": "Já carregado: nada a fazer.",
  "veh_photo": "A minha foto",
  "veh_dessin": "Voltar ao desenho",
  "veh_detourage": "A recortar… A foto fica neste navegador.",
  "veh_detourage_simple": "Recorte simples (fundo uniforme): ajuste a tolerância.",
  "veh_tolerance": "Tolerância",
  "veh_utiliser": "Usar esta imagem",
  "veh_annuler": "Cancelar",
  "veh_envoi": "A guardar…",
  "veh_erreur": "Falha: {e}",
  "carte_vehicle_nom": "UCANESS: veículo",
  "carte_vehicle_desc": "O seu carro elétrico, a sua carga e o plano de carregamento.",
  "veh_photo_ajouter": "Adicionar a foto do meu carro",
  "ban_charge": "A bateria está a carregar",
  "ban_decharge": "A bateria alimenta a casa",
  "ban_veille": "Bateria em repouso",
  "ban_achat": "Compra à rede",
  "ban_injection": "Excedente enviado para a rede",
  "ban_fin_reseau": "Já nada é tirado da rede",
  "ban_voiture": "Carregamento do carro iniciado",
  "ban_voiture_fin": "Carregamento do carro terminado",
  "ban_soleil": "Os painéis estão a produzir",
  "ucan_nuit": "Zzz… boa noite!",
  "ucan_charge_soleil": "Estou a encher-me de sol",
  "ucan_charge": "Estou a carregar",
  "ucan_tient": "A este ritmo aguento até às {h} (≈ {n} h)",
  "ucan_tient_long": "A este ritmo aguento mais de 24 h",
  "ucan_repos": "Tudo bem",
  "autonome": "100 % autónoma",
  "seuil_reseau": "Limite da rede {v} kW",
  "carte_appareil_nom": "UCANESS aparelho (só leitura)",
  "carte_appareil_desc": "Cartão de um aparelho sem botões de ação: toque para abrir a sua ficha.",
  "appareils_titre": "Aparelhos",
  "appareils_sans_piece": "Outros aparelhos",
  "appareils_ouvrir": "Abrir a ficha de {nom}",
  "appareils_vide": "Nenhum aparelho reconhecido.",
  "carte_appareils_nom": "UCANESS aparelhos (lista automática)",
  "carte_appareils_desc": "Todos os aparelhos da casa, um painel por divisão, só leitura.",
  "carte_bilan_nom": "UCANESS balanço do dia",
  "carte_bilan_desc": "Autonomia, sol, casa, rede e poupança do dia.",
  "carte_forecast_nom": "UCANESS meteorologia a 5 dias",
  "carte_forecast_desc": "O tempo dos próximos dias, com o sol previsto.",
  "bilan_autonomie": "Autonomia",
  "bilan_soleil": "Sol",
  "bilan_maison": "Casa",
  "bilan_reseau": "Rede",
  "bilan_economie": "Poupança",
  "bilan_utilise": "{pct} % aproveitado",
  "bilan_estimee": "estimada",
  "bilan_phrase": "Hoje a casa cobriu {pct} % das suas necessidades, com {soleil} kWh de sol.",
  "bilan_phrase_100": "Dia 100 % autónomo: {soleil} kWh de sol, nada da rede.",
  "aujourdhui": "Hoje",
  "meteo_5_jours": "Tempo dos próximos 5 dias",
  "meteo_attente": "Previsão a chegar…",
  "resume_titre": "O meu dia",
  "resume_soir": "Hoje, {soleil} kWh de sol: a casa funcionou {pct} % sem a rede, cerca de {eco} € poupados. Boa noite!",
  "resume_soir_sans_eco": "Hoje, {soleil} kWh de sol: a casa funcionou {pct} % sem a rede. Boa noite!",
  "carte_gauge_nom": "UCANESS mostrador",
  "carte_gauge_desc": "Mostrador de ponteiro para uma medida (produção, autoconsumo…).",
  "outil_infos": "Informações do dia",
  "outil_visite": "Visita guiada",
  "outil_animations": "Animações",
  "outil_cinema": "Modo cinema",
  "ucan_parler": "Falar com o Ucan",
  "outil_replay": "Replay do dia",
  "replay_charge": "A carregar o dia…",
  "replay_vide": "Ainda sem medições hoje.",
  "replay_arreter": "Parar o replay",
  "replay_titre": "Replay · {heure}",
  "carte_trophees_nom": "UCANESS troféus",
  "carte_trophees_desc": "Recorde de produção e dias 100 % autónomos, calculados a partir do histórico.",
  "trophee_record": "Recorde de produção",
  "trophee_record_le": "em {date}",
  "trophee_record_battu": "Recorde batido hoje!",
  "trophee_autonomes": "Dias 100 % autónomos",
  "trophee_derniere": "último em {date}",
  "trophee_aucune": "ainda não",
  "trophee_calcul": "A calcular…",
  "trophee_indispo": "Histórico indisponível",
  "anim_ucan": "Ucan na cena",
  "anim_ciel": "Céu animado (aves, estrelas, neve)",
  "anim_bandeau": "Faixa de eventos",
  "anim_reflet": "Reflexo à chuva",
  "infos_lever": "Nascer do sol",
  "infos_coucher": "Pôr do sol",
  "infos_meteo": "Tempo",
  "infos_batterie": "Bateria",
  "visite_etape": "Passo {n} de {total}",
  "visite_solaire": "Os painéis solares: a potência produzida neste momento.",
  "visite_reseau": "A rede: o que a casa compra, ou devolve quando há sol a mais.",
  "visite_batterie": "A bateria UHome: a sua carga e o que recebe ou fornece. Toque para abrir a página Bateria.",
  "visite_maison": "A casa: o que consome neste momento.",
  "visite_borne": "O carregador: o carregamento do carro.",
  "visite_suivant": "Seguinte",
  "visite_fin": "Terminar",
  "carte_commandes_nom": "UCANESS comandos",
  "carte_commandes_desc": "Aparelhos pilotados: estado, prioridade, modo, motivo, próxima ação e imposições de 2, 4 ou 10 h.",
  "commandes_titre": "Comandos",
  "commandes_simulation": "Simulação: nada é comandado",
  "commandes_vide": "Nenhum aparelho pilotado. Declare um nas opções da Ucan.",
  "cmd_marche": "Ligado",
  "cmd_arret": "Desligado",
  "cmd_priorite": "Prioridade {n}",
  "cmd_mode_surplus": "Excedente",
  "cmd_mode_programme": "Programado",
  "cmd_mode_manuel": "Manual",
  "cmd_mode_arret": "Desligado",
  "cmd_vehicule": "Veículo",
  "cmd_derogation_marche": "Ligado imposto · restam {reste}",
  "cmd_derogation_arret": "Desligado imposto · restam {reste}",
  "cmd_lever": "Retomar o modo",
  "cmd_forcer_marche": "Forçar ligar",
  "cmd_forcer_arret": "Forçar desligar",
  "cmd_recharger": "Carregar agora",
  "cmd_suspendre": "Pausar o carregamento",
  "cmd_duree": "Duração",
  "cmd_heures": "{n} h",
  "cmd_reste": "{h} h {m} min",
  "cmd_prochaine": "Depois: {action}",
  "cmd_erreur": "Ação recusada: {message}",
  "cmd_capacites": "O que a Ucan pode controlar",
  "cmd_active": "Ativado",
  "cmd_non_active": "Não ativado",
  "cmd_il_manque": "Falta: {liste}",
  "cmd_activer": "Ativar",
  "act_fermer": "Fechar",
  "act_avance": "Definições avançadas da integração",
  "act_il_faut": "Primeiro é preciso instalar:",
  "act_suite": "A Ucan faz-lhe depois algumas perguntas sobre o seu equipamento. Tudo fica em simulação 7 dias: nada é comandado sem o seu acordo.",
  "act_installateur": "Esta função requer uma ligação feita pelo seu instalador. A Ucan ativa-a assim que o equipamento for detetado.",
  "act_en_service": "Equipamento detetado: a função está em serviço. A Ucan trata dela, não há nada a configurar aqui.",
  "act_detectee_attente": "Equipamento detetado. A função arranca assim que as suas automatizações estiverem em serviço.",
  "act_commencer": "Começar",
  "act_plus_tard": "Mais tarde",
  "act_chargement": "A abrir o questionário…",
  "act_introuvable": "Integração UCANESS não encontrada.",
  "act_erreur": "O questionário não pôde continuar: {message}",
  "act_fini": "Guardado. A Ucan simula o controlo durante 7 dias antes de qualquer comando; acompanhe-o nesta página.",
  "act_annuler": "Cancelar",
  "act_valider": "Continuar",
  "act_chauffe_eau": "A Ucan aquece a água com o excedente solar em vez de a comprar à rede, e guarda água quente para as suas necessidades.",
  "act_piscine": "A Ucan põe a bomba da piscina a funcionar quando o sol produz mais do que a casa consome.",
  "act_pac": "A Ucan desloca a bomba de calor para as horas de sol, dentro dos seus limites de conforto.",
  "act_recharge_ve": "A Ucan carrega o carro primeiro com sol e depois em horas de vazio se for preciso, para estar pronto à partida.",
  "act_limite_phase": "A Ucan ajusta a potência do carregador fase a fase para nunca ultrapassar o seu contrato.",
  "act_pilotage_nuit": "A Ucan carrega a bateria à noite ao melhor preço quando o sol de amanhã não chegar.",
  "act_mode_alerte": "Antes de um corte anunciado, a Ucan enche a bateria para que a casa continue alimentada.",
  "prov_mesure": "Medido",
  "prov_estime": "Estimado",
  "prov_simule": "Simulado",
  "prov_legende": "≈: estimado",
  "t_r_derogation": "Imposição do utilizador até às {fin}",
  "t_r_mode_arret": "Modo Desligado",
  "t_r_mode_manuel": "Modo Manual: estado deixado ao utilizador",
  "t_r_programme_dans": "Dentro do horário programado",
  "t_r_programme_hors": "Fora do horário programado",
  "t_r_complement_chaud": "Complemento: depósito quente (termóstato desligado)",
  "t_r_complement_objectif": "Complemento em horas de vazio: {fait} h de aquecimento de {vise} h previstas",
  "t_r_complement_besoin": "Complemento em horas de vazio: a água quente prevista não cobre as necessidades seguintes",
  "t_r_complement_couvert": "Sem complemento: a água quente prevista cobre as necessidades seguintes",
  "t_r_complement_atteint": "Sem complemento: objetivo de aquecimento atingido",
  "t_r_hors_creneau": "Fora do período permitido {debut}–{fin}",
  "t_r_mesure_absente": "Medição no ponto de ligação indisponível ou desatualizada: modo seguro, carga desligada",
  "t_r_marche_min": "Funcionamento mínimo de {min} min não atingido",
  "t_r_arret_min": "Paragem mínima de {min} min não atingida",
  "t_r_bascules": "{n} comutações nesta hora: estado mantido",
  "t_r_thermostat": "Depósito quente (termóstato desligado): excedente deixado às cargas seguintes",
  "t_r_surplus_ok": "Excedente disponível {dispo} W, necessidade {besoin} W (prioridade {priorite})",
  "t_r_surplus_insuffisant": "Excedente disponível {dispo} W insuficiente para {besoin} W (prioridade {priorite})",
  "t_p_fin_derogation": "Fim da imposição às {fin}, regresso ao modo habitual",
  "t_p_programme": "Horário: mudança às {heure}",
  "t_p_complement": "Complemento em horas de vazio às {heure} se necessário",
  "t_p_creneau": "Período permitido a partir das {heure}",
  "t_p_surplus": "Segue o excedente solar",
  "t_v_observer": "Carregamento apenas observado: nada para controlar",
  "t_v_debranche": "Veículo desligado da tomada",
  "t_v_cible": "Objetivo de {cible} % atingido",
  "t_v_arret_utilisateur": "Carregamento parado pelo utilizador até às {fin}",
  "t_v_immediate_impossible": "Carregamento imediato pedido: impossível abaixo do limite de consumo",
  "t_v_immediate": "Carregamento imediato pedido até às {fin}: {p} W",
  "t_v_depart_impossible": "Partida às {depart}: carregamento impossível abaixo do limite de consumo",
  "t_v_depart": "Partida às {depart}: {kwh} kWh a carregar, carregamento a {p} W",
  "t_v_creuses_impossible": "Horas de vazio: potência indisponível abaixo do limite de consumo",
  "t_v_creuses": "Horas de vazio: carregamento a {p} W",
  "t_v_hors_creuses": "Fora das horas de vazio: em espera",
  "t_v_mesure_absente": "Medição no ponto de ligação indisponível: sem carregamento solar",
  "t_v_surplus_a": "Excedente {surplus} W: carregamento a {a} A",
  "t_v_surplus_w": "Excedente {surplus} W: carregamento a {p} W",
  "t_v_surplus_w_lent": "Excedente {surplus} W: carregamento a {p} W (pinça da bateria: carga lenta)",
  "t_v_surplus_insuffisant": "Excedente {surplus} W insuficiente para {besoin} W",
  "t_v_strategie_inconnue": "Estratégia desconhecida: nada",
  "t_vp_fin_derogation": "Fim da imposição às {fin}, regresso à estratégia",
  "t_vp_creuses": "Horas de vazio às {heure}",
  "t_vp_creuses_depart": "Horas de vazio às {heure}, partida às {depart}",
  "t_vp_depart": "Partida prevista às {depart}",
  "t_fonction_suivi": "Acompanhamento da bateria",
  "t_fonction_mise_en_service": "Colocação em serviço por código QR",
  "t_fonction_pilotage_nuit": "Carregamento noturno",
  "t_fonction_surplus": "Medição do excedente",
  "t_fonction_chauffe_eau": "Termoacumulador com excedente",
  "t_fonction_eau_chaude_mesuree": "Água quente conforme os seus hábitos",
  "t_fonction_piscine": "Piscina com excedente",
  "t_fonction_pac": "Bomba de calor com excedente",
  "t_fonction_solaire_ac": "Solar dos microinversores",
  "t_fonction_recharge_ve": "Carregamento do veículo com excedente",
  "t_fonction_limite_phase": "Carregamento limitado por fase",
  "t_fonction_mode_alerte": "Modo alerta antes de um corte",
  "t_apport_mesure_uhome": "a telemetria do UHome",
  "t_apport_mesure_reseau": "um contador no ponto de ligação",
  "t_apport_mesure_par_phase": "uma medição por fase",
  "t_apport_relais_chauffe_eau": "um relé no termoacumulador",
  "t_apport_relais_piscine": "um relé na bomba da piscina",
  "t_apport_commande_pac": "um comando compatível da bomba de calor",
  "t_apport_sonde_eau_chaude": "um sensor de água quente (sonda de temperatura do depósito ou contador de água quente)",
  "t_apport_borne_modulable": "um carregador controlável",
  "t_apport_prise_pilotee": "uma tomada reforçada controlada",
  "t_apport_passerelle_pv": "um gateway solar (microinversores)",
  "t_apport_sortie_secours": "a ligação da saída de emergência",
  "t_apport_prevision_solaire": "uma previsão de produção solar",
  "t_apport_tarif": "o contrato de eletricidade",
  "t_ou": "{a} ou {b}",
  "t_en_attente": "{titre} · à espera de: {liste}",
  "t_b_titre_inconnu": "Identificar o depósito antes de o configurar",
  "t_b_titre_thermo": "Termoacumulador termodinâmico: comando pela entrada fotovoltaica",
  "t_b_titre_resistif": "Termoacumulador elétrico: relé no comando do contactor",
  "t_b_section_materiel": "Material",
  "t_b_section_cablage": "Cablagem",
  "t_b_section_reglages": "Definições",
  "t_b_section_valider": "A validar",
  "t_b_section_plus_loin": "Para ir mais longe",
  "t_b_section_completer": "A completar",
  "t_b_plaque": "Veja a chapa de características: um fluido frigorigéneo (R134a, R290, R513A…) ou uma potência de bomba de calor indica um termoacumulador termodinâmico; uma única potência de resistência (1.500 a 3.000 W) indica um termoacumulador elétrico.",
  "t_b_revenir": "Volte depois a este passo com a tecnologia.",
  "t_b_manque_technologie": "tecnologia do depósito",
  "t_b_manque_puissance_pac": "potência da bomba de calor (chapa de características)",
  "t_b_manque_puissance_resistance": "potência da resistência (chapa de características)",
  "t_b_manque_commande": "comando atual (contactor de horas de vazio ou alimentação permanente)",
  "t_b_plus_loin_capteur": "Um sensor de água quente (sonda de temperatura do depósito ou contador na saída de água quente): em 14 dias a Ucan aprende quando a casa consome água quente e só aquece em horas de vazio o que falta para as necessidades seguintes, mantendo uma reserva de conforto.",
  "t_b_valider_electricien": "Cablagem por um eletricista qualificado, segundo as normas elétricas em vigor.",
  "t_b_valider_simulation": "A Ucan fica em simulação 7 dias; nenhum relé é comandado sem o seu acordo.",
  "t_b_reg_pince": "Sem contador no ponto de ligação, a Ucan usa a pinça da bateria (lida a cada 15 s): funcionamento e paragem mínimos de {min} min.",
  "t_b_reg_local": "Contador local presente: funcionamento e paragem mínimos de {min} min.",
  "t_b_thermo_materiel": "Um relé de contacto seco (livre de tensão) controlável pelo Home Assistant.",
  "t_b_thermo_cablage_pv": "Contacto seco do relé na entrada fotovoltaica (PV) do depósito, segundo o manual.",
  "t_b_thermo_cablage_alim": "Nunca cortar a alimentação do depósito: o compressor deve manter a sua regulação.",
  "t_b_thermo_reg_pv": "Ativar o modo PV do depósito (menu do instalador) e escolher a temperatura definida em modo solar.",
  "t_b_thermo_reg_puissance": "Potência a declarar: a da bomba de calor, sem o apoio elétrico.",
  "t_b_thermo_valider_borne": "Borne PV e temperatura solar: verificar no manual do fabricante; se a borne for partilhada com o sinal de horas de vazio, o eletricista escolhe a ligação.",
  "t_b_res_materiel_relais": "Um relé de contacto seco controlável pelo Home Assistant, na bobina do contactor.",
  "t_b_res_materiel_mesure": "Opcional: uma medição da potência do depósito (módulo com medição ou pinça). A Ucan vê então quando o termóstato desligou e cede o excedente às cargas seguintes.",
  "t_b_res_reg_part": "Parte solar 100 %: o depósito só arranca se o excedente cobrir toda a sua potência. Uma parte menor fá-lo arrancar mais cedo, tirando o resto da rede.",
  "t_b_res_valider_contacteur": "Contactor dimensionado para a potência do depósito: o relé nunca suporta a potência ele próprio.",
  "t_b_res_valider_hygiene": "Higiene da água: um termoacumulador elétrico deve subir regularmente a 55-60 °C; verificar a regulação do termóstato.",
  "t_b_hc_parallele": "Relé EM PARALELO com o contacto de horas de vazio na bobina do contactor dia/noite.",
  "t_b_hc_ouvert": "Relé aberto: o depósito aquece à noite como hoje (é o estado durante a simulação). Relé fechado: aquece também de dia com o excedente.",
  "t_b_hc_auto": "O contactor fica em «Auto»; a noite continua a ser o recurso se o sol não tiver chegado.",
  "t_b_perm_serie": "Relé em série na bobina de um contactor de potência que alimenta o depósito.",
  "t_b_perm_simulation": "Durante a simulação, deixar o relé fechado: o depósito continua alimentado como hoje.",
  "t_b_perm_complement": "A Ucan volta a ligar o depósito em horas de vazio se o excedente do dia não tiver dado {h} h de aquecimento.",
  "t_e_pas_de_complement": "Água quente disponível {dispo} kWh, necessidades até às {fenetre} h {besoin} kWh + reserva {reserve} kWh: sem complemento",
  "t_e_complement": "Complemento de {complement} kWh: disponível {dispo} kWh, necessidades até às {fenetre} h {besoin} kWh + reserva {reserve} kWh",
  "t_rc_titre_observer": "Observar o carregamento e aprender os seus hábitos",
  "t_rc_titre_surplus_seul": "Carregar com o sol, com um complemento de segurança antes da partida",
  "t_rc_titre_surplus_puis_creuses": "Primeiro o sol, complemento em horas de vazio",
  "t_rc_titre_heures_creuses": "Carregar em horas de vazio",
  "t_rc_titre_surplus_puis_programme": "Primeiro o sol, complemento programado antes da partida",
  "t_rc_resume_aucun": "Nenhum carregamento declarado em casa: por agora a Ucan não tem nada para controlar.",
  "t_rc_resume_suivi": "O carregamento é medido mas não comandável: a Ucan observa-o, aprende os seus hábitos e calcula o que um controlo renderia.",
  "t_rc_conseil_rendre_pilotable": "Uma tomada comandada ou um carregador controlável permitiria carregar com o excedente solar.",
  "t_rc_motif_mono": "O carro só carrega numa fase: o carregador trifásico trabalha em monofásico, o que baixa o limiar de arranque (bom para o excedente).",
  "t_rc_conseil_1p3p": "Em trifásico, o carregamento só arranca a partir de {seuil} kW de excedente. Se o carregador puder passar a monofásico, o limiar desce para {seuil_mono} kW.",
  "t_rc_manque_puissance_vehicule": "potência de carregamento do veículo",
  "t_rc_motif_plafond": "O carregamento será limitado a {plafond} kW para não ultrapassar a potência contratada.",
  "t_rc_manque_puissance_souscrite": "potência contratada",
  "t_rc_hyp_conso": "Consumo do veículo assumido em {conso} kWh/100 km",
  "t_rc_manque_km": "quilómetros por dia",
  "t_rc_manque_presence": "carro em casa durante o dia",
  "t_rc_hyp_captation": "Parte do excedente captada com um limiar de arranque de {seuil} kW: {pct} %",
  "t_rc_hyp_surplus": "Excedente medido {surplus} kWh/dia durante {jours} dias (depois da bateria da casa), sem correção sazonal",
  "t_rc_manque_14j": "14 dias de medições do excedente",
  "t_rc_motif_couverture": "O excedente solar cobre cerca de {pct} % das suas necessidades diárias.",
  "t_rc_motif_soleil_creuses": "O sol cobre cerca de {pct} % da necessidade; o resto é completado em horas de vazio.",
  "t_rc_motif_soleil_programme": "O sol cobre cerca de {pct} % da necessidade; o resto é completado antes da partida, no momento mais barato.",
  "t_rc_motif_creuses_faible": "O excedente disponível quando o carro está em casa é baixo: as horas de vazio são a fonte mais barata.",
  "t_rc_motif_creuses_attente": "Enquanto não houver medições suficientes, as horas de vazio são a escolha mais segura.",
  "t_rc_motif_sans_creuses": "Sem horas de vazio, a Ucan usa o excedente quando existe e completa antes da partida.",
  "t_rc_conseil_puissance": "Em horas de vazio, o equipamento carrega no máximo {hc} kWh para uma necessidade de {besoin} kWh por dia: uma tomada reforçada ou um carregador mais potente seria útil.",
  "t_rc_conseil_prise_classique": "Uma tomada normal não é feita para carregamentos longos e repetidos: uma tomada reforçada ou um carregador é mais seguro (parecer de um eletricista).",
  "t_rc_motif_tout_ou_rien": "A tomada carrega em tudo ou nada a {p} kW: a Ucan só a liga se o excedente cobrir essa potência durante alguns minutos.",
  "t_rc_conseil_reprise": "Verifique se o carro retoma sozinho o carregamento depois de um corte: caso contrário, o controlo pela tomada pode deixar o carro por carregar.",
  "t_rc_conseil_mesure": "Uma medição da potência de carregamento permitiria verificar cada ordem e aprender os seus hábitos mais depressa.",
  "t_rc_motif_batterie": "A bateria da casa não é esvaziada para o carro: fica para a casa à noite.",
  "t_rc_hyp_gain": "Ganho: kWh solares postos no carro × (preço evitado − preço de venda), mínimo a 70 % pelos dias em que o carro está ausente",
  "t_rc_pour_surplus_seul": "Custo mais baixo",
  "t_rc_contre_surplus_seul": "Carga incerta nos dias sem sol",
  "t_rc_pour_surplus_puis_creuses": "Bom compromisso entre custo e segurança",
  "t_rc_contre_surplus_puis_creuses": "Uma parte comprada à rede",
  "t_rc_pour_heures_creuses": "Carga garantida todas as manhãs",
  "t_rc_contre_heures_creuses": "O excedente solar vai para a rede",
  "t_rc_pour_surplus_puis_programme": "Primeiro o sol sem horas de vazio",
  "t_rc_contre_surplus_puis_programme": "Complemento a preço cheio",
  "t_rc_manque_depart": "hora habitual de partida",
  "t_rc_resume_simple": "{titre}.",
  "t_rc_resume": "{titre}: cerca de {kwh} kWh por dia, {cible} % previsto na partida.",
  "t_rc_resume_soleil": "{titre}: cerca de {kwh} kWh por dia, dos quais {pct} % do sol, {cible} % previsto na partida.",
  "t_rc_resume_depart": "{titre}: cerca de {kwh} kWh por dia, {cible} % previsto na partida das {depart}.",
  "t_rc_resume_soleil_depart": "{titre}: cerca de {kwh} kWh por dia, dos quais {pct} % do sol, {cible} % previsto na partida das {depart}.",
  "t_s_module_chauffe_eau": "um relé no termoacumulador",
  "t_s_module_recharge": "uma tomada reforçada controlada ou um carregador controlável",
  "t_s_module_secours": "a ligação da saída de emergência (LOAD) do UHome",
  "t_s_techno_resistif": "elétrico",
  "t_s_techno_thermodynamique": "termodinâmico",
  "t_s_techno_inconnu": "tipo de depósito não declarado",
  "t_s_hyp_ballon": "Injeção medida redirecionada para o depósito, limitada a {max} kWh por dia ({technologie})",
  "t_s_hyp_ballon_fourchette": "Injeção medida redirecionada para o depósito, limitada a {min} a {max} kWh por dia ({technologie})",
  "t_s_hyp_ecart_detail": "Diferença de preço {ecart} €/kWh (eletricidade evitada {evite}, venda {revente})",
  "t_s_hyp_ecart": "Diferença de preço {ecart} €/kWh",
  "t_s_hyp_extrapolation": "Extrapolação ao ano sem correção sazonal",
  "t_s_hyp_recharge": "Carregamento de {kwh} kWh por dia deslocável para o excedente (carro em casa)",
  "t_s_hyp_batterie_pleine": "Bateria cheia, {kwh} kWh úteis",
  "t_s_hyp_conso_moyenne": "Consumo médio da casa {kw} kW, sem solar",
  "t_s_hyp_circuits": "Circuitos de emergência a definir com o instalador: a autonomia real depende do que estiver ligado",
  "t_b_section_titre": "**{titre}**:",
  "t_prov_detail_grid_power": "Calculado: casa + bateria − solar. A instalação não tem medição no ponto de ligação.",
  "t_prov_detail_portail": "Estimativa do portal UCanPower, atualizada a cada 5 minutos: sem medição recente no ponto de ligação.",
  "t_rg_hyp_prix": "Preços usados: ponta {hp} €/kWh, complemento {hc} €/kWh, venda do excedente {injection} €/kWh",
  "t_rg_hyp_reference": "Poupança: a mesma energia tirada da rede ao preço do complemento, menos o excedente que deixa de ser vendido",
  "t_rg_lim_horaire": "Passo horário: dentro de uma hora, o excedente é considerado constante.",
  "t_rg_lim_apres_batterie": "Excedente realmente injetado, depois da bateria da casa: a regra não tira nada à bateria.",
  "t_rg_lim_passe": "Repetição de dias passados: o tempo e os hábitos futuros podem ser diferentes.",
  "t_rg_lim_tout_ou_rien": "Liga/desliga: o aparelho só arranca se o excedente cobrir {part} % da sua potência.",
  "t_rg_lim_peu_de_jours": "Apenas {n} dias completos (mínimo aconselhado: {mini}): resultado pouco representativo.",
  "t_s_hyp_suivi_mesure": "Ganho medido: energia que o módulo retirou do excedente nos 30 dias após a sua instalação, multiplicada pela diferença de preço",
  "t_pv_nom_champ": "string {n}",
  "t_pv_champ_arrete": "Os painéis da {champ} deixaram de produzir desde as {heure} enquanto a outra string dá {kw} kW: verificar o disjuntor ou o cabo",
  "t_pv_ecart": "Os painéis da {champ} produzem {pct} % menos do que o habitual face à outra string, em {jours} dos últimos 5 dias de sol: nova sombra ou sujidade",
  "t_pv_rendement": "Com céu limpo, os painéis produzem {pct} % menos do que o habitual: sujidade ou nova sombra",
  "t_pv_rendement_perte": "Com céu limpo, os painéis produzem {pct} % menos do que o habitual: sujidade ou nova sombra. Uma limpeza recuperaria cerca de {kwh} kWh por mês",
  "carte_bilan_periode_nom": "UCANESS balanço por período",
  "carte_bilan_periode_desc": "Balanço de energia do dia, da semana, do mês ou de um período escolhido: autossuficiência, autoconsumo, solar, compra, venda, bateria.",
  "bp_titre": "Período do balanço",
  "bp_jour": "Dia",
  "bp_semaine": "Semana",
  "bp_mois": "Mês",
  "bp_periode": "Período",
  "bp_du": "De",
  "bp_au": "a",
  "bp_precedent": "Período anterior",
  "bp_suivant": "Período seguinte",
  "bp_sans_entite": "Contadores de energia do UHome não encontrados.",
  "bp_erreur": "Balanço indisponível: {message}",
  "bp_chargement": "A calcular o balanço…",
  "bp_graphique": "Solar e compra à rede, passo a passo",
  "bp_autoproduction": "Autossuficiência",
  "bp_autoproduction_aide": "parte da casa coberta sem comprar à rede",
  "bp_autoconsommation": "Autoconsumo",
  "bp_autoconsommation_aide": "parte do solar usada no local",
  "bp_solaire": "Solar",
  "bp_maison": "Casa",
  "bp_achat": "Compra à rede",
  "bp_revente": "Venda",
  "bp_charge": "Bateria carregada",
  "bp_dont_reseau": "dos quais rede {kwh}",
  "bp_decharge": "Bateria descarregada",
  "bp_boucle": "Balanço fechado a {pct} % (perdas de conversão).",
  "bp_boucle_ecart": "Diferença de balanço de {pct} %: contadores incompletos no período?"
 }
}/* I18N-FIN */;
let UC_LANG_VUE = null;   // dernière langue vue, pour les appels sans hass (configuration, sélecteur de cartes)

/** Langue des cartes : celle du profil Home Assistant ; chinois → zh-Hans ; langue inconnue → anglais. */
function ucLang(hass) {
  const brute = (hass && ((hass.locale && hass.locale.language) || hass.language)) || UC_LANG_VUE
    || (typeof document !== 'undefined' && document.documentElement.lang) || 'fr';
  if (hass) UC_LANG_VUE = brute;
  if (UC_I18N[brute]) return brute;
  const base = String(brute).split('-')[0];
  if (base === 'zh') return 'zh-Hans';
  return UC_I18N[base] ? base : 'en';
}

/** Texte traduit ; {nom} est remplacé par params.nom. */
function ucT(hass, cle, params) {
  const l = ucLang(hass);
  let t = (UC_I18N[l] && UC_I18N[l][cle]) || UC_I18N.en[cle] || UC_I18N.fr[cle] || cle;
  if (params) t = t.replace(/\{(\w+)\}/g, (m, k) => (params[k] !== undefined && params[k] !== null ? String(params[k]) : m));
  return t;
}

/* Dossier où se trouve ce fichier (en général /local/ucaness/). */
const UC_BASE = (() => {
  try { return new URL('.', import.meta.url).href; } catch (e) { return '/local/ucaness/'; }
})();

/* ------------------------------------------------------------------ outils */

const esc = (v) => String(v ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

const UC_FONT = "'Times New Roman', Tinos, 'Liberation Serif', serif";
/* Le titre UCANESS garde toujours la police du portail, même quand le thème choisit une autre police. */
const UC_BRAND_FONT = UC_FONT;

/* Mode allégé, pour les tablettes peu puissantes : animations coupées.
 * « ?leger=1 » dans l'adresse l'active sur cet appareil (mémorisé), « ?leger=0 » le retire. */
const UC_LIGHT = (() => {
  try {
    const q = new URLSearchParams(window.location.search).get('leger');
    if (q === '1') window.localStorage.setItem('ucaness-leger', '1');
    if (q === '0') window.localStorage.removeItem('ucaness-leger');
    return window.localStorage.getItem('ucaness-leger') === '1';
  } catch (e) { return false; }
})();

/* Moins de mouvement demandé par l'appareil : toutes les animations coupées. */
const UC_REDUCED = (() => {
  try { return window.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) { return false; }
})();

/** Apparition d'une carte (cascade) : fondu et montée, flou → net ; fondu seul en mode allégé. */
function ucRise(el, delay) {
  if (UC_REDUCED || !el || !el.animate) return;
  const kf = UC_LIGHT
    ? [{ opacity: 0 }, { opacity: 1 }]
    : [{ opacity: 0, transform: 'translateY(14px)', filter: 'blur(6px)' }, { opacity: 1, transform: 'none', filter: 'blur(0)' }];
  try { el.animate(kf, { duration: UC_LIGHT ? 300 : 550, delay: delay || 0, easing: 'cubic-bezier(.2,.8,.2,1)', fill: 'backwards' }); } catch (e) { /* navigateur ancien : sans animation */ }
}

/** Chiffres qui défilent : chaque élément [data-n] (clé) [data-v] (valeur) [data-d] (décimales) [data-s] (signe −)
 *  part de la valeur précédente (0 à la première apparition) et rejoint la nouvelle en 0,8 s. */
function ucCount(card, root, hass) {
  card._ucPrev = card._ucPrev || {};
  root.querySelectorAll('[data-n]').forEach((el) => {
    const key = el.dataset.n;
    const to = Number(el.dataset.v);
    const d = Number(el.dataset.d || 0);
    const signed = el.dataset.s === '1';
    const from = card._ucPrev[key];
    card._ucPrev[key] = to;
    if (!Number.isFinite(to)) return;
    const fmt = (v) => (signed && v < -0.0001 ? '−' : '') + ucNumber(hass, signed ? Math.abs(v) : v, d);
    const start = from === undefined ? 0 : from;
    if (UC_REDUCED || UC_LIGHT || start === to || !window.requestAnimationFrame) { el.textContent = fmt(to); return; }
    const t0 = performance.now();
    const dur = 800;
    el.textContent = fmt(start);
    const step = (now) => {
      if (!el.isConnected || card._ucPrev[key] !== to) return;
      const k = Math.min(1, (now - t0) / dur);
      el.textContent = fmt(start + (to - start) * (1 - Math.pow(1 - k, 3)));
      if (k < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
    // Sécurité : si l'écran ne dessine plus (onglet caché, tablette en veille), la valeur finale s'écrit quand même.
    setTimeout(() => { if (el.isConnected && card._ucPrev[key] === to) el.textContent = fmt(to); }, dur + 150);
  });
}

/* ------------------------------------------------------------------ jour / nuit et ciel */

/* Météo-France → ciel : 0 beau, 1 nuageux, 2 pluie, 3 orage. */
const UC_METEO = {
  sunny: 0, 'clear-night': 0,
  partlycloudy: 1, cloudy: 1, fog: 1, windy: 1, 'windy-variant': 1, snowy: 1, hail: 1, exceptional: 1,
  rainy: 2, pouring: 2, 'snowy-rainy': 2,
  lightning: 3, 'lightning-rainy': 3,
};
const UC_METEO_NOMS = ['beau', 'nuageux', 'pluie', 'orage'];
const UC_METEO_ICONES = {
  sunny: 'mdi:weather-sunny', 'clear-night': 'mdi:weather-night', partlycloudy: 'mdi:weather-partly-cloudy',
  cloudy: 'mdi:weather-cloudy', fog: 'mdi:weather-fog', rainy: 'mdi:weather-rainy', pouring: 'mdi:weather-pouring',
  lightning: 'mdi:weather-lightning', 'lightning-rainy': 'mdi:weather-lightning-rainy', snowy: 'mdi:weather-snowy',
  'snowy-rainy': 'mdi:weather-snowy-rainy', windy: 'mdi:weather-windy', 'windy-variant': 'mdi:weather-windy-variant',
  hail: 'mdi:weather-hail', exceptional: 'mdi:alert-circle-outline',
};

/* Aperçu d'ambiance par l'adresse (affichage seulement, rien n'est écrit dans Home Assistant). */
function ucApercu() {
  try {
    const q = new URLSearchParams(window.location.search);
    return { ambiance: q.get('ambiance'), meteo: q.get('meteo'), coucher: q.get('coucher') === '1' };
  } catch (e) { return {}; }
}

/** Entité météo : celle de la configuration, sinon weather.maison, sinon la première entité météo. */
function ucWeatherId(hass, wanted) {
  if (!hass || !hass.states) return null;
  if (wanted && hass.states[wanted]) return wanted;
  if (hass.states['weather.maison']) return 'weather.maison';
  return Object.keys(hass.states).find((k) => k.startsWith('weather.')) || null;
}

/** Ambiance du moment : nuit (sun.sun sous l'horizon), météo, coucher du soleil, image du ciel. */
function ucAmbiance(hass, cfg) {
  const c = cfg || {};
  const ap = ucApercu();
  const sun = hass && hass.states ? hass.states[c.sun_entity || 'sun.sun'] : null;
  const wid = ucWeatherId(hass, c.weather_entity);
  const w = wid ? hass.states[wid] : null;
  const h = new Date().getHours();
  let night = sun ? sun.state === 'below_horizon' : (h < 7 || h >= 19);
  let meteo = w && UC_METEO[w.state] !== undefined ? UC_METEO[w.state] : (w ? 1 : 0);
  const a = (sun && sun.attributes) || {};
  let dusk = !!sun && a.rising === false && Number(a.elevation) <= 6 && Number(a.elevation) >= -4;
  if (ap.ambiance === 'nuit') { night = true; dusk = false; }
  if (ap.ambiance === 'jour') { night = false; dusk = false; }
  if (ap.coucher) { night = false; dusk = true; }
  if (ap.meteo && UC_METEO_NOMS.includes(ap.meteo)) meteo = UC_METEO_NOMS.indexOf(ap.meteo);
  const img = dusk && meteo <= 1 ? 'coucher'
    : night ? ['nuit-claire', 'nuit-couverte', 'nuit-couverte', 'nuit-orage'][meteo]
      : ['jour-beau', 'jour-nuageux', 'jour-pluie', 'jour-orage'][meteo];
  return { night, meteo, dusk, img, weather: w, sunId: c.sun_entity || 'sun.sun', weatherId: wid };
}

/* Calque du ciel (derrière tout le contenu) et vague d'ouverture, pour la mise en page et l'écran de téléphone. */
const UC_SKY_CSS = `
  .uc-sky { position: fixed; inset: 0; z-index: -1; pointer-events: none; overflow: hidden; background: #030B20; }
  .uc-sl { position: absolute; inset: -1%; background: #030B20 center / cover no-repeat; opacity: 0; transition: opacity 1.4s ease; transform-origin: 30% 20%; }
  .uc-sl.on { opacity: 1; }
  .uc-sl.drift { animation: ucDrift 90s ease-in-out infinite alternate; }
  @keyframes ucDrift { from { transform: scale(1); } to { transform: scale(1.08) translate(-1.5%, -1%); } }
  .uc-rain, .uc-flash { position: absolute; display: none; }
  .uc-rain { left: -10%; right: -10%; top: -100%; height: 200%; background: repeating-linear-gradient(105deg, rgba(160,210,255,0) 0 14px, rgba(160,210,255,.16) 14px 15px); animation: ucRain .9s linear infinite; }
  @keyframes ucRain { from { transform: translateY(0); } to { transform: translateY(50%); } }
  .uc-flash { inset: 0; background: radial-gradient(ellipse at 62% 20%, rgba(230,240,255,0.55) 0%, rgba(230,240,255,0) 60%); opacity: 0; animation: ucFlash 7s linear infinite; }
  @keyframes ucFlash { 0%, 86%, 100% { opacity: 0; } 87% { opacity: .9; } 88% { opacity: .1; } 89.5% { opacity: .7; } 92% { opacity: 0; } }
  ${UC_LIGHT || UC_REDUCED ? '' : '.uc-sky[data-meteo="2"] .uc-rain { display: block; } .uc-sky[data-meteo="3"] .uc-flash { display: block; }'}
  .uc-veil, .uc-veil-n { position: absolute; inset: 0; transition: opacity 1.4s ease; }
  .uc-veil { background: linear-gradient(180deg, rgba(6,26,62,0.42) 0%, rgba(5,20,50,0.58) 55%, rgba(3,11,32,0.76) 100%); opacity: calc(1 - var(--uc-night, 0)); }
  .uc-veil-n { background: linear-gradient(180deg, rgba(2,6,18,0.35) 0%, rgba(2,8,22,0.6) 55%, rgba(1,4,11,0.8) 100%); opacity: var(--uc-night, 0); }
  .uc-vague { position: fixed; top: 0; bottom: 0; left: -70%; width: 70%; z-index: 30; pointer-events: none; background: linear-gradient(90deg, rgba(0,209,214,0) 0%, rgba(0,209,214,.14) 36%, rgba(127,243,245,.5) 50%, rgba(26,111,190,.22) 62%, rgba(0,209,214,0) 100%); transform: skewX(-14deg); }
`;
const UC_SKY_HTML = `<div class="uc-sky" aria-hidden="true"><div class="uc-sl"></div><div class="uc-sl"></div><div class="uc-rain"></div><div class="uc-flash"></div><div class="uc-veil"></div><div class="uc-veil-n"></div></div><div class="uc-vague" aria-hidden="true"></div>`;

/** Met à jour l'ambiance d'un écran : variable --uc-night (héritée par toutes les cartes), image du ciel en fondu. */
function ucSkyUpdate(host, hass, cfg) {
  const root = host.shadowRoot;
  const sky = root && root.querySelector('.uc-sky');
  if (!sky || !hass) return;
  const amb = ucAmbiance(hass, cfg);
  host.style.setProperty('--uc-night', amb.night ? '1' : '0');
  host.toggleAttribute('nuit', amb.night);
  sky.dataset.meteo = String(amb.meteo);
  if (host._ucImg === amb.img) return;
  host._ucImg = amb.img;
  const layers = sky.querySelectorAll('.uc-sl');
  const cur = Array.from(layers).find((l) => l.classList.contains('on'));
  const next = cur === layers[0] ? layers[1] : layers[0];
  const url = `${UC_BASE}ciel/ciel-${amb.img}.jpg`;
  next.style.backgroundImage = `url(${url})`;
  next.classList.toggle('drift', !UC_LIGHT && !UC_REDUCED);
  // L'image s'affiche une fois chargée, pour un vrai fondu.
  const img = new Image();
  const show = () => { next.classList.add('on'); if (cur) cur.classList.remove('on'); };
  img.onload = show;
  img.onerror = show;
  img.src = url;
}

/** Vague cyan qui traverse l'écran à son ouverture (pas en mode allégé). */
function ucVague(host) {
  if (UC_LIGHT || UC_REDUCED) return;
  const v = host.shadowRoot && host.shadowRoot.querySelector('.uc-vague');
  if (!v || !v.animate) return;
  try {
    v.animate([{ transform: 'translateX(0) skewX(-14deg)' }, { transform: 'translateX(250%) skewX(-14deg)' }],
      { duration: 1300, delay: 150, easing: 'cubic-bezier(.45,0,.2,1)' });
  } catch (e) { /* sans animation */ }
}

/** Pictogramme et température de la météo, pour l'en-tête. */
function ucMeteoHtml(hass, cfg) {
  const wid = ucWeatherId(hass, cfg && cfg.weather_entity);
  if (!wid || (cfg && cfg.weather === false)) return '';
  const w = hass.states[wid];
  const t = Number((w.attributes || {}).temperature);
  const unit = (w.attributes || {}).temperature_unit || '°C';
  return `<span class="meteo" role="img" aria-label="${esc(ucT(hass, 'meteo', { etat: hass.formatEntityState ? hass.formatEntityState(w) : w.state }))}${Number.isFinite(t) ? ', ' + esc(ucNumber(hass, t, 0)) + ' ' + esc(unit) : ''}"><ha-icon icon="${esc(UC_METEO_ICONES[w.state] || 'mdi:weather-partly-cloudy')}"></ha-icon>${Number.isFinite(t) ? `<span>${esc(ucNumber(hass, t, 0))}${esc(unit === '°C' ? '°' : ' ' + unit)}</span>` : ''}</span>`;
}

/** Vrai si l'état d'une des entités a changé depuis le dernier appel pour cette carte.
 *  Home Assistant transmet `hass` à chaque changement d'état de la maison : on ne redessine
 *  la carte que pour ses propres entités. */
function ucChanged(card, hass, ids) {
  if (hass) ucLang(hass);
  const next = ids.map((id) => (hass && hass.states ? hass.states[id] : undefined));
  const prev = card._ucSeen;
  card._ucSeen = next;
  if (!prev || prev.length !== next.length) return true;
  return next.some((st, i) => st !== prev[i]);
}

function ucNumber(hass, value, digits) {
  const lang = (hass && hass.locale && hass.locale.language) || (hass && hass.language) || 'fr';
  try {
    return new Intl.NumberFormat(lang, { minimumFractionDigits: digits, maximumFractionDigits: digits }).format(value);
  } catch (e) {
    return Number(value).toFixed(digits);
  }
}

/** État numérique d'une entité, ou null si absente ou indisponible. */
function ucNum(hass, entityId) {
  const st = entityId && hass && hass.states ? hass.states[entityId] : undefined;
  if (!st) return null;
  const v = parseFloat(st.state);
  return Number.isFinite(v) ? v : null;
}

/** Puissance en W (convertit kW si l'unité l'indique). */
function ucWatts(hass, entityId) {
  const v = ucNum(hass, entityId);
  if (v === null) return null;
  const unit = (hass.states[entityId].attributes || {}).unit_of_measurement;
  return unit === 'kW' ? v * 1000 : v;
}

/** Valeur affichée d'une entité avec son unité (« 51,8 V »). */
/* Provenance d'un chiffre (lot 4) : « mesure », « estime », « simule » (attribut provenance des entités d'Ucan),
 * sinon null. Un chiffre estimé est précédé de « ≈ », avec l'explication au survol (ucProvTitre). */
function ucProv(hass, entityId) {
  const st = entityId && hass && hass.states ? hass.states[entityId] : undefined;
  return (st && st.attributes && st.attributes.provenance) || null;
}

function ucApprox(hass, entityId) {
  return ucProv(hass, entityId) === 'estime' ? '≈\u202f' : '';
}

function ucProvTitre(hass, entityId) {
  const p = ucProv(hass, entityId);
  if (!p) return '';
  const a = hass.states[entityId].attributes;
  const nom = ucT(hass, p === 'estime' ? 'prov_estime' : p === 'simule' ? 'prov_simule' : 'prov_mesure');
  const detail = ucTexte(hass, a.provenance_detail_code, a.provenance_detail || '');
  return detail ? `${nom} : ${detail}` : nom;
}

function ucDisplay(hass, entityId) {
  const st = entityId && hass && hass.states ? hass.states[entityId] : undefined;
  if (!st || st.state === 'unavailable' || st.state === 'unknown') return '—';
  const approx = ucApprox(hass, entityId);
  const unit = (st.attributes || {}).unit_of_measurement || '';
  const v = parseFloat(st.state);
  if (!Number.isFinite(v)) return st.state;
  let digits = Math.abs(v) >= 10 ? 1 : 2;
  if (unit === 'Hz') digits = 2;
  if (unit === '%' || unit === 'W') digits = 0;
  return `${approx}${ucNumber(hass, v, digits)}${unit ? ' ' + unit : ''}`;
}

function ucMoreInfo(node, entityId) {
  if (!entityId) return;
  node.dispatchEvent(new CustomEvent('hass-more-info', { bubbles: true, composed: true, detail: { entityId } }));
}

function ucNavigate(path) {
  window.history.pushState(null, '', path);
  window.dispatchEvent(new CustomEvent('location-changed', { detail: { replace: false } }));
}

/** Rend un modèle Jinja côté Home Assistant (même mécanisme que la carte markdown) et
 *  rappelle `onChange` à chaque nouveau résultat. Un seul abonnement par clé et par carte. */
function ucTemplate(card, key, template, hass, onChange) {
  card._ucTpl = card._ucTpl || {};
  const slot = card._ucTpl[key] || (card._ucTpl[key] = {});
  if (!template || !hass || !hass.connection) return slot.value;
  if (slot.template === template && slot.conn === hass.connection && slot.unsub) return slot.value;
  if (slot.unsub) slot.unsub.then((u) => u && u()).catch(() => {});
  slot.template = template;
  slot.conn = hass.connection;
  slot.unsub = hass.connection.subscribeMessage((msg) => {
    if (msg && Object.prototype.hasOwnProperty.call(msg, 'result')) {
      slot.value = String(msg.result);
      onChange();
    }
  }, { type: 'render_template', template, strict: false }).catch(() => null);
  return slot.value;
}

function ucTemplatesOff(card) {
  for (const slot of Object.values(card._ucTpl || {})) {
    if (slot.unsub) slot.unsub.then((u) => u && u()).catch(() => {});
  }
  card._ucTpl = {};
}

/** Pose l'attribut `narrow` sur la carte quand SA largeur passe sous `limit` px :
 *  la mise en page suit la place réellement disponible (barre latérale comprise), pas l'écran. */
function ucWatchWidth(card, limit, onChange) {
  if (card._ucRo || typeof ResizeObserver === 'undefined') return;
  card._ucRo = new ResizeObserver(() => {
    const w = card.getBoundingClientRect().width;
    if (!w) return;
    const narrow = w < limit;
    if (narrow !== card.hasAttribute('narrow')) {
      card.toggleAttribute('narrow', narrow);
      if (onChange) onChange(narrow);
    }
  });
  card._ucRo.observe(card);
}

function ucUnwatchWidth(card) {
  if (card._ucRo) card._ucRo.disconnect();
  card._ucRo = null;
}

/** Nombre formaté avec son unité (€ pour EUR). */
function ucFormat(hass, value, digits, unit) {
  if (value === null || value === undefined || !Number.isFinite(Number(value))) return '—';
  const u = unit === 'EUR' ? '€' : (unit || '');
  return `${ucNumber(hass, Number(value), digits)}${u ? '\u202f' + u : ''}`;
}

/** Crée les cartes enfants avec les outils de Home Assistant. */
async function ucCreateCards(configs, hass, host) {
  const helpers = window.loadCardHelpers ? await window.loadCardHelpers() : null;
  return (configs || []).map((conf) => {
    const make = () => {
      const el = helpers ? helpers.createCardElement(conf) : document.createElement('div');
      el.hass = host._hass || hass;
      return el;
    };
    let el = make();
    el.addEventListener('ll-rebuild', (ev) => {
      ev.stopPropagation();
      const fresh = make();
      fresh.hass = host._hass;
      el.replaceWith(fresh);
      el = fresh;
    });
    return el;
  });
}

/* Polices locales (Tinos, métriquement identique à Times New Roman), chargées une seule fois. */
(function ucInjectFonts() {
  if (typeof document === 'undefined' || document.getElementById('ucaness-fonts')) return;
  const base = UC_BASE;
  const style = document.createElement('style');
  style.id = 'ucaness-fonts';
  style.textContent = [400, 700].map((w) => `@font-face{font-family:Tinos;font-style:normal;font-weight:${w};font-display:swap;src:url(${base}fonts/tinos-latin-${w}-normal.woff2) format('woff2')}`).join('');
  document.head.appendChild(style);
})();

/* Styles communs (variables surchargeables par le thème). */
const UC_BASE_CSS = `
  :host {
    --uc-font: var(--ucaness-font, ${UC_FONT});
    --uc-text: var(--ucaness-text, #FFFFFF);
    --uc-muted: var(--ucaness-muted, #7DABCD);
    --uc-label: var(--ucaness-label, #02E8EA);
    --uc-value: var(--ucaness-value, #00FFFF);
    --uc-accent: var(--ucaness-accent, #2AB7E2);
    --uc-tab: var(--ucaness-tab, #00D1D6);
    --uc-tab-border: var(--ucaness-tab-border, #446E74);
    --uc-orange: var(--ucaness-orange, #F39C12);
    --uc-green: var(--ucaness-green, #2ECC71);
    --uc-panel-bg: var(--ucaness-panel-bg, linear-gradient(180deg, rgba(10,27,54,0.92) 0%, rgba(8,20,42,0.92) 100%));
    --uc-panel-border: var(--ucaness-panel-border, #12345E);
    --uc-title-bg: var(--ucaness-title-bg, linear-gradient(180deg, #154B84 0%, #0B2C55 100%));
    /* 0.5.0 : cartes intérieures arrondies, bordure fine cyan transparente, ombre douce */
    --uc-card-border: var(--ucaness-card-border, rgba(42,183,226,0.22));
    --uc-card-bg: var(--ucaness-card-bg, linear-gradient(180deg, rgba(20,52,94,0.88) 0%, rgba(12,32,62,0.88) 100%));
    --uc-card-shadow: 0 4px 12px rgba(0,0,0,0.28);
    font-family: var(--uc-font);
    color: var(--uc-text);
  }
  /* Boutons cliquables en relief : liseré clair en haut, bord sombre en bas, ombre portée.
     Clic : le bouton s'enfonce, puis une onde cyan part du centre au relâchement. */
  .uc-key { position: relative; overflow: hidden; box-shadow: inset 0 1px 0 rgba(255,255,255,.18), inset 0 -2px 0 rgba(0,0,0,.35), 0 3px 8px rgba(0,0,0,.4); transition: transform .18s cubic-bezier(.2,.8,.2,1), box-shadow .2s ease, filter .2s ease; -webkit-tap-highlight-color: transparent; }
  .uc-key::after { content: ""; position: absolute; left: 50%; top: 50%; width: 12px; height: 12px; margin: -6px 0 0 -6px; border-radius: 50%; background: radial-gradient(circle, rgba(127,243,245,.7) 0%, rgba(0,209,214,0) 70%); transform: scale(16); opacity: 0; pointer-events: none; transition: transform .55s ease-out, opacity .6s ease-out; }
  .uc-key:active { transform: translateY(1px) scale(.96); filter: brightness(1.05); box-shadow: inset 0 2px 6px rgba(0,0,0,.55), 0 1px 2px rgba(0,0,0,.4); transition-duration: .06s; }
  .uc-key:active::after { transform: scale(0); opacity: 1; transition: 0s; }
  .uc-tile { transition: transform .18s cubic-bezier(.2,.8,.2,1), box-shadow .2s ease, filter .2s ease; -webkit-tap-highlight-color: transparent; }
  .uc-tile:active { transform: scale(.97); }
  .uc-tap { transition: transform .15s ease, filter .2s ease; -webkit-tap-highlight-color: transparent; }
  .uc-tap:active { transform: scale(.94); }
  /* Survol : écrans avec souris seulement. */
  @media (hover: hover) {
    .uc-key:hover { transform: translateY(-2px); filter: brightness(1.15); box-shadow: inset 0 1px 0 rgba(255,255,255,.22), inset 0 -2px 0 rgba(0,0,0,.3), 0 8px 18px rgba(0,0,0,.45), 0 0 16px rgba(0,209,214,.45); }
    .uc-key:hover:active { transform: translateY(1px) scale(.96); }
    .uc-tile:hover { transform: translateY(-2px); filter: brightness(1.1); box-shadow: 0 8px 18px rgba(0,0,0,.4), 0 0 14px rgba(0,209,214,.35); }
    .uc-tap:hover { filter: brightness(1.25); }
  }
  @media (prefers-reduced-motion: reduce) {
    *, *::before, *::after { animation: none !important; transition: none !important; }
    .uc-key, .uc-key:active, .uc-tile, .uc-tile:active, .uc-tap, .uc-tap:active { transform: none !important; }
  }
  ${UC_LIGHT ? '*:not(.uc-flow) { animation: none !important; }' : ''}
`;

const UC_DIAMOND = `<span class="diamond" aria-hidden="true"><span><i></i></span></span>`;
const UC_BARS = `<span class="bars" aria-hidden="true"><i class="o"></i><i></i><i></i></span>`;
const UC_TITLE_CSS = `
  .titlebar { position: relative; height: 40px; display: flex; align-items: center; }
  .titlebar .tab { height: 36px; display: flex; align-items: center; gap: 10px; padding: 0 30px 0 6px; background: var(--uc-title-bg); border-top-left-radius: 12px; clip-path: polygon(0 0, calc(100% - 16px) 0, 100% 100%, 0 100%); }
  .titlebar h2 { margin: 0; font: 400 19px var(--uc-font); color: var(--uc-text); white-space: nowrap; }
  .titlebar .line { position: absolute; left: 0; right: 0; bottom: 1px; height: 2px; background: linear-gradient(90deg, var(--uc-accent) 0%, rgba(42,183,226,0.35) 60%, rgba(42,183,226,0) 100%); }
  /* Nuit : filet ambré, en fondu de 1,4 s. */
  .titlebar .line::after { content: ''; position: absolute; inset: 0; background: linear-gradient(90deg, #F39C12 0%, rgba(243,156,18,0.35) 60%, rgba(243,156,18,0) 100%); opacity: var(--uc-night, 0); transition: opacity 1.4s ease; }
  .titlebar .status { margin-left: auto; padding-right: 6px; font-size: 13px; color: var(--uc-muted); min-width: 0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
  .diamond { width: 26px; height: 26px; box-sizing: border-box; border: 1px solid rgba(58,134,200,0.7); border-radius: 7px; background: #0A2546; display: flex; align-items: center; justify-content: center; flex: 0 0 26px; }
  .diamond > span { width: 11px; height: 11px; box-sizing: border-box; border: 1.5px solid #6FD6F5; border-radius: 2px; transform: rotate(45deg); display: flex; align-items: center; justify-content: center; }
  .diamond i { width: 3px; height: 3px; background: #BFF2FF; }
  .bars { display: flex; gap: 3px; margin: 0 0 16px 2px; }
  .bars i { width: 8px; height: 6px; background: var(--uc-accent); transform: skewX(-40deg); }
  .bars i.o { background: var(--uc-orange); }
`;

/* ------------------------------------------------------------------ en-tête */

class UcanessHeaderCard extends HTMLElement {
  setConfig(config) {
    this._config = Object.assign({ title: 'UCANESS HOME ASSISTANT', site: 'Maison', tabs: [], alert_entities: [] }, config || {});
    this._ucSeen = null;
    if (!this.shadowRoot) this.attachShadow({ mode: 'open' });
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    const c = this._config || {};
    const ids = [c.connectivity_entity, c.subtitle_entity, ...(c.alert_entities || []), ...(c.tabs || []).map((t) => t.entity), ucWeatherId(hass, c.weather_entity)].filter(Boolean);
    if (ucChanged(this, hass, ids)) this._render();
  }

  connectedCallback() {
    this._timer = setInterval(() => this._render(), 30000);
    this._onLoc = () => this._render();
    window.addEventListener('location-changed', this._onLoc);
    ucWatchWidth(this, (this._config && this._config.mobile_breakpoint) || 900);
    // 0.4.3 : onglets sous le titre quand ils le chevaucheraient (écran moyen, nombreux onglets).
    if (!this._ucFit && typeof ResizeObserver !== 'undefined') {
      this._ucFit = new ResizeObserver(() => this._fitRows());
      this._ucFit.observe(this);
    }
  }

  disconnectedCallback() {
    clearInterval(this._timer);
    window.removeEventListener('location-changed', this._onLoc);
    ucUnwatchWidth(this);
    if (this._ucFit) this._ucFit.disconnect();
    this._ucFit = null;
  }

  getCardSize() { return 1; }

  _render() {
    if (!this.shadowRoot || !this._config) return;
    const c = this._config;
    const hass = this._hass;
    const lang = (hass && hass.locale && hass.locale.language) || 'fr';
    const now = new Date();
    const time = now.toLocaleTimeString(lang, { hour: '2-digit', minute: '2-digit' });
    const date = now.toLocaleDateString(lang, { weekday: 'short', day: '2-digit', month: '2-digit', year: 'numeric' });
    const path = window.location.pathname;
    const alerts = (c.alert_entities || []).filter((e) => hass && hass.states[e] && hass.states[e].state === 'on').length;
    const conn = c.connectivity_entity && hass ? hass.states[c.connectivity_entity] : null;
    const online = conn ? conn.state === 'on' : null;
    const subtitle = c.subtitle_entity && hass && hass.states[c.subtitle_entity] ? hass.states[c.subtitle_entity].state : (c.subtitle || '');
    const tabs = (c.tabs || []).map((t, i) => {
      const active = path.endsWith('/' + String(t.path).replace(/^\/+/, '').split('/').pop());
      const extra = t.entity && hass && hass.states[t.entity] ? ` <b>${esc(ucDisplay(hass, t.entity))}</b>` : '';
      return `<button type="button" class="tab${active ? ' on' : ''}" data-i="${i}" ${active ? 'aria-current="page"' : ''}><span class="uc-key">${esc(t.title)}${extra}</span></button>`;
    }).join('');
    this.shadowRoot.innerHTML = `
      <style>${UC_BASE_CSS}
        :host { display: block; }
        header { position: relative; height: 62px; display: flex; align-items: center; justify-content: space-between; padding: 0 16px; background: linear-gradient(180deg, #0B2F5C 0%, #061B3D 100%); border-bottom: 1px solid #1C5C9E; box-shadow: 0 2px 14px rgba(0,0,0,0.55); overflow: hidden; }
        header::before { content: ''; position: absolute; inset: 0; background: linear-gradient(180deg, #081A36 0%, #040D1F 100%); opacity: var(--uc-night, 0); transition: opacity 1.4s ease; pointer-events: none; }
        .meteo { display: flex; align-items: center; gap: 4px; font: 400 17px var(--uc-font); color: #E6ECF5; --mdc-icon-size: 24px; }
        .meteo ha-icon { color: #FFD27A; }
        :host([narrow]) .meteo { font-size: 15px; --mdc-icon-size: 20px; }
        .plate { position: absolute; left: 50%; top: 0; width: min(620px, 52%); height: 58px; transform: translateX(-50%); clip-path: polygon(0 0, 100% 0, 95% 100%, 5% 100%); background: linear-gradient(180deg, #1A6FBE 0%, #0E4382 62%, #0A2F5E 100%); overflow: hidden; }
        .sweep { position: absolute; top: 0; left: 0; width: 140px; height: 58px; background: linear-gradient(90deg, rgba(255,255,255,0) 0%, rgba(160,220,255,0.22) 50%, rgba(255,255,255,0) 100%); animation: sweep 7s ease-in-out infinite; }
        @keyframes sweep { 0% { transform: translateX(-120%); } 60%, 100% { transform: translateX(520%); } }
        h1 { position: relative; margin: 0; height: 58px; display: flex; align-items: center; justify-content: center; font: 700 clamp(18px, 2.4vw, 31px) ${UC_BRAND_FONT}; background: linear-gradient(180deg, #FFFFFF 78%, #7DABCD 100%); -webkit-background-clip: text; background-clip: text; color: transparent; white-space: nowrap; }
        .left, .right { display: flex; align-items: center; gap: 14px; z-index: 1; }
        .site { display: flex; align-items: center; gap: 8px; font: 500 19px var(--uc-font); color: #C9CACA; }
        .tab { height: 44px; padding: 0 2px; border: 0; background: transparent; cursor: pointer; font: inherit; }
        .tab span { display: block; padding: 5px 14px; border: 1px solid var(--uc-tab-border); border-radius: 18px; background: linear-gradient(180deg, rgba(26,111,190,0.35) 0%, rgba(10,37,70,0.6) 100%); color: var(--uc-text); font: 400 16px var(--uc-font); }
        .tab.on span { background: linear-gradient(180deg, #33E4E8 0%, var(--uc-tab) 55%, #00A9AE 100%); border-color: #7FF3F5; }
        .tab b { font-weight: 400; color: var(--uc-green); }
        .tab.on b { color: var(--uc-text); }
        .bell { position: relative; display: flex; }
        .badge { position: absolute; right: -9px; top: -7px; min-width: 18px; height: 16px; padding: 0 4px; box-sizing: border-box; border-radius: 8px; background: #E5484D; font: 700 11px var(--uc-font); display: flex; align-items: center; justify-content: center; }
        .clock { display: flex; flex-direction: column; align-items: flex-end; line-height: 1.1; }
        .clock b { font: 700 22px var(--uc-font); }
        .clock span { font-size: 12px; color: var(--uc-muted); }
        :host([rows]) header { height: auto; flex-wrap: wrap; padding: 0 16px 8px; }
        :host([rows]) .plate { position: relative; left: auto; transform: none; flex: 0 0 min(620px, 60%); margin: 0 auto; }
        :host([rows]) .right { position: absolute; top: 0; right: 16px; height: 58px; }
        :host([rows]) .left { flex: 0 0 100%; margin-top: 4px; }
        :host([narrow]) header { height: auto; min-height: 56px; flex-wrap: wrap; gap: 6px 12px; padding: 6px 10px; }
        :host([narrow]) .plate { display: none; }
        :host([narrow]) .site span { display: none; }
        :host([narrow]) .left, :host([narrow]) .right { gap: 8px; }
        :host([narrow]) .clock b { font-size: 18px; }
      </style>
      <header>
        <div class="plate"><div class="sweep" aria-hidden="true"></div><h1>${esc(c.title)}</h1></div>
        <div class="left">
          <span class="site"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#F0883E" stroke-width="2" stroke-linejoin="round" aria-hidden="true"><path d="M3 11.5L12 4l9 7.5"/><path d="M6 10v10h12V10"/></svg><span>${esc(c.site)}</span></span>
          <nav aria-label="${esc(ucT(hass, 'vues'))}">${tabs}</nav>
        </div>
        <div class="right">
          ${(c.alert_entities || []).length ? `<span class="bell" role="img" aria-label="${esc(ucT(hass, 'alertes_en_cours', { n: alerts }))}"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#7DABCD" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 16V11a6 6 0 0 1 12 0v5l1.5 2h-15z"/><path d="M10 20a2 2 0 0 0 4 0"/></svg>${alerts ? `<span class="badge">${alerts}</span>` : ''}</span>` : ''}
          ${online === null ? '' : `<svg role="img" aria-label="${esc(ucT(hass, online ? 'cloud_en_ligne' : 'cloud_perdu'))}" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="${online ? '#2ED198' : '#E5484D'}" stroke-width="2" stroke-linecap="round"><path d="M2 9a15 15 0 0 1 20 0M5 12.5a10 10 0 0 1 14 0M8.5 16a5 5 0 0 1 7 0"/><circle cx="12" cy="19.5" r="1" fill="currentColor"/></svg>`}
          ${hass ? ucMeteoHtml(hass, c) : ''}
          <span class="clock"><b>${esc(time)}</b><span>${esc(date)}${subtitle ? ' · ' + esc(subtitle) : ''}</span></span>
        </div>
      </header>`;
    this.shadowRoot.querySelectorAll('.tab').forEach((b) => b.addEventListener('click', () => {
      const t = c.tabs[Number(b.dataset.i)];
      if (t && t.path) ucNavigate(t.path);
    }));
    this._fitRows();
  }

  /** Passe les onglets sur une 2e ligne si le bloc de gauche ou de droite empiète sur le titre. */
  _fitRows() {
    const r = this.shadowRoot;
    if (!r) return;
    if (this.hasAttribute('narrow')) { this.removeAttribute('rows'); return; }
    const plate = r.querySelector('.plate');
    const left = r.querySelector('.left');
    const right = r.querySelector('.right');
    if (!plate || !left || !right) return;
    this.removeAttribute('rows');
    const p = plate.getBoundingClientRect();
    if (!p.width) return;
    const inset = p.width * 0.05;
    const clash = left.getBoundingClientRect().right > p.left + inset - 6
      || right.getBoundingClientRect().left < p.right - inset + 6;
    this.toggleAttribute('rows', clash);
  }
}

/* ------------------------------------------------------------------ mise en page */

class UcanessLayoutCard extends HTMLElement {
  setConfig(config) {
    if (!config || !Array.isArray(config.columns) || !config.columns.length) {
      throw new Error(ucT(null, 'err_layout'));
    }
    this._config = config;
    if (!this.shadowRoot) this.attachShadow({ mode: 'open' });
    this._build();
  }

  set hass(hass) {
    this._hass = hass;
    (this._children || []).forEach((el) => { el.hass = hass; });
    if (this._header) this._header.hass = hass;
    // 0.5.0 : ambiance jour / nuit et ciel, recalculés quand le soleil ou la météo changent.
    const c = this._config || {};
    if (c.sky !== false && ucChanged(this, hass, [c.sun_entity || 'sun.sun', ucWeatherId(hass, c.weather_entity)].filter(Boolean))) ucSkyUpdate(this, hass, c);
  }

  getCardSize() { return 12; }

  connectedCallback() {
    ucWatchWidth(this, (this._config && this._config.mobile_breakpoint) || 1000);
    if (this._children && this._children.length) this._entree();
    const c = this._config || {};
    if (c.swipe !== false && c.header && Array.isArray(c.header.tabs)) ucSwipe(this, () => ((this._config.header || {}).tabs || []).map((x) => x.path));
  }

  disconnectedCallback() { ucUnwatchWidth(this); }

  /** Ouverture de l'écran : vague cyan, puis les cartes en cascade. */
  _entree() {
    ucVague(this);
    (this._children || []).forEach((el, i) => ucRise(el, Math.min(80 + i * 70, 700)));
  }

  async _build() {
    const c = this._config;
    const widths = c.columns.map((col) => col.width || '1fr').join(' ');
    const main = Number.isInteger(c.mobile_first_column) ? c.mobile_first_column : Math.floor(c.columns.length / 2);
    const sky = c.sky !== false;
    this._ucSeen = null;
    this._ucImg = null;
    this.shadowRoot.innerHTML = `
      <style>${UC_BASE_CSS}${sky ? UC_SKY_CSS : ''}
        :host { display: block; min-height: 100%; position: relative; isolation: isolate; background: ${sky ? 'transparent' : 'var(--ucaness-page-bg, radial-gradient(ellipse at 50% 42%, #0D2A58 0%, #071A3A 48%, #030B20 100%))'}; }
        .wrap { display: flex; flex-direction: column; gap: 10px; padding-bottom: 14px; }
        .grid { display: grid; grid-template-columns: ${widths}; gap: ${c.gap || '12px'}; padding: 0 16px; align-items: start; }
        .col { display: flex; flex-direction: column; gap: 10px; min-width: 0; }
        :host([narrow]) .grid { grid-template-columns: minmax(0, 1fr); padding: 0 8px; }
        :host([narrow]) .col[data-i="${main}"] { order: -1; }
      </style>
      ${sky ? UC_SKY_HTML : ''}<div class="wrap"><div class="head"></div><div class="grid"></div></div>`;
    if (sky && this._hass) ucSkyUpdate(this, this._hass, c);
    const grid = this.shadowRoot.querySelector('.grid');
    if (c.header) {
      this._header = document.createElement('ucaness-header-card');
      this._header.setConfig(c.header);
      if (this._hass) this._header.hass = this._hass;
      this.shadowRoot.querySelector('.head').appendChild(this._header);
    }
    this._children = [];
    for (let i = 0; i < c.columns.length; i++) {
      const colEl = document.createElement('div');
      colEl.className = 'col';
      colEl.dataset.i = String(i);
      grid.appendChild(colEl);
      const cards = await ucCreateCards(c.columns[i].cards, this._hass, this);
      cards.forEach((el) => { colEl.appendChild(el); this._children.push(el); });
    }
    this._entree();
  }
}

/* ------------------------------------------------------------------ panneau */

class UcanessPanelCard extends HTMLElement {
  setConfig(config) {
    if (!config || (!config.cards && !config.slides)) {
      throw new Error(ucT(null, 'err_panel'));
    }
    this._config = config;
    this._slide = 0;
    if (!this.shadowRoot) this.attachShadow({ mode: 'open' });
    this._build();
  }

  set hass(hass) {
    this._hass = hass;
    (this._children || []).flat().forEach((el) => { el.hass = hass; });
    // status_template : état en clair à droite du titre (modèle Jinja), visible même panneau réduit.
    if (this._config && this._config.status_template) ucTemplate(this, 's', this._config.status_template, hass, () => this._status());
    this._status();
  }

  connectedCallback() {
    this._startTimer();
    if (this._hass && this._config && this._config.status_template) this.hass = this._hass;
  }

  /** Défilement automatique du carrousel ; relancé après un choix manuel pour laisser le temps de lire. */
  _startTimer() {
    clearInterval(this._timer);
    const c = this._config || {};
    if (this.isConnected && c.slides && c.slides.length > 1 && c.interval !== 0 && !c.tabs) {
      this._timer = setInterval(() => this._show((this._slide + 1) % c.slides.length), (c.interval || 8) * 1000);
    }
  }

  disconnectedCallback() { clearInterval(this._timer); ucTemplatesOff(this); }

  getCardSize() { return 4; }

  async _build() {
    const c = this._config;
    const slides = c.slides || [{ title: c.title, cards: c.cards }];
    // tabs: true → titre fixe, onglets nommés en haut du panneau, pas de défilement automatique.
    const tabs = !!(c.tabs && c.slides && c.slides.length > 1);
    const title = tabs ? (c.title || '') : (slides[0].title || '');
    this.shadowRoot.innerHTML = `
      <style>${UC_BASE_CSS}${UC_TITLE_CSS}
        :host { display: block; }
        .body { position: relative; isolation: isolate; box-sizing: border-box; padding: 8px; display: flex; flex-direction: column; gap: 8px; background: var(--uc-panel-bg); border: 1px solid var(--uc-card-border); border-top: 0; border-radius: 0 0 12px 12px; box-shadow: 0 6px 18px rgba(0,0,0,0.28); --ha-card-border-radius: 12px; --ha-card-border-color: var(--uc-card-border); }
        /* Nuit : panneau plus foncé, en fondu de 1,4 s. */
        .body::before { content: ''; position: absolute; inset: 0; z-index: -1; border-radius: inherit; background: linear-gradient(180deg, rgba(10,18,36,0.93) 0%, rgba(5,10,22,0.93) 100%); opacity: var(--uc-night, 0); transition: opacity 1.4s ease; pointer-events: none; }
        .body.dots-on { padding-bottom: 24px; }
        .slide { display: flex; flex-direction: column; gap: 8px; animation: ucIn .45s ease-out both; }
        .slide[hidden] { display: none; }
        @keyframes ucIn { from { opacity: 0; transform: translateY(-12px); } to { opacity: 1; transform: none; } }
        .dots { position: absolute; left: 0; right: 0; bottom: 0; display: flex; justify-content: center; }
        .dots button { width: 44px; height: 22px; border: 0; background: transparent; cursor: pointer; display: flex; align-items: center; justify-content: center; }
        .dots i { display: block; width: 14px; height: 3px; background: #4E6C93; }
        .dots button.on i { width: 24px; background: #FFFFFF; }
        .tabs { display: flex; gap: 6px; }
        .tabs button { flex: 1 1 0; min-width: 0; min-height: 48px; box-sizing: border-box; padding: 4px 2px; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 2px; border: 1px solid #1E4E85; border-radius: 12px; background: linear-gradient(180deg, rgba(26,111,190,0.32) 0%, rgba(10,30,60,0.7) 100%); color: var(--uc-text); font: 400 12px var(--uc-font); cursor: pointer; --mdc-icon-size: 18px; }
        .tabs button ha-icon { color: #9CC9F5; }
        .tabs button[aria-selected="true"] { border-color: #22E0F0; background: rgba(18,80,150,0.55); box-shadow: 0 0 10px rgba(34,224,240,0.55); }
        .titlebar.toggle { cursor: pointer; -webkit-tap-highlight-color: transparent; }
        .titlebar.toggle:focus-visible { outline: 2px solid #22E0F0; outline-offset: 2px; }
        .chev { width: 12px; height: 12px; margin: 0 4px 0 2px; color: #00D1D6; transition: transform .2s ease; flex: 0 0 12px; }
        section.reduit .chev { transform: rotate(-90deg); }
        section.reduit .body { display: none; }
      </style>
      <section aria-label="${esc(title)}">
        <div class="titlebar"><div class="tab">${UC_DIAMOND}<h2>${esc(title)}</h2>${c.collapsible === false ? '' : '<svg class="chev" viewBox="0 0 12 12" aria-hidden="true"><path d="M2 4l4 4 4-4" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>'}</div>${c.slides && !tabs ? '' : UC_BARS}<span class="status"></span><div class="line" aria-hidden="true"></div></div>
        <div class="body${slides.length > 1 && !tabs ? ' dots-on' : ''}"></div>
      </section>`;
    const body = this.shadowRoot.querySelector('.body');
    this._setupCollapse(title);
    this._children = [];
    if (tabs) {
      const bar = document.createElement('div');
      bar.className = 'tabs';
      bar.setAttribute('role', 'tablist');
      bar.setAttribute('aria-label', title);
      bar.innerHTML = slides.map((s, i) => `<button type="button" class="uc-key" role="tab" aria-selected="${i ? 'false' : 'true'}" data-i="${i}">${s.icon ? `<ha-icon icon="${esc(s.icon)}"></ha-icon>` : ''}<span>${esc(s.tab || s.title || i + 1)}</span></button>`).join('');
      bar.querySelectorAll('button').forEach((b) => b.addEventListener('click', () => this._show(Number(b.dataset.i))));
      body.appendChild(bar);
    }
    for (let i = 0; i < slides.length; i++) {
      const s = document.createElement('div');
      s.className = 'slide';
      if (i) s.hidden = true;
      body.appendChild(s);
      const cards = await ucCreateCards(slides[i].cards || (slides[i].card ? [slides[i].card] : []), this._hass, this);
      cards.forEach((el) => s.appendChild(el));
      this._children.push(cards);
    }
    if (slides.length > 1 && !tabs) {
      const dots = document.createElement('div');
      dots.className = 'dots';
      dots.innerHTML = slides.map((s, i) => `<button type="button" aria-label="${esc(ucT(null, 'afficher', { titre: s.title || i + 1 }))}" class="${i ? '' : 'on'}" data-i="${i}"><i></i></button>`).join('');
      dots.querySelectorAll('button').forEach((b) => b.addEventListener('click', () => { this._show(Number(b.dataset.i)); this._startTimer(); }));
      body.appendChild(dots);
    }
    this._status();
  }

  /** Réduire ou déplier le panneau d'un appui sur son titre ; état gardé sur l'appareil (page + titre). */
  _setupCollapse(title) {
    const c = this._config;
    if (c.collapsible === false) return;
    const section = this.shadowRoot.querySelector('section');
    const bar = this.shadowRoot.querySelector('.titlebar');
    const key = 'ucaness-reduit:' + location.pathname + ':' + (c.collapse_id || title);
    let reduit = false;
    try { reduit = localStorage.getItem(key) === '1'; } catch (e) { /* stockage indisponible : panneau déplié */ }
    if (c.collapsed_default && !(() => { try { return localStorage.getItem(key) !== null; } catch (e) { return false; } })()) reduit = true;
    const apply = () => {
      section.classList.toggle('reduit', reduit);
      bar.setAttribute('aria-expanded', String(!reduit));
      bar.title = ucT(null, reduit ? 'deplier' : 'reduire');
    };
    bar.classList.add('toggle');
    bar.setAttribute('role', 'button');
    bar.tabIndex = 0;
    const toggle = () => {
      reduit = !reduit;
      try { localStorage.setItem(key, reduit ? '1' : '0'); } catch (e) { /* sans mémoire : état perdu au rechargement */ }
      apply();
      this.dispatchEvent(new Event('iron-resize', { bubbles: true, composed: true }));
    };
    bar.addEventListener('click', toggle);
    bar.addEventListener('keydown', (ev) => { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); toggle(); } });
    apply();
  }

  _show(i) {
    const slides = this._config.slides || [];
    if (!this.shadowRoot || !slides[i]) return;
    this._slide = i;
    this.shadowRoot.querySelectorAll('.slide').forEach((s, k) => { s.hidden = k !== i; });
    this.shadowRoot.querySelectorAll('.dots button').forEach((b, k) => b.classList.toggle('on', k === i));
    this.shadowRoot.querySelectorAll('.tabs button').forEach((b, k) => b.setAttribute('aria-selected', String(k === i)));
    if (this._config.tabs) return;  // onglets : le titre du panneau ne change pas
    this.shadowRoot.querySelector('.titlebar h2').textContent = slides[i].title || '';
    this.shadowRoot.querySelector('section').setAttribute('aria-label', slides[i].title || '');
  }

  _status() {
    const c = this._config;
    const el = this.shadowRoot && this.shadowRoot.querySelector('.status');
    if (!el || !this._hass) return;
    if (c.status_template) el.textContent = (this._ucTpl && this._ucTpl.s && this._ucTpl.s.value) || '';
    else if (c.status_entity) el.textContent = ucDisplay(this._hass, c.status_entity);
  }
}

/* ------------------------------------------------------------------ vue en direct */

/** Position du soleil (formules simplifiées de la NOAA, précision de quelques minutes) : élévation et azimut en degrés,
 *  rising = avant midi solaire ; lever et coucher du jour (Date) pour le calcul des journées autonomes. */
function ucSoleil(date, lat, lon) {
  const rad = Math.PI / 180;
  const debutAn = Date.UTC(date.getUTCFullYear(), 0, 1);
  const jour = Math.floor((date.getTime() - debutAn) / 86400000) + 1;
  const hUtc = date.getUTCHours() + date.getUTCMinutes() / 60 + date.getUTCSeconds() / 3600;
  const g = 2 * Math.PI / 365 * (jour - 1 + (hUtc - 12) / 24);
  const eqt = 229.18 * (0.000075 + 0.001868 * Math.cos(g) - 0.032077 * Math.sin(g) - 0.014615 * Math.cos(2 * g) - 0.040849 * Math.sin(2 * g));
  const decl = 0.006918 - 0.399912 * Math.cos(g) + 0.070257 * Math.sin(g) - 0.006758 * Math.cos(2 * g) + 0.000907 * Math.sin(2 * g) - 0.002697 * Math.cos(3 * g) + 0.00148 * Math.sin(3 * g);
  const tst = hUtc * 60 + eqt + 4 * lon;                       // temps solaire vrai, en minutes
  const ha = (tst / 4 - 180) * rad;
  const phi = lat * rad;
  const cosZ = Math.sin(phi) * Math.sin(decl) + Math.cos(phi) * Math.cos(decl) * Math.cos(ha);
  const zen = Math.acos(Math.max(-1, Math.min(1, cosZ)));
  let az = Math.acos(Math.max(-1, Math.min(1, (Math.sin(phi) * Math.cos(zen) - Math.sin(decl)) / (Math.cos(phi) * Math.sin(zen) || 1e-9)))) / rad;
  az = ha > 0 ? (az + 180) % 360 : (540 - az) % 360;
  const cosH = (Math.cos(90.833 * rad) - Math.sin(phi) * Math.sin(decl)) / (Math.cos(phi) * Math.cos(decl));
  const midi = Date.UTC(date.getUTCFullYear(), date.getUTCMonth(), date.getUTCDate()) + (720 - 4 * lon - eqt) * 60000;
  const demi = Math.abs(cosH) <= 1 ? Math.acos(cosH) / rad * 4 * 60000 : null;
  return {
    elevation: Math.round((90 - zen / rad) * 10) / 10,
    azimuth: Math.round(az * 10) / 10,
    rising: ha < 0,
    lever: demi === null ? null : new Date(midi - demi),
    coucher: demi === null ? null : new Date(midi + demi),
  };
}

/** Images du replay : une par tranche de 5 minutes avec au moins une mesure ; une mesure manquante reprend la précédente. */
function ucReplayFrames(stats, ids, debut, fin) {
  const parId = {};
  for (const id of ids) {
    parId[id] = new Map(((stats || {})[id] || []).map((x) => [Number(typeof x.start === 'number' ? x.start : Date.parse(x.start)), x.mean]));
  }
  const frames = [];
  const dernier = {};
  for (let t = debut; t <= fin; t += 300000) {
    let vu = false;
    const v = {};
    for (const id of ids) {
      const m = parId[id].get(t);
      if (m !== undefined && m !== null && Number.isFinite(Number(m))) { dernier[id] = Number(m); vu = true; }
      if (dernier[id] !== undefined) v[id] = Math.round(dernier[id] * 10) / 10;
    }
    if (vu) frames.push({ t, v });
  }
  return frames;
}

/** Trophées (0.13.0) à partir des statistiques horaires : record de production sur une journée, et journées 100 %
 *  autonomes (achats au réseau entre le lever et le coucher du soleil, heures entières, au plus « tolerance » kWh).
 *  prod et achat : listes {start, change} heure par heure ; la journée en cours n'est comptée qu'après le coucher. */
function ucTrophees(prod, achat, lat, lon, maintenant, tolerance) {
  const tol = tolerance === undefined ? 0.1 : Number(tolerance);
  const jourDe = (ms) => { const d = new Date(ms); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`; };
  const ms = (x) => Number(typeof x.start === 'number' ? x.start : Date.parse(x.start));
  const prodJour = {};
  for (const x of prod || []) { const k = jourDe(ms(x)); prodJour[k] = (prodJour[k] || 0) + Math.max(0, Number(x.change) || 0); }
  const aujourdhui = jourDe(maintenant);
  let record = null;
  for (const [k, v] of Object.entries(prodJour)) if (k !== aujourdhui && (!record || v > record.kwh)) record = { kwh: Math.round(v * 10) / 10, date: k };
  const jours = {};
  for (const x of achat || []) {
    const t = ms(x);
    const sol = ucSoleil(new Date(t + 1800000), lat, lon);
    if (!sol.lever || !sol.coucher || t < sol.lever.getTime() || t + 3600000 > sol.coucher.getTime()) continue;
    const k = jourDe(t);
    if (k === aujourdhui && maintenant < sol.coucher.getTime()) continue;
    jours[k] = (jours[k] || { kwh: 0, heures: 0 });
    jours[k].kwh += Math.max(0, Number(x.change) || 0);
    jours[k].heures += 1;
  }
  const autonomes = Object.keys(jours).filter((k) => jours[k].heures >= 4 && jours[k].kwh <= tol && (prodJour[k] || 0) > 0).sort();
  return { record, prodAujourdhui: Math.round((prodJour[aujourdhui] || 0) * 10) / 10, autonomes: autonomes.length, derniere: autonomes.length ? autonomes[autonomes.length - 1] : null };
}

/** « Parler à Ucan » (0.14.0) : ouvre Assist, l'assistant de Home Assistant. L'évènement part de la carte (dans
 *  l'arbre du tableau de bord), sinon Home Assistant ne le reçoit pas. parler: true ou {pipeline_id | pipeline (nom de
 *  l'assistant), start_listening}. */
async function ucAssist(el, opts, hass) {
  const o = Object.assign({}, opts && typeof opts === 'object' ? opts : {});
  if (!o.pipeline_id && o.pipeline && hass && typeof hass.callWS === 'function') {
    try {
      const l = await hass.callWS({ type: 'assist_pipeline/pipeline/list' });
      const p = ((l && l.pipelines) || []).find((x) => x.name === o.pipeline);
      if (p) o.pipeline_id = p.id;
    } catch (e) { /* liste indisponible : dernier assistant utilisé */ }
  }
  el.dispatchEvent(new CustomEvent('hass-action', {
    bubbles: true,
    composed: true,
    detail: { config: { tap_action: { action: 'assist', pipeline_id: o.pipeline_id || 'last_used', start_listening: !!o.start_listening } }, action: 'tap' },
  }));
}

/** Photo à afficher selon l'ambiance : nuit, coucher de soleil, pluie ou orage, ciel couvert, sinon jour.
 *  Une photo absente est remplacée par la plus proche (pluie → couvert → jour), puis par l'image de base. */
function ucPhoto(photos, amb, base) {
  const p = photos || {};
  const a = amb || { night: false, dusk: false, meteo: 0 };
  const ordre = a.night ? ['nuit']
    : a.dusk && a.meteo <= 1 ? ['coucher', 'jour']
      : a.meteo >= 3 ? ['orage', 'pluie', 'couvert', 'jour']
        : a.meteo === 2 ? ['pluie', 'couvert', 'jour']
          : a.meteo === 1 ? ['couvert', 'jour'] : ['jour'];
  for (const k of ordre) if (p[k]) return p[k];
  return base || p.jour || null;
}

const UC_FLOW_DEFAULTS = {
  image: UC_BASE + 'maison-exemple.svg',
  aspect_ratio: 1.45,
  image_area: { x: 0, y: 6.5, w: 100 },
  min_power: 30,
  calibration: false,
  nodes: {
    solar: { entity: 'sensor.uhome_puissance_solaire', x: 44, y: 11.5, details: ['sensor.uhome_tension_solaire'], details_side: 'left' },
    grid: { entity: 'sensor.uhome_puissance_reseau', x: 65, y: 11.5, details: ['sensor.uhome_tension_reseau', 'sensor.uhome_frequence_reseau'], details_side: 'right' },
    inverter: { x: 44, y: 46 },
    battery: { entity: 'sensor.uhome_puissance_batterie', soc_entity: 'sensor.uhome_soc', x: 20, y: 79, details: ['sensor.uhome_tension_batterie', 'sensor.uhome_courant_batterie'], details_side: 'right' },
    home: { entity: 'sensor.uhome_puissance_maison', x: 60, y: 79, details: [], details_side: 'right' },
  },
};

class UcanessFlowCard extends HTMLElement {
  static getStubConfig() { return {}; }

  setConfig(config) {
    const c = Object.assign({}, UC_FLOW_DEFAULTS, config || {});
    c.nodes = {};
    for (const k of Object.keys(UC_FLOW_DEFAULTS.nodes)) {
      c.nodes[k] = Object.assign({}, UC_FLOW_DEFAULTS.nodes[k], ((config || {}).nodes || {})[k] || {});
    }
    c.image_area = Object.assign({}, UC_FLOW_DEFAULTS.image_area, (config || {}).image_area || {});
    this._config = c;
    this._ucSeen = null;
    if (!this.shadowRoot) this.attachShadow({ mode: 'open' });
    this.shadowRoot.innerHTML = '';
    this._render();
  }

  set hass(hass) {
    if (this._rejeu) { this._rejeu.reel = hass; return; }   // replay en cours : la scène montre l'historique
    this._hass = hass;
    if (ucChanged(this, hass, this._ids())) this._render();
  }

  /** Entités affichées par la carte (puissances, charge, détails). */
  _ids() {
    const ids = [];
    const c = this._config;
    for (const n of Object.values(c.nodes)) {
      if (n.entity) ids.push(n.entity);
      if (n.soc_entity) ids.push(n.soc_entity);
      (n.details || []).forEach((d) => ids.push(d));
    }
    if (c.ev) [c.ev.entity, c.ev.state_entity].forEach((e) => e && ids.push(e));
    if (c.mode_entity) ids.push(c.mode_entity);
    return ids;
  }

  /* L'âge du relevé (« il y a 20 s ») avance même sans nouvelle mesure. */
  connectedCallback() { this._timer = setInterval(() => this._render(), 30000); }

  disconnectedCallback() { clearInterval(this._timer); this._replayStop(); }

  getCardSize() { return 8; }

  /** Sens et intensité d'un flux : 'in' = vers l'onduleur, 'out' = depuis l'onduleur, null = au repos. */
  _flow(key) {
    const n = this._config.nodes[key];
    const w = ucWatts(this._hass, n.entity);
    if (w === null) return { w: null, dir: null };
    const v = n.invert ? -w : w;
    if (Math.abs(v) < this._config.min_power) return { w: v, dir: null };
    if (key === 'solar') return { w: v, dir: v > 0 ? 'in' : null };
    if (key === 'home') return { w: v, dir: v > 0 ? 'out' : null };
    if (key === 'battery') return { w: v, dir: v > 0 ? 'out' : 'in' };  // charge > 0 : de l'onduleur vers la batterie
    if (key === 'grid') return { w: v, dir: v > 0 ? 'in' : 'out' };     // soutirage > 0 : du réseau vers l'onduleur
    return { w: v, dir: null };
  }

  /** Tracé orthogonal de la boule vers l'onduleur (coordonnées en unités du SVG). */
  _route(key, W, H) {
    const c = this._config;
    const n = c.nodes[key];
    const inv = c.nodes.inverter;
    const P = (p) => [p[0] * W / 100, p[1] * H / 100];
    if (Array.isArray(n.path) && n.path.length >= 2) return n.path.map(P);
    const r = (key === 'solar' ? 6.75 : key === 'grid' ? 6.1 : 5.8) * W / 100;  // rayon des boules
    const iw = 7.7 * W / 100, ih = 4.5 * W / 100;                             // demi-onduleur
    const [nx, ny] = P([n.x, n.y]);
    const [ix, iy] = P([inv.x, inv.y]);
    if (ny < iy) {  // boule au-dessus de l'onduleur
      if (Math.abs(nx - ix) < iw * 0.6) return [[nx, ny + r], [nx, iy - ih]];
      const side = nx > ix ? ix + iw : ix - iw;
      return [[nx, ny + r], [nx, iy], [side, iy]];
    }
    // boule sous l'onduleur
    const sx = Math.max(ix - iw * 0.75, Math.min(ix + iw * 0.75, nx));
    if (Math.abs(nx - sx) < 1) return [[nx, ny - r], [sx, iy + ih]];
    const midY = iy + ih + Math.max(12, (ny - r - iy - ih) * 0.35);
    const endX = nx < ix ? ix - iw * 0.45 : ix + iw * 0.45;
    return [[nx, ny - r], [nx, midY], [endX, midY], [endX, iy + ih]];
  }

  _render() {
    if (!this.shadowRoot || !this._config) return;
    if (this._config.scene === '3d' || this._config.scene === 'maison-3d') return this._renderScene();
    const c = this._config;
    const hass = this._hass || { states: {} };
    const W = 1000, H = Math.round(1000 / c.aspect_ratio);
    const kw = (w) => (w === null ? '—' : ucNumber(hass, Math.abs(w) / 1000, 2));
    let paths = '';
    const flows = {};
    for (const key of ['solar', 'grid', 'battery', 'home']) {
      const f = this._flow(key);
      flows[key] = f;
      let pts = this._route(key, W, H);
      const active = f.dir !== null;
      if (active && f.dir === 'out') pts = pts.slice().reverse();
      const d = 'M' + pts.map((p) => p[0].toFixed(1) + ' ' + p[1].toFixed(1)).join(' L');
      if (active) {
        const [ex, ey] = pts[pts.length - 1];
        const [px, py] = pts[pts.length - 2];
        const ang = Math.atan2(ey - py, ex - px);
        const a = 13, s = 0.6;
        const p1 = [ex - a * Math.cos(ang - s), ey - a * Math.sin(ang - s)];
        const p2 = [ex - a * Math.cos(ang + s), ey - a * Math.sin(ang + s)];
        paths += `<path class="flow" d="${d}"/><path class="pulse" d="${d}"/><path class="arrow" d="M${p1[0].toFixed(1)} ${p1[1].toFixed(1)} L${ex.toFixed(1)} ${ey.toFixed(1)} L${p2[0].toFixed(1)} ${p2[1].toFixed(1)}"/>`;
      } else {
        paths += `<path class="idle" d="${d}"/>`;
      }
    }
    const names = { solar: ucT(hass, 'solaire'), grid: ucT(hass, 'reseau'), battery: ucT(hass, 'batterie'), home: ucT(hass, 'maison') };
    const nodeHtml = (key, cls, label) => {
      const n = c.nodes[key];
      const f = flows[key];
      const on = f.dir !== null;
      const det = c.details === false ? '' : (n.details || []).map((e) => esc(ucDisplay(hass, e))).join('<br>');
      const side = n.details_side === 'left' ? 'left' : 'right';
      return `
        <button type="button" class="ball ${cls}${on ? ' on' : ''}${f.w === null ? ' na' : ''}" style="left:${n.x}%;top:${n.y}%" data-entity="${esc(n.entity || '')}" aria-label="${esc((label || names[key]) + ' : ' + kw(f.w) + ' kW')}">
          ${label ? `<span class="lbl">${esc(label)}</span>` : ''}<span class="val"${ucProvTitre(hass, n.entity) ? ` title="${esc(ucProvTitre(hass, n.entity))}"` : ''}>${esc(f.w === null ? '' : ucApprox(hass, n.entity))}${key === 'battery' && f.w !== null && f.w < 0 ? '−' : ''}${esc(kw(f.w))}</span><span class="unit">kW</span>
        </button>
        ${det ? `<div class="det ${side} ${cls}" style="left:${n.x}%;top:${n.y}%">${det}</div>` : ''}`;
    };
    const inv = c.nodes.inverter;
    const bat = c.nodes.battery;
    const soc = ucNum(hass, bat.soc_entity);
    const bf = flows.battery;
    const batState = ucT(hass, bf.dir === 'out' ? 'bat_chargement' : bf.dir === 'in' ? 'bat_decharge' : 'bat_veille');
    const home = c.nodes.home;
    let grid = '';
    if (c.calibration) {
      for (let i = 10; i < 100; i += 10) {
        grid += `<div class="cal v" style="left:${i}%"><span>${i}</span></div><div class="cal h" style="top:${i}%"><span>${i}</span></div>`;
      }
    }
    const ages = Object.values(c.nodes).map((n) => n.entity && hass.states[n.entity] && Date.parse(hass.states[n.entity].last_updated)).filter((t) => Number.isFinite(t));
    const age = ages.length ? Math.max(0, Math.round((Date.now() - Math.max(...ages)) / 1000)) : null;
    const ia = c.image_area;
    this.shadowRoot.innerHTML = `
      <style>${UC_BASE_CSS}
        :host { display: block; }
        .stage { position: relative; width: 100%; aspect-ratio: ${c.aspect_ratio}; container-type: inline-size; --bs: ${Number(c.ball_scale) || 1}; }
        .house { position: absolute; left: ${ia.x}%; top: ${ia.y}%; width: ${ia.w}%; height: auto; pointer-events: none; user-select: none; }
        svg.lines { position: absolute; inset: 0; width: 100%; height: 100%; overflow: visible; pointer-events: none; }
        .flow, .pulse, .idle, .arrow { fill: none; vector-effect: non-scaling-stroke; stroke-linejoin: round; stroke-linecap: round; }
        .flow { stroke: var(--uc-green); stroke-width: 3; }
        .arrow { stroke: var(--uc-green); stroke-width: 3; }
        .pulse { stroke: #D9FFE9; stroke-width: 3; stroke-dasharray: 2 16; animation: flow 1.2s linear infinite; }
        .idle { stroke: #C9CED6; stroke-width: 3; stroke-dasharray: 10 8; opacity: .8; }
        @keyframes flow { to { stroke-dashoffset: -36; } }
        .ball { position: absolute; transform: translate(-50%, -50%); width: calc(11.6cqw * var(--bs)); height: calc(11.6cqw * var(--bs)); box-sizing: border-box; border-radius: 50%; border: .65cqw solid #B9C2CC; padding: 0; background: radial-gradient(circle at 38% 30%, #FFFFFF 0%, #DDE2E8 55%, #A9B3BE 100%); box-shadow: inset 0 -4px 8px rgba(0,0,0,0.18); display: flex; flex-direction: column; align-items: center; justify-content: center; color: #133960; font: 800 max(${c.ball_scale ? 11 : 9}px, calc(2.1cqw * var(--bs))) var(--uc-font); line-height: 1.05; cursor: pointer; }
        .ball.solar { width: calc(13.5cqw * var(--bs)); height: calc(13.5cqw * var(--bs)); }
        .ball.grid { width: calc(12.2cqw * var(--bs)); height: calc(12.2cqw * var(--bs)); }
        .ball.on { border-color: var(--uc-green); box-shadow: 0 0 2.6cqw rgba(46,204,113,0.6), inset 0 -4px 8px rgba(0,0,0,0.18); }
        .ball.na { opacity: .6; }
        .ball .val { font-size: max(${c.ball_scale ? 16 : 11}px, calc(3cqw * var(--bs))); }
        .det { position: absolute; transform: translateY(-50%); font-size: max(10px, 2.2cqw); line-height: 1.35; white-space: nowrap; text-shadow: 0 1px 3px #000; }
        .det.right { margin-left: 7.5cqw; }
        .det.left { transform: translate(-100%, -50%); margin-left: -8.2cqw; text-align: right; }
        .inv { position: absolute; left: ${inv.x}%; top: ${inv.y}%; transform: translate(-50%, -50%); width: 15.4cqw; height: 9cqw; box-sizing: border-box; border: 2px solid #2F80ED; border-radius: 4px; background: linear-gradient(180deg, #0F3470 0%, #0A2450 100%); box-shadow: 0 0 3.5cqw rgba(47,128,237,0.6); display: flex; flex-direction: column; align-items: center; justify-content: center; gap: .3cqw; color: #CFE6FF; font-size: 1.8cqw; letter-spacing: 1px; }
        .inv svg { width: 7cqw; height: auto; }
        .bat { position: absolute; left: ${bat.x}%; top: ${bat.y}%; transform: translate(-2.6cqw, 7.6cqw); display: flex; align-items: flex-end; gap: 1.6cqw; color: var(--uc-text); background: none; border: 0; padding: 0; font: inherit; cursor: pointer; }
        .bat .cell { position: relative; width: 5.1cqw; height: 6.4cqw; box-sizing: border-box; border: 2px solid #3A8EEA; border-radius: 3px; background: rgba(10,36,80,0.7); box-shadow: 0 0 1.6cqw rgba(58,142,234,0.5); }
        .bat .cell::before { content: ''; position: absolute; left: 30%; top: -.9cqw; width: 40%; height: .6cqw; background: #3A8EEA; }
        .bat .fill { position: absolute; left: 3px; right: 3px; bottom: 3px; background: var(--uc-green); }
        .bat .txt { display: flex; flex-direction: column; align-items: center; font-size: max(${c.ball_scale ? 13 : 10}px, calc(2.4cqw * var(--bs))); line-height: 1.2; text-shadow: 0 1px 3px #000; }
        .bulb { position: absolute; left: ${home.x}%; top: ${home.y}%; transform: translate(-50%, 6.6cqw); width: 6.4cqw; height: auto; filter: drop-shadow(0 0 1.3cqw rgba(255,196,64,${flows.home.dir ? '0.8' : '0.15'})); opacity: ${flows.home.dir ? 1 : 0.5}; }
        .live { position: absolute; left: .6%; top: .4%; display: flex; align-items: center; gap: 6px; font-size: max(11px, 1.8cqw); color: var(--uc-value); }
        .live i { width: 7px; height: 7px; border-radius: 50%; background: #2ED198; animation: pulse 1.6s ease-in-out infinite; }
        @keyframes pulse { 50% { opacity: .3; } }
        .glow { position: absolute; left: 37%; bottom: -7px; width: 26%; height: 4px; border-radius: 2px; background: #22E0F0; box-shadow: 0 0 14px #22E0F0, 0 0 4px #FFFFFF; animation: bar 2.4s ease-in-out infinite; }
        @keyframes bar { 50% { opacity: .55; } }
        .cal { position: absolute; background: rgba(255,80,80,.45); pointer-events: none; }
        .cal.v { top: 0; bottom: 0; width: 1px; }
        .cal.h { left: 0; right: 0; height: 1px; }
        .cal span { position: absolute; font: 11px monospace; color: #FF8080; left: 2px; top: 2px; }
      </style>
      <div class="stage" role="group" aria-label="${esc(ucT(hass, 'flux_direct'))}">
        <img class="house" src="${esc(c.image)}" alt="">
        <svg class="lines" viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" aria-hidden="true">${paths}</svg>
        <div class="inv" aria-hidden="true"><svg viewBox="0 0 44 26" fill="none" stroke="#8FD3FF" stroke-width="2" stroke-linecap="round"><rect x="2" y="2" width="40" height="22" rx="3"/><path d="M9 13c2-5 4-5 6 0s4 5 6 0 4-5 6 0 4 5 6 0"/></svg><span>${esc(inv.label || ucT(hass, 'onduleur'))}</span></div>
        ${nodeHtml('solar', 'solar', c.nodes.solar.label || names.solar)}
        ${nodeHtml('grid', 'grid', c.nodes.grid.label || names.grid)}
        ${nodeHtml('battery', 'battery', c.nodes.battery.label || '')}
        ${nodeHtml('home', 'home', c.nodes.home.label || '')}
        <button type="button" class="bat" data-entity="${esc(bat.soc_entity || '')}" aria-label="${esc(ucT(hass, 'batterie_a', { soc: soc === null ? '—' : Math.round(soc), etat: batState }))}">
          <span class="cell"><span class="fill" style="height:${soc === null ? 0 : Math.max(6, Math.min(100, soc)) * 0.86}%"></span></span>
          <span class="txt">${soc === null ? '—' : esc(ucNumber(hass, Math.round(soc), 0))} %<span>${batState}</span></span>
        </button>
        <svg class="bulb" viewBox="0 0 24 26" fill="none" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 4a6 6 0 0 0-4 10.5c.8.8 1 1.6 1 2.5h6c0-.9.2-1.7 1-2.5A6 6 0 0 0 12 4z" fill="#FFC440" stroke="#FFB020" stroke-width="1"/><path d="M9.5 19h5M10 21.5h4" stroke="#9AA6BE" stroke-width="1.6"/><path d="M3 5l2 1.5M21 5l-2 1.5M1.5 11.5h2.5M20 11.5h2.5M5 18l1.6-1.2M19 18l-1.6-1.2" stroke="#FFC440" stroke-width="1.4"/></svg>
        <div class="live"><i></i>${esc(age === null ? ucT(hass, 'en_attente_mesures') : ucT(hass, 'en_direct', { age: age < 120 ? age + ' s' : Math.round(age / 60) + ' min' }))}${['solar', 'grid', 'battery', 'home'].some((k) => ucProv(hass, c.nodes[k].entity) === 'estime') ? `<span class="pv"> · ${esc(ucT(hass, 'prov_legende'))}</span>` : ''}</div>
        <div class="glow" aria-hidden="true"></div>
        ${grid}
      </div>`;
    this.shadowRoot.querySelectorAll('[data-entity]').forEach((el) => el.addEventListener('click', () => ucMoreInfo(this, el.dataset.entity)));
  }

  /* ---------------------------------------------------------------- Maison en direct, vue 3D (0.5.0)
   * scene: 3d : plus aucune pastille. Chaque élément est l'objet dessiné, avec ses chiffres écrits à côté :
   *   panneaux du toit (s'illuminent quand ils produisent), colonne UHome (onduleur + 3 modules, sans logo),
   *   ampoule (maison), borne de recharge (facultative), poteau (réseau).
   * Flux sans flèches : le défilement des tirets montre le sens. Trajets séparés et colorés : soleil orange,
   * recharge bleue, maison verte, réseau orange ; pointillés gris au repos. Plus la puissance est forte,
   * plus les tirets sont serrés et rapides.
   * Toutes les positions sont en % de la carte (comme « nodes » de la vue à pastilles), à caler sur votre
   * image avec « calibration: true » (voir dashboard/MAISON.md) :
   *   nodes.solar   : x, y (point d'accroche des chiffres), align (left | right), routes (un ou plusieurs
   *                   trajets, des panneaux vers l'UHome), glow ([cx, cy, rx, ry, angle] : lueur sur les panneaux,
   *                   rx et ry en % de la largeur), leader (pointillé des chiffres vers les panneaux)
   *   nodes.grid    : x, y, align, route (du haut du poteau vers l'UHome)
   *   nodes.battery : x, y, align (chiffres de l'UHome), uhome: {x, y, w} (coin haut gauche et largeur)
   *   nodes.home    : x, y, align, route (de l'UHome vers l'ampoule), bulb: {x, y, w}
   *   ev            : entity, state_entity, name, x, y, align, route, borne: {x, y, w}   (facultatif)
   * Autres options : mode_entity (mode de l'onduleur en clair), battery_path (un appui sur l'UHome ouvre
   * cette page), label_scale, details: false (sans tensions ni fréquence).
   * Le rendu complet n'est refait que si un flux change d'état ou d'allure ; sinon seuls les chiffres changent,
   * pour ne pas relancer les animations à chaque mesure. */
  _renderScene() {
    const c = this._config;
    const hass = this._hass || { states: {} };
    const min = Number(c.min_power) || 30;
    const N = c.nodes;
    const E = c.ev || null;
    const W = 1000;
    const H = W / (Number(c.aspect_ratio) || 1.45);
    const P = (p) => `${(p[0] * W / 100).toFixed(1)} ${(p[1] * H / 100).toFixed(1)}`;
    const D = (pts) => (Array.isArray(pts) && pts.length >= 2 ? 'M' + pts.map(P).join(' L') : '');
    const pv = ucWatts(hass, N.solar.entity);
    const grid = ucWatts(hass, N.grid.entity);
    const bat = ucWatts(hass, N.battery.entity);
    const home = ucWatts(hass, N.home.entity);
    const soc = ucNum(hass, N.battery.soc_entity);
    const ev = E && E.entity ? ucWatts(hass, E.entity) : null;
    const evRaw = E && E.state_entity && hass.states[E.state_entity] ? String(hass.states[E.state_entity].state) : '';
    const on = (w) => w !== null && Math.abs(w) >= min;
    const sunOn = on(pv) && pv > 0;
    const charging = on(bat) && bat > 0;
    const discharging = on(bat) && bat < 0;
    const etatBat = ucT(hass, charging ? 'en_charge' : discharging ? 'en_decharge' : 'au_repos');
    const homeOn = on(home) && home > 0;
    const gridIn = on(grid) && grid > 0;
    const gridOut = on(grid) && grid < 0;
    const evOn = ev !== null && ev >= 50;
    const uhColor = charging ? '#00D1D6' : discharging ? '#F39C12' : '#7DABCD';
    // Allure d'un flux : tirets plus serrés et plus rapides avec la puissance (motif de 10, 15 ou 20 pour boucler sur 60).
    const pace = (w) => {
      const p = Math.abs(w || 0);
      return { gap: p > 2400 ? 7 : p > 1000 ? 12 : 17, dur: Math.max(0.35, Math.round(600 / (30 + p * 0.04)) / 10) };
    };
    const halo = Math.max(0.6, (charging ? 2.6 : 2.2) - Math.min(1.6, Math.abs(bat || 0) / 2600));
    // Scène vivante (0.8.0, option vivant: true) : néons et particules, modules qui s'allument, étiquette et carte
    // de niveau, bandeau d'événement, Ucan, soleil et lune, oiseaux, étoile filante, arc-en-ciel, neige.
    const V = !!c.vivant;
    const anime = V && !UC_LIGHT && !UC_REDUCED;
    const PH = c.photos && typeof c.photos === 'object' ? c.photos : null;
    const amb = V || PH ? ucAmbiance(hass, c) : null;
    const autonome = V && sunOn && homeOn && !gridIn;
    const sig = JSON.stringify([V && [amb.night, autonome], sunOn && pace(pv), charging, discharging, homeOn && pace(home), (gridIn || gridOut) && [gridIn, pace(grid)], evOn && pace(ev), soc === null ? null : Math.round(soc / 5), uhColor, Math.round(halo * 5)]);
    const glow = UC_LIGHT ? '' : 'filter: drop-shadow(0 0 4px VAR);';
    const flow = (pts, base, dash, glowColor, w, reverse) => {
      const d = D(pts);
      if (!d) return '';
      const p = pace(w);
      return `<path d="${d}" fill="none" stroke="${base}" stroke-width="4.5" stroke-opacity="0.75" stroke-linejoin="round"/>`
        + `<path class="uc-flow" d="${d}" fill="none" stroke="${dash}" stroke-width="4.8" stroke-linecap="round" stroke-linejoin="round" style="stroke-dasharray: 4.5 ${p.gap * 1.5}; animation-duration: ${p.dur}s;${reverse ? ' animation-direction: reverse;' : ''} ${glow.replace('VAR', glowColor)}"/>`;
    };
    // Néon : halo large, tube coloré, filet clair, et des points de lumière qui suivent le trajet (plus nombreux et
    // plus rapides avec la puissance). Mode allégé ou moins de mouvement : tirets habituels.
    const tirets = flow;
    const neon = (pts, base, dash, glowColor, w, reverse) => {
      if (!anime) return tirets(pts, base, dash, glowColor, w, reverse);
      const d = D(pts);
      if (!d) return '';
      const pw = Math.abs(w || 0);
      const n = pw > 2400 ? 5 : pw > 1000 ? 3 : 2;
      const T = Math.max(2.2, 7 - pw / 600);
      const sens = reverse ? ' keyPoints="1;0" keyTimes="0;1" calcMode="linear"' : '';
      let pts2 = '';
      for (let i = 0; i < n; i++) pts2 += `<circle r="5.5" fill="${dash}" style="filter: drop-shadow(0 0 5px ${glowColor})"><animateMotion dur="${T.toFixed(1)}s" begin="-${(i * T / n).toFixed(2)}s" repeatCount="indefinite" path="${d}"${sens}/></circle>`;
      return `<path d="${d}" fill="none" stroke="${base}" stroke-width="13" stroke-opacity="0.2" stroke-linecap="round" stroke-linejoin="round"/>`
        + `<path d="${d}" fill="none" stroke="${base}" stroke-width="5.5" stroke-opacity="0.92" stroke-linecap="round" stroke-linejoin="round"/>`
        + `<path d="${d}" fill="none" stroke="${dash}" stroke-width="1.6" stroke-opacity="0.95" stroke-linecap="round" stroke-linejoin="round"/>${pts2}`;
    };
    const F = V ? neon : tirets;
    const contour = (pts, color) => (V && Array.isArray(pts) && pts.length >= 3 ? `<path class="${anime ? 'uc-live' : ''}" d="${D(pts)} Z" fill="none" stroke="${color}" stroke-width="3" stroke-opacity="0.85" stroke-linejoin="round" style="filter: drop-shadow(0 0 6px ${color})"/>` : '');
    const idle = (pts) => { const d = D(pts); return d ? `<path d="${d}" fill="none" stroke="#9AA7B5" stroke-width="3.8" stroke-dasharray="9 9" stroke-opacity="0.7" stroke-linejoin="round"/>` : ''; };
    const many = (list, fn) => (Array.isArray(list) && Array.isArray(list[0]) && Array.isArray(list[0][0]) ? list : (list ? [list] : [])).map(fn).join('');
    const solarRoutes = N.solar.routes || (N.solar.route ? [N.solar.route] : []);
    const uh = Object.assign({ x: 33, y: 61, w: 9 }, N.battery.uhome || {});
    const uhR = uh.image ? (Number(uh.ratio) || 2.37) : 126 / 60;
    const uhH = uh.w * uhR * (W / H);                        // hauteur de la colonne en % de la carte
    const bulb = Object.assign({ x: 75, y: 73, w: 6 }, N.home.bulb || {});
    const borne = E ? Object.assign({ x: 73, y: 56, w: 3 }, E.borne || {}) : null;
    const pole = Array.isArray(N.grid.route) && N.grid.route[0];
    const evLed = evOn ? '#2ED198' : '#6FD6F5';
    const art = () => `
      <svg class="ov" viewBox="0 0 ${W} ${H.toFixed(1)}" preserveAspectRatio="none" aria-hidden="true">
        ${sunOn && Array.isArray(N.solar.glow) ? `<g class="uc-live" style="mix-blend-mode: screen">${N.solar.glow.map((g) => `<ellipse cx="${(g[0] * W / 100).toFixed(1)}" cy="${(g[1] * H / 100).toFixed(1)}" rx="${(g[2] * W / 100).toFixed(1)}" ry="${(g[3] * W / 100).toFixed(1)}" transform="rotate(${Number(g[4]) || 0} ${(g[0] * W / 100).toFixed(1)} ${(g[1] * H / 100).toFixed(1)})" fill="${autonome ? 'rgba(255,205,60,0.5)' : 'rgba(255,210,122,0.22)'}"/>`).join('')}</g>` : ''}
        ${V && amb.night && Array.isArray(c.lights) ? `<g style="mix-blend-mode: screen">${c.lights.map((q) => `<path d="${D(q)} Z" fill="rgba(255,196,90,0.62)" style="filter: drop-shadow(0 0 7px rgba(255,190,80,0.9))"/>`).join('')}</g>` : ''}
        ${homeOn ? contour(N.home.outline, '#2ED198') : ''}${E && evOn ? contour(E.outline, '#2AB7E2') : ''}
        ${solarRoutes.map((r) => (sunOn ? F(r, '#F39C12', '#FFE7B0', 'rgba(243,156,18,0.9)', pv) : idle(r))).join('')}
        ${gridIn || gridOut ? `${UC_LIGHT || !pole ? '' : `<circle class="uc-wave" cx="${(pole[0] * W / 100).toFixed(1)}" cy="${(pole[1] * H / 100).toFixed(1)}" r="11" fill="none" stroke="#F7B248" stroke-width="3" style="animation-duration: 1.6s"/>`}${F(N.grid.route, '#F39C12', '#FFE7B0', 'rgba(243,156,18,0.9)', grid, gridOut)}` : idle(N.grid.route)}
        ${homeOn ? F(N.home.route, '#2ED198', '#D9FFE9', 'rgba(46,209,152,0.9)', home) : idle(N.home.route)}
        ${E ? (evOn ? F(E.route, '#2AB7E2', '#D6F6FF', 'rgba(42,183,226,0.9)', ev) : idle(E.route)) : ''}
        ${(charging || discharging) && !UC_LIGHT ? `<circle class="uc-wave" cx="${((uh.x + uh.w / 2) * W / 100).toFixed(1)}" cy="${((uh.y + uhH / 2) * H / 100).toFixed(1)}" r="${(uh.w * 0.72 * W / 100).toFixed(1)}" fill="none" stroke="${uhColor}" stroke-width="3.8" style="animation-duration: ${halo.toFixed(1)}s"/>` : ''}
        ${N.solar.leader ? `<path d="${D(N.solar.leader)}" fill="none" stroke="#F7B248" stroke-width="1.5" stroke-dasharray="3 4.5" stroke-opacity="0.8"/>` : ''}
      </svg>
      ${borne ? `<svg class="borne" style="left:${borne.x}%;top:${borne.y}%;width:${borne.w}%" viewBox="0 0 19 33" aria-hidden="true"><polygon points="0,8.5 16,0 16,24.5 0,33" fill="#1B2130" stroke="#6FD6F5" stroke-width="1.3" stroke-linejoin="round"/><polygon points="16,0 19,1.5 19,26 16,24.5" fill="#11151F" stroke="#6FD6F5" stroke-width="0.8"/><circle cx="8" cy="15" r="4" fill="none" stroke="${evLed}" stroke-width="1.8"/>${evOn && !UC_LIGHT ? `<circle class="uc-wave" cx="8" cy="15" r="4" fill="none" stroke="${evLed}" stroke-width="1.8" style="animation-duration: 1.6s"/>` : ''}</svg>` : ''}
      <button type="button" class="uh${V ? (charging || discharging ? ' actif' : ' veille') : ''}" style="left:${uh.x}%;top:${uh.y}%;width:${uh.w}%" aria-label="${esc(ucT(hass, 'uhome_batterie_a', { soc: soc === null ? '—' : Math.round(soc), etat: etatBat }) + (c.battery_path ? '. ' + ucT(hass, 'ouvrir_page_batterie') : ''))}">
        ${uh.image ? `<img src="${esc(uh.image)}" alt="" aria-hidden="true">` : `
        <svg viewBox="0 0 60 126" aria-hidden="true">
          <defs><linearGradient id="uhm" x1="0" x2="1"><stop offset="0" stop-color="#2B2E34"/><stop offset=".55" stop-color="#34373E"/><stop offset="1" stop-color="#24262B"/></linearGradient>
          <linearGradient id="uht" x1="0" x2="1"><stop offset="0" stop-color="#30333A"/><stop offset=".55" stop-color="#3A3D45"/><stop offset="1" stop-color="#2A2D33"/></linearGradient></defs>
          <rect x="4" y="4" width="56" height="120" rx="7" fill="#1A1C20"/>
          <rect x="0.5" y="0.5" width="56" height="120" rx="7" fill="#2A2D33" stroke="#50555F"/>
          <path d="M2 2.5 H55" stroke="#D5DAE2" stroke-width="2" stroke-linecap="round"/>
          <path d="M1 42 V8 a7 7 0 0 1 7 -7 H49 a7 7 0 0 1 7 7 V42 Z" fill="url(#uht)"/>
          <path d="M13 4 V20 a14 14 0 0 0 28 0 V4" fill="none" stroke="#50555F"/>
          <rect x="20" y="13" width="16" height="13" rx="5" fill="#15171B" stroke="${uhColor}" stroke-width="2"/>
          ${[42, 68, 94].map((y, i) => `<g class="uc-mod" style="animation-delay: ${(2 - i) * 180}ms"><rect x="1" y="${y}" width="55" height="25" fill="url(#uhm)"/><path d="M1 ${y} H56" stroke="#15171B"/><rect class="uc-slit" x="17" y="${y + 11}" width="22" height="2.5" rx="1.2" fill="${uhColor}" style="animation-delay: ${i * 250}ms"/></g>`).join('')}
          <rect x="50" y="44" width="3" height="72" rx="1.5" fill="#15171B"/>
          <rect x="50" y="${(116 - 72 * Math.max(0.03, Math.min(1, (soc || 0) / 100))).toFixed(1)}" width="3" height="${(72 * Math.max(0.03, Math.min(1, (soc || 0) / 100))).toFixed(1)}" rx="1.5" fill="${uhColor}"/>
          <rect x="4" y="120" width="12" height="5" rx="1.5" fill="#15171B"/><rect x="41" y="120" width="12" height="5" rx="1.5" fill="#15171B"/>
        </svg>`}
      </button>
      <svg class="bulb${homeOn ? ' lit' : ''}" style="left:${bulb.x}%;top:${bulb.y}%;width:${bulb.w}%" viewBox="0 0 24 26" fill="none" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 4a6 6 0 0 0-4 10.5c.8.8 1 1.6 1 2.5h6c0-.9.2-1.7 1-2.5A6 6 0 0 0 12 4z" fill="#FFC440" stroke="#FFB020" stroke-width="1"/><path d="M9.5 19h5M10 21.5h4" stroke="#9AA6BE" stroke-width="1.6"/><path d="M3 5l2 1.5M21 5l-2 1.5M1.5 11.5h2.5M20 11.5h2.5M5 18l1.6-1.2M19 18l-1.6-1.2" stroke="#FFC440" stroke-width="1.4"/></svg>`;
    // Chiffres écrits à côté des objets.
    const det = (n) => (c.details === false ? '' : (n.details || []).map((e) => esc(ucDisplay(hass, e))).join(' · '));
    const kwv = (key, w, ent) => (w === null ? '<b>—</b>' : `<b${ucProvTitre(hass, ent) ? ` title="${esc(ucProvTitre(hass, ent))}"` : ''}>${esc(ucApprox(hass, ent))}<span data-n="${key}" data-v="${Math.abs(w) / 1000}" data-d="2">${esc(ucNumber(hass, Math.abs(w) / 1000, 2))}</span> kW</b>`);
    const estimes = [N.solar, N.grid, N.home, E].some((n) => n && ucProv(hass, n.entity) === 'estime');
    const modeRaw = c.mode_entity && hass.states[c.mode_entity] ? hass.states[c.mode_entity].state : null;
    const modeNames = Object.assign({ 'Match Load Mode': ucT(hass, 'scene_mode_autoconsommation'), 'Peak Fill Mode': ucT(hass, 'scene_mode_arbitrage'), 'Backup Mode': ucT(hass, 'scene_mode_secours') }, c.mode_names || {});
    const mode = modeRaw && !['unknown', 'unavailable'].includes(modeRaw) ? (modeNames[modeRaw] || modeRaw) : null;
    const B = (k) => ucT(hass, 'borne_' + k);
    const evNames = Object.assign({ charging: B('en_charge'), ready: B('libre'), paused: B('en_pause'), scheduled: B('programmee'), 'waiting for car demand': B('branchee'), 'connected: waiting car demand': B('branchee'), 'waiting for next schedule': B('programmee'), disconnected: B('hors_ligne'), error: B('en_defaut'), unavailable: B('indisponible'), unknown: B('inconnue') }, (E && E.state_names) || {});
    const evState = evOn ? B('en_charge') : (evNames[evRaw.toLowerCase()] || evNames[evRaw] || (evRaw ? evRaw.toLowerCase() : B('libre')));
    const ages = Object.values(N).map((n) => n.entity && hass.states[n.entity] && Date.parse(hass.states[n.entity].last_updated)).filter((t) => Number.isFinite(t));
    const age = ages.length ? Math.max(0, Math.round((Date.now() - Math.max(...ages)) / 1000)) : null;
    const L = (n, defAlign, ent, html, cls) => {
      const al = n.align || defAlign;
      const x = Number(n.x), y = Number(n.y);
      return `<div class="lb ${al === 'right' ? 'r' : 'l'}${cls ? ' ' + cls : ''}" style="${al === 'right' ? `right:${(100 - x).toFixed(2)}%` : `left:${x.toFixed(2)}%`};top:${y.toFixed(2)}%"${ent ? ` data-entity="${esc(ent)}" role="button" tabindex="0"` : ''}>${html}</div>`;
    };
    const sd = det(N.solar);
    const gd = det(N.grid);
    const hd = det(N.home);
    const labels = `
      <div class="live"><i></i>${esc(age === null ? ucT(hass, 'en_attente_mesures') : ucT(hass, 'en_direct', { age: age < 120 ? age + ' s' : Math.round(age / 60) + ' min' }))}${estimes ? `<span class="pv"> · ${esc(ucT(hass, 'prov_legende'))}</span>` : ''}</div>
      ${L(N.solar, 'right', N.solar.entity, `<span class="t" style="color:#F7B248">${esc(N.solar.label && N.solar.label !== 'Solaire' ? N.solar.label : ucT(hass, 'panneaux_solaires'))}</span><br>${kwv('pv', pv, N.solar.entity)}${sd ? `<br><span class="o">${sd}</span>` : ''}`)}
      ${N.battery.hide_label ? '' : L(N.battery, 'right', N.battery.soc_entity, `<span class="t" style="color:${uhColor}">${esc(N.battery.label || 'UHome')}</span><br><b>${soc === null ? '—' : `<span data-n="soc" data-v="${Math.round(soc)}" data-d="0">${esc(ucNumber(hass, Math.round(soc), 0))}</span>`} % · ${bat === null ? '—' : `<span data-n="bat" data-v="${Math.abs(bat) / 1000}" data-d="2">${esc(ucNumber(hass, Math.abs(bat) / 1000, 2))}</span>`} kW</b><br><span class="o">${esc(ucT(hass, 'batterie_deux_points'))}</span>${esc(etatBat)}${mode ? `<br><span class="o">${esc(ucT(hass, 'onduleur_mode', { mode }))}</span>` : ''}`)}
      ${E && !E.hide_label ? L(E, 'left', E.entity, `<span class="t" style="color:${evOn ? '#2ED198' : '#9CC9F5'}">${esc(ucT(hass, 'recharge'))}</span><br>${kwv('ev', ev, E.entity)}<br><span class="o">${esc(E.name || ucT(hass, 'borne'))} · </span>${esc(evState)}`) : ''}
      ${L(N.home, 'right', N.home.entity, `<span class="t" style="color:#FFC440">${esc(N.home.label || ucT(hass, 'maison'))}</span><br>${kwv('home', home, N.home.entity)}${hd ? `<br><span class="o">${hd}</span>` : ''}`)}
      ${L(N.grid, 'left', N.grid.entity, `<span class="t" style="color:#F7B248">${esc(N.grid.label || ucT(hass, 'reseau'))}</span><br>${kwv('grid', grid, N.grid.entity)}${gridOut ? '<br>' + esc(ucT(hass, 'injection')) : ''}${gd ? `<br><span class="o">${gd.replace(' · ', '<br>')}</span>` : ''}`, 'g')}`;
    const label = [
      sunOn ? ucT(hass, 'scene_soleil', { kw: ucNumber(hass, pv / 1000, 2) }) : '',
      soc === null ? ucT(hass, 'scene_batterie', { etat: etatBat }) : ucT(hass, 'scene_batterie_soc', { etat: etatBat, soc: Math.round(soc) }),
      ucT(hass, 'scene_maison', { kw: home === null ? '—' : ucNumber(hass, Math.max(0, home) / 1000, 2) }),
      gridIn ? ucT(hass, 'scene_achat') : gridOut ? ucT(hass, 'scene_injection') : '',
      evOn ? ucT(hass, 'scene_voiture') : '',
    ].filter(Boolean).join(' ');
    const root = this.shadowRoot;
    if (!root.querySelector('.stage.scene')) {
      const ia = c.image_area;
      const rf = Math.max(20, Math.min(100, Number(c.reflet) || 85));
      let cal = '';
      if (c.calibration) {
        for (let i = 5; i < 100; i += 5) cal += `<div class="cal v${i % 10 ? ' f' : ''}" style="left:${i}%"><span>${i % 10 ? '' : i}</span></div><div class="cal h${i % 10 ? ' f' : ''}" style="top:${i}%"><span>${i % 10 ? '' : i}</span></div>`;
      }
      root.innerHTML = `
        <style>${UC_BASE_CSS}
          :host { display: block; }
          .stage { position: relative; width: 100%; aspect-ratio: ${Number(c.aspect_ratio) || 1.45}; container-type: inline-size; --ls: ${Number(c.label_scale) || 1}; }
          .house { position: absolute; left: ${ia.x}%; top: ${ia.y}%; width: ${ia.w}%; height: auto; pointer-events: none; user-select: none; }
          .art, .lbls { position: absolute; inset: 0; }
          .lbls { pointer-events: none; }
          .ov { position: absolute; inset: 0; width: 100%; height: 100%; overflow: visible; pointer-events: none; }
          @keyframes ucFlow { to { stroke-dashoffset: -90; } }
          .uc-flow { animation-name: ucFlow; animation-timing-function: linear; animation-iteration-count: infinite; }
          @keyframes ucWave { 0% { transform: scale(1); opacity: .9; } 100% { transform: scale(1.9); opacity: 0; } }
          .uc-wave { transform-box: fill-box; transform-origin: center; animation-name: ucWave; animation-timing-function: ease-out; animation-iteration-count: infinite; }
          @keyframes ucPulse { 50% { opacity: .3; } }
          .uc-live { animation: ucPulse 1.6s ease-in-out infinite; }
          @keyframes ucSlit { 0%, 100% { opacity: .45; } 50% { opacity: 1; } }
          .uc-slit { animation: ucSlit 1.6s ease-in-out infinite; }
          .sky2, .fx { position: absolute; inset: 0; pointer-events: none; overflow: hidden; }
          .sky2 > * { position: absolute; }
          .astre { width: 5.5%; aspect-ratio: 1; border-radius: 50%; transform: translate(-50%, -50%); transition: left 1.4s ease, top 1.4s ease; }
          .astre.soleil { background: radial-gradient(circle, #FFF6D6 0%, #FFD27A 38%, rgba(243,156,18,0.55) 62%, rgba(243,156,18,0) 72%); filter: drop-shadow(0 0 2.2cqw rgba(255,196,64,0.75)); }
          .astre.lune { width: 4.2%; background: radial-gradient(circle at 38% 36%, #FFFFFF 0%, #DCE8F7 55%, #9FB6D2 100%); filter: drop-shadow(0 0 1.6cqw rgba(190,215,255,0.7)); }
          .arc { left: 8%; top: 6%; width: 84%; height: auto; opacity: .55; }
          .oiseaux { left: 0; top: 9%; width: 9%; height: auto; opacity: .75; animation: ucVol 46s linear infinite; }
          @keyframes ucVol { 0% { transform: translate(-120%, 0); } 45%, 100% { transform: translate(1250%, -60%); } }
          .filante { left: 62%; top: 6%; width: 9%; height: 2px; border-radius: 1px; background: linear-gradient(90deg, rgba(255,255,255,0), #FFFFFF); opacity: 0; transform: rotate(152deg); animation: ucFilante 23s linear infinite; }
          @keyframes ucFilante { 0%, 92% { opacity: 0; transform: rotate(152deg) translateX(0); } 93% { opacity: 1; } 97% { opacity: 0; transform: rotate(152deg) translateX(260%); } 100% { opacity: 0; } }
          .flocon { top: -3%; width: .7%; aspect-ratio: 1; border-radius: 50%; background: #FFFFFF; opacity: .85; animation: ucNeige linear infinite; }
          @keyframes ucNeige { to { transform: translate(3cqw, 72cqw); } }
          .tag { position: absolute; transform: translate(-50%, -100%); padding: .3cqw .8cqw; border: 1px solid var(--uc-card-border); border-radius: 1cqw; background: rgba(8,22,46,0.86); font: 700 max(9px, 1.5cqw) / 1.25 var(--uc-font); color: #E6ECF5; white-space: nowrap; text-align: center; }
          .tag i { display: block; height: .45cqw; margin: .25cqw 0; border-radius: .3cqw; background: #16365F; overflow: hidden; }
          .tag i u { display: block; height: 100%; border-radius: .3cqw; }
          .niv { position: absolute; left: 1.5%; bottom: 2.5%; display: flex; align-items: center; gap: 1.2cqw; padding: 1cqw 1.4cqw; border: 1px solid var(--uc-card-border); border-radius: 1.4cqw; background: linear-gradient(180deg, rgba(20,52,94,0.92) 0%, rgba(12,32,62,0.92) 100%); box-shadow: var(--uc-card-shadow); transform: translateY(140%); opacity: 0; transition: transform .5s cubic-bezier(.2,.8,.2,1), opacity .4s ease; }
          .niv.on { transform: none; opacity: 1; }
          .niv .n { font-size: max(9px, 1.4cqw); color: #9CC9F5; text-transform: uppercase; letter-spacing: .4px; }
          .niv b { display: block; font: 700 max(15px, 3.4cqw) / 1 var(--uc-font); color: #FFFFFF; }
          .niv .p { font: 700 max(10px, 1.7cqw) var(--uc-font); }
          .niv .seg { display: flex; flex-direction: column-reverse; gap: .25cqw; }
          .niv .seg i { width: 1.5cqw; height: .7cqw; border-radius: .2cqw; background: #16365F; }
          .ban { position: absolute; left: 50%; top: 4%; max-width: 86%; padding: .7cqw 1.6cqw; border: 1px solid rgba(42,183,226,0.5); border-radius: 1.2cqw; background: rgba(8,22,46,0.9); box-shadow: 0 4px 14px rgba(0,0,0,.4), 0 0 14px rgba(0,209,214,.25); font: 700 max(12px, 2.1cqw) var(--uc-font); color: #FFFFFF; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; transform: translate(-50%, -160%); opacity: 0; transition: transform .45s cubic-bezier(.2,.8,.2,1), opacity .35s ease; }
          .ban.on { transform: translate(-50%, 0); opacity: 1; }
          .pastilles { position: absolute; right: 1%; top: 1%; display: flex; flex-direction: column; align-items: flex-end; gap: .5cqw; }
          .pastille { padding: .3cqw 1cqw; border: 1px solid var(--uc-tab-border); border-radius: 1.2cqw; background: rgba(8,22,46,0.86); font: 700 max(9px, 1.4cqw) var(--uc-font); color: #CFE6FF; white-space: nowrap; }
          .pastille.or { border-color: #C9A227; color: #FFD86B; box-shadow: 0 0 10px rgba(255,205,60,.35); }
          .pastille.warn { border-color: #F39C12; color: #FFD08A; background: rgba(243,156,18,0.18); }
          .ucan { position: absolute; display: flex; align-items: flex-end; gap: .6cqw; }
          .ucan svg { flex: 0 0 auto; height: auto; animation: ucBob 4.2s ease-in-out infinite; }
          @keyframes ucBob { 50% { transform: translateY(-4%); } }
          .ucan .bulle { margin-bottom: 55%; padding: .5cqw 1cqw; border: 1px solid var(--uc-card-border); border-radius: 1.2cqw 1.2cqw 1.2cqw .2cqw; background: rgba(8,22,46,0.9); font: 400 max(10px, 1.55cqw) / 1.25 var(--uc-font); color: #E6ECF5; white-space: nowrap; }
          .uh.veille svg { filter: brightness(.74) saturate(.6); }
          .uh.veille .uc-slit { animation: none; opacity: .25; }
          @keyframes ucLift { 0% { transform: translateY(7px); opacity: .45; } 60% { transform: translateY(-2px); opacity: 1; } 100% { transform: none; } }
          .uh.actif .uc-mod { animation: ucLift .7s cubic-bezier(.2,.8,.2,1) backwards; }
          .uh { position: absolute; padding: 0; border: 0; background: none; cursor: pointer; filter: drop-shadow(0 8px 10px rgba(0,0,0,0.5)); }
          .uh svg, .uh img { display: block; width: 100%; height: auto; }
          .uh.veille img { filter: brightness(.8) saturate(.7); }
          .house.ph { opacity: 0; transition: opacity 1.4s ease; }
          .house.ph.on { opacity: 1; }
          .borne { position: absolute; height: auto; overflow: visible; }
          .bulb { position: absolute; height: auto; opacity: .45; }
          .bulb.lit { opacity: 1; filter: drop-shadow(0 0 1.3cqw rgba(255,196,64,0.85)); }
          .lb { position: absolute; pointer-events: auto; cursor: pointer; white-space: nowrap; font: 400 max(10px, calc(1.92cqw * var(--ls))) / 1.3 var(--uc-font); color: #E6ECF5; text-shadow: 0 1px 3px #000, 0 0 6px rgba(0,0,0,0.6); }
          .lb.r { text-align: right; }
          .lb b { font-size: max(12px, calc(2.56cqw * var(--ls))); font-weight: 700; color: #FFFFFF; }
          .lb:focus-visible { outline: 2px solid #22E0F0; outline-offset: 2px; }
          .live { position: absolute; left: .6%; top: .4%; display: flex; align-items: center; gap: 6px; font-size: max(11px, 1.8cqw); color: var(--uc-value); text-shadow: 0 1px 3px #000; }
          .live i { width: 7px; height: 7px; border-radius: 50%; background: #2ED198; animation: ucPulse 1.6s ease-in-out infinite; }
          .cal { position: absolute; background: rgba(255,80,80,.45); pointer-events: none; }
          .cal.f { background: rgba(255,80,80,.18); }
          .cal.v { top: 0; bottom: 0; width: 1px; }
          .cal.h { left: 0; right: 0; height: 1px; }
          .cal span { position: absolute; font: 11px monospace; color: #FF8080; left: 2px; top: 2px; }
          .reflet { position: absolute; left: ${ia.x}%; top: ${ia.y}%; width: ${ia.w}%; height: auto; pointer-events: none; user-select: none; display: none; transform-origin: 50% ${rf}%; transform: scaleY(-1); opacity: .22; filter: blur(1.5px) saturate(1.2); -webkit-mask-image: linear-gradient(to bottom, transparent ${rf - 18}%, #000 ${rf}%, transparent ${rf}%); mask-image: linear-gradient(to bottom, transparent ${rf - 18}%, #000 ${rf}%, transparent ${rf}%); }
          .stage.mouille .reflet { display: block; }
          .stage.sans-reflet .reflet, .stage.sans-ucan .ucan, .stage.sans-ciel .sky2, .stage.sans-bandeau .ban { display: none !important; }
          .outils { position: absolute; right: 1%; bottom: 2%; display: flex; gap: .6cqw; }
          .outils button { width: max(30px, 4.2cqw); height: max(30px, 4.2cqw); display: flex; align-items: center; justify-content: center; padding: 0; border: 1px solid var(--uc-tab-border); border-radius: 50%; background: rgba(8,22,46,0.85); color: #CFE6FF; cursor: pointer; --mdc-icon-size: max(16px, 2.4cqw); }
          .outils button[aria-expanded="true"] { border-color: var(--uc-tab); color: var(--uc-tab); }
          .outils button:focus-visible, .tiroir button:focus-visible, .visite button:focus-visible { outline: 2px solid #22E0F0; outline-offset: 2px; }
          .tiroir { position: absolute; right: 1%; bottom: calc(4% + max(30px, 4.2cqw)); min-width: min(260px, 62%); padding: 10px 12px; border: 1px solid var(--uc-card-border); border-radius: 12px; background: rgba(8,22,46,0.96); box-shadow: var(--uc-card-shadow); font-size: 13px; color: #E6ECF5; animation: ucTiroir .3s ease; }
          @keyframes ucTiroir { from { transform: translateY(12px); opacity: 0; } }
          .tiroir[hidden], .visite[hidden], .replay[hidden] { display: none; }
          .replay { position: absolute; left: 50%; bottom: 2%; transform: translateX(-50%); width: min(260px, 42%); box-sizing: border-box; padding: 8px 12px; border: 1px solid var(--uc-tab); border-radius: 12px; background: rgba(8,22,46,0.9); box-shadow: 0 0 14px rgba(0,209,214,.3); color: #FFFFFF; font: 700 max(13px, 2cqw) var(--uc-font); text-align: center; }
          .stage.rejeu .live { display: none; }
          .replay i { display: block; height: 4px; margin-top: 6px; border-radius: 2px; background: #16365F; overflow: hidden; }
          .replay i u { display: block; height: 100%; width: 0; background: var(--uc-tab); }
          .replay button { margin-top: 6px; min-height: 32px; padding: 0 12px; border: 1px solid var(--uc-tab-border); border-radius: 16px; background: transparent; color: #CFE6FF; cursor: pointer; font: 400 13px var(--uc-font); }
          .tiroir .k { margin: 0 0 6px; font-size: 12px; letter-spacing: .08em; text-transform: uppercase; color: var(--uc-label); }
          .tiroir .x { position: absolute; right: 4px; top: 2px; min-width: 32px; min-height: 32px; border: 0; background: none; color: #9CC9F5; font-size: 20px; cursor: pointer; }
          .tiroir .li { display: grid; grid-template-columns: 22px 1fr auto; gap: 6px; align-items: center; padding: 3px 0; --mdc-icon-size: 18px; }
          .tiroir .li b { color: #FFFFFF; }
          .tiroir label { display: flex; gap: 8px; align-items: center; min-height: 32px; cursor: pointer; }
          .visite { position: absolute; inset: 0; overflow: hidden; }
          .visite .halo { position: absolute; width: 12%; aspect-ratio: 1; transform: translate(-50%, -50%); border: 3px solid var(--uc-tab); border-radius: 50%; box-shadow: 0 0 0 9999px rgba(3,11,32,0.55), 0 0 18px var(--uc-tab); }
          .visite .expl { position: absolute; max-width: 44%; padding: 10px 12px; border: 1px solid var(--uc-tab); border-radius: 12px; background: rgba(8,22,46,0.97); color: #E6ECF5; font-size: max(12px, 1.6cqw); }
          .visite .expl p { margin: 0 0 6px; }
          .visite .k { font-size: 11px; color: var(--uc-label); text-transform: uppercase; letter-spacing: .08em; }
          .visite .btns { display: flex; gap: 6px; justify-content: flex-end; }
          .visite button { min-height: 32px; padding: 0 12px; border: 1px solid var(--uc-tab-border); border-radius: 16px; background: transparent; color: #CFE6FF; cursor: pointer; font: inherit; }
          .visite button.p { border-color: var(--uc-tab); background: var(--uc-tab); color: #031428; }
          :host(:fullscreen) { display: flex; align-items: center; justify-content: center; background: #030B20; }
          :host(:fullscreen) .stage, .stage.cinema { width: min(100vw, calc(100vh * ${Number(c.aspect_ratio) || 1.45})); }
          .stage.cinema { position: fixed; inset: 0; z-index: 9999; margin: auto; background: #030B20; }
          @media (prefers-reduced-motion: reduce) { .tiroir { animation: none; } }
          /* Petite largeur (téléphone) : seulement le nom et les chiffres principaux. */
          @container (max-width: 520px) { .replay { bottom: auto; top: 14%; width: 62%; } .tag { display: none; } .lb .o { display: none; } .lb.g { left: auto !important; right: 0; text-align: right; } }
        </style>
        <div class="stage scene" role="img">
          ${V ? '<div class="sky2" aria-hidden="true"></div>' : ''}
          ${PH ? '<img class="house ph" alt=""><img class="house ph" alt="">' : `<img class="house" src="${esc(c.image)}" alt="">`}
          ${V && !PH ? `<img class="reflet" src="${esc(c.image)}" alt="" aria-hidden="true">` : ''}
          <div class="art"></div>
          <div class="lbls"></div>
          ${V ? '<div class="fx"><div class="fxc"></div><div class="ban" role="status"></div></div>' : ''}
          ${V && c.outils !== false ? `<div class="outils noswipe">${[['infos', 'mdi:information-outline'], ['visite', 'mdi:map-marker-path'], ['animations', 'mdi:tune-variant'], ['replay', 'mdi:history'], ['cinema', 'mdi:fullscreen']].map(([o, i]) => `<button type="button" data-outil="${o}" aria-label="${esc(ucT(hass, 'outil_' + o))}" title="${esc(ucT(hass, 'outil_' + o))}"><ha-icon icon="${i}"></ha-icon></button>`).join('')}</div><div class="tiroir noswipe" hidden></div><div class="visite noswipe" hidden></div><div class="replay noswipe" hidden></div>` : ''}
          ${cal}
        </div>`;
      root.querySelector('.art').addEventListener('click', (ev) => {
        if (!ev.composedPath().some((el) => el.classList && el.classList.contains('uh'))) return;
        if (c.battery_path) ucNavigate(c.battery_path); else ucMoreInfo(this, N.battery.soc_entity);
      });
      root.querySelector('.lbls').addEventListener('click', (ev) => {
        const el = ev.composedPath().find((x) => x.dataset && x.dataset.entity);
        if (el) ucMoreInfo(this, el.dataset.entity);
      });
      root.querySelector('.lbls').addEventListener('keydown', (ev) => {
        if (ev.key !== 'Enter' && ev.key !== ' ') return;
        const el = ev.composedPath().find((x) => x.dataset && x.dataset.entity);
        if (el) { ev.preventDefault(); ucMoreInfo(this, el.dataset.entity); }
      });
      if (V) this._outils();
      this._sceneSig = null;
    }
    root.querySelector('.stage').setAttribute('aria-label', label);
    if (this._sceneSig !== sig) {
      this._sceneSig = sig;
      root.querySelector('.art').innerHTML = art();
    }
    root.querySelector('.lbls').innerHTML = labels;
    ucCount(this, root.querySelector('.lbls'), hass);
    if (PH) this._photo(ucPhoto(PH, amb, c.image));
    if (V) {
      this._amb = amb;
      this._appliquerPrefs(amb);
      this._vivant({ amb, anime, uh, uhColor, soc, bat, grid, charging, discharging, sunOn, gridIn, gridOut, evOn, autonome });
      if (this._ouvert === 'infos') this._remplirTiroir();
    }
  }

  /** Replay de la journée (0.13.0) : la journée depuis minuit en 30 s, à partir des statistiques sur 5 minutes de
   *  Home Assistant (puissances, charge). Le soleil suit le lever et le coucher calculés ; la météo reste celle du moment. */
  async _replay() {
    const root = this.shadowRoot;
    const box = root && root.querySelector('.replay');
    const reel = this._hass;
    if (!box || !reel || typeof reel.callWS !== 'function') return;
    const c = this._config;
    const N = c.nodes;
    const ids = [N.solar.entity, N.grid.entity, N.battery.entity, N.home.entity, N.battery.soc_entity, c.ev && c.ev.entity].filter(Boolean);
    this._rejeu = { reel, frames: [], i: 0 };
    const bouton = root.querySelector('[data-outil="replay"]');
    if (bouton) bouton.setAttribute('aria-expanded', 'true');
    box.hidden = false;
    root.querySelector('.stage').classList.add('rejeu');
    box.innerHTML = esc(ucT(reel, 'replay_charge'));
    const debut = new Date(); debut.setHours(0, 0, 0, 0);
    let stats = {};
    try {
      stats = await reel.callWS({ type: 'recorder/statistics_during_period', start_time: debut.toISOString(), period: '5minute', statistic_ids: ids, types: ['mean'] }) || {};
    } catch (e) { stats = {}; }
    if (!this._rejeu) return;
    const frames = ucReplayFrames(stats, ids, debut.getTime(), Date.now());
    if (!frames.length) { box.innerHTML = esc(ucT(reel, 'replay_vide')); setTimeout(() => this._replayStop(), 2500); return; }
    const conf = reel.config || {};
    const lat = Number(conf.latitude), lon = Number(conf.longitude);
    this._rejeu.frames = frames;
    box.innerHTML = `<span class="h"></span><i><u></u></i><button type="button" data-stop>${esc(ucT(reel, 'replay_arreter'))}</button>`;
    box.querySelector('[data-stop]').addEventListener('click', () => this._replayStop());
    const pas = Math.max(40, Math.round(30000 / frames.length));
    const tick = () => {
      const r = this._rejeu;
      if (!r) return;
      if (r.i >= r.frames.length) { this._replayStop(); return; }
      const f = r.frames[r.i];
      const states = Object.assign({}, r.reel.states);
      for (const [id, v] of Object.entries(f.v)) {
        const st = r.reel.states[id] || { attributes: {} };
        states[id] = Object.assign({}, st, { state: String(v), last_updated: new Date(f.t).toISOString() });
      }
      const sol = Number.isFinite(lat) && Number.isFinite(lon) ? ucSoleil(new Date(f.t), lat, lon) : null;
      if (sol) {
        const sid = c.sun_entity || 'sun.sun';
        const st = r.reel.states[sid] || { attributes: {} };
        states[sid] = Object.assign({}, st, { state: sol.elevation > 0 ? 'above_horizon' : 'below_horizon', attributes: Object.assign({}, st.attributes, { elevation: sol.elevation, azimuth: sol.azimuth, rising: sol.rising }) });
      }
      this._hass = Object.assign({}, r.reel, { states });
      this._render();
      const d = new Date(f.t);
      const deux = (n) => (n < 10 ? '0' : '') + n;
      const heure = `${deux(d.getHours())}:${deux(d.getMinutes())}`;
      box.querySelector('.h').textContent = ucT(r.reel, 'replay_titre', { heure });
      box.querySelector('u').style.width = `${Math.round((r.i + 1) / r.frames.length * 100)}%`;
      r.i += 1;
      r.timer = setTimeout(tick, pas);
    };
    tick();
  }

  _replayStop() {
    const r = this._rejeu;
    if (!r) return;
    clearTimeout(r.timer);
    this._rejeu = null;
    const root = this.shadowRoot;
    const box = root && root.querySelector('.replay');
    if (box) { box.hidden = true; box.innerHTML = ''; }
    const st = root && root.querySelector('.stage');
    if (st) st.classList.remove('rejeu');
    const bouton = root && root.querySelector('[data-outil="replay"]');
    if (bouton) bouton.setAttribute('aria-expanded', 'false');
    this._hass = r.reel;
    this._render();
  }

  /** Photo de la maison (option photos, 0.12.0) : fondu enchaîné entre deux calques quand l'ambiance change. */
  _photo(url) {
    const root = this.shadowRoot;
    const ls = root ? root.querySelectorAll('.house.ph') : [];
    if (ls.length !== 2 || !url || this._photoUrl === url) return;
    this._photoUrl = url;
    const cur = Array.from(ls).find((l) => l.classList.contains('on'));
    const next = cur === ls[0] ? ls[1] : ls[0];
    const montrer = () => { next.classList.add('on'); if (cur) cur.classList.remove('on'); };
    next.onload = montrer;
    next.src = url;
    if (next.complete && next.naturalWidth) montrer();
  }

  /** Scène vivante : ciel (soleil, lune, oiseaux, étoile filante, arc-en-ciel, neige), étiquette et carte de niveau
   *  de l'UHome, Ucan et sa bulle, pastilles, bandeau d'événement. Chaque calque n'est redessiné que s'il change. */
  _vivant(e) {
    const c = this._config;
    const hass = this._hass || { states: {} };
    const root = this.shadowRoot;
    const N = c.nodes;
    const effet = (() => { try { return new URLSearchParams(window.location.search).get('effet'); } catch (x) { return null; } })();
    // --- ciel
    const sun = hass.states[e.amb.sunId];
    const a = (sun && sun.attributes) || {};
    const now = new Date();
    const hh = now.getHours() + now.getMinutes() / 60;
    let sx, sy;
    const tj = Math.max(0, Math.min(1, (hh - 7) / 12));
    const num = (v) => (v === undefined || v === null || v === '' ? NaN : Number(v));
    sx = Number.isFinite(num(a.azimuth)) ? 8 + 84 * Math.max(0, Math.min(1, (num(a.azimuth) - 60) / 240)) : 8 + 84 * tj;
    sy = Number.isFinite(num(a.elevation)) ? 30 - 26 * Math.max(0, Math.min(1, num(a.elevation) / 62)) : 30 - 24 * Math.sin(Math.PI * tj);
    const tn = ((hh - 19 + 24) % 24) / 12;
    const mx = 10 + 80 * Math.min(1, tn), my = 24 - 18 * Math.sin(Math.PI * Math.min(1, tn));
    const etat = e.amb.weather ? e.amb.weather.state : '';
    const neige = effet === 'neige' || etat === 'snowy' || etat === 'snowy-rainy';
    const photo = !!(c.photos && typeof c.photos === 'object');
    const arc = !photo && (effet === 'arcenciel' || (!e.amb.night && e.amb.meteo === 2 && Number(a.elevation) > 3 && Number(a.elevation) < 42));
    const cielSig = JSON.stringify([e.amb.night, e.amb.meteo, neige, arc, Math.round(sx), Math.round(sy), Math.round(mx), e.anime]);
    if (this._cielSig !== cielSig) {
      this._cielSig = cielSig;
      const bandes = ['#E5484D', '#F39C12', '#FFD86B', '#2ED198', '#2AB7E2', '#7A6BE0'];
      let h = photo ? '' : e.amb.night
        ? `<div class="astre lune" style="left:${mx.toFixed(1)}%;top:${my.toFixed(1)}%"></div>`
        : (e.amb.meteo <= 1 ? `<div class="astre soleil" style="left:${sx.toFixed(1)}%;top:${sy.toFixed(1)}%"></div>` : '');
      if (arc) h += `<svg class="arc" viewBox="0 0 400 200">${bandes.map((col, i) => `<path d="M${20 + i * 5},200 A${180 - i * 5},${180 - i * 5} 0 0 1 ${380 - i * 5},200" fill="none" stroke="${col}" stroke-width="5"/>`).join('')}</svg>`;
      if (e.anime) {
        if (!e.amb.night && e.amb.meteo <= 1 && !neige) h += `<svg class="oiseaux" viewBox="0 0 60 24" fill="none" stroke="#DCE8F7" stroke-width="1.6" stroke-linecap="round"><path d="M2 12q4-5 7 0q3-5 7 0M24 5q3-4 6 0q3-4 6 0M40 15q3-4 6 0q3-4 6 0"/></svg>`;
        if (e.amb.night && e.amb.meteo === 0) h += '<div class="filante"></div>';
        if (neige) for (let i = 0; i < 26; i++) h += `<i class="flocon" style="left:${(i * 37) % 100}%;animation-duration:${7 + (i * 13) % 6}s;animation-delay:-${(i * 1.7) % 9}s;${i % 3 ? '' : 'width:.45%;'}"></i>`;
      }
      root.querySelector('.sky2').innerHTML = h;
    }
    // --- UHome : étiquette, carte de niveau ; Ucan ; pastilles
    const actif = e.charging || e.discharging;
    const kw = e.bat === null ? null : Math.abs(e.bat) / 1000;
    const fleche = e.charging ? '▲' : e.discharging ? '▼' : '';
    const pct = e.soc === null ? null : Math.max(0, Math.min(100, e.soc));
    const plancher = c.floor !== undefined ? Number(c.floor) : ucNum(hass, N.battery.floor_entity || 'input_number.jarvis_batterie_plancher');
    const capacite = c.capacity !== undefined ? Number(c.capacity) : ucNum(hass, N.battery.capacity_entity || 'input_number.jarvis_batterie_capacite');
    let bulle = ucT(hass, 'ucan_repos');
    let humeur = 'content';
    if (e.amb.night && !actif) { bulle = ucT(hass, 'ucan_nuit'); humeur = 'dort'; }
    else if (e.charging) bulle = ucT(hass, e.sunOn ? 'ucan_charge_soleil' : 'ucan_charge');
    else if (e.discharging && pct !== null && plancher !== null && capacite && kw > 0) {
      const heures = capacite * Math.max(0, pct - plancher) / 100 / kw;
      if (heures >= 24) bulle = ucT(hass, 'ucan_tient_long');
      else {
        const fin = new Date(Date.now() + heures * 3600000);
        bulle = ucT(hass, 'ucan_tient', { h: fin.toLocaleTimeString(ucLang(hass), { hour: '2-digit', minute: '2-digit' }), n: ucNumber(hass, heures, heures < 10 ? 1 : 0) });
      }
    }
    this._autonomieTexte = e.discharging && bulle !== ucT(hass, 'ucan_repos') ? bulle : ucT(hass, e.charging ? 'en_charge' : 'au_repos');
    const limite = Number(N.grid.limit_kw) || null;
    const proche = limite && e.gridIn && e.grid / 1000 >= 0.8 * limite;
    const U = c.ucan || null;
    const fxSig = JSON.stringify([actif, fleche, pct === null ? null : Math.round(pct), kw === null ? null : Math.round(kw * 50), e.uhColor, bulle, humeur, e.autonome, proche]);
    if (this._fxSig !== fxSig) {
      this._fxSig = fxSig;
      const nom = N.battery.label || 'UHome';
      const segs = 8, pleins = pct === null ? 0 : Math.round(pct / 100 * segs);
      const puissance = kw === null || !actif ? '' : `${fleche} ${esc(ucNumber(hass, kw, 2))} kW`;
      root.querySelector('.fxc').innerHTML = `
        <div class="tag" style="left:${(e.uh.x + e.uh.w / 2).toFixed(1)}%;top:${(e.uh.y - 1.2).toFixed(1)}%">${esc(nom)}<i><u style="width:${pct === null ? 0 : pct}%;background:${e.uhColor}"></u></i><span style="color:${e.uhColor}">${puissance || esc(ucT(hass, 'au_repos'))}</span></div>
        <div class="niv${actif ? ' on' : ''}"><div><span class="n">${esc(nom)}</span><b>${pct === null ? '—' : esc(ucNumber(hass, Math.round(pct), 0))} %</b><span class="p" style="color:${e.uhColor}">${puissance}</span></div><div class="seg">${Array.from({ length: segs }, (x, i) => `<i${i < pleins ? ` style="background:${e.uhColor};box-shadow:0 0 6px ${e.uhColor}"` : ''}></i>`).join('')}</div></div>
        ${U ? `<div class="ucan" style="left:${Number(U.x)}%;top:${Number(U.y)}%"><span style="width:${Number(U.w) || 6}cqw;display:block">${ucUcanSvg(humeur, pct === null ? 0 : pct, U.couleur)}</span><span class="bulle">${esc(bulle)}</span></div>` : ''}
        <div class="pastilles">${e.autonome ? `<span class="pastille or">${esc(ucT(hass, 'autonome'))}</span>` : ''}${limite ? `<span class="pastille${proche ? ' warn' : ''}">${esc(ucT(hass, 'seuil_reseau', { v: ucNumber(hass, limite, 1) }))}</span>` : ''}</div>`;
    }
    // --- bandeau d'événement : ce qui vient de changer, 6 s
    const etats = { bat: e.charging ? 'charge' : e.discharging ? 'decharge' : 'veille', res: e.gridIn ? 'achat' : e.gridOut ? 'injection' : 'rien', ev: e.evOn, sol: e.sunOn };
    const avant = this._etats;
    this._etats = e.bat === null ? undefined : etats;      // pas d'annonce tant que les mesures ne sont pas là
    let msg = null;
    if (avant) {
      if (avant.bat !== etats.bat) msg = ucT(hass, etats.bat === 'charge' ? 'ban_charge' : etats.bat === 'decharge' ? 'ban_decharge' : 'ban_veille');
      else if (avant.res !== etats.res) msg = ucT(hass, etats.res === 'achat' ? 'ban_achat' : etats.res === 'injection' ? 'ban_injection' : 'ban_fin_reseau');
      else if (avant.ev !== etats.ev) msg = ucT(hass, etats.ev ? 'ban_voiture' : 'ban_voiture_fin');
      else if (avant.sol !== etats.sol && etats.sol) msg = ucT(hass, 'ban_soleil');
    }
    const be = c.banner_entity && hass.states[c.banner_entity] ? hass.states[c.banner_entity].state : null;
    if (be !== null && this._banEtat !== undefined && be !== this._banEtat && !['unknown', 'unavailable', ''].includes(be)) msg = be;
    this._banEtat = be;
    if (msg) this.annoncer(msg);
  }

  /* --- 0.11.0 : outils de la scène vivante (option outils, active par défaut avec vivant: true) ---------------
   * Menu des animations (préférences de cet appareil), tiroir d'infos du jour, visite guidée, mode cinéma ;
   * reflet de la scène sur le sol mouillé quand il pleut (reflet: hauteur de l'axe en % de l'image, 85 par défaut). */
  _prefs() {
    let p = {};
    try { p = JSON.parse(window.localStorage.getItem(UC_ANIM_PREFS) || '{}') || {}; } catch (x) { p = {}; }
    return Object.assign({ ucan: true, ciel: true, bandeau: true, reflet: true }, p);
  }

  _appliquerPrefs(amb) {
    const st = this.shadowRoot && this.shadowRoot.querySelector('.stage.scene');
    if (!st) return;
    const p = this._prefs();
    for (const k of ['ucan', 'ciel', 'bandeau', 'reflet']) st.classList.toggle(`sans-${k}`, !p[k]);
    const effet = (() => { try { return new URLSearchParams(window.location.search).get('effet'); } catch (x) { return null; } })();
    st.classList.toggle('mouille', !UC_LIGHT && !!amb && (amb.meteo >= 2 || effet === 'pluie'));
  }

  _outils() {
    const root = this.shadowRoot;
    const bar = root.querySelector('.outils');
    if (!bar) return;
    bar.addEventListener('click', (ev) => {
      const b = ev.composedPath().find((x) => x.dataset && x.dataset.outil);
      if (!b) return;
      const o = b.dataset.outil;
      if (o === 'cinema') this._cinema();
      else if (o === 'replay') { if (this._rejeu) this._replayStop(); else this._replay(); }
      else if (o === 'visite') this._visite(0);
      else this._panneau(this._ouvert === o ? null : o);
    });
    root.querySelector('.tiroir').addEventListener('change', (ev) => {
      const k = ev.target && ev.target.dataset && ev.target.dataset.pref;
      if (!k) return;
      const p = this._prefs();
      p[k] = !!ev.target.checked;
      try { window.localStorage.setItem(UC_ANIM_PREFS, JSON.stringify(p)); } catch (x) { /* stockage indisponible : réglage pour cette fois */ }
      this._appliquerPrefs(this._amb);
    });
    root.querySelector('.tiroir').addEventListener('click', (ev) => {
      if (ev.composedPath().some((x) => x.dataset && x.dataset.fermer !== undefined)) this._panneau(null);
    });
    root.querySelector('.visite').addEventListener('click', (ev) => {
      const b = ev.composedPath().find((x) => x.dataset && x.dataset.etape !== undefined);
      if (b) this._visite(Number(b.dataset.etape));
    });
    this._dejaPlein = false;
    this._echapCine = () => {
      if (document.fullscreenElement === this) { this._dejaPlein = true; return; }
      if (this._dejaPlein) { this._dejaPlein = false; this.shadowRoot.querySelector('.stage').classList.remove('cinema'); }   // Échap
    };
    document.addEventListener('fullscreenchange', this._echapCine);
  }

  /** Ouvre le tiroir « infos » ou « animations » (null : ferme). */
  _panneau(quoi) {
    this._ouvert = quoi;
    const t = this.shadowRoot.querySelector('.tiroir');
    this.shadowRoot.querySelectorAll('.outils button').forEach((b) => b.setAttribute('aria-expanded', String(b.dataset.outil === quoi)));
    if (!quoi) { t.hidden = true; t.innerHTML = ''; return; }
    t.hidden = false;
    this._remplirTiroir();
  }

  _remplirTiroir() {
    const t = this.shadowRoot && this.shadowRoot.querySelector('.tiroir');
    if (!t || !this._ouvert) return;
    const h = this._hass || { states: {} };
    const fermer = `<button type="button" class="x" data-fermer aria-label="${esc(ucT(h, 'fermer'))}">×</button>`;
    if (this._ouvert === 'animations') {
      const p = this._prefs();
      const ligne = (k) => `<label><input type="checkbox" data-pref="${k}"${p[k] ? ' checked' : ''}> ${esc(ucT(h, 'anim_' + k))}</label>`;
      t.innerHTML = `${fermer}<p class="k">${esc(ucT(h, 'outil_animations'))}</p>${['ucan', 'ciel', 'bandeau', 'reflet'].map(ligne).join('')}`;
      return;
    }
    const lang = ucLang(h) === 'zh-Hans' ? 'zh-CN' : ucLang(h);
    const sun = h.states[(this._amb && this._amb.sunId) || 'sun.sun'];
    const a = (sun && sun.attributes) || {};
    const heure = (v) => { const d = v ? new Date(v) : null; return d && !isNaN(d) ? d.toLocaleTimeString(lang, { hour: '2-digit', minute: '2-digit' }) : '—'; };
    const w = this._amb && this._amb.weather;
    const temp = w && Number.isFinite(Number(w.attributes.temperature)) ? `${ucNumber(h, Number(w.attributes.temperature), 1)} °` : '';
    const lignes = [
      ['mdi:weather-sunset-up', ucT(h, 'infos_lever'), heure(a.next_rising)],
      ['mdi:weather-sunset-down', ucT(h, 'infos_coucher'), heure(a.next_setting)],
      ['mdi:weather-partly-cloudy', ucT(h, 'infos_meteo'), w ? `${temp} ${(h.formatEntityState ? h.formatEntityState(w) : w.state)}`.trim() : '—'],
      ['mdi:battery-clock-outline', ucT(h, 'infos_batterie'), this._autonomieTexte || '—'],
    ];
    t.innerHTML = `${fermer}<p class="k">${esc(ucT(h, 'outil_infos'))}</p>${lignes.map(([i, n, v]) => `<div class="li"><ha-icon icon="${i}"></ha-icon><span>${esc(n)}</span><b>${esc(v)}</b></div>`).join('')}`;
  }

  /** Visite guidée : une étape par élément de la scène, avec un halo et une explication. */
  _visite(i) {
    const v = this.shadowRoot.querySelector('.visite');
    const c = this._config;
    const N = c.nodes;
    const h = this._hass;
    const uh = Object.assign({ x: 33, y: 61, w: 9 }, N.battery.uhome || {});
    const bulb = Object.assign({ x: 75, y: 73, w: 6 }, N.home.bulb || {});
    const etapes = [
      ['solaire', N.solar.x, N.solar.y + 4],
      ['reseau', N.grid.x, N.grid.y + 4],
      ['batterie', uh.x + uh.w / 2, uh.y + 8],
      ['maison', bulb.x + bulb.w / 2, bulb.y + 3],
      ...(c.ev && c.ev.borne ? [['borne', c.ev.borne.x + 1.5, c.ev.borne.y + 4]] : []),
    ];
    if (!(i >= 0 && i < etapes.length)) { v.hidden = true; v.innerHTML = ''; return; }
    const [cle, x, y] = etapes[i];
    const fin = i === etapes.length - 1;
    const gauche = x > 55;
    v.hidden = false;
    v.innerHTML = `<div class="halo" style="left:${x}%;top:${y}%"></div>
      <div class="expl" role="dialog" aria-label="${esc(ucT(h, 'outil_visite'))}" style="${gauche ? `right:${(100 - x + 4).toFixed(1)}%` : `left:${(x + 4).toFixed(1)}%`};top:${Math.min(70, Math.max(4, y - 6)).toFixed(1)}%">
        <p class="k">${esc(ucT(h, 'visite_etape', { n: i + 1, total: etapes.length }))}</p><p>${esc(ucT(h, 'visite_' + cle))}</p>
        <div class="btns"><button type="button" data-etape="-1">${esc(ucT(h, 'fermer'))}</button>
        <button type="button" class="p" data-etape="${fin ? -1 : i + 1}">${esc(ucT(h, fin ? 'visite_fin' : 'visite_suivant'))}</button></div></div>`;
    const p = v.querySelector('.p');
    if (p) p.focus();
  }

  /** Mode cinéma : la scène seule, en plein écran (ou sur toute la fenêtre si le plein écran est refusé). */
  _cinema() {
    const st = this.shadowRoot.querySelector('.stage');
    if (st.classList.contains('cinema') || document.fullscreenElement === this) {
      st.classList.remove('cinema');
      if (document.fullscreenElement === this) document.exitFullscreen().catch(() => {});
      return;
    }
    st.classList.add('cinema');                      // toute la fenêtre tout de suite, plein écran si le navigateur l'accepte
    if (this.requestFullscreen) this.requestFullscreen().catch(() => {});
  }

  /** Affiche un texte dans le bandeau de la scène pendant 6 s. */
  annoncer(texte) {
    const ban = this.shadowRoot && this.shadowRoot.querySelector('.ban');
    if (!ban) return;
    ban.textContent = texte;
    ban.classList.add('on');
    clearTimeout(this._banT);
    this._banT = setTimeout(() => ban.classList.remove('on'), 6000);
  }
}

/* ------------------------------------------------------------------ anneau de charge */

class UcanessSocCard extends HTMLElement {
  setConfig(config) {
    this._config = Object.assign({
      soc_entity: 'sensor.uhome_soc',
      power_entity: 'sensor.uhome_puissance_batterie',
      floor_entity: 'input_number.jarvis_batterie_plancher',
      capacity_entity: 'input_number.jarvis_batterie_capacite',
    }, config || {});
    this._ucSeen = null;
    if (!this.shadowRoot) this.attachShadow({ mode: 'open' });
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    const c = this._config;
    if (ucChanged(this, hass, [c.soc_entity, c.power_entity, c.floor_entity, c.capacity_entity, c.mode_entity, c.simulation_entity].filter(Boolean))) this._render();
  }

  getCardSize() { return this._config && this._config.compact ? 3 : 6; }

  /** 0.5.0 : dégradé de l'anneau et halo selon l'état (cyan en charge, orange en décharge, vert au repos). */
  _look(p) {
    const moving = p !== null && Math.abs(p) >= 30;
    const g = !moving ? ['#2ED198', '#8FF0C8'] : p > 0 ? ['#00D1D6', '#7FF3F5'] : ['#F39C12', '#FFD27A'];
    const dur = Math.max(0.6, (p > 0 ? 2.6 : 2.2) - Math.min(1.6, Math.abs(p || 0) / 2600));
    return { moving, g, dur };
  }

  _render() {
    if (!this.shadowRoot || !this._config) return;
    if (this._config.compact) return this._renderCompact();
    const c = this._config;
    const hass = this._hass || { states: {} };
    const soc = ucNum(hass, c.soc_entity);
    const p = ucWatts(hass, c.power_entity);
    const floor = c.floor !== undefined ? c.floor : ucNum(hass, c.floor_entity);
    const cap = c.capacity !== undefined ? c.capacity : ucNum(hass, c.capacity_entity);
    const R = 88, C = 2 * Math.PI * R;
    const dash = soc === null ? 0 : C * Math.max(0, Math.min(100, soc)) / 100;
    const state = ucT(hass, p === null || Math.abs(p) < 30 ? 'bat_veille' : p > 0 ? 'bat_chargement' : 'bat_decharge');
    const stored = soc !== null && cap ? ucNumber(hass, cap * soc / 100, 2) + ' kWh' : '—';
    const avail = soc !== null && cap && floor !== null ? ucNumber(hass, Math.max(0, cap * (soc - floor) / 100), 2) + ' kWh' : '—';
    const lk = this._look(p);
    const first = !this._drawn;
    this._drawn = true;
    this.shadowRoot.innerHTML = `
      <style>${UC_BASE_CSS}
        :host { display: block; }
        .wrap { display: flex; flex-direction: column; align-items: center; gap: 12px; padding: 8px 0; }
        .ring { position: relative; width: min(250px, 100%); aspect-ratio: 1; }
        .ring svg { width: 100%; height: 100%; overflow: visible; }
        .arc { filter: drop-shadow(0 0 6px ${lk.g[0]}99); }
        .arc.draw { animation: draw 1.2s ease-out both; }
        @keyframes draw { from { stroke-dasharray: 0 ${C.toFixed(1)}; } }
        .halo { transform-box: fill-box; transform-origin: center; animation: ucHalo ${lk.dur.toFixed(1)}s ease-out infinite; }
        @keyframes ucHalo { 0% { transform: scale(.92); opacity: .85; } 100% { transform: scale(1.18); opacity: 0; } }
        .mid { position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 2px; text-align: center; }
        .mid small { font-size: 13px; color: var(--uc-muted); letter-spacing: 2px; }
        .mid b { font: 700 clamp(36px, 10vw, 62px) var(--uc-font); line-height: 1; }
        .mid > span { font-size: 15px; color: ${lk.g[0]}; }
        .mid em { font-style: normal; font-size: 13px; color: var(--uc-muted); }
        .row { display: flex; gap: 22px; font-size: 13px; }
        .row span span { color: var(--uc-value); }
        .row span.warn span { color: var(--uc-orange); }
      </style>
      <div class="wrap">
        <div class="ring">
          <svg viewBox="0 0 250 250" role="img" aria-label="${esc(ucT(hass, 'charge_de_la_batterie', { v: soc === null ? ucT(hass, 'indisponible') : Math.round(soc) + ' %' }))}">
            <defs><linearGradient id="ucg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="${lk.g[1]}"/><stop offset="1" stop-color="${lk.g[0]}"/></linearGradient></defs>
            ${lk.moving && !UC_LIGHT ? `<circle class="halo" cx="125" cy="125" r="${R}" fill="none" stroke="${lk.g[0]}" stroke-width="6"/>` : ''}
            <circle cx="125" cy="125" r="104" fill="none" stroke="#12345E" stroke-width="2" stroke-dasharray="3 6"/>
            <circle cx="125" cy="125" r="${R}" fill="none" stroke="#16365F" stroke-width="20"/>
            <circle class="arc${first ? ' draw' : ''}" cx="125" cy="125" r="${R}" fill="none" stroke="url(#ucg)" stroke-width="20" stroke-linecap="round" stroke-dasharray="${dash.toFixed(1)} ${C.toFixed(1)}" transform="rotate(-90 125 125)"/>
          </svg>
          <div class="mid"><small>${esc(ucT(hass, 'charge_majuscules'))}</small><b>${soc === null ? '—' : `<span data-n="soc" data-v="${Math.round(soc)}" data-d="0">${esc(ucNumber(hass, Math.round(soc), 0))}</span>`} %</b><span>${state}${p !== null && Math.abs(p) >= 30 ? ' · ' + esc(ucNumber(hass, Math.abs(p) / 1000, 2)) + ' kW' : ''}</span>${floor !== null ? `<em>plancher ${esc(ucNumber(hass, floor, 0))} %${cap ? ' · ' + esc(ucNumber(hass, cap, 1)) + ' kWh' : ''}</em>` : ''}</div>
        </div>
        <div class="row"><span>${esc(ucT(hass, 'stockee'))} <span>${esc(stored)}</span></span><span class="warn">${esc(ucT(hass, 'avant_plancher'))} <span>${esc(avail)}</span></span></div>
      </div>`;
    ucCount(this, this.shadowRoot, hass);
  }

  /** Version téléphone (compact: true) : petit anneau à gauche, réserve et énergie utilisable à droite.
   *  Options : title (Batterie), mode_entity (mode de l'onduleur, affiché en clair),
   *  simulation_entity (pastille orange « Simulation » quand elle est à « on »). */
  _renderCompact() {
    const c = this._config;
    const hass = this._hass || { states: {} };
    const soc = ucNum(hass, c.soc_entity);
    const p = ucWatts(hass, c.power_entity);
    const floor = c.floor !== undefined ? c.floor : ucNum(hass, c.floor_entity);
    const cap = c.capacity !== undefined ? c.capacity : ucNum(hass, c.capacity_entity);
    const R = 52, C = 2 * Math.PI * R;
    const dash = soc === null ? 0 : C * Math.max(0, Math.min(100, soc)) / 100;
    const low = soc !== null && floor !== null && soc <= floor + 2;
    const moving = p !== null && Math.abs(p) >= 30;
    const state = p === null ? '' : ucT(hass, !moving ? 'au_repos' : p > 0 ? 'en_charge' : 'en_decharge');
    const stateColor = !moving ? 'var(--uc-muted)' : p > 0 ? '#2ECC71' : '#7FD3FF';
    const kwh = (v) => esc(ucFormat(hass, v, v < 10 ? 1 : 0, 'kWh'));
    const stored = soc !== null && cap ? kwh(cap * soc / 100) : '—';
    const avail = soc !== null && cap && floor !== null ? kwh(Math.max(0, cap * (soc - floor) / 100)) : '—';
    const modeRaw = c.mode_entity && hass.states[c.mode_entity] ? hass.states[c.mode_entity].state : null;
    const modeNames = Object.assign({ 'Match Load Mode': ucT(hass, 'mode_autoconsommation'), 'Peak Fill Mode': ucT(hass, 'mode_arbitrage'), 'Backup Mode': ucT(hass, 'mode_secours') }, c.mode_names || {});
    const mode = modeRaw && !['unknown', 'unavailable'].includes(modeRaw) ? (modeNames[modeRaw] || modeRaw) : null;
    const sim = c.simulation_entity && hass.states[c.simulation_entity] && hass.states[c.simulation_entity].state === 'on';
    const lk = this._look(p);
    const g = low ? ['#F39C12', '#FFD27A'] : lk.g;
    const first = !this._drawn;
    this._drawn = true;
    this.shadowRoot.innerHTML = `
      <style>${UC_BASE_CSS}
        :host { display: block; }
        button.box { width: 100%; box-sizing: border-box; padding: 10px 12px; display: flex; flex-direction: column; gap: 6px; border: 1px solid var(--uc-card-border); border-radius: 14px; background: var(--uc-card-bg); box-shadow: var(--uc-card-shadow); color: var(--uc-text); font: inherit; text-align: left; cursor: pointer; }
        .ring svg { overflow: visible; }
        .arc.draw { animation: draw 1.2s ease-out both; }
        @keyframes draw { from { stroke-dasharray: 0 ${C.toFixed(1)}; } }
        .halo { transform-box: fill-box; transform-origin: center; animation: ucHalo ${lk.dur.toFixed(1)}s ease-out infinite; }
        @keyframes ucHalo { 0% { transform: scale(.92); opacity: .85; } 100% { transform: scale(1.18); opacity: 0; } }
        .head { display: flex; align-items: center; justify-content: space-between; gap: 8px; min-height: 26px; }
        .t { font-size: 15px; color: var(--uc-label); }
        .chips { display: flex; gap: 6px; flex-wrap: wrap; justify-content: flex-end; }
        .chip { padding: 3px 10px; border: 1px solid var(--uc-tab-border); border-radius: 12px; font-size: 13px; color: #CFE6FF; white-space: nowrap; }
        .chip.sim { border-color: #8A5A12; background: rgba(243,156,18,0.14); color: #FFD08A; }
        .body { display: flex; align-items: center; gap: 14px; }
        .ring { position: relative; width: 124px; height: 124px; flex: 0 0 124px; }
        .ring svg { position: absolute; inset: 0; width: 100%; height: 100%; }
        .mid { position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; line-height: 1.1; text-align: center; }
        .mid b { font: 700 32px var(--uc-font); }
        .mid > span { font-size: 13px; }
        .figs { flex: 1 1 auto; min-width: 0; display: flex; flex-direction: column; gap: 8px; }
        .figs .f { display: flex; flex-direction: column; }
        .n { font-size: 12px; color: #9CC9F5; text-transform: uppercase; letter-spacing: .4px; }
        .v { font: 700 22px var(--uc-font); color: var(--uc-value); }
        .v.warn { color: var(--uc-orange); }
        .s { font-size: 13px; color: #9CC9F5; }
      </style>
      <button type="button" class="box" aria-label="${esc(ucT(hass, 'batterie_etat', { v: soc === null ? ucT(hass, 'charge_indisponible') : Math.round(soc) + ' %' }))}">
        <span class="head"><span class="t">${esc(c.title || ucT(hass, 'batterie'))}</span><span class="chips">${mode ? `<span class="chip">${esc(mode)}</span>` : ''}${sim ? `<span class="chip sim">${esc(ucT(hass, 'simulation'))}</span>` : ''}</span></span>
        <span class="body">
          <span class="ring">
            <svg viewBox="0 0 124 124" aria-hidden="true">
              <defs><linearGradient id="ucgc" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="${g[1]}"/><stop offset="1" stop-color="${g[0]}"/></linearGradient></defs>
              ${lk.moving && !UC_LIGHT ? `<circle class="halo" cx="62" cy="62" r="${R}" fill="none" stroke="${g[0]}" stroke-width="4"/>` : ''}
              <circle cx="62" cy="62" r="${R}" fill="none" stroke="#173A66" stroke-width="10"/>
              <circle class="arc${first ? ' draw' : ''}" cx="62" cy="62" r="${R}" fill="none" stroke="url(#ucgc)" stroke-width="10" stroke-linecap="round" stroke-dasharray="${dash.toFixed(1)} ${C.toFixed(1)}" transform="rotate(-90 62 62)" style="filter: drop-shadow(0 0 4px ${g[0]}99)"/>
            </svg>
            <span class="mid"><b>${soc === null ? '—' : `<span data-n="soc" data-v="${Math.round(soc)}" data-d="0">${esc(ucNumber(hass, Math.round(soc), 0))}</span> %`}</b>${state ? `<span style="color:${stateColor}">${esc(state)}</span>` : ''}${moving ? `<span style="color:#CFE6FF">${esc(ucFormat(hass, Math.abs(p) / 1000, 2, 'kW'))}</span>` : ''}</span>
          </span>
          <span class="figs">
            <span class="f"><span class="n">${esc(ucT(hass, 'en_reserve'))}</span><span class="v">${stored}</span></span>
            <span class="f"><span class="n">${esc(ucT(hass, 'utilisable_avant_plancher'))}</span><span class="v warn">${avail}</span></span>
            ${floor !== null ? `<span class="s">${esc(ucT(hass, 'plancher', { v: ucNumber(hass, floor, 0) }))}${cap ? ' · ' + esc(ucFormat(hass, cap, 1, 'kWh')) : ''}</span>` : ''}
          </span>
        </span>
      </button>`;
    this.shadowRoot.querySelector('button').addEventListener('click', () => ucMoreInfo(this, c.soc_entity));
    ucCount(this, this.shadowRoot, hass);
  }
}

/* ------------------------------------------------------------------ texte repliable */

/*
 * custom:ucaness-note-card : un texte (carte markdown) replié sur quelques lignes, terminé par « … ».
 * Un appui sur le texte ou sur « … » le déplie en entier ; un nouvel appui le replie.
 * Remplace directement une carte markdown : changer « type: markdown » en
 * « type: custom:ucaness-note-card » et garder « content: ». Option « lines » (4 par défaut),
 * « mobile_lines » sous 900 px de large (par défaut la même valeur), ou « card » pour une autre carte.
 */
class UcanessNoteCard extends HTMLElement {
  setConfig(config) {
    if (!config || (!config.content && !config.card)) {
      throw new Error(ucT(null, 'err_note'));
    }
    this._config = Object.assign({ lines: 4 }, config);
    this._open = false;
    if (!this.shadowRoot) this.attachShadow({ mode: 'open' });
    this._build();
  }

  set hass(hass) {
    this._hass = hass;
    if (this._child) this._child.hass = hass;
  }

  getCardSize() { return Math.ceil((this._lines() * 21 + 16) / 50); }

  disconnectedCallback() {
    if (this._ro) this._ro.disconnect();
    if (this._onResize) window.removeEventListener('resize', this._onResize);
  }

  connectedCallback() {
    const slot = this.shadowRoot && this.shadowRoot.querySelector('.slot');
    if (this._ro && slot) this._ro.observe(slot);
    if (this._onResize) window.addEventListener('resize', this._onResize);
  }

  _lines() {
    const c = this._config || {};
    const mobile = typeof window !== 'undefined' && window.matchMedia && window.matchMedia('(max-width: 900px)').matches;
    return Math.max(1, Number(mobile && c.mobile_lines ? c.mobile_lines : c.lines) || 4);
  }

  async _build() {
    // Home Assistant peut rappeler setConfig avant la fin de la construction précédente :
    // seule la dernière construction est gardée, et l'ancienne surveillance de taille est arrêtée.
    const build = (this._buildId = (this._buildId || 0) + 1);
    if (this._ro) { this._ro.disconnect(); this._ro = null; }
    if (this._onResize) { window.removeEventListener('resize', this._onResize); this._onResize = null; }
    const c = this._config;
    const childConf = c.card || Object.assign({ type: 'markdown' }, c.content !== undefined ? { content: c.content } : {});
    this.shadowRoot.innerHTML = `
      <style>${UC_BASE_CSS}
        :host { display: block; }
        .clip { position: relative; overflow: hidden; cursor: pointer; border-radius: 0; }
        .slot { display: flow-root; }
        .clip.open { cursor: auto; }
        .fade { position: absolute; left: 0; right: 0; bottom: 0; height: 2.4em; background: linear-gradient(180deg, rgba(22,40,72,0) 0%, rgba(22,40,72,0.96) 78%); pointer-events: none; }
        .more { position: absolute; right: 6px; bottom: 2px; min-width: 44px; height: 32px; padding: 0 12px; border: 1px solid var(--uc-tab-border); border-radius: 16px; background: linear-gradient(180deg, #123A68 0%, #0A2546 100%); color: var(--uc-tab); font: 700 16px var(--uc-font); letter-spacing: 1px; cursor: pointer; }
        .less { display: block; margin: 2px 6px 6px auto; min-width: 44px; height: 32px; padding: 0 12px; border: 1px solid var(--uc-tab-border); border-radius: 16px; background: linear-gradient(180deg, #123A68 0%, #0A2546 100%); color: var(--uc-tab); font: 400 14px var(--uc-font); cursor: pointer; }
        .clip:not(.cut) .fade, .clip:not(.cut) .more, .clip.open .fade, .clip.open .more { display: none; }
        .less[hidden] { display: none; }
      </style>
      <div class="clip" part="clip"><div class="slot"></div><div class="fade" aria-hidden="true"></div><button type="button" class="more uc-key" aria-expanded="false" aria-label="${esc(ucT(null, 'lire_la_suite'))}">…</button></div>
      <button type="button" class="less uc-key" aria-expanded="true" hidden>${esc(ucT(null, 'reduire'))}</button>`;
    const clip = this.shadowRoot.querySelector('.clip');
    const more = this.shadowRoot.querySelector('.more');
    const less = this.shadowRoot.querySelector('.less');
    const [child] = await ucCreateCards([childConf], this._hass, this);
    if (build !== this._buildId) return;
    this._child = child;
    child.style.display = 'block';
    this.shadowRoot.querySelector('.slot').appendChild(child);
    const toggle = (open) => {
      this._open = open;
      clip.classList.toggle('open', open);
      clip.style.maxHeight = open ? 'none' : `${this._lines() * 21 + 16}px`;
      more.setAttribute('aria-expanded', String(open));
      less.hidden = !open || !clip.classList.contains('cut');
    };
    const slot = this.shadowRoot.querySelector('.slot');
    // La hauteur se mesure sur le conteneur : une carte de Home Assistant est un élément « en ligne »
    // dont la hauteur propre vaut 0.
    const measure = () => {
      const limit = this._lines() * 21 + 16;
      clip.classList.toggle('cut', slot.scrollHeight > limit + 4);
      toggle(this._open);
    };
    clip.addEventListener('click', (ev) => {
      if (!clip.classList.contains('cut') || this._open) return;
      // Un lien reste un lien. Il est dans le shadow DOM de la carte markdown : on suit le chemin complet de l'appui.
      if (ev.composedPath().some((el) => el.tagName === 'A')) return;
      toggle(true);
    });
    more.addEventListener('click', (ev) => { ev.stopPropagation(); toggle(true); });
    less.addEventListener('click', () => toggle(false));
    if (typeof ResizeObserver !== 'undefined') {
      this._ro = new ResizeObserver(measure);
      this._ro.observe(slot);
    }
    this._onResize = measure;
    window.addEventListener('resize', this._onResize);
    measure();
  }
}

/* ------------------------------------------------------------------ écran de téléphone */

/*
 * custom:ucaness-app-card : un écran de téléphone complet, dans une vue `panel: true`.
 * En-tête compact sur une ligne (lieu, titre UCANESS, alertes, heure), cartes en une colonne,
 * barre de navigation en bas, toujours visible (collée au bas de l'écran pendant le défilement).
 *
 *   type: custom:ucaness-app-card
 *   site: Maison
 *   alert_entities: [binary_sensor.x, {entity: binary_sensor.y, alert_state: 'off'}]
 *   nav:
 *     - {title: Accueil, icon: mdi:home, path: /mon-tableau/accueil}
 *     - {title: Sécurité, icon: mdi:shield-outline, path: /mon-tableau/securite, badge_entities: [...]}
 *   wide_redirect: {min_width: 900, path: /mon-tableau-complet/accueil}   (facultatif)
 *   cards: [...]
 *
 * wide_redirect : sur un écran plus large que min_width (ordinateur, tablette), ouvre plutôt `path`.
 * Utile quand ce tableau est le tableau par défaut du compte (réglage commun à tous ses appareils).
 * « ?mobile » à la fin de l'adresse garde l'écran de téléphone (pour le voir ou le vérifier sur ordinateur).
 */
const UC_APP_CSS = `
  :host { display: block; }
  :host { position: relative; isolation: isolate; }
  .app { box-sizing: border-box; min-height: var(--ucaness-app-height, 100dvh); display: flex; flex-direction: column; background: transparent; overflow-x: hidden; }
  :host([no-sky]) .app { background: var(--ucaness-page-bg, radial-gradient(ellipse at 50% 30%, #0D2A58 0%, #071A3A 52%, #030B20 100%)); }
  header { position: relative; height: 52px; flex: 0 0 52px; box-sizing: border-box; display: flex; align-items: center; justify-content: space-between; padding: 0 6px 0 12px; background: linear-gradient(180deg, #0B2F5C 0%, #061B3D 100%); border-bottom: 1px solid #1C5C9E; }
  header::before, nav::before { content: ''; position: absolute; inset: 0; background: linear-gradient(180deg, #081A36 0%, #040D1F 100%); opacity: var(--uc-night, 0); transition: opacity 1.4s ease; pointer-events: none; }
  .site { position: relative; display: flex; align-items: center; gap: 6px; font-size: 16px; color: #E6ECF5; min-width: 0; }
  .site .meteo { display: flex; align-items: center; gap: 2px; font-size: 15px; --mdc-icon-size: 20px; }
  .site .meteo ha-icon { color: #FFD27A; }
  .site .nom { display: none; }
  .site.sans-meteo .nom { display: inline; }
  @media (min-width: 440px) { .site .nom { display: inline; } }
  .plate { position: absolute; left: 50%; top: 0; width: 150px; height: 44px; margin-left: -75px; clip-path: polygon(0 0, 100% 0, 92% 100%, 8% 100%); background: linear-gradient(180deg, #1A6FBE 0%, #0E4382 62%, #0A2F5E 100%); display: flex; align-items: center; justify-content: center; pointer-events: none; }
  .plate span { font: 700 19px ${UC_BRAND_FONT}; letter-spacing: .5px; background: linear-gradient(180deg, #FFFFFF 78%, #7DABCD 100%); -webkit-background-clip: text; background-clip: text; color: transparent; }
  .right { position: relative; display: flex; align-items: center; gap: 2px; }
  .bell { position: relative; width: 44px; height: 44px; border: 0; padding: 0; background: transparent; display: flex; align-items: center; justify-content: center; cursor: pointer; }
  .badge { position: absolute; right: 4px; top: 6px; min-width: 18px; height: 18px; padding: 0 4px; box-sizing: border-box; border-radius: 9px; background: #E5484D; color: #FFFFFF; font: 700 12px var(--uc-font); display: flex; align-items: center; justify-content: center; }
  .clock { display: flex; flex-direction: column; align-items: flex-end; line-height: 1.05; padding-right: 6px; }
  .clock b { font: 700 18px var(--uc-font); }
  .clock span { font-size: 12px; color: #9CC9F5; }
  main { flex: 1 1 auto; box-sizing: border-box; padding: 10px 8px 12px; display: flex; flex-direction: column; gap: 8px; min-width: 0; --ha-card-border-radius: 12px; }
  nav { position: sticky; bottom: 0; z-index: 5; flex: 0 0 auto; box-sizing: border-box; display: grid; grid-auto-flow: column; grid-auto-columns: minmax(0, 1fr); padding-bottom: env(safe-area-inset-bottom, 0px); background: #061B3D; border-top: 1px solid #1C5C9E; box-shadow: 0 -4px 14px rgba(0,0,0,0.45); }
  nav button { position: relative; z-index: 1; height: 64px; border: 0; padding: 0; background: transparent; color: #9CC9F5; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 3px; font: 400 12px var(--uc-font); cursor: pointer; --mdc-icon-size: 24px; }
  nav button[aria-current="page"] { color: var(--uc-tab); }
  nav button[aria-current="page"]::before { content: ''; position: absolute; top: 0; left: 22%; right: 22%; height: 3px; background: var(--uc-tab); }
  nav .badge { right: calc(50% - 22px); top: 6px; }
`;

class UcanessAppCard extends HTMLElement {
  setConfig(config) {
    if (!config || !Array.isArray(config.cards)) throw new Error(ucT(null, 'err_app'));
    this._config = Object.assign({ site: 'Maison', title: 'UCANESS', nav: [], alert_entities: [] }, config);
    if (!this.shadowRoot) this.attachShadow({ mode: 'open' });
    this._build();
  }

  set hass(hass) {
    this._hass = hass;
    (this._children || []).forEach((el) => { el.hass = hass; });
    const c = this._config || {};
    const ids = [...ucAlertList(c.alert_entities).map((a) => a.entity), ...(c.nav || []).flatMap((n) => n.badge_entities || []), c.sun_entity || 'sun.sun', ucWeatherId(hass, c.weather_entity)].filter(Boolean);
    if (ucChanged(this, hass, ids)) {
      this._chrome();
      if (c.sky !== false) ucSkyUpdate(this, hass, c);
    }
  }

  connectedCallback() {
    if ((this._config || {}).swipe !== false) ucSwipe(this, () => ((this._config || {}).nav || []).map((n) => n.path));
    this._timer = setInterval(() => this._chrome(), 30000);
    if (this._children && this._children.length) this._entree();
    this._onLoc = () => this._chrome();
    window.addEventListener('location-changed', this._onLoc);
    window.addEventListener('popstate', this._onLoc);
    this._wide();
  }

  /** Écran large : ouvre le tableau complet à la place (sauf « ?mobile » dans l'adresse). */
  _wide() {
    const w = this._config && this._config.wide_redirect;
    if (!w || !w.path) return;
    const q = new URLSearchParams(window.location.search);
    if (q.has('mobile') || q.has('edit')) return;
    if (window.innerWidth < (w.min_width || 900) || window.location.pathname === w.path) return;
    window.history.replaceState(null, '', w.path);
    window.dispatchEvent(new CustomEvent('location-changed', { detail: { replace: true } }));
  }

  disconnectedCallback() {
    clearInterval(this._timer);
    window.removeEventListener('location-changed', this._onLoc);
    window.removeEventListener('popstate', this._onLoc);
  }

  getCardSize() { return 12; }

  /** Ouverture de l'écran : vague cyan, puis les cartes en cascade. */
  _entree() {
    ucVague(this);
    (this._children || []).forEach((el, i) => ucRise(el, Math.min(80 + i * 70, 700)));
  }

  async _build() {
    const c = this._config;
    const build = (this._buildId = (this._buildId || 0) + 1);
    const sky = c.sky !== false;
    this.toggleAttribute('no-sky', !sky);
    this._ucSeen = null;
    this._ucImg = null;
    this.shadowRoot.innerHTML = `
      <style>${UC_BASE_CSS}${UC_APP_CSS}${sky ? UC_SKY_CSS : ''}</style>
      ${sky ? UC_SKY_HTML : ''}
      <div class="app">
        <header>
          <span class="site"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#F0883E" stroke-width="2" stroke-linejoin="round" aria-hidden="true"><path d="M3 11.5L12 4l9 7.5"/><path d="M6 10v10h12V10"/></svg><span class="nom">${esc(c.site)}</span><span class="meteo-slot"></span></span>
          <div class="plate" aria-hidden="true"><span>${esc(c.title)}</span></div>
          <div class="right"><span class="alerts"></span><span class="clock"></span></div>
        </header>
        <main></main>
        <nav aria-label="${esc(ucT(null, 'navigation'))}"></nav>
      </div>`;
    const cards = await ucCreateCards(c.cards, this._hass, this);
    if (build !== this._buildId) return;
    const main = this.shadowRoot.querySelector('main');
    cards.forEach((el) => main.appendChild(el));
    this._children = cards;
    this._chrome();
    if (sky && this._hass) ucSkyUpdate(this, this._hass, c);
    this._entree();
  }

  /** En-tête (alertes, heure) et navigation : redessinés sans toucher aux cartes. */
  _chrome() {
    if (!this.shadowRoot || !this._config) return;
    const c = this._config;
    const hass = this._hass;
    const lang = (hass && hass.locale && hass.locale.language) || 'fr';
    const now = new Date();
    const clock = this.shadowRoot.querySelector('.clock');
    if (!clock) return;
    clock.innerHTML = `<b>${esc(now.toLocaleTimeString(lang, { hour: '2-digit', minute: '2-digit' }))}</b><span>${esc(now.toLocaleDateString(lang, { weekday: 'short', day: '2-digit', month: '2-digit' }))}</span>`;
    const slot = this.shadowRoot.querySelector('.meteo-slot');
    if (slot) {
      const m = hass ? ucMeteoHtml(hass, c) : '';
      slot.innerHTML = m;
      slot.parentElement.classList.toggle('sans-meteo', !m);
    }
    const active = ucActiveAlerts(hass, c.alert_entities);
    const alerts = this.shadowRoot.querySelector('.alerts');
    alerts.innerHTML = ucAlertList(c.alert_entities).length ? `<button type="button" class="bell" aria-label="${esc(active.length ? ucT(hass, 'alertes_en_cours', { n: active.length }) : ucT(hass, 'aucune_alerte'))}"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="${active.length ? '#FFB4B6' : '#7DABCD'}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 16V11a6 6 0 0 1 12 0v5l1.5 2h-15z"/><path d="M10 20a2 2 0 0 0 4 0"/></svg>${active.length ? `<span class="badge">${active.length}</span>` : ''}</button>` : '';
    const bell = alerts.querySelector('button');
    if (bell && active.length) bell.addEventListener('click', () => ucMoreInfo(this, active[0].entity));
    const path = window.location.pathname;
    const nav = this.shadowRoot.querySelector('nav');
    nav.innerHTML = (c.nav || []).map((n, i) => {
      const on = n.path && (path === n.path || path.startsWith(n.path + '/'));
      const count = (n.badge_entities || []).filter((e) => hass && hass.states[e] && hass.states[e].state === 'on').length;
      return `<button type="button" class="uc-tap" data-i="${i}"${on ? ' aria-current="page"' : ''}><ha-icon icon="${esc(n.icon || 'mdi:circle-outline')}"></ha-icon><span>${esc(n.title)}</span>${count ? `<span class="badge">${count}</span>` : ''}</button>`;
    }).join('');
    nav.querySelectorAll('button').forEach((b) => b.addEventListener('click', () => {
      const n = c.nav[Number(b.dataset.i)];
      if (n && n.path) ucNavigate(n.path);
    }));
  }
}

/** Liste d'alertes : une entité seule = alerte quand elle est à « on » ; sinon {entity, alert_state, name}. */
function ucAlertList(list) {
  return (list || []).map((a) => (typeof a === 'string' ? { entity: a, alert_state: 'on' } : Object.assign({ alert_state: 'on' }, a))).filter((a) => a.entity);
}

function ucActiveAlerts(hass, list) {
  if (!hass) return [];
  return ucAlertList(list).filter((a) => hass.states[a.entity] && hass.states[a.entity].state === a.alert_state).map((a) => {
    const st = hass.states[a.entity];
    return Object.assign({}, a, { name: a.name || (st.attributes && st.attributes.friendly_name) || a.entity });
  });
}

/* ------------------------------------------------------------------ bandeau d'état */

/*
 * custom:ucaness-status-card : « Tout va bien » en vert, ou les alertes en cours en rouge,
 * avec à droite une information courte (modèle Jinja facultatif, par exemple le tarif).
 *   alert_entities: [...] (comme ucaness-app-card) ; notice_entities: [...] (orange, pour information)
 *   ok_text: Tout va bien ; info_template: "{{ ... }}"
 */
class UcanessStatusCard extends HTMLElement {
  setConfig(config) {
    this._config = Object.assign({ alert_entities: [], notice_entities: [] }, config || {});
    this._ucSeen = null;
    if (!this.shadowRoot) this.attachShadow({ mode: 'open' });
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    const c = this._config;
    if (c.info_template) ucTemplate(this, 'info', c.info_template, hass, () => this._render());
    const ids = [...ucAlertList(c.alert_entities), ...ucAlertList(c.notice_entities)].map((a) => a.entity);
    if (ucChanged(this, hass, ids)) this._render();
  }

  disconnectedCallback() { ucTemplatesOff(this); }

  connectedCallback() { if (this._hass) this.hass = this._hass; }

  getCardSize() { return 1; }

  _render() {
    if (!this.shadowRoot || !this._config) return;
    const c = this._config;
    const alerts = ucActiveAlerts(this._hass, c.alert_entities);
    const notices = ucActiveAlerts(this._hass, c.notice_entities);
    const info = (this._ucTpl && this._ucTpl.info && this._ucTpl.info.value) || '';
    const kind = alerts.length ? 'alert' : notices.length ? 'notice' : 'ok';
    const list = alerts.length ? alerts : notices;
    const text = kind === 'ok' ? esc(c.ok_text || ucT(this._hass, 'tout_va_bien')) : `${alerts.length > 1 ? esc(ucT(this._hass, 'n_alertes', { n: alerts.length })) : ''}${list.map((a) => esc(a.name)).join(' · ')}`;
    this.shadowRoot.innerHTML = `
      <style>${UC_BASE_CSS}
        :host { display: block; }
        button { width: 100%; min-height: 44px; box-sizing: border-box; padding: 6px 12px; display: flex; align-items: center; justify-content: space-between; gap: 10px; border: 1px solid rgba(46,204,113,0.45); border-radius: 12px; background: linear-gradient(180deg, rgba(46,204,113,0.16) 0%, rgba(46,204,113,0.07) 100%); box-shadow: var(--uc-card-shadow); color: var(--uc-text); font: 400 16px var(--uc-font); text-align: left; cursor: default; }
        button.alert { border-color: #8E2C30; background: rgba(229,72,77,0.16); cursor: pointer; }
        button.notice { border-color: #8A5A12; background: rgba(243,156,18,0.14); cursor: pointer; }
        .l { display: flex; align-items: center; gap: 8px; min-width: 0; }
        .dot { flex: 0 0 10px; width: 10px; height: 10px; border-radius: 5px; background: #2ECC71; }
        .alert .dot { background: #E5484D; }
        .notice .dot { background: #F39C12; }
        .r { flex: 0 1 auto; font-size: 14px; color: #9CC9F5; text-align: right; }
      </style>
      <button type="button" class="${kind}${kind === 'ok' ? '' : ' uc-tile'}"><span class="l"><span class="dot" aria-hidden="true"></span><span>${text}</span></span>${info ? `<span class="r">${esc(info)}</span>` : ''}</button>`;
    if (kind !== 'ok') this.shadowRoot.querySelector('button').addEventListener('click', () => ucMoreInfo(this, list[0].entity));
  }
}

/* ------------------------------------------------------------------ chiffres clés */

/*
 * custom:ucaness-stats-card : deux à quatre chiffres côte à côte (libellé, valeur, précision).
 *   items:
 *     - {name: Réseau, entity: sensor.cout_du_jour, digits: 2, sub: aujourd'hui}
 *     - {name: Soleil, entity: sensor.production_du_jour, digits: 1, sub_template: "sur {{ ... }} prévus"}
 *     - {name: Dehors, entity: weather.maison, attribute: temperature, unit: °C, digits: 1}
 *   Un appui ouvre la fiche de l'entité.
 */
class UcanessStatsCard extends HTMLElement {
  setConfig(config) {
    if (!config || !Array.isArray(config.items) || !config.items.length) throw new Error(ucT(null, 'err_stats'));
    this._config = config;
    this._ucSeen = null;
    if (!this.shadowRoot) this.attachShadow({ mode: 'open' });
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    const c = this._config;
    c.items.forEach((it, i) => {
      if (it.value_template) ucTemplate(this, 'v' + i, it.value_template, hass, () => this._render());
      if (it.sub_template) ucTemplate(this, 's' + i, it.sub_template, hass, () => this._render());
    });
    if (ucChanged(this, hass, c.items.map((it) => it.entity).filter(Boolean))) this._render();
  }

  disconnectedCallback() { ucTemplatesOff(this); }

  connectedCallback() { if (this._hass) this.hass = this._hass; }

  getCardSize() { return 2; }

  _value(it, i) {
    const hass = this._hass;
    const tpl = this._ucTpl || {};
    if (it.value_template) return tpl['v' + i] && tpl['v' + i].value !== undefined ? tpl['v' + i].value : '…';
    const st = it.entity && hass ? hass.states[it.entity] : undefined;
    if (!st) return '—';
    const raw = it.attribute ? (st.attributes || {})[it.attribute] : st.state;
    const unit = it.unit !== undefined ? it.unit : (it.attribute ? '' : (st.attributes || {}).unit_of_measurement);
    const v = parseFloat(raw);
    if (!Number.isFinite(v)) return raw === undefined || raw === 'unavailable' || raw === 'unknown' ? '—' : String(raw);
    return ucFormat(hass, v, it.digits !== undefined ? it.digits : (Math.abs(v) >= 10 ? 0 : 1), unit);
  }

  /** Valeur affichée ; un nombre lu sur une entité défile jusqu'à sa nouvelle valeur (0.5.0). */
  _countHtml(it, i) {
    const text = esc(this._value(it, i));
    const hass = this._hass;
    const st = !it.value_template && it.entity && hass ? hass.states[it.entity] : undefined;
    if (!st) return text;
    const v = parseFloat(it.attribute ? (st.attributes || {})[it.attribute] : st.state);
    if (!Number.isFinite(v)) return text;
    const d = it.digits !== undefined ? it.digits : (Math.abs(v) >= 10 ? 0 : 1);
    const shown = ucNumber(hass, v, d);
    const at = text.indexOf(esc(shown));
    if (at < 0) return text;
    return `${text.slice(0, at)}<span data-n="i${i}" data-v="${v}" data-d="${d}">${esc(shown)}</span>${text.slice(at + esc(shown).length)}`;
  }

  _render() {
    if (!this.shadowRoot || !this._config) return;
    const c = this._config;
    const tpl = this._ucTpl || {};
    const cols = c.columns || Math.min(4, c.items.length);
    this.shadowRoot.innerHTML = `
      <style>${UC_BASE_CSS}
        :host { display: block; }
        .grid { display: grid; grid-template-columns: repeat(${cols}, minmax(0, 1fr)); gap: 8px; }
        button { min-height: 76px; box-sizing: border-box; padding: 8px 10px; display: flex; flex-direction: column; align-items: flex-start; justify-content: center; gap: 2px; border: 1px solid var(--uc-card-border); border-radius: 12px; background: var(--uc-card-bg); box-shadow: var(--uc-card-shadow); color: var(--uc-text); font: inherit; text-align: left; cursor: pointer; min-width: 0; }
        .n { font-size: 12px; color: #9CC9F5; text-transform: uppercase; letter-spacing: .4px; }
        .v { font: 700 21px var(--uc-font); color: var(--uc-value); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 100%;${UC_LIGHT ? '' : ' text-shadow: 0 0 12px color-mix(in srgb, currentColor 55%, transparent);'} }
        .s { font-size: 12px; color: #9CC9F5; }
      </style>
      <div class="grid">${c.items.map((it, i) => {
        const sub = it.sub_template ? (tpl['s' + i] && tpl['s' + i].value) || '' : (it.sub || '');
        return `<button type="button" class="uc-tile" data-i="${i}"><span class="n">${esc(it.name || '')}</span><span class="v"${it.color ? ` style="color:${esc(it.color)}"` : ''}>${this._countHtml(it, i)}</span>${sub ? `<span class="s">${esc(sub)}</span>` : ''}</button>`;
      }).join('')}</div>`;
    this.shadowRoot.querySelectorAll('button').forEach((b) => b.addEventListener('click', () => {
      const it = c.items[Number(b.dataset.i)];
      if (it.navigation_path) ucNavigate(it.navigation_path);
      else ucMoreInfo(this, it.entity);
    }));
    ucCount(this, this.shadowRoot, this._hass);
  }
}

/* ------------------------------------------------------------------ ligne d'information */

/*
 * custom:ucaness-info-card : une ou deux lignes de texte, calculées par un modèle Jinja
 * (même syntaxe que la carte markdown, sans mise en forme), précédées d'un titre en couleur.
 *   title: Cette nuit ; icon: mdi:weather-night ; template: "{{ ... }}"
 *   title_template: "{{ ... }}" (facultatif : titre calculé, à la place de title)
 *   navigation_path: /tableau/energie (facultatif : la ligne devient un lien)
 */
class UcanessInfoCard extends HTMLElement {
  setConfig(config) {
    if (!config || (!config.template && !config.text)) throw new Error(ucT(null, 'err_info'));
    this._config = config;
    if (!this.shadowRoot) this.attachShadow({ mode: 'open' });
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    if (this._config.template) ucTemplate(this, 't', this._config.template, hass, () => this._render());
    if (this._config.title_template) ucTemplate(this, 'h', this._config.title_template, hass, () => this._render());
  }

  disconnectedCallback() { ucTemplatesOff(this); }

  connectedCallback() { if (this._hass) this.hass = this._hass; }

  getCardSize() { return 1; }

  _render() {
    if (!this.shadowRoot || !this._config) return;
    const c = this._config;
    const text = c.template ? ((this._ucTpl && this._ucTpl.t && this._ucTpl.t.value) || '…') : c.text;
    const title = c.title_template ? ((this._ucTpl && this._ucTpl.h && this._ucTpl.h.value) || '') : c.title;
    const link = !!(c.navigation_path || c.entity);
    this.shadowRoot.innerHTML = `
      <style>${UC_BASE_CSS}
        :host { display: block; }
        .row { width: 100%; min-height: 48px; box-sizing: border-box; padding: 9px 12px; display: flex; align-items: center; gap: 10px; border: 1px solid var(--uc-card-border); border-radius: 12px; background: var(--uc-card-bg); box-shadow: var(--uc-card-shadow); color: var(--uc-text); font: 400 16px/1.35 var(--uc-font); text-align: left; --mdc-icon-size: 22px; }
        button.row { cursor: pointer; }
        ha-icon { flex: 0 0 auto; color: #9CC9F5; }
        .txt { flex: 1 1 auto; min-width: 0; white-space: pre-line; }
        .t { color: var(--uc-label); }
        .chev { flex: 0 0 auto; color: var(--uc-tab); }
      </style>
      <${link ? 'button type="button"' : 'div'} class="row${link ? ' uc-tile' : ''}">${c.icon ? `<ha-icon icon="${esc(c.icon)}"></ha-icon>` : ''}<span class="txt">${title ? `<span class="t">${esc(title)}</span> : ` : ''}${esc(text)}</span>${link ? '<svg class="chev" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg>' : ''}</${link ? 'button' : 'div'}>`;
    if (link) this.shadowRoot.querySelector('.row').addEventListener('click', () => (c.navigation_path ? ucNavigate(c.navigation_path) : ucMoreInfo(this, c.entity)));
  }
}

/* ------------------------------------------------------------------ raccourcis */

/*
 * custom:ucaness-shortcuts-card : tuiles icône + nom, quatre par ligne.
 *   items: [{name, icon, color, navigation_path | entity}]
 *   Un élément dont l'entité n'existe pas n'est pas affiché (appareil pas encore relié).
 */
class UcanessShortcutsCard extends HTMLElement {
  setConfig(config) {
    if (!config || !Array.isArray(config.items)) throw new Error(ucT(null, 'err_shortcuts'));
    this._config = config;
    this._ucSeen = null;
    if (!this.shadowRoot) this.attachShadow({ mode: 'open' });
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    const ids = this._config.items.map((it) => it.entity).filter(Boolean);
    if (ucChanged(this, hass, ids)) this._render();
  }

  getCardSize() { return 2; }

  _render() {
    if (!this.shadowRoot || !this._config) return;
    const c = this._config;
    const hass = this._hass;
    const items = c.items.map((it, i) => Object.assign({ i }, it)).filter((it) => !it.entity || !hass || hass.states[it.entity]);
    const cols = c.columns || 4;
    this.shadowRoot.innerHTML = `
      <style>${UC_BASE_CSS}
        :host { display: block; }
        .grid { display: grid; grid-template-columns: repeat(${cols}, minmax(0, 1fr)); gap: 8px; }
        button { position: relative; overflow: hidden; height: 72px; box-sizing: border-box; padding: 4px; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 6px; border: 1px solid var(--uc-card-border); border-radius: 12px; background: var(--uc-card-bg); box-shadow: var(--uc-card-shadow); color: var(--uc-text); font: 400 13px var(--uc-font); cursor: pointer; --mdc-icon-size: 24px; min-width: 0; }
        button span { max-width: 100%; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
        button.on ha-icon { filter: drop-shadow(0 0 6px currentColor); }
        /* Appareil allumé : la tuile se remplit de cyan. */
        button::before { content: ''; position: absolute; inset: 0; background: linear-gradient(0deg, rgba(0,209,214,0.28) 0%, rgba(0,209,214,0.08) 100%); transform: scaleY(0); transform-origin: 50% 100%; transition: transform .5s cubic-bezier(.2,.8,.2,1); pointer-events: none; }
        button.on::before { transform: scaleY(1); }
        button > * { position: relative; }
      </style>
      <div class="grid">${items.map((it) => {
        const st = it.entity && hass ? hass.states[it.entity] : null;
        const on = st && ['on', 'heat', 'open', 'playing'].includes(st.state);
        return `<button type="button" data-i="${it.i}" class="uc-tile${on ? ' on' : ''}"><ha-icon icon="${esc(it.icon || 'mdi:circle-outline')}" style="color:${esc(it.color || 'var(--uc-tab)')}"></ha-icon><span>${esc(it.name || '')}</span></button>`;
      }).join('')}</div>`;
    this.shadowRoot.querySelectorAll('button').forEach((b) => b.addEventListener('click', () => {
      const it = c.items[Number(b.dataset.i)];
      if (it.navigation_path) ucNavigate(it.navigation_path);
      else ucMoreInfo(this, it.entity);
    }));
  }
}

/* ------------------------------------------------------------------ décision expliquée */

/** Petit sous-ensemble de markdown, pour les explications : titres « #### », listes « - » et « 1. »,
 *  gras « **…** », paragraphes séparés par une ligne vide. Le texte est échappé avant mise en forme. */
function ucMiniMarkdown(text) {
  const inline = (s) => esc(s).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>');
  const out = [];
  let list = null;
  const close = () => { if (list) { out.push(`</${list}>`); list = null; } };
  String(text || '').split('\n').forEach((raw) => {
    const line = raw.trim();
    let m;
    if (!line) { close(); return; }
    if ((m = line.match(/^#{1,6}\s+(.*)$/))) { close(); out.push(`<h4>${inline(m[1])}</h4>`); return; }
    if ((m = line.match(/^[-*]\s+(.*)$/))) { if (list !== 'ul') { close(); list = 'ul'; out.push('<ul>'); } out.push(`<li>${inline(m[1])}</li>`); return; }
    if ((m = line.match(/^\d+\.\s+(.*)$/))) { if (list !== 'ol') { close(); list = 'ol'; out.push('<ol>'); } out.push(`<li>${inline(m[1])}</li>`); return; }
    close();
    out.push(`<p>${inline(line)}</p>`);
  });
  close();
  return out.join('');
}

/*
 * custom:ucaness-detail-card : une décision en clair, l'explication sur demande.
 *   title | title_template ; aside_template (à droite du titre) ;
 *   headline | headline_template (la décision, en gros) ; template (une phrase) ;
 *   details (modèle Jinja, petit markdown) affiché par le bouton details_label (« Pourquoi ? ») ;
 *   buttons: [{name, icon, entity | navigation_path | logbook}] : un appui ouvre la fiche ou la page ;
 *     avec « logbook: <nom> », il déplie dans la carte les dernières entrées du journal de Home Assistant
 *     écrites sous ce nom (action logbook.log), sur « days » jours (3 par défaut), « limit » au plus (8).
 *     « logbook_entities: [automation.…] » (conseillé) : seules les entrées écrites par ces automatismes
 *     sont cherchées, sans télécharger tout le journal de la maison.
 */
class UcanessDetailCard extends HTMLElement {
  setConfig(config) {
    if (!config || (!config.headline && !config.headline_template)) throw new Error(ucT(null, 'err_detail'));
    this._config = config;
    this._panel = null;
    this._journal = null;
    if (!this.shadowRoot) this.attachShadow({ mode: 'open' });
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    const c = this._config;
    [['h', c.title_template], ['a', c.aside_template], ['l', c.headline_template], ['t', c.template], ['d', c.details]]
      .forEach(([k, t]) => { if (t) ucTemplate(this, k, t, hass, () => this._render()); });
  }

  disconnectedCallback() { ucTemplatesOff(this); }

  connectedCallback() { if (this._hass) this.hass = this._hass; }

  getCardSize() { return this._panel ? 6 : 3; }

  /** Dernières entrées du journal écrites sous le nom `b.logbook` (les plus récentes d'abord). */
  async _loadJournal(b) {
    const hass = this._hass;
    if (!hass || !hass.callWS) return;
    this._journal = { loading: true, entries: [] };
    this._render();
    try {
      const start = new Date(Date.now() - (Number(b.days) || 3) * 86400e3).toISOString();
      let events;
      if (Array.isArray(b.logbook_entities) && b.logbook_entities.length) {
        // Léger : les exécutions des automatismes indiqués, puis les entrées écrites pendant chacune
        // (même contexte). Le journal complet de la maison n'est pas téléchargé.
        const runs = (await hass.callWS({ type: 'logbook/get_events', start_time: start, entity_ids: b.logbook_entities }))
          .filter((e) => e.context_id && e.domain === 'automation' && typeof e.when === 'number')
          .slice(-(Number(b.limit) || 8) * 2);
        const parts = await Promise.all(runs.map((e) => hass.callWS({
          type: 'logbook/get_events', context_id: e.context_id,
          start_time: new Date(e.when * 1000 - 1000).toISOString(), end_time: new Date(e.when * 1000 + 15 * 60e3).toISOString(),
        }).catch(() => [])));
        events = parts.flat();
      } else {
        events = await hass.callWS({ type: 'logbook/get_events', start_time: start });
      }
      const seen = new Set();
      const entries = (events || []).filter((e) => e.name === b.logbook && e.message && !seen.has(e.when + e.message) && seen.add(e.when + e.message))
        .map((e) => ({ when: new Date(typeof e.when === 'number' ? e.when * 1000 : e.when), text: String(e.message).replace(/\s+/g, ' ').trim() }))
        .sort((x, y) => y.when - x.when).slice(0, Number(b.limit) || 8);
      this._journal = { entries };
    } catch (err) {
      this._journal = { error: true, entries: [] };
    }
    if (this._panel === 'journal') this._render();
  }

  _journalHtml() {
    const j = this._journal;
    if (!j || j.loading) return `<p class="m">${esc(ucT(this._hass, 'chargement'))}</p>`;
    if (j.error) return `<p class="m">${esc(ucT(this._hass, 'journal_indisponible'))}</p>`;
    if (!j.entries.length) return `<p class="m">${esc(ucT(this._hass, 'journal_vide'))}</p>`;
    const lang = (this._hass && this._hass.locale && this._hass.locale.language) || 'fr';
    return `<ul class="jl">${j.entries.map((e, i) => {
      const date = e.when.toLocaleDateString(lang, { weekday: 'short', day: '2-digit', month: '2-digit' }) + ' ' + e.when.toLocaleTimeString(lang, { hour: '2-digit', minute: '2-digit' });
      const sim = /^\[simulation\]/i.test(e.text);
      const text = e.text.replace(/^\[(réel|simulation)\]\s*/i, '').replace(/(\d)\.(\d)/g, '$1,$2');
      return `<li><button type="button" class="je" data-j="${i}" aria-expanded="false"><span class="jd">${esc(date)}${sim ? ' · ' + esc(ucT(this._hass, 'journal_simulation')) : ''}</span><span class="jt">${esc(text)}</span></button></li>`;
    }).join('')}</ul>`;
  }

  _tpl(key, fallback) {
    const slot = this._ucTpl && this._ucTpl[key];
    return slot && slot.value !== undefined ? slot.value : fallback;
  }

  _render() {
    if (!this.shadowRoot || !this._config) return;
    const c = this._config;
    const title = c.title_template ? this._tpl('h', '') : (c.title || '');
    const aside = c.aside_template ? this._tpl('a', '') : '';
    const headline = c.headline_template ? this._tpl('l', '…') : c.headline;
    const text = c.template ? this._tpl('t', '') : (c.text || '');
    const details = c.details ? this._tpl('d', '') : '';
    const buttons = [];
    const why = this._panel === 'why';
    if (c.details) buttons.push(`<button type="button" class="b uc-key${why ? ' on' : ''}" data-k="why" aria-expanded="${why}">${esc(why ? (c.details_close_label || ucT(this._hass, 'reduire')) : (c.details_label || ucT(this._hass, 'pourquoi')))}</button>`);
    (c.buttons || []).forEach((b, i) => {
      const on = b.logbook && this._panel === 'journal';
      buttons.push(`<button type="button" class="b uc-key${on ? ' on' : ''}" data-k="${i}"${b.logbook ? ` aria-expanded="${on}"` : ''}>${b.icon ? `<ha-icon icon="${esc(b.icon)}"></ha-icon>` : ''}${esc(on ? ucT(this._hass, 'reduire') : (b.name || ''))}</button>`);
    });
    this.shadowRoot.innerHTML = `
      <style>${UC_BASE_CSS}
        :host { display: block; }
        section { box-sizing: border-box; padding: 10px 12px; display: flex; flex-direction: column; gap: 6px; border: 1px solid var(--uc-card-border); border-radius: 12px; background: var(--uc-card-bg); box-shadow: var(--uc-card-shadow); }
        .head { display: flex; align-items: baseline; justify-content: space-between; gap: 8px; }
        .t { font-size: 15px; color: var(--uc-label); }
        .a { font-size: 13px; color: #9CC9F5; text-align: right; }
        .l { font: 700 21px/1.2 var(--uc-font); }
        .x { font-size: 15px; line-height: 1.35; color: #E6ECF5; }
        .btns { display: flex; gap: 8px; margin-top: 4px; }
        .b { height: 44px; flex: 1 1 0; min-width: 0; display: flex; align-items: center; justify-content: center; gap: 6px; border: 1px solid var(--uc-tab-border); border-radius: 22px; background: linear-gradient(180deg, #123A68 0%, #0A2546 100%); color: var(--uc-tab); font: 400 15px var(--uc-font); cursor: pointer; --mdc-icon-size: 20px; }
        .d { margin-top: 4px; padding-top: 8px; border-top: 1px solid #1C4F86; font-size: 15px; line-height: 1.4; color: #E6ECF5; }
        .d[hidden] { display: none; }
        .d h4 { margin: 4px 0 6px; font: 700 15px var(--uc-font); color: var(--uc-label); }
        .d p { margin: 0 0 8px; }
        .d ul, .d ol { margin: 0 0 8px; padding-left: 20px; }
        .d li { margin-bottom: 4px; }
        .d b { color: #FFFFFF; }
        .b.on { background: rgba(0,209,214,0.14); }
        .m { margin: 0; color: #9CC9F5; }
        .jl { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 6px; }
        .je { width: 100%; padding: 6px 0; border: 0; border-bottom: 1px solid #16365F; background: transparent; color: #E6ECF5; font: 400 14px/1.35 var(--uc-font); text-align: left; display: flex; flex-direction: column; gap: 2px; cursor: pointer; }
        .jd { font-size: 12px; color: var(--uc-label); text-transform: capitalize; }
        .jt { display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical; overflow: hidden; }
        .je[aria-expanded="true"] .jt { display: block; }
      </style>
      <section aria-label="${esc(title || headline)}">
        ${title || aside ? `<div class="head"><span class="t">${esc(title)}</span><span class="a">${esc(aside)}</span></div>` : ''}
        <span class="l">${esc(headline)}</span>
        ${text ? `<span class="x">${esc(text)}</span>` : ''}
        ${buttons.length ? `<div class="btns">${buttons.join('')}</div>` : ''}
        ${c.details ? `<div class="d"${why ? '' : ' hidden'}>${ucMiniMarkdown(details)}</div>` : ''}
        ${this._panel === 'journal' ? `<div class="d">${this._journalHtml()}</div>` : ''}
      </section>`;
    // 0.5.0 : la carte se retourne quand la décision change (fondu en mode allégé).
    const known = this._lastHead !== undefined && this._lastHead !== '…';
    if (known && headline !== '…' && headline !== this._lastHead && !UC_REDUCED) {
      const sec = this.shadowRoot.querySelector('section');
      const kf = UC_LIGHT ? [{ opacity: 0 }, { opacity: 1 }]
        : [{ transform: 'perspective(900px) rotateY(-180deg)', opacity: 0.2 }, { transform: 'perspective(900px) rotateY(-90deg)', opacity: 0.5, offset: 0.45 }, { transform: 'perspective(900px) rotateY(0deg)', opacity: 1 }];
      try { sec.animate(kf, { duration: UC_LIGHT ? 400 : 900, easing: 'cubic-bezier(.2,.8,.2,1)' }); } catch (e) { /* sans animation */ }
    }
    if (headline !== '…') this._lastHead = headline;
    this.shadowRoot.querySelectorAll('.je').forEach((el) => el.addEventListener('click', () => {
      el.setAttribute('aria-expanded', String(el.getAttribute('aria-expanded') !== 'true'));
    }));
    this.shadowRoot.querySelectorAll('.b').forEach((el) => el.addEventListener('click', () => {
      if (el.dataset.k === 'why') { this._panel = this._panel === 'why' ? null : 'why'; this._render(); return; }
      const b = c.buttons[Number(el.dataset.k)];
      if (b.logbook) {
        this._panel = this._panel === 'journal' ? null : 'journal';
        if (this._panel) this._loadJournal(b); else this._render();
        return;
      }
      if (b.navigation_path) ucNavigate(b.navigation_path);
      else ucMoreInfo(this, b.entity);
    }));
  }
}

/* ------------------------------------------------------------------ graphique heure par heure */

/*
 * custom:ucaness-hours-card : un seul graphique de la journée, heure par heure, avec un choix en haut.
 * Données : statistiques horaires de Home Assistant (heure en cours complétée par les statistiques
 * à 5 minutes). Un appui sur une heure affiche sa valeur ; un second appui revient au total.
 *   tabs:
 *     - name: Soleil
 *       statistic: sensor.production_totale     # compteur d'énergie (stat_type: change, par défaut)
 *       unit: kWh ; color: "#F5C542" ; digits: 1
 *       hours: auto                              # ou [7, 19] ; par défaut toute la journée
 *       total_label: Produit aujourd'hui
 *       forecast_entity: sensor.solcast_...      # facultatif : prévision en pointillés
 *       forecast_attribute: detailedHourly ; forecast_key: pv_estimate ; forecast_label: prévu
 *     - name: Batterie
 *       statistic: sensor.soc ; stat_type: mean ; kind: line ; unit: "%" ; min: 0 ; max: 100
 *       floor_entity: input_number.plancher      # facultatif : ligne du plancher
 */
class UcanessHoursCard extends HTMLElement {
  setConfig(config) {
    if (!config || !Array.isArray(config.tabs) || !config.tabs.length) throw new Error(ucT(null, 'err_hours_tabs'));
    if (config.tabs.some((t) => !t.statistic)) throw new Error(ucT(null, 'err_hours_stat'));
    this._config = config;
    this._tab = Math.min(Number(config.default_tab) || 0, config.tabs.length - 1);
    this._sel = null;
    this._data = {};
    this._ucSeen = null;
    if (!this.shadowRoot) this.attachShadow({ mode: 'open' });
    this._render();
    if (this._hass) this._load(true);
  }

  set hass(hass) {
    const first = !this._hass;
    this._hass = hass;
    if (first) this._load();
    const ids = this._config.tabs.flatMap((t) => [t.forecast_entity, t.floor_entity]).filter(Boolean);
    if (ucChanged(this, hass, ids)) this._render();
  }

  connectedCallback() {
    clearInterval(this._timer);
    this._timer = setInterval(() => this._load(true), 5 * 60 * 1000);
    if (this._hass) this._load();
  }

  disconnectedCallback() { clearInterval(this._timer); }

  getCardSize() { return 5; }

  async _load(force) {
    const hass = this._hass;
    const key = this._tab;
    const t = this._config.tabs[key];
    const cached = this._data[key];
    const today = new Date().toDateString();
    if (!hass || !hass.callWS) return;
    if (!force && cached && cached.day === today && Date.now() - cached.at < 5 * 60 * 1000) { this._render(); return; }
    if (this._loading === key) return;
    this._loading = key;
    const type = t.stat_type || 'change';
    const start = new Date(); start.setHours(0, 0, 0, 0);
    const hour = new Date(); hour.setMinutes(0, 0, 0);
    const vals = new Array(24).fill(null);
    try {
      const ask = (from, period) => hass.callWS({ type: 'recorder/statistics_during_period', start_time: from.toISOString(), period, statistic_ids: [t.statistic], types: [type], units: {} });
      const [hourly, recent] = await Promise.all([ask(start, 'hour'), ask(hour, '5minute')]);
      (hourly[t.statistic] || []).forEach((p) => {
        const d = new Date(p.start);
        if (d >= start && p[type] !== null && p[type] !== undefined) vals[d.getHours()] = Number(p[type]);
      });
      const five = (recent[t.statistic] || []).map((p) => p[type]).filter((v) => v !== null && v !== undefined).map(Number);
      if (five.length && hour >= start) vals[hour.getHours()] = type === 'change' ? five.reduce((a, b) => a + b, 0) : five.reduce((a, b) => a + b, 0) / five.length;
      if (!cached || cached.day !== today) this._grow = true;  // première fois pour cet onglet : les barres poussent
      this._data[key] = { at: Date.now(), day: today, vals, current: hour.getHours() };
    } catch (e) {
      this._data[key] = { at: Date.now(), day: today, vals, current: hour.getHours(), error: true };
    }
    this._loading = null;
    if (key === this._tab) this._render();
  }

  _forecast(t) {
    if (!t.forecast_entity || !this._hass) return null;
    const st = this._hass.states[t.forecast_entity];
    const list = st && st.attributes ? st.attributes[t.forecast_attribute || 'detailedHourly'] : null;
    if (!Array.isArray(list)) return null;
    const out = new Array(24).fill(null);
    const today = new Date().toDateString();
    list.forEach((p) => {
      const d = new Date(p.period_start || p.start || p.datetime);
      const v = Number(p[t.forecast_key || 'pv_estimate']);
      if (!Number.isNaN(d.getTime()) && d.toDateString() === today && Number.isFinite(v)) out[d.getHours()] = v;
    });
    return out;
  }

  _render() {
    if (!this.shadowRoot || !this._config) return;
    const hass = this._hass;
    const c = this._config;
    const t = c.tabs[this._tab];
    const data = this._data[this._tab];
    const vals = data ? data.vals : new Array(24).fill(null);
    const fc = this._forecast(t);
    const line = t.kind === 'line';
    const unit = t.unit || '';
    const digits = t.digits !== undefined ? t.digits : (unit === '%' ? 0 : 1);
    const fmt = (v, d = digits) => ucFormat(hass, v, d, unit);
    // Plage d'heures : fixe, ou « auto » autour des heures non nulles (mesure ou prévision).
    let from = 0, to = 24;
    if (Array.isArray(t.hours) && t.hours.length === 2) [from, to] = t.hours.map(Number);
    else if (t.hours === 'auto') {
      const on = [...Array(24).keys()].filter((h) => (vals[h] || 0) > 0.005 || (fc && (fc[h] || 0) > 0.005));
      if (on.length) { from = Math.max(0, on[0] - 1); to = Math.min(24, on[on.length - 1] + 2); }
      if (to - from < 6) { const mid = (from + to) / 2; from = Math.max(0, Math.floor(mid - 3)); to = Math.min(24, from + 6); }
    }
    const n = Math.max(1, to - from);
    const shown = vals.slice(from, to);
    const shownFc = fc ? fc.slice(from, to) : null;
    const floor = t.floor_entity ? ucNum(hass, t.floor_entity) : null;
    const all = [...shown, ...(shownFc || []), floor].filter((v) => v !== null && Number.isFinite(v));
    let max = t.max !== undefined ? Number(t.max) : Math.max(0, ...all);
    if (t.max === undefined) {
      const step = [0.1, 0.2, 0.5, 1, 2, 5, 10, 20, 50, 100, 200, 500, 1000].find((s) => s * 2 >= max) || Math.ceil(max / 2);
      max = Math.max(step * 2, 0.1);
    }
    const min = t.min !== undefined ? Number(t.min) : 0;
    const W = 340, H = 150, x0 = 30, x1 = W - 4, y0 = 10, y1 = H - 22;
    const bw = (x1 - x0) / n;
    const X = (i) => x0 + bw * i + bw / 2;
    const Y = (v) => y1 - (Math.max(min, Math.min(max, v)) - min) / (max - min || 1) * (y1 - y0);
    const color = t.color || 'var(--uc-value)';
    const ticks = [min, (min + max) / 2, max];
    const tickDigits = (v) => (Math.abs(max) < 1 ? 1 : Number.isInteger(v) ? 0 : 1);
    const every = n > 16 ? 6 : n > 8 ? 3 : 2;
    let marks = '';
    ticks.forEach((v, k) => {
      marks += `<line x1="${x0}" y1="${Y(v).toFixed(1)}" x2="${x1}" y2="${Y(v).toFixed(1)}" stroke="${k === 0 ? '#3A6A9A' : '#1C3F6A'}" stroke-width="1"/>`;
      marks += `<text x="${x0 - 4}" y="${(Y(v) + 4).toFixed(1)}" text-anchor="end" class="ax">${esc(ucNumber(hass, v, tickDigits(v)))}</text>`;
    });
    for (let h = from; h < to; h += 1) if ((h - from) % every === 0) marks += `<text x="${(x0 + bw * (h - from)).toFixed(1)}" y="${H - 6}" class="ax">${h} h</text>`;
    let body = '';
    // 0.5.0 : barres qui poussent en cascade et courbe qui se trace (à l'ouverture et au changement d'onglet seulement).
    const grow = !!(this._grow && data && !UC_REDUCED);
    if (data) this._grow = false;
    let defs = '';
    if (line) {
      const pts = shown.map((v, i) => (v === null ? null : [X(i), Y(v)]));
      let seg = [];
      const segs = [];
      pts.forEach((p) => { if (p) seg.push(p); else if (seg.length) { segs.push(seg); seg = []; } });
      if (seg.length) segs.push(seg);
      defs = `<defs><linearGradient id="ucarea" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${color}" stop-opacity="0.38"/><stop offset="1" stop-color="${color}" stop-opacity="0"/></linearGradient></defs>`;
      segs.forEach((sg) => {
        if (sg.length < 2) return;
        const d = sg.map((p, k) => `${k ? 'L' : 'M'}${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join(' ');
        body += `<path class="${grow && !UC_LIGHT ? 'area' : ''}" d="${d} L${sg[sg.length - 1][0].toFixed(1)} ${y1} L${sg[0][0].toFixed(1)} ${y1} Z" fill="url(#ucarea)"/>`;
        body += `<path class="${grow && !UC_LIGHT ? 'trace' : ''}" pathLength="1" d="${d}" fill="none" stroke="${color}" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"/>`;
      });
      shown.forEach((v, i) => { if (v !== null) body += `<circle cx="${X(i).toFixed(1)}" cy="${Y(v).toFixed(1)}" r="${this._sel === from + i ? 4.5 : 2.6}" fill="${color}"/>`; });
    } else {
      shown.forEach((v, i) => {
        if (v === null || v <= 0) return;
        const cur = data && from + i === data.current;
        const y = Y(v);
        const x = X(i) - bw * 0.36;
        const w = bw * 0.72;
        const h = Math.max(1, y1 - y);
        const r = Math.min(3, w / 2, h);
        // Haut de la barre arrondi.
        const d = `M${x.toFixed(1)} ${y1} V${(y + r).toFixed(1)} Q${x.toFixed(1)} ${y.toFixed(1)} ${(x + r).toFixed(1)} ${y.toFixed(1)} H${(x + w - r).toFixed(1)} Q${(x + w).toFixed(1)} ${y.toFixed(1)} ${(x + w).toFixed(1)} ${(y + r).toFixed(1)} V${y1} Z`;
        body += `<path class="${grow ? 'bar' : ''}" style="${grow ? `animation-delay:${i * 25}ms` : ''}" d="${d}" fill="${color}" opacity="${cur ? 0.55 : (this._sel !== null && this._sel !== from + i ? 0.6 : 1)}"/>`;
      });
    }
    if (shownFc) {
      const p = shownFc.map((v, i) => (v === null ? null : `${X(i).toFixed(1)},${Y(v).toFixed(1)}`)).filter(Boolean);
      if (p.length > 1) body += `<polyline points="${p.join(' ')}" fill="none" stroke="#FFFFFF" stroke-width="1.6" stroke-dasharray="5 4"/>`;
    }
    if (floor !== null) body += `<line x1="${x0}" y1="${Y(floor).toFixed(1)}" x2="${x1}" y2="${Y(floor).toFixed(1)}" stroke="#F39C12" stroke-width="1.4" stroke-dasharray="4 4"/><text x="${x1}" y="${(Y(floor) - 4).toFixed(1)}" text-anchor="end" class="ax" style="fill:#F39C12">plancher</text>`;
    if (this._sel !== null && this._sel >= from && this._sel < to) {
      body += `<rect x="${(x0 + bw * (this._sel - from)).toFixed(1)}" y="${y0 - 4}" width="${bw.toFixed(1)}" height="${(y1 - y0 + 4).toFixed(1)}" rx="4" fill="rgba(0,209,214,0.10)" stroke="#00D1D6" stroke-width="1"/>`;
      // Bulle au toucher : la valeur de l'heure choisie, au-dessus de la barre.
      const v = vals[this._sel];
      if (v !== null) {
        const txt = `${this._sel} h : ${fmt(v, line ? digits : 2)}`;
        const tw = Math.max(44, txt.length * 6.2 + 12);
        const tx = Math.max(x0, Math.min(x1 - tw, X(this._sel - from) - tw / 2));
        const ty = Math.max(0, Y(v) - 24);
        body += `<g class="tip"><rect x="${tx.toFixed(1)}" y="${ty.toFixed(1)}" width="${tw.toFixed(1)}" height="18" rx="9" fill="#0A2546" stroke="#00D1D6"/><text x="${(tx + tw / 2).toFixed(1)}" y="${(ty + 13).toFixed(1)}" text-anchor="middle" class="tt">${esc(txt)}</text></g>`;
      }
    }
    let hits = '';
    for (let i = 0; i < n; i += 1) hits += `<rect data-h="${from + i}" x="${(x0 + bw * i).toFixed(1)}" y="0" width="${bw.toFixed(1)}" height="${H}" fill="transparent"/>`;
    // Légende sous le graphique : total de la journée, ou la valeur de l'heure choisie.
    const known = vals.filter((v) => v !== null);
    let caption;
    if (!data) caption = ucT(this._hass, 'chargement');
    else if (data.error && !known.length) caption = ucT(this._hass, 'historique_indisponible');
    else if (!known.length) caption = ucT(this._hass, 'pas_de_mesure');
    else if (this._sel !== null) {
      const v = vals[this._sel];
      const f = fc ? fc[this._sel] : null;
      caption = `${this._sel} h – ${this._sel + 1} h : ${v === null ? '—' : fmt(v, line ? digits : 2)}${f !== null && f !== undefined ? ` · ${t.forecast_label || ucT(this._hass, 'prevu')} ${fmt(f, 2)}` : ''}`;
    } else if (line) {
      caption = ucT(this._hass, 'de_a', { nom: t.total_label || t.name, min: fmt(Math.min(...known)), max: fmt(Math.max(...known)) });
    } else {
      const total = known.reduce((a, b) => a + b, 0);
      const fTotal = fc ? fc.filter((v) => v !== null).reduce((a, b) => a + b, 0) : null;
      caption = `${t.total_label || t.name} : ${fmt(total)}${fTotal !== null ? ` · ${t.forecast_label || ucT(this._hass, 'prevu')} ${fmt(fTotal)}` : ''}`;
    }
    const legend = [line ? '' : (data && data.current >= from && data.current < to ? ucT(this._hass, 'heure_en_cours') : ''), shownFc ? ucT(this._hass, 'pointilles_prevision') : ''].filter(Boolean).join(' · ');
    this.shadowRoot.innerHTML = `
      <style>${UC_BASE_CSS}
        :host { display: block; }
        section { box-sizing: border-box; padding: 8px 10px 10px; display: flex; flex-direction: column; gap: 6px; border: 1px solid var(--uc-card-border); border-radius: 12px; background: var(--uc-card-bg); box-shadow: var(--uc-card-shadow); }
        .tabs { display: grid; grid-auto-flow: column; grid-auto-columns: minmax(0, 1fr); gap: 6px; }
        .tabs button { height: 40px; border: 1px solid var(--uc-tab-border); border-radius: 20px; background: linear-gradient(180deg, #123A68 0%, #0A2546 100%); color: #CFE6FF; font: 400 15px var(--uc-font); cursor: pointer; }
        .tabs button[aria-selected="true"] { background: linear-gradient(180deg, #33E4E8 0%, var(--uc-tab) 55%, #00A9AE 100%); border-color: #7FF3F5; color: #06203F; font-weight: 700; }
        .bar { transform-box: fill-box; transform-origin: 50% 100%; animation: ucGrow .6s cubic-bezier(.2,.8,.2,1) both; }
        @keyframes ucGrow { from { transform: scaleY(0); } to { transform: scaleY(1); } }
        .trace { stroke-dasharray: 1 1; animation: ucTrace 1.6s ease-out both; }
        @keyframes ucTrace { from { stroke-dashoffset: 1; } to { stroke-dashoffset: 0; } }
        .area { transform-box: fill-box; transform-origin: 50% 100%; animation: ucArea 1.1s cubic-bezier(.2,.8,.2,1) .5s both; }
        @keyframes ucArea { from { opacity: 0; transform: scaleY(.2); } to { opacity: 1; transform: none; } }
        .tt { fill: #FFFFFF; font: 11px var(--uc-font); }
        svg { width: 100%; height: auto; max-height: 240px; display: block; touch-action: manipulation; }
        svg rect[data-h] { cursor: pointer; }
        .ax { fill: #9CC9F5; font: 12px var(--uc-font); }
        .cap { font-size: 15px; color: #E6ECF5; }
        .leg { font-size: 12px; color: #9CC9F5; }
      </style>
      <section aria-label="${esc(ucT(this._hass, 'graphique_heures'))}">
        ${c.tabs.length > 1 ? `<div class="tabs" role="tablist">${c.tabs.map((x, i) => `<button type="button" class="uc-key" role="tab" data-i="${i}" aria-selected="${i === this._tab}">${esc(x.name)}</button>`).join('')}</div>` : ''}
        <svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(ucT(this._hass, 'nom_heures', { nom: t.name }))}">${defs}${marks}${body}${hits}</svg>
        <span class="cap">${esc(caption)}</span>
        ${legend ? `<span class="leg">${esc(legend)}</span>` : ''}
      </section>`;
    this.shadowRoot.querySelectorAll('.tabs button').forEach((b) => b.addEventListener('click', () => {
      this._tab = Number(b.dataset.i);
      this._sel = null;
      this._grow = true;
      this._render();
      this._load();
    }));
    this.shadowRoot.querySelectorAll('rect[data-h]').forEach((r) => r.addEventListener('click', () => {
      const h = Number(r.dataset.h);
      this._sel = this._sel === h ? null : h;
      this._render();
    }));
  }
}

/* ------------------------------------------------------------------ Ucan, l'assistant */

/*
 * custom:ucaness-ucan-card : Ucan, la batterie UHome avec un visage, et son conseil du moment.
 *   conseil: sensor.ucan_conseil (pilotage/packages/ucan_conseils.yaml) ; soc: sensor.uhome_soc ;
 *   alert_entities: [...] (comme ucaness-status-card) ; script: script.ucan_conseil_reponse ;
 *   compact: true (téléphone : petit avatar à côté de la bulle) ;
 *   simulateur: {puissance_actuelle_kva, abonnement_actuel_eur_an, jours} (0.5.5) : boutons « Et si… » dans la
 *   fenêtre (contrat, puissance), calcul seul par ucaness.simuler ;
 *   floating: true (0.5.3) : Ucan en bouton rond en bas à droite, devant les cartes ; un appui ouvre la
 *   conversation ; pastille et léger battement quand un conseil attend ; offset_bottom, offset_right (px).
 * Expression : « à surveiller » (lumière orange) si une alerte est en cours, « un conseil » si un
 * conseil attend, « la nuit » (yeux fermés) quand le soleil est couché, sinon « tout va bien ».
 * Les barres des trois modules s'allument avec la charge (au-dessus de 0, 33 et 66 %).
 * Boutons : « Je le fais », « Pas maintenant », « Ne plus proposer » (réponse au script).
 */
const UC_UCAN_POS = 'ucaness-ucan-position';
const UC_ANIM_PREFS = 'ucaness-animations';   // préférences d'animation de la scène, propres à cet appareil (0.11.0)

function ucUcanSvg(humeur, charge, couleur) {
  const lum = humeur === 'alerte' ? '#F39C12' : (/^#[0-9a-f]{6}$/i.test(couleur || '') ? couleur : '#00D1D6');
  const off = '#1B2230';
  const c = Number.isFinite(charge) ? charge : 0;
  const bar = (seuil) => (c > seuil ? lum : off);
  const caisse = 'fill="#2A2D33" stroke="#50555F" stroke-width="2"';
  const face = {
    dort: `<path d="M74 62q10 7 20 0M126 62q10 7 20 0M102 84q8 4 16 0" fill="none" stroke="${lum}" stroke-width="4" stroke-linecap="round"/>`,
    content: `<rect x="76" y="52" width="16" height="16" rx="8" fill="${lum}"/><rect x="128" y="52" width="16" height="16" rx="8" fill="${lum}"/><path d="M94 80q16 14 32 0" fill="none" stroke="${lum}" stroke-width="4" stroke-linecap="round"/>`,
    conseil: `<rect x="76" y="52" width="16" height="16" rx="8" fill="${lum}"/><rect x="128" y="52" width="16" height="16" rx="8" fill="${lum}"/><path d="M96 82q14 9 28 0M124 44l20-5" fill="none" stroke="${lum}" stroke-width="4" stroke-linecap="round"/>`,
    alerte: `<rect x="76" y="52" width="16" height="16" rx="8" fill="${lum}"/><rect x="128" y="52" width="16" height="16" rx="8" fill="${lum}"/><rect x="104" y="78" width="12" height="12" rx="6" fill="${lum}"/><path d="M72 44l20 6M148 44l-20 6" fill="none" stroke="${lum}" stroke-width="3.5" stroke-linecap="round"/>`,
  }[humeur] || '';
  return `<svg viewBox="0 0 220 300" role="img" aria-label="Ucan">
    <ellipse cx="110" cy="286" rx="92" ry="10" fill="#000" opacity=".35"/>
    <rect x="34" y="18" width="152" height="96" rx="22" ${caisse}/>
    <rect x="34" y="120" width="152" height="50" rx="8" ${caisse}/><rect x="34" y="174" width="152" height="50" rx="8" ${caisse}/><rect x="34" y="228" width="152" height="50" rx="8" ${caisse}/>
    <rect x="74" y="143" width="72" height="5" rx="2.5" fill="${bar(66)}"/><rect x="74" y="197" width="72" height="5" rx="2.5" fill="${bar(33)}"/><rect x="74" y="251" width="72" height="5" rx="2.5" fill="${bar(0)}"/>
    <rect x="172" y="132" width="5" height="138" rx="2.5" fill="${lum}" opacity=".85"/>
    <rect x="44" y="24" width="132" height="84" rx="26" fill="${lum}" opacity=".14"/>
    <rect x="52" y="32" width="116" height="68" rx="20" fill="#061B3D" stroke="${lum}" stroke-width="2.5"/>
    ${face}</svg>`;
}

class UcanessUcanCard extends HTMLElement {
  setConfig(config) {
    this._config = Object.assign({ conseil: 'sensor.ucan_conseil', soc: 'sensor.uhome_soc', script: 'script.ucan_conseil_reponse' }, config || {});
    this._ucSeen = null;
    if (!this.shadowRoot) this.attachShadow({ mode: 'open' });
    if (this.isConnected) this._flottant();
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    const c = this._config;
    const r = c.resume || {};
    const ids = [c.conseil, c.soc, 'sun.sun', ...ucAlertList(c.alert_entities).map((a) => a.entity),
      ...[].concat(r.production || [], r.consommation || [], r.achat || [], r.economie || [], r.prix || [])];
    if (ucChanged(this, hass, ids)) this._render();
  }

  connectedCallback() { this._flottant(); this._render(); }

  disconnectedCallback() {
    if (this._flot) { this._flot.remove(); this._flot = null; }
    if (this._echap) { window.removeEventListener('keydown', this._echap); this._echap = null; }
  }

  getCardSize() { return this._config && this._config.floating ? 0 : this._config && this._config.compact ? 3 : 5; }

  /* Mode « bulle » (floating: true) : Ucan vit en bas à droite de l'écran, devant les cartes.
     L'élément est posé sur <body> pour ne dépendre d'aucune carte (ni transformation ni défilement). */
  _flottant() {
    if (!this._config || !this._config.floating) {
      if (this._flot) { this._flot.remove(); this._flot = null; }
      return;
    }
    if (this._flot || typeof document === 'undefined') return;
    this._flot = document.createElement('div');
    this._flot.className = 'ucaness-ucan-bulle';
    this._flot.attachShadow({ mode: 'open' });
    document.body.appendChild(this._flot);
    this._echap = (e) => { if (e.key === 'Escape' && this._ouvert) { this._ouvert = false; this._render(); } };
    window.addEventListener('keydown', this._echap);
  }

  /* Position de la bulle : celle choisie par l'utilisateur sur cet appareil (glisser-déposer,
     gardée dans le navigateur), sinon offset_bottom / offset_right. Toujours ramenée dans l'écran. */
  _position() {
    const c = this._config;
    if (this._deplace === undefined) {
      try { this._deplace = JSON.parse(window.localStorage.getItem(UC_UCAN_POS) || 'null'); } catch (e) { this._deplace = null; }
    }
    const p = this._deplace || { droite: Number(c.offset_right ?? 20), bas: Number(c.offset_bottom ?? 20) };
    const w = window.innerWidth || 1280;
    const h = window.innerHeight || 800;
    return { droite: Math.min(Math.max(4, p.droite), Math.max(4, w - 68)), bas: Math.min(Math.max(4, p.bas), Math.max(4, h - 68)) };
  }

  /* Un appui ouvre ou ferme ; un glissement de plus de 6 px déplace la bulle (souris ou doigt). */
  _glisser(fab) {
    let depart = null;
    fab.addEventListener('pointerdown', (e) => {
      const p = this._position();
      depart = { x: e.clientX, y: e.clientY, droite: p.droite, bas: p.bas, bouge: false };
      try { fab.setPointerCapture(e.pointerId); } catch (err) { /* pointeur déjà relâché */ }
    });
    fab.addEventListener('pointermove', (e) => {
      if (!depart) return;
      const dx = e.clientX - depart.x;
      const dy = e.clientY - depart.y;
      if (!depart.bouge && Math.hypot(dx, dy) < 6) return;
      depart.bouge = true;
      this._enGlisse = true;
      fab.classList.add('glisse');
      const w = window.innerWidth || 1280;
      const h = window.innerHeight || 800;
      const droite = Math.min(Math.max(4, depart.droite - dx), w - 68);
      const bas = Math.min(Math.max(4, depart.bas - dy), h - 68);
      this._flot.style.setProperty('right', `${droite}px`, 'important');
      this._flot.style.setProperty('bottom', `${bas}px`, 'important');
      depart.fin = { droite, bas };
    });
    const fin = () => {
      if (!depart) return;
      const d = depart;
      depart = null;
      this._enGlisse = false;
      if (d.bouge && d.fin) {
        this._deplace = d.fin;
        try { window.localStorage.setItem(UC_UCAN_POS, JSON.stringify(d.fin)); } catch (e) { /* stockage indisponible */ }
        this._flot.style.removeProperty('right');
        this._flot.style.removeProperty('bottom');
      } else {
        this._ouvert = !this._ouvert;
      }
      this._render();
    };
    fab.addEventListener('pointerup', fin);
    fab.addEventListener('pointercancel', () => { depart = null; this._enGlisse = false; this._render(); });
    // Clavier (Entrée, Espace) ou appel du programme : un « click » sans pointeur (detail 0).
    fab.addEventListener('click', (e) => { if (e.detail === 0) { this._ouvert = !this._ouvert; this._render(); } });
  }

  _etat() {
    const h = this._hass;
    const c = this._config;
    const st = h && h.states[c.conseil];
    const conseil = st && !['aucun', 'unknown', 'unavailable'].includes(st.state) ? st : null;
    const soc = h && h.states[c.soc] ? parseFloat(h.states[c.soc].state) : NaN;
    const alertes = ucActiveAlerts(h, c.alert_entities);
    const nuit = !!(h && h.states['sun.sun'] && h.states['sun.sun'].state === 'below_horizon');
    const humeur = alertes.length ? 'alerte' : conseil ? 'conseil' : nuit ? 'dort' : 'content';
    return { conseil, soc, alertes, humeur };
  }

  _corps(conseil, alertes) {
    const a = conseil ? conseil.attributes : {};
    if (conseil) {
      return `<p class="k">${esc(a.titre || ucT(this._hass, 'un_conseil'))}</p>
        <p class="t">${esc(a.constat || '')}</p><p class="t">${esc(a.geste || '')}</p>
        ${a.gain ? `<p class="t g">${esc(a.gain)}</p>` : ''}${a.avertissement ? `<p class="n">${esc(a.avertissement)}</p>` : ''}
        <div class="btns">
          <button type="button" class="uc-key p" data-r="fait">${esc(ucT(this._hass, 'je_le_fais'))}</button>
          <button type="button" class="uc-key s" data-r="plus_tard">${esc(ucT(this._hass, 'pas_maintenant'))}</button>
          <button type="button" class="uc-key q" data-r="jamais">${esc(ucT(this._hass, 'ne_plus_proposer'))}</button>
        </div>`;
    }
    if (alertes.length) return `<p class="t">${esc(ucT(this._hass, 'alerte_conseils_attendront', { noms: alertes.map((x) => x.name).join(', ') }))}</p>`;
    const resume = this._resume();
    if (resume) return `<p class="k">${esc(ucT(this._hass, 'resume_titre'))}</p><p class="t">${esc(resume)}</p>`;
    return `<p class="t">${esc(ucT(this._hass, 'ucan_tout_va_bien'))}</p>`;
  }

  /* Résumé du soir (0.10.0, option resume: {heure: '20:00', production, consommation, achat, prix, economie…},
   * mêmes clés que custom:ucaness-bilan-card) : à partir de l'heure donnée, quand aucun conseil n'attend,
   * Ucan raconte la journée. */
  _resume() {
    const r = this._config.resume;
    if (!r || !this._hass) return '';
    const [hh, mm] = String(r.heure || '20:00').split(':').map(Number);
    const n = new Date();
    if (n.getHours() * 60 + n.getMinutes() < (hh || 0) * 60 + (mm || 0)) return '';
    const b = ucBilanJour(this._hass, r);
    if (b.prod === null || b.autonomie === null) return '';
    const p = { soleil: ucNombre(this._hass, b.prod, 1), pct: Math.round(b.autonomie * 100), eco: ucNombre(this._hass, b.economie, 2) };
    return ucT(this._hass, b.economie === null ? 'resume_soir_sans_eco' : 'resume_soir', p);
  }

  /* Simulateur « et si » (option simulateur: {puissance_actuelle_kva, abonnement_actuel_eur_an, jours}) :
     calcul seul par l'action ucaness.simuler, réponse affichée comme un message d'Ucan. */
  _etsiHtml() {
    const c = this._config;
    if (!c.simulateur) return '';
    const s = this._simu;
    const h = this._hass;
    const eur = (v) => `${Math.round(v).toLocaleString(ucLang(h))} €`;
    let rep = '';
    if (s && s.charge) rep = `<p class="t">${esc(ucT(h, 'calcul_en_cours'))}</p>`;
    else if (s && s.erreur) rep = `<p class="t">${esc(ucT(h, 'calcul_impossible', { erreur: s.erreur }))}</p>`;
    else if (s && s.r && s.r.question === 'contrat') {
      const r = s.r;
      const act = r.contrat_actuel;
      const lignes = (r.classement || []).slice(0, 3).map((l) => `<li>${esc(ucT(h, 'offre_par_an', { nom: l.nom, montant: eur(l.cout_annuel_eur) }))}${typeof l.ecart_avec_contrat_actuel_eur_an === 'number' ? ` (${l.ecart_avec_contrat_actuel_eur_an <= 0 ? '' : '+'}${eur(l.ecart_avec_contrat_actuel_eur_an)})` : ''}</li>`).join('');
      const fiab = ['fiable', 'indicatif', 'insuffisant'].includes(r.fiabilite) ? ucT(h, 'fiab_' + r.fiabilite) : r.fiabilite;
      rep = `<p class="t">${esc(ucT(h, 'sur_vos_jours', { jours: act ? act.jours_mesures : r.jours_demandes, fiabilite: fiab }))}</p>
        ${act ? `<p class="t">${esc(ucT(h, 'contrat_actuel_par_an', { montant: eur(act.cout_annuel_eur) }))}</p>` : ''}<ul class="t">${lignes}</ul>
        <p class="n">${esc((r.limites || [])[0] || '')} ${esc(ucT(h, 'prix_a_verifier'))}</p>`;
    } else if (s && s.r && s.r.question === 'puissance') {
      const r = s.r;
      const nb = (v) => Number(v).toLocaleString(ucLang(h));
      rep = r.conseil === 'inconnu' ? `<p class="t">${esc(r.raison || '')}</p>`
        : `<p class="t">${esc(['garder', 'baisser', 'augmenter'].includes(r.conseil) ? ucT(h, 'puissance_' + r.conseil, { pointe: nb(r.pointe_mesuree_kva), jours: r.jours_mesures, actuelle: nb(r.puissance_souscrite_kva), reco: nb(r.puissance_recommandee_kva), marge: r.marge_pct }) : (r.raison || r.conseil || ''))}</p>
          ${(r.remarques || []).map((x) => `<p class="n">${esc(x)}</p>`).join('')}`;
    }
    return `<div class="etsi"><p class="k">${esc(ucT(h, 'et_si'))}</p><div class="btns">
        <button type="button" class="uc-key s" data-q="contrat">${esc(ucT(h, 'q_contrat'))}</button>
        <button type="button" class="uc-key s" data-q="puissance">${esc(ucT(h, 'q_puissance'))}</button></div>
        ${rep ? `<div class="msg">${rep}</div>` : ''}</div>`;
  }

  async _simuler(question) {
    const c = this._config;
    const sim = c.simulateur || {};
    this._simu = { charge: true };
    this._render();
    try {
      const data = { question, jours: sim.jours || 30 };
      if (sim.puissance_actuelle_kva) data.puissance_actuelle_kva = sim.puissance_actuelle_kva;
      if (sim.abonnement_actuel_eur_an != null) data.abonnement_actuel_eur_an = sim.abonnement_actuel_eur_an;
      const rep = await this._hass.connection.sendMessagePromise({ type: 'call_service', domain: 'ucaness', service: 'simuler', service_data: data, return_response: true });
      this._simu = { r: rep && rep.response };
    } catch (err) {
      this._simu = { erreur: (err && err.message) || ucT(this._hass, 'erreur_inconnue') };
    }
    this._render();
  }

  _boutons(root) {
    const c = this._config;
    root.querySelectorAll('button[data-q]').forEach((b) => b.addEventListener('click', () => this._simuler(b.dataset.q)));
    root.querySelectorAll('button[data-r]').forEach((b) => b.addEventListener('click', () => {
      const [dom, svc] = String(c.script).split('.');
      if (this._hass && dom && svc) this._hass.callService(dom, svc, { reponse: b.dataset.r });
    }));
  }

  _render() {
    if (!this.shadowRoot || !this._config) return;
    const c = this._config;
    const { conseil, soc, alertes, humeur } = this._etat();
    const cssBulle = `
        p { margin: 0; }
        .k { font-size: 13px; letter-spacing: .1em; text-transform: uppercase; color: var(--uc-label); }
        .t { font: 400 16px/1.45 var(--uc-font); }
        .g { color: var(--uc-green); }
        .n { font-size: 13px; color: var(--uc-muted); }
        .btns { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 4px; }
        button[data-r] { min-height: 44px; padding: 0 16px; border-radius: 22px; cursor: pointer; font: 400 16px var(--uc-font); }
        .p { border: 0; background: var(--uc-tab); color: #031428; }
        .s { border: 1px solid var(--uc-tab-border); background: linear-gradient(180deg, rgba(26,111,190,.35) 0%, rgba(10,37,70,.6) 100%); color: var(--uc-text); }
        .q { border: 1px solid var(--uc-tab-border); background: transparent; color: #9CC9F5; }`;
    if (c.floating) {
      this.shadowRoot.innerHTML = '<style>:host { display: none; }</style>';
      if (!this._flot || this._enGlisse) return;
      const pos = this._position();
      const bas = pos.bas;
      const droite = pos.droite;
      const ouvrirDessous = bas > (window.innerHeight || 800) / 2;
      const attente = !!conseil || alertes.length > 0;
      const label = esc(conseil ? ucT(this._hass, 'ucan_conseil_attend') : alertes.length ? ucT(this._hass, 'ucan_alerte') : 'Ucan');
      const r = this._flot.shadowRoot;
      r.innerHTML = `
        <style>${UC_BASE_CSS}
          :host { position: fixed; right: ${droite}px; bottom: ${bas}px; z-index: 9; display: flex; flex-direction: ${ouvrirDessous ? 'column-reverse' : 'column'}; align-items: flex-end; gap: 12px; }
          .fab { position: relative; touch-action: none; width: 64px; height: 64px; padding: 0; border-radius: 50%; border: 2px solid ${humeur === 'alerte' ? '#F39C12' : '#00D1D6'}; background: radial-gradient(circle at 50% 40%, #0D2A58 0%, #061B3D 70%); cursor: pointer; box-shadow: 0 6px 18px rgba(0,0,0,.5), 0 0 14px rgba(0,209,214,.35); }
          .fab svg { position: absolute; left: 6px; top: 7px; width: 50px; height: 50px; }
          .pastille { position: absolute; top: -2px; right: -2px; width: 16px; height: 16px; border-radius: 50%; background: ${humeur === 'alerte' ? '#F39C12' : '#2ECC71'}; border: 2px solid #061B3D; }
          @keyframes ucan-appel { 0%, 100% { box-shadow: 0 6px 18px rgba(0,0,0,.5), 0 0 0 0 rgba(0,209,214,.55); } 50% { box-shadow: 0 6px 18px rgba(0,0,0,.5), 0 0 0 10px rgba(0,209,214,0); } }
          .fab.appel { animation: ucan-appel 2.4s ease-in-out infinite; }
          .fab.glisse { cursor: grabbing; }
          .panneau { width: min(360px, calc(100vw - 32px)); max-height: calc(100vh - ${ouvrirDessous ? (window.innerHeight || 800) - bas + 30 : bas + 110}px); overflow: auto; box-sizing: border-box; border: 1px solid var(--uc-panel-border); border-radius: 14px; background: var(--uc-panel-bg); box-shadow: 0 10px 30px rgba(0,0,0,.55); }
          .tete { display: flex; align-items: center; gap: 10px; padding: 8px 8px 8px 14px; background: var(--uc-title-bg); border-bottom: 2px solid var(--uc-tab); border-radius: 14px 14px 0 0; }
          .tete .av { width: 30px; height: 41px; }
          .tete .av svg { width: 100%; height: 100%; display: block; }
          .tete h2 { margin: 0; font: 400 19px var(--uc-font); flex: 1; }
          .replacer { min-height: 36px; padding: 0 10px; border: 1px solid var(--uc-tab-border); border-radius: 18px; background: transparent; color: #9CC9F5; font: 400 14px var(--uc-font); cursor: pointer; }
          .parler { width: 44px; height: 44px; display: flex; align-items: center; justify-content: center; border: 1px solid var(--uc-tab-border); border-radius: 22px; background: transparent; color: var(--uc-tab); cursor: pointer; --mdc-icon-size: 22px; }
          .fermer { width: 44px; height: 44px; border: 0; background: transparent; color: var(--uc-text); cursor: pointer; border-radius: 22px; }
          .etsi { margin: 0 14px 14px; display: flex; flex-direction: column; gap: 8px; }
          .etsi .msg { margin: 4px 0 0; }
          .etsi ul { margin: 0; padding-left: 18px; }
          .msg { margin: 14px; padding: 14px 16px; border: 1px solid var(--uc-card-border); border-radius: 4px 14px 14px 14px; background: var(--uc-card-bg); display: flex; flex-direction: column; gap: 8px; }
          ${cssBulle}
        </style>
        ${this._ouvert ? `<section class="panneau" role="dialog" aria-label="Ucan">
          <div class="tete"><div class="av">${ucUcanSvg(humeur, soc)}</div><h2>Ucan</h2>
            ${this._deplace ? `<button type="button" class="replacer">${esc(ucT(this._hass, 'replacer'))}</button>` : ''}
            ${c.parler ? `<button type="button" class="parler" aria-label="${esc(ucT(this._hass, 'ucan_parler'))}" title="${esc(ucT(this._hass, 'ucan_parler'))}"><ha-icon icon="mdi:microphone-message"></ha-icon></button>` : ''}
            <button type="button" class="fermer" aria-label="${esc(ucT(this._hass, 'fermer'))}"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg></button></div>
          <div class="msg">${this._corps(conseil, alertes)}</div>${this._etsiHtml()}</section>` : ''}
        <button type="button" class="fab uc-tap${attente && !this._ouvert && !UC_REDUCED && !UC_LIGHT ? ' appel' : ''}" aria-label="${label}" aria-expanded="${this._ouvert ? 'true' : 'false'}">
          ${ucUcanSvg(humeur, soc).replace('viewBox="0 0 220 300"', 'viewBox="30 4 160 118"')}${attente && !this._ouvert ? '<span class="pastille" aria-hidden="true"></span>' : ''}
        </button>`;
      this._glisser(r.querySelector('.fab'));
      const rp = r.querySelector('.replacer');
      if (rp) rp.addEventListener('click', () => {
        this._deplace = null;
        try { window.localStorage.removeItem(UC_UCAN_POS); } catch (e) { /* stockage indisponible */ }
        this._render();
      });
      const f = r.querySelector('.fermer');
      if (f) f.addEventListener('click', () => { this._ouvert = false; this._render(); });
      const pa = r.querySelector('.parler');
      if (pa) pa.addEventListener('click', () => { this._ouvert = false; this._render(); ucAssist(this, c.parler, this._hass); });
      this._boutons(r);
      return;
    }
    this.shadowRoot.innerHTML = `
      <style>${UC_BASE_CSS}
        :host { display: block; }
        .w { display: flex; flex-wrap: wrap; gap: 12px 16px; align-items: flex-start; }
        .av { flex: 0 0 auto; width: ${c.compact ? 64 : 150}px; height: ${c.compact ? 87 : 204}px; }
        .av svg { width: 100%; height: 100%; display: block; }
        .b { flex: 1 1 230px; min-width: 0; padding: 14px 18px; border: 1px solid var(--uc-card-border); border-radius: 4px 14px 14px 14px; background: var(--uc-card-bg); box-shadow: var(--uc-card-shadow); display: flex; flex-direction: column; gap: 8px; }
        ${cssBulle}
        .t { font-size: ${c.compact ? 16 : 17}px; }
      </style>
      <div class="w"><div class="av">${ucUcanSvg(humeur, soc)}</div><div class="b">${this._corps(conseil, alertes)}</div></div>`;
    this._boutons(this.shadowRoot);
  }
}

/* ------------------------------------------------------------------ véhicule électrique (0.7.0) */

/*
 * custom:ucaness-vehicle-card : la voiture de la maison (Options UCANESS > « Configurer votre véhicule »).
 * Silhouette dessinée (citadine, compacte, berline, SUV, grand SUV, utilitaire) à la couleur choisie, ou photo de la voiture
 * détourée dans ce navigateur ; état de charge et objectif ; plan de recharge (calcul seul, rien n'est
 * envoyé à la borne).
 * Options : entity (sensor.ucaness_vehicule), charger_entity (état de la borne, facultatif), title.
 *
 * Photo : le détourage se fait dans le navigateur, la photo n'est envoyée nulle part ailleurs que dans
 * Home Assistant (/api/image/upload). Avec le modèle u2netp (Apache-2.0) et onnxruntime-web (MIT)
 * installés dans www/ucaness/detourage/ (tools/vehicules/installer_detourage.sh), le fond est retiré
 * automatiquement ; sinon, détourage simple d'un fond uni, avec une tolérance réglable.
 */

/* Gabarits dessinés de profil, avant à gauche, sol à y = 140 (viewBox 400 × 160).
 * body : carrosserie avec les passages de roue ; glass : vitres ; door : lignes d'ouvrants ;
 * wheels : centres x, r : rayon du pneu, wy : hauteur du centre ; lights : phare avant, feu arrière. */
const UC_GABARITS = {
  citadine: {
    body: 'M48,124 L48,98 Q50,85 66,81 L124,72 Q150,44 182,40 L286,38 Q314,40 328,62 L342,82 Q350,92 350,104 L350,124 L323,124 A31,31 0 0 0 261,124 L141,124 A31,31 0 0 0 79,124 Z',
    glass: ['M132,74 Q154,50 182,46 L236,46 L236,75 Z', 'M242,75 L242,46 L286,45 Q308,47 320,66 L324,75 Z'],
    door: 'M128,77 L130,121 M239,47 L239,121 M330,78 L332,121',
    handles: [[214, 84], [304, 84]], mirror: [134, 70], wheels: [110, 292], r: 25, wy: 120,
    head: 'M52,90 Q58,84 76,82 L80,87 Q64,91 52,95 Z', tail: 'M342,78 L349,88 L349,98 L342,95 Z', sill: [141, 261, 112],
  },
  berline: {
    body: 'M26,124 L26,97 Q28,86 46,82 L118,71 Q150,42 192,37 L262,37 Q302,40 324,66 L360,71 Q372,75 372,92 L372,124 L333,124 A31,31 0 0 0 271,124 L133,124 A31,31 0 0 0 71,124 Z',
    glass: ['M128,73 Q154,49 192,44 L244,44 L244,73 Z', 'M250,73 L250,44 L262,44 Q294,47 314,70 L316,73 Z'],
    door: 'M122,76 L124,121 M247,45 L247,121 M318,74 L322,121',
    handles: [[222, 82], [296, 82]], mirror: [128, 68], wheels: [102, 302], r: 25, wy: 120,
    head: 'M30,90 Q38,84 58,81 L62,86 Q44,90 30,94 Z', tail: 'M362,72 L371,78 L371,88 L360,84 Z', sill: [133, 271, 112],
  },
  compacte: {
    body: 'M36,124 L36,98 Q38,86 54,82 L112,74 Q140,44 174,40 L294,38 Q322,40 338,62 L354,84 Q362,94 362,106 L362,124 L333,124 A31,31 0 0 0 271,124 L131,124 A31,31 0 0 0 69,124 Z',
    glass: ['M122,76 Q146,50 176,46 L238,46 L238,76 Z', 'M244,76 L244,46 L294,45 Q318,47 332,68 L336,76 Z'],
    door: 'M118,79 L120,121 M241,47 L241,121 M342,80 L344,121',
    handles: [[220, 86], [318, 86]], mirror: [124, 72], wheels: [100, 302], r: 25, wy: 120,
    head: 'M40,92 Q48,86 66,83 L70,88 Q52,92 40,96 Z', tail: 'M354,82 L361,92 L361,102 L354,99 Z', sill: [131, 271, 112],
  },
  suv: {
    body: 'M32,124 L32,86 Q34,73 52,69 L110,62 Q134,32 168,28 L318,28 Q340,30 352,50 L362,64 Q368,72 368,88 L368,124 L332,124 A35,35 0 0 0 262,124 L140,124 A35,35 0 0 0 70,124 Z',
    glass: ['M120,64 Q140,38 168,34 L228,34 L228,64 Z', 'M234,64 L234,34 L314,34 Q334,36 344,54 L348,64 Z'],
    door: 'M116,67 L118,121 M231,35 L231,121 M350,66 L354,121',
    handles: [[208, 74], [300, 74]], mirror: [122, 60], wheels: [105, 297], r: 28, wy: 120,
    head: 'M36,80 Q44,72 66,69 L70,75 Q50,79 36,84 Z', tail: 'M360,58 L367,68 L367,80 L359,76 Z', sill: [140, 262, 110],
    rails: 'M172,23 L314,23 M180,23 L180,28 M306,23 L306,28', cladding: true,
  },
  grand_suv: {
    body: 'M18,124 L18,84 Q20,70 40,66 L100,58 Q122,26 156,22 L340,22 Q360,24 368,42 L376,60 Q382,70 382,88 L382,124 L350,124 A36,36 0 0 0 278,124 L130,124 A36,36 0 0 0 58,124 Z',
    glass: ['M110,60 Q130,32 156,28 L216,28 L216,60 Z', 'M222,60 L222,28 L296,28 L296,60 Z', 'M302,60 L302,28 L338,28 Q356,30 364,48 L368,60 Z'],
    door: 'M106,63 L108,121 M219,29 L219,121 M299,29 L299,112 M370,62 L374,121',
    handles: [[200, 70], [284, 70]], mirror: [112, 56], wheels: [94, 314], r: 28, wy: 120,
    head: 'M22,78 Q30,70 52,67 L56,73 Q36,77 22,82 Z', tail: 'M374,54 L381,64 L381,78 L373,74 Z', sill: [130, 278, 108],
    rails: 'M160,18 L336,18 M168,18 L168,22 M328,18 L328,22', cladding: true,
  },
  utilitaire: {
    body: 'M24,124 L24,89 Q26,76 44,72 L84,66 Q102,34 128,26 L362,23 Q376,23 376,36 L376,124 L346,124 A33,33 0 0 0 280,124 L125,124 A33,33 0 0 0 59,124 Z',
    glass: ['M92,66 Q108,40 128,32 L154,31 L154,66 Z'],
    door: 'M88,69 L90,121 M158,30 L158,121 M262,24 L262,121 M160,66 L260,66',
    handles: [[146, 76], [250, 76]], mirror: [92, 62], wheels: [92, 313], r: 26, wy: 120,
    head: 'M28,82 Q36,75 56,72 L60,78 Q42,82 28,86 Z', tail: 'M368,40 L375,40 L375,72 L368,72 Z', sill: [125, 280, 112],
  },
};

/** Couleur « #rrggbb » mélangée avec du blanc (t > 0) ou du noir (t < 0). */
function ucMix(hex, t) {
  const m = /^#?([0-9a-f]{6})$/i.exec(String(hex || '')) ? String(hex).replace('#', '') : '4a90d9';
  const c = [0, 2, 4].map((i) => parseInt(m.slice(i, i + 2), 16));
  const o = t >= 0 ? 255 : 0, k = Math.abs(t);
  return '#' + c.map((v) => Math.round(v + (o - v) * k).toString(16).padStart(2, '0')).join('');
}

/** Silhouette de profil en volume (dégradés, reflets, ombre portée), avant à gauche. */
function ucCarSvg(gabarit, couleur, label) {
  const g = UC_GABARITS[gabarit] || UC_GABARITS.citadine;
  const base = /^#[0-9a-f]{6}$/i.test(couleur || '') ? couleur : '#4a90d9';
  const id = 'uccar' + Math.random().toString(36).slice(2, 8);
  const sombre = ucMix(base, -0.6);
  const rayons = [0, 72, 144, 216, 288];
  const roue = (x) => `
    <g transform="translate(${x} ${g.wy})">
      <circle r="${g.r}" fill="#0B0F17"/>
      <circle r="${g.r - 1.5}" fill="none" stroke="#1E2633" stroke-width="2"/>
      <circle r="${(g.r * 0.66).toFixed(1)}" fill="url(#${id}j)"/>
      ${rayons.map((a) => `<rect x="-2.2" y="${(-g.r * 0.64).toFixed(1)}" width="4.4" height="${(g.r * 0.5).toFixed(1)}" rx="2" fill="#1B2433" opacity=".55" transform="rotate(${a})"/>`).join('')}
      <circle r="${(g.r * 0.2).toFixed(1)}" fill="#C9D3E0" stroke="#5E6B7E"/>
    </g>`;
  return `<svg viewBox="0 0 400 160" role="img" aria-label="${esc(label || '')}">
    <defs>
      <linearGradient id="${id}b" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stop-color="${ucMix(base, 0.5)}"/><stop offset=".3" stop-color="${ucMix(base, 0.12)}"/>
        <stop offset=".62" stop-color="${base}"/><stop offset="1" stop-color="${ucMix(base, -0.5)}"/>
      </linearGradient>
      <linearGradient id="${id}h" x1="0" y1="0" x2="1" y2="0">
        <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".35" stop-color="#fff" stop-opacity=".28"/>
        <stop offset=".6" stop-color="#fff" stop-opacity=".06"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
      </linearGradient>
      <linearGradient id="${id}g" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stop-color="#5D8FC4"/><stop offset=".45" stop-color="#18406E"/><stop offset="1" stop-color="#0A1F3D"/>
      </linearGradient>
      <radialGradient id="${id}j" cx=".4" cy=".35"><stop offset="0" stop-color="#F2F6FB"/><stop offset=".7" stop-color="#9AA8BA"/><stop offset="1" stop-color="#55637A"/></radialGradient>
      <radialGradient id="${id}s"><stop offset="0" stop-color="#000" stop-opacity=".65"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>
      <radialGradient id="${id}c"><stop offset="0" stop-color="#00D1D6" stop-opacity=".35"/><stop offset="1" stop-color="#00D1D6" stop-opacity="0"/></radialGradient>
      <clipPath id="${id}k"><path d="${g.body}"/></clipPath>
    </defs>
    <ellipse cx="200" cy="146" rx="190" ry="11" fill="url(#${id}c)"/>
    <ellipse cx="200" cy="144" rx="168" ry="6" fill="url(#${id}s)"/>
    ${g.wheels.map((x) => `<circle cx="${x}" cy="${g.wy}" r="${g.r + 6}" fill="#05080F"/>`).join('')}
    <path d="${g.body}" fill="url(#${id}b)"/>
    <g clip-path="url(#${id}k)">
      <rect x="0" y="0" width="400" height="80" fill="url(#${id}h)"/>
      <rect x="0" y="${g.sill[2]}" width="400" height="20" fill="${sombre}" opacity=".55"/>
    </g>
    <path d="${g.body}" fill="none" stroke="${sombre}" stroke-width="1.4" stroke-linejoin="round"/>
    ${g.rails ? `<path d="${g.rails}" stroke="#2A2F38" stroke-width="3.5" stroke-linecap="round"/>` : ''}
    ${g.glass.map((d) => `<path d="${d}" fill="url(#${id}g)" stroke="#0A1626" stroke-width="1.2"/>`).join('')}
    ${g.glass.map((d) => `<path d="${d}" fill="#fff" opacity=".08" clip-path="url(#${id}k)"/>`).join('')}
    <path d="${g.door}" fill="none" stroke="${sombre}" stroke-width="1.1" opacity=".8"/>
    ${g.handles.map(([x, y]) => `<rect x="${x - 7}" y="${y}" width="14" height="3.4" rx="1.7" fill="${ucMix(base, -0.35)}"/>`).join('')}
    <path d="M${g.mirror[0]},${g.mirror[1]} q-8,-1 -10,6 q6,2 12,1 z" fill="${ucMix(base, -0.25)}" stroke="${sombre}" stroke-width=".8"/>
    <path d="${g.head}" fill="#E8FBFF" stroke="#7FF3F5" stroke-width="1"/>
    <path d="${g.tail}" fill="#D8322C" stroke="#7A1010" stroke-width=".8"/>
    ${g.cladding ? g.wheels.map((x) => `<path d="M${x - g.r - 7},${g.wy - 3} A${g.r + 7},${g.r + 7} 0 0 1 ${x + g.r + 7},${g.wy - 3}" fill="none" stroke="#1F242C" stroke-width="5"/>`).join('') : ''}
    ${g.wheels.map(roue).join('')}
  </svg>`;
}

/* -------- détourage de la photo (dans le navigateur) */

let UC_DETOURAGE = null;

/** Modèle u2netp servi par Home Assistant (www/ucaness/detourage/), ou null s'il n'est pas installé. */
async function ucModeleDetourage() {
  if (UC_DETOURAGE !== null) return UC_DETOURAGE;
  try {
    const base = UC_BASE + 'detourage/';
    const ort = await import(base + 'ort.wasm.min.mjs');
    ort.env.wasm.wasmPaths = base;
    ort.env.wasm.numThreads = 1;          // Home Assistant n'isole pas la page : pas de fils d'exécution
    const session = await ort.InferenceSession.create(base + 'u2netp.onnx', { executionProviders: ['wasm'] });
    UC_DETOURAGE = { ort, session };
  } catch (e) {
    console.info('UCANESS : modèle de détourage absent, détourage simple', e);
    UC_DETOURAGE = false;
  }
  return UC_DETOURAGE;
}

function ucCanvas(w, h) {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  return c;
}

/** Image chargée, ramenée à `max` px au plus, dans un canevas. */
function ucImageCanvas(img, max) {
  const k = Math.min(1, max / Math.max(img.naturalWidth || img.width, img.naturalHeight || img.height));
  const c = ucCanvas(Math.round((img.naturalWidth || img.width) * k), Math.round((img.naturalHeight || img.height) * k));
  c.getContext('2d').drawImage(img, 0, 0, c.width, c.height);
  return c;
}

/** Masque u2netp (320 × 320, 0 à 255) : prétraitement de rembg (division par le maximum, moyenne et écart ImageNet). */
async function ucMasqueModele(src, modele) {
  const S = 320;
  const c = ucCanvas(S, S);
  const x = c.getContext('2d');
  x.drawImage(src, 0, 0, S, S);
  const px = x.getImageData(0, 0, S, S).data;
  let max = 1;
  for (let i = 0; i < px.length; i += 4) max = Math.max(max, px[i], px[i + 1], px[i + 2]);
  const mean = [0.485, 0.456, 0.406], std = [0.229, 0.224, 0.225];
  const t = new Float32Array(3 * S * S);
  for (let p = 0; p < S * S; p++) for (let k = 0; k < 3; k++) t[k * S * S + p] = (px[p * 4 + k] / max - mean[k]) / std[k];
  const { ort, session } = modele;
  const sortie = await session.run({ [session.inputNames[0]]: new ort.Tensor('float32', t, [1, 3, S, S]) });
  const d = sortie[session.outputNames[0]].data;
  let lo = Infinity, hi = -Infinity;
  for (const v of d) { if (v < lo) lo = v; if (v > hi) hi = v; }
  const m = ucCanvas(S, S);
  const mx = m.getContext('2d');
  const out = mx.createImageData(S, S);
  for (let p = 0; p < S * S; p++) { out.data[p * 4 + 3] = Math.round(255 * (d[p] - lo) / ((hi - lo) || 1)); }
  mx.putImageData(out, 0, 0);
  return m;
}

/** Détourage simple : le fond uni qui touche les bords est retiré (remplissage depuis les bords). */
function ucMasqueFondUni(src, tolerance) {
  const w = src.width, h = src.height;
  const px = src.getContext('2d').getImageData(0, 0, w, h).data;
  const alpha = new Uint8ClampedArray(w * h).fill(255);
  const ref = new Int32Array(w * h).fill(-1);
  const pile = [];
  const tol2 = tolerance * tolerance * 3;
  const pousse = (p, r) => { if (ref[p] === -1) { ref[p] = r; pile.push(p); } };
  for (let x = 0; x < w; x++) { pousse(x, x); pousse((h - 1) * w + x, (h - 1) * w + x); }
  for (let y = 0; y < h; y++) { pousse(y * w, y * w); pousse(y * w + w - 1, y * w + w - 1); }
  while (pile.length) {
    const p = pile.pop(), r = ref[p];
    const dr = px[p * 4] - px[r * 4], dg = px[p * 4 + 1] - px[r * 4 + 1], db = px[p * 4 + 2] - px[r * 4 + 2];
    if (dr * dr + dg * dg + db * db > tol2) continue;
    alpha[p] = 0;
    const x = p % w;
    if (x > 0) pousse(p - 1, r);
    if (x < w - 1) pousse(p + 1, r);
    if (p >= w) pousse(p - w, r);
    if (p < w * (h - 1)) pousse(p + w, r);
  }
  const m = ucCanvas(w, h);
  const mx = m.getContext('2d');
  const out = mx.createImageData(w, h);
  for (let p = 0; p < w * h; p++) out.data[p * 4 + 3] = alpha[p];
  mx.putImageData(out, 0, 0);
  return m;
}

/** Applique le masque, recadre sur la voiture (marge 3 %) et rend un canevas transparent. */
function ucAppliquerMasque(src, masque) {
  const w = src.width, h = src.height;
  const c = ucCanvas(w, h);
  const x = c.getContext('2d');
  x.drawImage(src, 0, 0);
  x.globalCompositeOperation = 'destination-in';
  x.imageSmoothingEnabled = true;
  x.drawImage(masque, 0, 0, w, h);
  const a = x.getImageData(0, 0, w, h).data;
  let x0 = w, y0 = h, x1 = -1, y1 = -1;
  for (let y = 0; y < h; y++) for (let xx = 0; xx < w; xx++) {
    if (a[(y * w + xx) * 4 + 3] > 24) { if (xx < x0) x0 = xx; if (xx > x1) x1 = xx; if (y < y0) y0 = y; if (y > y1) y1 = y; }
  }
  if (x1 < 0) return c;
  const mg = Math.round(0.03 * Math.max(x1 - x0, y1 - y0));
  x0 = Math.max(0, x0 - mg); y0 = Math.max(0, y0 - mg); x1 = Math.min(w - 1, x1 + mg); y1 = Math.min(h - 1, y1 + mg);
  const r = ucCanvas(x1 - x0 + 1, y1 - y0 + 1);
  r.getContext('2d').drawImage(c, x0, y0, r.width, r.height, 0, 0, r.width, r.height);
  return r;
}

/* Vue véhicule (lot 4) : niveau de gestion, stratégie recommandée avec ses seuils et sa justification
 * (sensor.ucan_recharge_recommandee, calcul seul), recharge immédiate par dérogation de 2, 4 ou 10 h
 * (service ucaness.deroger, charge « recharge_vehicule »). Tant que la recharge est en simulation, la carte le dit. */
function ucVehiculePilotage(hass, c, duree) {
  const reco = hass.states[c.recommandation || 'sensor.ucan_recharge_recommandee'];
  const sim = hass.states[c.recharge || 'sensor.ucan_recharge_simulee'];
  const active = !!(sim && sim.state !== 'unavailable');
  const ra = (reco && reco.state !== 'unavailable' && reco.attributes) || null;
  const sa = (active && sim.attributes) || {};
  const co = (ra && ra.codes) || {};
  const kw = (w) => ucNumber(hass, (Number(w) || 0) / 1000, 1);
  let niveau, niveauTxt, cls;
  if (active) {
    niveau = ucT(hass, 'veh_niv_simulation'); cls = 'sim';
    niveauTxt = ucT(hass, 'veh_niv_simulation_txt', { j: Math.min(7, Math.floor(Number(sa.jours_de_simulation) || 0) + 1), n: 7 });
  } else if (ra && ra.strategie && ra.strategie !== 'observer') {
    niveau = ucT(hass, 'veh_niv_non'); cls = 'non'; niveauTxt = ucT(hass, 'veh_niv_non_txt');
  } else {
    niveau = ucT(hass, 'veh_niv_observation'); cls = 'obs'; niveauTxt = ucT(hass, 'veh_niv_observation_txt');
  }
  const seuils = [];
  if (ra) {
    if (ra.seuil_demarrage_w) seuils.push(ucT(hass, 'veh_seuil_demarrage', { v: kw(ra.seuil_demarrage_w) }));
    if (ra.puissance_max_w) seuils.push(ucT(hass, 'veh_seuil_max', { v: kw(ra.puissance_max_w) }));
    if (ra.strategie !== 'observer' && ra.cible_pct) seuils.push(ra.depart
      ? ucT(hass, 'veh_seuil_cible_depart', { v: ucNumber(hass, ra.cible_pct, 0), h: ra.depart })
      : ucT(hass, 'veh_seuil_cible', { v: ucNumber(hass, ra.cible_pct, 0) }));
    if (ra.besoin_kwh_j) seuils.push(ucT(hass, 'veh_seuil_besoin', { v: ucNumber(hass, ra.besoin_kwh_j, 1) }));
    if (ra.couverture_solaire !== null && ra.couverture_solaire !== undefined)
      seuils.push(ucT(hass, 'veh_seuil_soleil', { v: ucNumber(hass, Math.round(ra.couverture_solaire * 100), 0) }));
    if (ra.gain_euros_an) seuils.push(ucT(hass, 'veh_gain', { bas: ucNumber(hass, ra.gain_euros_an.bas, 0), haut: ucNumber(hass, ra.gain_euros_an.haut, 0) }));
  }
  const liste = (brut, codes) => (brut || []).map((x, i) => ucTexte(hass, (codes || [])[i], x)).filter(Boolean);
  const motifs = ra ? liste(ra.motifs, co.motifs) : [];
  const hypotheses = ra ? liste(ra.hypotheses, co.hypotheses) : [];
  const alternatives = ra ? (ra.alternatives || []).map((x, i) => {
    const k = (co.alternatives || [])[i] || {};
    return { titre: ucTexte(hass, k.titre, x.titre), pour: ucTexte(hass, k.pour, x.pour), contre: ucTexte(hass, k.contre, x.contre) };
  }) : [];
  const pourquoi = motifs.length || hypotheses.length || alternatives.length ? `<details class="why"><summary>${esc(ucT(hass, 'veh_pourquoi'))}</summary>
      ${motifs.length ? `<ul>${motifs.map((m) => `<li>${esc(m)}</li>`).join('')}</ul>` : ''}
      ${hypotheses.length ? `<div class="t3">${esc(ucT(hass, 'veh_hypotheses'))}</div><ul class="muted">${hypotheses.map((m) => `<li>${esc(m)}</li>`).join('')}</ul>` : ''}
      ${alternatives.length ? `<div class="t3">${esc(ucT(hass, 'veh_alternatives'))}</div><ul class="alt">${alternatives.map((x) =>
        `<li><b>${esc(x.titre)}</b><span class="plus">+ ${esc(x.pour)}</span><span class="moins">− ${esc(x.contre)}</span></li>`).join('')}</ul>` : ''}
    </details>` : '';
  let immediate = '';
  if (active) {
    const decision = ucTexte(hass, sa.motif_code, sa.motif);
    const derog = sa.derogation === 'recharge' ? 'marche' : sa.derogation === 'arret' ? 'arret' : null;
    immediate = `<div class="imm"><div class="t3">${esc(ucT(hass, 'veh_immediate'))}</div>
      ${decision ? `<div class="muted">${esc(ucT(hass, 'veh_decision', { m: decision }))}</div>` : ''}
      ${derog ? `<div class="dg">${esc(ucT(hass, derog === 'marche' ? 'cmd_derogation_marche' : 'cmd_derogation_arret', { reste: ucReste(hass, sa.derogation_fin) }))}
          <button type="button" class="uc-key btn ghost" data-etat="lever">${esc(ucT(hass, 'cmd_lever'))}</button></div>`
        : `<div class="ac"><span class="du" role="group" aria-label="${esc(ucT(hass, 'cmd_duree'))}">${[2, 4, 10].map((n) =>
            `<button type="button" class="ch${n === duree ? ' on' : ''}" aria-pressed="${n === duree}" data-duree="${n}">${esc(ucT(hass, 'cmd_heures', { n }))}</button>`).join('')}</span>
          <button type="button" class="uc-key btn" data-etat="marche">${esc(ucT(hass, 'cmd_recharger'))}</button>
          <button type="button" class="uc-key btn ghost" data-etat="arret">${esc(ucT(hass, 'cmd_suspendre'))}</button></div>`}
      <p class="sim">${esc(ucT(hass, 'veh_immediate_sim'))}</p></div>`;
  }
  return `<div class="pil">
      <div class="ph"><span class="t2">${esc(ucT(hass, 'veh_pilotage'))}</span><span class="niv ${cls}">${esc(niveau)}</span></div>
      <p class="muted">${esc(niveauTxt)}</p>
      ${active ? '' : `<button type="button" class="uc-key btn" id="activer">${esc(ucT(hass, 'cmd_activer'))}</button>`}
      ${ra ? `<div class="st">${esc(ucTexte(hass, co.titre, ra.titre))}</div>${ra.resume ? `<p>${esc(ucTexte(hass, co.resume, ra.resume))}</p>` : ''}` : ''}
      ${seuils.length ? `<ul class="seuils">${seuils.map((x) => `<li>${esc(x)}</li>`).join('')}</ul>` : ''}
      ${pourquoi}${immediate}
    </div>`;
}

/* Images de silhouette introuvables (404) : on garde le dessin pour cette page, sans redemander. */
const UC_SILHOUETTES_ABSENTES = new Set();

class UcanessVehicleCard extends HTMLElement {
  setConfig(config) {
    this._config = Object.assign({ entity: 'sensor.ucaness_vehicule' }, config || {});
    this._ucSeen = null;
    if (!this.shadowRoot) {
      this.attachShadow({ mode: 'open' });
      this.shadowRoot.innerHTML = `<style>${UC_BASE_CSS}${UC_VEHICLE_CSS}</style><div id="main"></div><div id="dlg"></div>`;
    }
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    const c = this._config;
    if (ucChanged(this, hass, [c.entity, c.charger_entity, c.pilotage === false ? null : (c.recommandation || 'sensor.ucan_recharge_recommandee'),
      c.pilotage === false ? null : (c.recharge || 'sensor.ucan_recharge_simulee')].filter(Boolean))) this._render();
  }

  connectedCallback() {
    this._minuterie = setInterval(() => this._render(), 30000);   // compte à rebours de la recharge immédiate
  }

  disconnectedCallback() {
    clearInterval(this._minuterie);
  }

  async _deroger(etat) {
    const data = etat === 'lever' ? { charge: 'recharge_vehicule', etat } : { charge: 'recharge_vehicule', etat, heures: this._duree || 2 };
    try {
      await this._hass.callService('ucaness', 'deroger', data);
      this._erreurDerog = null;
    } catch (err) {
      this._erreurDerog = ucT(this._hass, 'cmd_erreur', { message: (err && err.message) || String(err) });
      this._render();
    }
  }

  getCardSize() { return 5; }

  _render() {
    if (!this.shadowRoot || !this._config) return;
    const hass = this._hass || { states: {} };
    const c = this._config;
    const st = hass.states[c.entity];
    const main = this.shadowRoot.getElementById('main');
    if (!st || st.state === 'unavailable') {
      main.innerHTML = `<div class="box"><div class="t">${esc(c.title || ucT(hass, 'veh_titre'))}</div><p class="muted">${esc(ucT(hass, 'veh_absent'))}</p></div>`;
      return;
    }
    const a = st.attributes || {};
    const soc = ucNum(hass, c.entity);
    const cible = Number(a.soc_cible) || 80;
    const brut = c.charger_entity && hass.states[c.charger_entity] ? hass.states[c.charger_entity].state : null;
    const charge = brut === 'charging';
    const BN = { charging: 'en_charge', ready: 'libre', paused: 'en_pause', scheduled: 'programmee', disconnected: 'hors_ligne', error: 'en_defaut', unavailable: 'indisponible' };
    const borne = brut === null ? null : BN[brut] ? ucT(hass, 'borne_' + BN[brut]) : brut;
    const kw = Math.min(Number(a.ac_kw) || 0, Number(a.puissance_borne_kw) || 0);
    const nom = a.nom || ucT(hass, 'veh_titre');
    // Silhouette : image du gabarit déposée dans Home Assistant (www/ucaness/vehicules/<gabarit>.png), sinon dessin.
    const gab = UC_GABARITS[a.gabarit] ? a.gabarit : 'citadine';
    const silhouette = c.silhouettes === false ? null : `${c.silhouettes_dossier || '/local/ucaness/vehicules'}/${gab}.png`;
    const visuel = a.image
      ? `<img class="photo" src="${esc(a.image)}" alt="${esc(nom)}">`
      : silhouette && !UC_SILHOUETTES_ABSENTES.has(silhouette)
        ? `<img class="photo gab" src="${esc(silhouette)}" alt="${esc(nom)}">`
        : ucCarSvg(a.gabarit, a.couleur, nom);
    main.innerHTML = `
      <div class="box">
        <div class="head"><span class="t">${esc(c.title || nom)}</span>${borne ? `<span class="chip${charge ? ' on' : ''}">${esc(ucT(hass, 'borne'))} · ${esc(borne)}</span>` : ''}</div>
        <div class="car${charge ? ' charging' : ''}">${visuel}</div>
        <div class="soc">
          <div class="bar"><i style="width:${soc === null ? 0 : Math.max(0, Math.min(100, soc))}%"></i><b style="left:${cible}%"></b></div>
          <div class="row"><span class="v">${soc === null ? esc(ucT(hass, 'veh_soc_inconnu')) : esc(ucNumber(hass, Math.round(soc), 0)) + ' %'}</span><span class="muted">${esc(ucT(hass, 'veh_cible', { v: ucNumber(hass, cible, 0) }))}</span></div>
          <div class="row muted"><span>${esc(ucT(hass, 'veh_batterie', { v: ucNumber(hass, Number(a.capacite_kwh) || 0, 1) }))}</span><span>${esc(ucT(hass, 'veh_recharge', { v: ucNumber(hass, kw, 1) }))}</span></div>
        </div>
        ${c.pilotage === false ? '' : ucVehiculePilotage(hass, c, this._duree || 2)}
        ${this._erreurDerog ? `<p class="err">${esc(this._erreurDerog)}</p>` : ''}
        <div class="actions">
          ${soc === null ? `<label class="saisie">${esc(ucT(hass, 'veh_saisir_soc'))} <input id="soc" type="number" min="0" max="100" step="1" inputmode="numeric"></label>` : ''}
          ${a.image ? '' : `<button type="button" class="uc-key btn photo1" id="photo">${esc(ucT(hass, 'veh_photo_ajouter'))}</button>`}
          <button type="button" class="uc-key btn" id="plan">${esc(ucT(hass, 'veh_planifier'))}</button>
          ${a.image ? `<button type="button" class="uc-key btn ghost" id="photo">${esc(ucT(hass, 'veh_photo'))}</button>` : ''}
          ${a.image ? `<button type="button" class="uc-key btn ghost" id="dessin">${esc(ucT(hass, 'veh_dessin'))}</button>` : ''}
          <input id="fichier" type="file" accept="image/*" hidden>
        </div>
        <div id="resultat">${this._planHtml || ''}</div>
      </div>`;
    const $ = (id) => main.querySelector('#' + id);
    const gabImg = main.querySelector('.car .gab');
    if (gabImg) gabImg.addEventListener('error', () => { UC_SILHOUETTES_ABSENTES.add(silhouette); this._render(); }, { once: true });
    main.querySelector('.car').addEventListener('click', () => ucMoreInfo(this, c.entity));
    $('plan').addEventListener('click', () => this._planifier());
    $('photo').addEventListener('click', () => $('fichier').click());
    $('fichier').addEventListener('change', (ev) => { const f = ev.target.files && ev.target.files[0]; ev.target.value = ''; if (f) this._ouvrirPhoto(f); });
    if ($('dessin')) $('dessin').addEventListener('click', () => this._hass.callService('ucaness', 'definir_image_vehicule', { image: '' }));
    if ($('activer')) $('activer').addEventListener('click', () => ucActiver(this._hass, 'recharge_ve'));
    main.querySelectorAll('.pil .ch').forEach((b) => b.addEventListener('click', () => { this._duree = Number(b.dataset.duree); this._render(); }));
    main.querySelectorAll('.pil [data-etat]').forEach((b) => b.addEventListener('click', () => this._deroger(b.dataset.etat)));
  }

  async _planifier() {
    const hass = this._hass;
    const data = {};
    const champ = this.shadowRoot.querySelector('#soc');
    if (champ && champ.value !== '') data.soc_actuel = Number(champ.value);
    this._planHtml = `<p class="muted">…</p>`;
    this._render();
    try {
      const r = await hass.callWS({ type: 'call_service', domain: 'ucaness', service: 'planifier_recharge_vehicule', service_data: data, return_response: true });
      this._planHtml = this._formatPlan(r.response || {});
    } catch (e) {
      this._planHtml = `<p class="err">${esc(ucT(hass, 'veh_erreur', { e: (e && e.message) || e }))}</p>`;
    }
    this._render();
  }

  _formatPlan(p) {
    const hass = this._hass;
    const lang = ucLang(hass);
    const heure = (iso) => new Date(iso).toLocaleTimeString(lang, { hour: '2-digit', minute: '2-digit' });
    const jour = (iso) => new Date(iso).toLocaleDateString(lang, { weekday: 'short' });
    let euros;
    try { euros = new Intl.NumberFormat(lang, { style: 'currency', currency: (hass.config && hass.config.currency) || 'EUR' }); } catch (e) { euros = { format: (v) => v.toFixed(2) }; }
    if (!p.energie_kwh) return `<p class="ok">${esc(ucT(hass, 'veh_rien'))}</p>`;
    const lignes = (p.plages || []).map((l) => `
      <li><span>${esc(jour(l.debut))} ${esc(heure(l.debut))}–${esc(heure(l.fin))}</span>
      <span>${esc(ucFormat(hass, l.energie_kwh, 1, 'kWh'))}</span>
      <span class="${l.tenir_batterie_maison ? 'res' : 'sol'}">${esc(ucT(hass, l.tenir_batterie_maison ? 'veh_plage_reseau' : 'veh_plage_solaire'))}</span></li>`).join('');
    return `
      <div class="plan">
        <div class="t2">${esc(ucT(hass, 'veh_plan_titre'))} · ${esc(ucT(hass, 'veh_depart', { h: jour(p.depart) + ' ' + heure(p.depart) }))}</div>
        <ul>${lignes}</ul>
        <div class="tot">${esc(ucT(hass, 'veh_plan_total', { e: ucNumber(hass, p.energie_kwh, 1), c: euros.format(p.cout_estime_eur || 0), s: p.part_solaire_pct || 0 }))}</div>
        ${p.complet ? '' : `<p class="err">${esc(ucT(hass, 'veh_plan_incomplet', { e: ucNumber(hass, p.manque_kwh, 1) }))}</p>`}
      </div>`;
  }

  /* -------- photo : détourage dans le navigateur, puis enregistrement dans Home Assistant */

  async _ouvrirPhoto(fichier) {
    const hass = this._hass;
    const dlg = this.shadowRoot.getElementById('dlg');
    const url = URL.createObjectURL(fichier);
    const img = new Image();
    try {
      await new Promise((ok, ko) => { img.onload = ok; img.onerror = ko; img.src = url; });
    } catch (e) { URL.revokeObjectURL(url); return; }
    const src = ucImageCanvas(img, 1600);
    URL.revokeObjectURL(url);
    dlg.innerHTML = `
      <div class="voile"><div class="fen" role="dialog" aria-modal="true" aria-label="${esc(ucT(hass, 'veh_photo'))}">
        <p class="muted" id="etat">${esc(ucT(hass, 'veh_detourage'))}</p>
        <div class="damier"><canvas id="apercu"></canvas></div>
        <label class="tol" hidden>${esc(ucT(hass, 'veh_tolerance'))} <input id="tol" type="range" min="4" max="80" value="28"></label>
        <div class="actions"><button type="button" class="uc-key btn" id="ok" disabled>${esc(ucT(hass, 'veh_utiliser'))}</button>
        <button type="button" class="uc-key btn ghost" id="non">${esc(ucT(hass, 'veh_annuler'))}</button></div>
      </div></div>`;
    const $ = (id) => dlg.querySelector('#' + id);
    const fermer = () => { dlg.innerHTML = ''; };
    $('non').addEventListener('click', fermer);
    let resultat = null;
    const montrer = (canvas) => {
      resultat = canvas;
      const a = $('apercu');
      if (!a) return;
      a.width = canvas.width; a.height = canvas.height;
      a.getContext('2d').drawImage(canvas, 0, 0);
      $('ok').disabled = false;
    };
    const modele = await ucModeleDetourage();
    if (!$('etat')) return;               // fenêtre fermée entre-temps
    if (modele) {
      try {
        montrer(ucAppliquerMasque(src, await ucMasqueModele(src, modele)));
        $('etat').textContent = '';
      } catch (e) {
        $('etat').textContent = ucT(hass, 'veh_erreur', { e: (e && e.message) || e });
      }
    } else {
      const petit = ucImageCanvas(src, 800);
      const refaire = () => montrer(ucAppliquerMasque(src, ucMasqueFondUni(petit, Number($('tol').value))));
      $('etat').textContent = ucT(hass, 'veh_detourage_simple');
      dlg.querySelector('.tol').hidden = false;
      $('tol').addEventListener('change', refaire);
      refaire();
    }
    $('ok').addEventListener('click', async () => {
      if (!resultat) return;
      $('ok').disabled = true;
      $('etat').textContent = ucT(hass, 'veh_envoi');
      try {
        const final = ucImageCanvas(resultat, 1024);
        const blob = await new Promise((ok) => final.toBlob(ok, 'image/png'));
        const fd = new FormData();
        fd.append('file', blob, 'vehicule.png');
        const r = await fetch('/api/image/upload', { method: 'POST', headers: { Authorization: `Bearer ${hass.auth.data.access_token}` }, body: fd });
        if (!r.ok) throw new Error(`HTTP ${r.status}`);
        const j = await r.json();
        await hass.callService('ucaness', 'definir_image_vehicule', { image: `/api/image/serve/${j.id}/original` });
        fermer();
      } catch (e) {
        $('etat').textContent = ucT(hass, 'veh_erreur', { e: (e && e.message) || e });
        $('ok').disabled = false;
      }
    });
  }
}

const UC_VEHICLE_CSS = `
  :host { display: block; }
  .box { padding: 12px; display: flex; flex-direction: column; gap: 10px; border: 1px solid var(--uc-card-border); border-radius: 14px; background: var(--uc-card-bg); box-shadow: var(--uc-card-shadow); }
  .head { display: flex; justify-content: space-between; align-items: center; gap: 8px; }
  .t { font-size: 16px; color: var(--uc-label); }
  .t2 { font-size: 14px; color: var(--uc-label); margin-bottom: 4px; }
  .chip { padding: 3px 10px; border: 1px solid var(--uc-tab-border); border-radius: 12px; font-size: 13px; color: #CFE6FF; }
  .chip.on { border-color: #00D1D6; color: #7FF3F5; }
  .muted { color: var(--uc-muted); font-size: 13px; margin: 0; }
  .car { cursor: pointer; display: flex; justify-content: center; }
  .car svg { width: min(420px, 100%); height: auto; overflow: visible; }
  .car .photo { max-width: min(360px, 100%); max-height: 170px; object-fit: contain; filter: drop-shadow(0 10px 10px rgba(0,0,0,.5)) drop-shadow(0 0 10px rgba(0,209,214,.25)); }
  .car.charging svg, .car.charging .photo { animation: ucVeh 2.4s ease-in-out infinite; }
  @keyframes ucVeh { 50% { filter: drop-shadow(0 0 12px rgba(0,209,214,.7)); } }
  .bar { position: relative; height: 10px; border-radius: 5px; background: #16365F; }
  .bar i { position: absolute; inset: 0 auto 0 0; border-radius: 5px; background: linear-gradient(90deg, #00D1D6, #7FF3F5); }
  .bar b { position: absolute; top: -4px; width: 2px; height: 18px; background: var(--uc-orange); }
  .row { display: flex; justify-content: space-between; gap: 8px; margin-top: 4px; }
  .v { font: 700 22px var(--uc-font); color: var(--uc-value); }
  .actions { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
  .btn { padding: 8px 14px; border: 1px solid #2AB7E2; border-radius: 10px; background: linear-gradient(180deg, #154B84, #0B2C55); color: #fff; font: inherit; font-size: 14px; cursor: pointer; }
  .btn.photo1 { border-color: var(--uc-orange); background: linear-gradient(180deg, #8A5A12, #5A3A0B); }
  .btn.ghost { background: transparent; border-color: var(--uc-tab-border); color: #CFE6FF; }
  .btn:disabled { opacity: .5; cursor: default; }
  .saisie { font-size: 13px; color: var(--uc-muted); }
  .saisie input { width: 64px; margin-left: 4px; padding: 5px; border-radius: 8px; border: 1px solid var(--uc-tab-border); background: #0A2546; color: #fff; font: inherit; }
  .plan ul { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 4px; }
  .plan li { display: grid; grid-template-columns: 1.6fr 1fr 1.6fr; gap: 6px; font-size: 13px; }
  .plan .sol { color: #FFD27A; }
  .plan .res { color: #9CC9F5; }
  .tot { margin-top: 6px; font-size: 14px; color: var(--uc-value); }
  .err { color: var(--uc-orange); font-size: 13px; margin: 4px 0 0; }
  .ok { color: var(--uc-green); font-size: 13px; margin: 0; }
  .voile { position: fixed; inset: 0; z-index: 9; background: rgba(3,10,22,.72); display: flex; align-items: center; justify-content: center; padding: 16px; }
  .fen { width: min(560px, 100%); max-height: 90vh; overflow: auto; display: flex; flex-direction: column; gap: 10px; padding: 14px; border: 1px solid var(--uc-card-border); border-radius: 14px; background: #0A1B36; }
  .damier { display: flex; justify-content: center; border-radius: 10px; background: repeating-conic-gradient(#1A3358 0 25%, #10243F 0 50%) 0 0 / 20px 20px; }
  .damier canvas { max-width: 100%; max-height: 50vh; }
  .tol { font-size: 13px; color: var(--uc-muted); display: flex; gap: 8px; align-items: center; }
  .tol[hidden] { display: none; }
  .pil { display: flex; flex-direction: column; gap: 6px; padding: 10px; border: 1px solid var(--uc-tab-border); border-radius: 10px; background: rgba(6, 27, 61, .55); }
  .pil p { margin: 0; font-size: 13px; color: #CFE6FF; }
  .ph { display: flex; justify-content: space-between; align-items: center; gap: 8px; }
  .niv { padding: 2px 9px; border-radius: 10px; font-size: 12px; border: 1px solid var(--uc-tab-border); color: #CFE6FF; }
  .niv.sim { border-color: #F5C542; color: #F5C542; }
  .niv.non { color: var(--uc-muted); }
  .st { font-size: 14px; color: var(--uc-value); }
  .seuils { margin: 0; padding-left: 18px; font-size: 13px; color: #CFE6FF; display: grid; gap: 2px; }
  .why summary { cursor: pointer; font-size: 13px; color: var(--uc-label); }
  .why ul { margin: 4px 0; padding-left: 18px; font-size: 13px; color: #CFE6FF; }
  .why ul.muted { color: var(--uc-muted); }
  .alt li { display: flex; flex-direction: column; }
  .alt .plus { color: #7FE3A0; } .alt .moins { color: #F5A3A3; }
  .t3 { font-size: 13px; color: var(--uc-label); margin-top: 4px; }
  .imm .ac, .imm .dg { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; margin-top: 4px; font-size: 13px; color: #CFE6FF; }
  .du { display: inline-flex; gap: 4px; }
  .du .ch { padding: 3px 8px; border: 1px solid var(--uc-tab-border); border-radius: 8px; background: none; color: #CFE6FF; font: inherit; font-size: 12px; cursor: pointer; }
  .du .ch.on { border-color: #00D1D6; color: #7FF3F5; }
  .pil .sim { font-size: 12px; color: #F5C542; }
`;

/* ------------------------------------------------------------------ cadran, glissement entre vues (0.11.0) */
/* Glissement entre vues : sur écran tactile, un geste horizontal franc (70 px au moins, nettement plus horizontal
 * que vertical, en moins de 0,6 s) ouvre la page voisine de la liste (onglets de l'en-tête, navigation du
 * téléphone). Rien sur la scène, les curseurs et les zones marquées « noswipe ». Option swipe: false pour l'arrêter. */
function ucSwipe(host, chemins) {
  if (host._ucSwipe) return;
  host._ucSwipe = true;
  let d = null;
  host.addEventListener('touchstart', (e) => {
    d = null;
    if (e.touches.length !== 1) return;
    const bloque = e.composedPath().some((el) => el.classList && (el.classList.contains('stage') || el.classList.contains('noswipe'))
      || ['INPUT', 'TEXTAREA', 'HA-SLIDER', 'HA-CONTROL-SLIDER'].includes(el.tagName));
    if (bloque) return;
    const t = e.touches[0];
    d = { x: t.clientX, y: t.clientY, t: Date.now() };
  }, { passive: true });
  host.addEventListener('touchend', (e) => {
    if (!d) return;
    const t = e.changedTouches[0];
    const dx = t.clientX - d.x, dy = t.clientY - d.y, dt = Date.now() - d.t;
    d = null;
    const voisin = ucVoisin(chemins(), window.location.pathname, dx, dy, dt);
    if (voisin) ucNavigate(voisin);
  }, { passive: true });
}

/** Page voisine pour un geste (dx, dy en px, dt en ms), ou null. Fonction pure (testée). */
function ucVoisin(chemins, ici, dx, dy, dt) {
  if (Math.abs(dx) < 70 || Math.abs(dx) < 1.5 * Math.abs(dy) || dt > 600) return null;
  const liste = (chemins || []).filter(Boolean);
  const i = liste.findIndex((p) => String(p).split('?')[0] === ici);
  if (i < 0) return null;
  const j = i + (dx < 0 ? 1 : -1);
  return j >= 0 && j < liste.length ? liste[j] : null;
}

/* custom:ucaness-trophees-card (0.13.0) : record de production et journées 100 % autonomes, calculés à l'affichage
 * depuis les statistiques horaires de Home Assistant (gardées sans limite). production (statistique d'énergie du jour,
 * par défaut sensor.uhome_production_solaire_aujourdhui), achat (énergie achetée au réseau, sensor.uhome_soutirage_reseau_total),
 * tolerance (kWh achetés tolérés en journée, 0,1), depuis (date de début, AAAA-MM-JJ ; par défaut un an). */
class UcanessTropheesCard extends HTMLElement {
  setConfig(config) {
    this._config = Object.assign({ production: 'sensor.uhome_production_solaire_aujourdhui', achat: 'sensor.uhome_soutirage_reseau_total', tolerance: 0.1 }, config || {});
    this._res = null;
    this._quand = 0;
    if (!this.shadowRoot) this.attachShadow({ mode: 'open' });
    this._render();
  }

  set hass(hass) {
    const premier = !this._hass;
    this._hass = hass;
    if (premier || Date.now() - this._quand > 3600000) this._calculer();
    else if (ucChanged(this, hass, [this._config.production])) this._render();
  }

  getCardSize() { return 2; }

  async _calculer() {
    const hass = this._hass;
    const c = this._config;
    this._quand = Date.now();
    if (!hass || typeof hass.callWS !== 'function') return;
    const depuis = c.depuis ? new Date(c.depuis) : new Date(Date.now() - 366 * 86400000);
    try {
      const r = await hass.callWS({ type: 'recorder/statistics_during_period', start_time: depuis.toISOString(), period: 'hour', statistic_ids: [c.production, c.achat], types: ['change'] }) || {};
      const conf = hass.config || {};
      this._res = ucTrophees(r[c.production], r[c.achat], Number(conf.latitude), Number(conf.longitude), Date.now(), c.tolerance);
    } catch (e) {
      this._res = { erreur: true };
    }
    this._render();
  }

  _render() {
    const hass = this._hass;
    const r = this._res;
    const date = (k) => { if (!k) return ''; const [a, m, j] = k.split('-'); return `${j}/${m}/${a}`; };
    const live = ucNum(hass, this._config.production);
    let corps;
    if (!r) corps = `<p class="o">${esc(ucT(hass, 'trophee_calcul'))}</p>`;
    else if (r.erreur) corps = `<p class="o">${esc(ucT(hass, 'trophee_indispo'))}</p>`;
    else {
      const battu = r.record && live !== null && live > r.record.kwh;
      corps = `
        <div class="t${battu ? ' or' : ''}"><ha-icon icon="mdi:trophy"></ha-icon><div><span>${esc(ucT(hass, 'trophee_record'))}</span>
          <b>${r.record ? `${esc(ucNumber(hass, r.record.kwh, 1))} kWh` : '—'}</b>
          <small>${battu ? esc(ucT(hass, 'trophee_record_battu')) : (r.record ? esc(ucT(hass, 'trophee_record_le', { date: date(r.record.date) })) : '')}</small></div></div>
        <div class="t"><ha-icon icon="mdi:trophy-award"></ha-icon><div><span>${esc(ucT(hass, 'trophee_autonomes'))}</span>
          <b>${esc(ucNumber(hass, r.autonomes, 0))}</b>
          <small>${r.derniere ? esc(ucT(hass, 'trophee_derniere', { date: date(r.derniere) })) : esc(ucT(hass, 'trophee_aucune'))}</small></div></div>`;
    }
    this.shadowRoot.innerHTML = `<style>${UC_BASE_CSS}
      :host { display: block; }
      .g { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
      .t { display: flex; gap: 8px; align-items: flex-start; padding: 8px; border: 1px solid var(--uc-card-border); border-radius: 10px; background: rgba(8,22,46,0.5); --mdc-icon-size: 22px; color: #E6ECF5; }
      .t ha-icon { color: #9CC9F5; flex: 0 0 auto; }
      .t.or { border-color: #C9A227; box-shadow: 0 0 10px rgba(255,205,60,.35); }
      .t.or ha-icon { color: #FFD86B; }
      .t span { display: block; font-size: 12px; color: var(--uc-label); }
      .t b { display: block; font: 700 20px var(--uc-font); color: #FFFFFF; }
      .t small { font-size: 12px; color: #9CC9F5; }
      .o { margin: 0; color: var(--uc-label); }
    </style><div class="g">${corps}</div>`;
  }
}

/* custom:ucaness-gauge-card : cadran à aiguille (« poste de supervision »). entity (ou attribute), name, min (0),
 * max, unit, digits, color, zones: [{ from, color }] (couleur de l'arc à partir d'une valeur). */
class UcanessGaugeCard extends HTMLElement {
  setConfig(config) {
    if (!config || !config.entity) throw new Error('ucaness-gauge-card : « entity » manquant');
    this._config = Object.assign({ min: 0, max: 100, digits: 1 }, config);
    if (!this.shadowRoot) this.attachShadow({ mode: 'open' });
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    const c = this._config;
    if (ucChanged(this, hass, [c.entity, c.max_entity].filter(Boolean))) this._render();
  }

  getCardSize() { return 3; }

  _render() {
    if (!this.shadowRoot || !this._config) return;
    const h = this._hass;
    const c = this._config;
    const st = h && h.states[c.entity];
    const brut = st ? (c.attribute ? st.attributes[c.attribute] : st.state) : null;
    const v = parseFloat(brut);
    const maxLu = c.max_entity && h && h.states[c.max_entity] ? parseFloat(h.states[c.max_entity].state) : NaN;
    const min = Number(c.min) || 0;
    const max = Number.isFinite(maxLu) && maxLu > min ? maxLu : Number(c.max);
    const f = Number.isFinite(v) && max > min ? Math.max(0, Math.min(1, (v - min) / (max - min))) : 0;
    const unit = c.unit !== undefined ? c.unit : ((st && st.attributes.unit_of_measurement) || '');
    const zones = (Array.isArray(c.zones) ? c.zones : []).slice().sort((a, b) => a.from - b.from);
    const couleur = (zones.filter((z) => Number.isFinite(v) && v >= z.from).pop() || {}).color || c.color || 'var(--uc-tab)';
    const R = 80, cx = 100, cy = 100;
    const pt = (t) => [cx - R * Math.cos(Math.PI * t), cy - R * Math.sin(Math.PI * t)];
    const arc = (t0, t1, col, w) => { const [x0, y0] = pt(t0), [x1, y1] = pt(t1); return `<path d="M${x0.toFixed(1)} ${y0.toFixed(1)} A${R} ${R} 0 0 1 ${x1.toFixed(1)} ${y1.toFixed(1)}" fill="none" stroke="${col}" stroke-width="${w}" stroke-linecap="round"/>`; };
    const graduations = Array.from({ length: 11 }, (x, i) => {
      const t = i / 10, a = Math.PI * t, r1 = R - 14, r2 = R - (i % 5 ? 19 : 24);
      return `<line x1="${(cx - r1 * Math.cos(a)).toFixed(1)}" y1="${(cy - r1 * Math.sin(a)).toFixed(1)}" x2="${(cx - r2 * Math.cos(a)).toFixed(1)}" y2="${(cy - r2 * Math.sin(a)).toFixed(1)}" stroke="#4E6C93" stroke-width="${i % 5 ? 1.2 : 2}"/>`;
    }).join('');
    const angle = -90 + 180 * f;
    this.shadowRoot.innerHTML = `<style>${UC_BASE_CSS}
        :host { display: block; }
        .g { position: relative; max-width: 260px; margin: 0 auto; }
        svg { display: block; width: 100%; height: auto; }
        .aig { transform-origin: 100px 100px; transition: transform ${UC_REDUCED || UC_LIGHT ? '0s' : '1.2s'} cubic-bezier(.3,1.3,.5,1); }
        .v { margin-top: 2px; text-align: center; font: 700 22px var(--uc-font); color: var(--uc-value); }
        .v small { font-size: 13px; color: var(--uc-muted); }
        .n { margin: 2px 0 0; text-align: center; font-size: 13px; color: var(--uc-label); }
        .b { display: flex; justify-content: space-between; padding: 0 6%; font-size: 11px; color: var(--uc-muted); }
      </style>
      <div class="g" role="meter" aria-valuemin="${min}" aria-valuemax="${max}" aria-valuenow="${Number.isFinite(v) ? v : ''}" aria-label="${esc(c.name || (st && st.attributes.friendly_name) || '')}">
        <svg viewBox="0 0 200 112">${arc(0, 1, '#16365F', 12)}${f > 0 ? arc(0, f, couleur, 12) : ''}${graduations}
          <g class="aig" style="transform: rotate(${angle.toFixed(1)}deg)"><path d="M97 100 L100 30 L103 100 Z" fill="#E6ECF5"/></g>
          <circle cx="100" cy="100" r="7" fill="#0A1B36" stroke="#E6ECF5" stroke-width="2"/></svg>
        <div class="v">${Number.isFinite(v) ? esc(ucNumber(h, v, Number(c.digits))) : '—'} <small>${esc(unit)}</small></div>
      </div>
      <div class="b"><span>${esc(ucNumber(h, min, 0))}</span><span>${esc(ucNumber(h, max, 0))}</span></div>
      ${c.name ? `<p class="n">${esc(c.name)}</p>` : ''}`;
    this.shadowRoot.querySelector('.g').addEventListener('click', () => ucMoreInfo(this, c.entity));
  }
}

/* ------------------------------------------------------------------ bilan du jour, météo 5 jours (0.10.0) */
/* Bilan de la journée d'après les compteurs du jour (kWh) : partagé par custom:ucaness-bilan-card et par le
 * résumé du soir d'Ucan. Options : production, consommation, achat (une entité ou une liste, additionnées),
 * injection, cout (€ ; sinon achat × prix), economie (€ ; sinon (consommation − achat) × prix, « estimée »), prix. */
function ucKwh(hass, id) {
  const st = id && hass && hass.states[id];
  if (!st) return null;
  const v = parseFloat(st.state);
  if (!Number.isFinite(v)) return null;
  const u = String((st.attributes || {}).unit_of_measurement || '');
  return u === 'Wh' ? v / 1000 : u === 'MWh' ? v * 1000 : v;
}

function ucBilanJour(hass, c = {}) {
  const somme = (x) => {
    const ids = Array.isArray(x) ? x : (x ? [x] : []);
    const vals = ids.map((id) => ucKwh(hass, id)).filter((v) => v !== null);
    return vals.length ? vals.reduce((a, b) => a + b, 0) : null;
  };
  const prod = somme(c.production);
  const conso = somme(c.consommation);
  const achat = somme(c.achat);
  const injection = somme(c.injection);
  const prixSt = c.prix && hass && hass.states[c.prix];
  const prix = prixSt ? parseFloat(prixSt.state) : (Number.isFinite(Number(c.prix)) ? Number(c.prix) : NaN);
  const borne = (v) => Math.max(0, Math.min(1, v));
  const autonomie = conso > 0 && achat !== null ? borne(1 - achat / conso) : null;
  const autoconso = prod > 0 && injection !== null ? borne((prod - injection) / prod) : null;
  const coutLu = somme(c.cout);
  const cout = coutLu !== null ? coutLu : (achat !== null && Number.isFinite(prix) ? achat * prix : null);
  const ecoLue = somme(c.economie);
  const economie = ecoLue !== null ? ecoLue
    : (conso !== null && achat !== null && Number.isFinite(prix) ? Math.max(0, conso - achat) * prix : null);
  return { prod, conso, achat, injection, autonomie, autoconso, cout, economie, economieEstimee: ecoLue === null && economie !== null };
}

function ucNombre(hass, v, digits) {
  return Number.isFinite(v) ? v.toLocaleString(ucLang(hass) === 'zh-Hans' ? 'zh-CN' : ucLang(hass), { minimumFractionDigits: digits, maximumFractionDigits: digits }) : '—';
}

/* custom:ucaness-bilan-card : le bilan chiffré de la journée (autonomie, soleil, maison, réseau, économie). */
class UcanessBilanCard extends HTMLElement {
  setConfig(config) {
    this._config = Object.assign({}, config || {});
    if (!this.shadowRoot) this.attachShadow({ mode: 'open' });
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    const c = this._config;
    const ids = [].concat(c.production || [], c.consommation || [], c.achat || [], c.injection || [], c.cout || [], c.economie || [], c.prix || []);
    if (ucChanged(this, hass, ids)) this._render();
  }

  getCardSize() { return 4; }

  _render() {
    if (!this.shadowRoot || !this._config) return;
    const h = this._hass;
    const c = this._config;
    const b = ucBilanJour(h, c);
    const kwh = (v) => `${ucNombre(h, v, 1)} kWh`;
    const eur = (v) => `${ucNombre(h, v, 2)} €`;
    const pct = b.autonomie === null ? null : Math.round(b.autonomie * 100);
    const tuile = (cle, val, sous, id, couleur) => `<button type="button" class="tu" data-id="${esc(Array.isArray(id) ? id[0] || '' : id || '')}">
        <span class="l">${esc(ucT(h, cle))}</span><span class="v" style="color:${couleur}">${esc(val)}</span>${sous ? `<span class="s">${esc(sous)}</span>` : ''}</button>`;
    const phrase = pct === null ? '' : ucT(h, pct >= 100 ? 'bilan_phrase_100' : 'bilan_phrase', { pct, soleil: ucNombre(h, b.prod, 1) });
    this.shadowRoot.innerHTML = `<style>${UC_BASE_CSS}
        :host { display: block; }
        .bi { display: grid; grid-template-columns: 112px 1fr; gap: 12px; align-items: center; }
        .an { position: relative; width: 112px; height: 112px; }
        .an svg { width: 100%; height: 100%; transform: rotate(-90deg); }
        .an .c { position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; }
        .an .p { font: 700 26px var(--uc-font); color: var(--uc-value); }
        .an .k { font-size: 11px; letter-spacing: .08em; text-transform: uppercase; color: var(--uc-label); }
        .gr { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; }
        .tu { display: flex; flex-direction: column; gap: 2px; padding: 6px 8px; border: 1px solid var(--uc-tab-border); border-radius: 8px;
          background: rgba(6, 27, 61, .55); color: inherit; font: inherit; text-align: left; cursor: pointer; min-height: 44px; }
        .tu .l { font-size: 12px; color: var(--uc-label); }
        .tu .v { font: 700 18px var(--uc-font); }
        .tu .s { font-size: 11px; color: var(--uc-muted); }
        .ph { margin: 8px 0 0; font-size: 14px; color: #CFE6FF; }
        @media (max-width: 360px) { .bi { grid-template-columns: 1fr; justify-items: center; } }
      </style>
      <div class="bi">
        <div class="an" role="img" aria-label="${esc(ucT(h, 'bilan_autonomie'))} ${pct === null ? '—' : pct + ' %'}">
          <svg viewBox="0 0 120 120"><circle cx="60" cy="60" r="50" fill="none" stroke="#1B2F52" stroke-width="12"/>
            <circle cx="60" cy="60" r="50" fill="none" stroke="var(--uc-green)" stroke-width="12" stroke-linecap="round"
              stroke-dasharray="${(pct || 0) * 3.1416} 400" /></svg>
          <div class="c"><span class="p">${pct === null ? '—' : pct + ' %'}</span><span class="k">${esc(ucT(h, 'bilan_autonomie'))}</span></div>
        </div>
        <div class="gr">
          ${tuile('bilan_soleil', kwh(b.prod), b.autoconso === null ? '' : ucT(h, 'bilan_utilise', { pct: Math.round(b.autoconso * 100) }), c.production, '#F5C542')}
          ${tuile('bilan_maison', kwh(b.conso), '', c.consommation, '#00FFFF')}
          ${tuile('bilan_reseau', kwh(b.achat), b.cout === null ? '' : eur(b.cout), c.achat, '#9CC9F5')}
          ${tuile('bilan_economie', eur(b.economie), b.economieEstimee ? ucT(h, 'bilan_estimee') : '', c.economie || c.prix, '#2ECC71')}
        </div>
      </div>
      ${phrase ? `<p class="ph">${esc(phrase)}</p>` : ''}`;
    this.shadowRoot.querySelectorAll('.tu').forEach((el) => el.addEventListener('click', () => {
      const id = el.dataset.id;
      if (id && this._hass && this._hass.states[id]) this.dispatchEvent(new CustomEvent('hass-more-info', { detail: { entityId: id }, bubbles: true, composed: true }));
    }));
  }
}

/* custom:ucaness-forecast-card : la météo des 5 prochains jours (entity: weather.x, jours: 5), avec, si
 * fourni, le soleil prévu chaque jour (solaire: [sensor du jour 1, du jour 2, …] en kWh). */
class UcanessForecastCard extends HTMLElement {
  setConfig(config) {
    if (!config || !config.entity) throw new Error('ucaness-forecast-card : « entity » manquant');
    this._config = Object.assign({ jours: 5 }, config);
    this._jours = null;
    if (!this.shadowRoot) this.attachShadow({ mode: 'open' });
    this._abonner();
    this._render();
  }

  set hass(hass) {
    const premier = !this._hass;
    this._hass = hass;
    if (premier) this._abonner();
    const ids = [this._config.entity, ...(this._config.solaire || [])];
    if (ucChanged(this, hass, ids)) this._render();
  }

  connectedCallback() { this._abonner(); }

  disconnectedCallback() {
    if (this._desabo) { Promise.resolve(this._desabo).then((f) => typeof f === 'function' && f()).catch(() => {}); }
    this._desabo = null;
  }

  getCardSize() { return 3; }

  _abonner() {
    const h = this._hass;
    if (this._desabo || !h || !h.connection || !this._config || !this.isConnected) return;
    this._desabo = h.connection.subscribeMessage((ev) => {
      this._jours = (ev && ev.forecast) || [];
      this._render();
    }, { type: 'weather/subscribe_forecast', forecast_type: 'daily', entity_id: this._config.entity }).catch(() => { this._desabo = null; });
  }

  _render() {
    if (!this.shadowRoot || !this._config) return;
    const h = this._hass;
    const c = this._config;
    const lang = ucLang(h) === 'zh-Hans' ? 'zh-CN' : ucLang(h);
    const jours = (this._jours || (h && h.states[c.entity] && h.states[c.entity].attributes.forecast) || []).slice(0, c.jours);
    const sol = c.solaire || [];
    const col = jours.map((j, i) => {
      const d = new Date(j.datetime);
      const nom = i === 0 ? ucT(h, 'aujourdhui') : d.toLocaleDateString(lang, { weekday: 'short' });
      const kwh = sol[i] ? ucKwh(h, sol[i]) : null;
      const pluie = Number.isFinite(j.precipitation_probability) ? `${Math.round(j.precipitation_probability)} %` : (Number.isFinite(j.precipitation) && j.precipitation > 0 ? `${ucNombre(h, j.precipitation, 1)} mm` : '');
      return `<div class="j"><span class="n">${esc(nom)}</span>
        <ha-icon icon="${esc(UC_METEO_ICONES[j.condition] || 'mdi:weather-cloudy')}"></ha-icon>
        <span class="t"><b>${Number.isFinite(j.temperature) ? Math.round(j.temperature) + '°' : '—'}</b> ${Number.isFinite(j.templow) ? Math.round(j.templow) + '°' : ''}</span>
        <span class="p">${esc(pluie)}</span>
        ${sol.length ? `<span class="s">${kwh === null ? '—' : esc(ucNombre(h, kwh, 1) + ' kWh')}</span>` : ''}</div>`;
    }).join('');
    this.shadowRoot.innerHTML = `<style>${UC_BASE_CSS}
        :host { display: block; }
        .r { display: grid; grid-template-columns: repeat(${Math.max(1, jours.length || c.jours)}, minmax(0, 1fr)); gap: 4px; }
        .j { display: flex; flex-direction: column; align-items: center; gap: 3px; padding: 6px 2px; border-radius: 8px; background: rgba(6, 27, 61, .45); }
        .j:first-child { outline: 1px solid var(--uc-tab-border); }
        .n { font-size: 12px; color: var(--uc-label); text-transform: capitalize; }
        ha-icon { --mdc-icon-size: 26px; color: #9CC9F5; }
        .t { font-size: 13px; color: var(--uc-muted); } .t b { font: 700 16px var(--uc-font); color: #fff; }
        .p { font-size: 11px; color: #7DABCD; min-height: 13px; }
        .s { font-size: 12px; color: #F5C542; }
        .v { font-size: 13px; color: var(--uc-muted); }
      </style>${jours.length ? `<div class="r" role="list" aria-label="${esc(ucT(h, 'meteo_5_jours'))}">${col}</div>` : `<p class="v">${esc(ucT(h, 'meteo_attente'))}</p>`}`;
  }
}

/* ------------------------------------------------------------------ appareils : vue automatique (0.9.0) */
/* Vue « Appareils » construite à chaque ouverture à partir des appareils de Home Assistant : chaque appareil
 * reconnu reçoit une carte des « Appliance Électroménager Cards » (skyrotter, facultatives, à installer à part),
 * enveloppée dans custom:ucaness-appareil-card qui la rend inerte : aucun bouton, aucun curseur, aucune commande ;
 * un appui ouvre la fiche de l'appareil. Un appareil ajouté plus tard apparaît tout seul, sans modifier de fichier.
 *
 *   views:
 *     - theme: UCANESS                            # facultatif : sur la vue, à côté de la stratégie
 *       strategy:
 *         type: custom:ucaness-appareils
 *         prix: sensor.jarvis_prix_du_kwh_reseau  # facultatif : coût du jour au prix du tarif en cours
 *         exclure: [HA-MCP Server]                # facultatif : noms ou identifiants d'appareils
 *         appareils:                              # facultatif : réglages propres à un appareil (false = masqué)
 *           Prise lave-linge: { entity: binary_sensor.lave_linge_en_marche }
 */

const UC_APP_NOYAU = [
  // [famille de carte (cartes « prise + puissance »), mots du nom ou du modèle, sans accents ni majuscules]
  ['washer_dryer', /lave.?linge.?sechant|washer.?dryer|waschtrockner|lavasciuga|lavasecadora|maquina de lavar e secar/],
  ['washer', /lave.?linge|washer|washing|waschmaschine|lavatrice|lavadora|maquina de lavar roupa/],
  ['dishwasher', /lave.?vaisselle|dishwasher|spulmaschine|geschirrspuler|lavastoviglie|lavavajillas|maquina de lavar loica/],
  ['dryer', /seche.?linge|dryer|trockner|asciugatrice|secadora|maquina de secar/],
  ['towel_dryer', /seche.?serviette|towel|handtuch|scaldasalviette|toallero|toalheiro/],
  ['water_heater', /chauffe.?eau|ballon|water.?heater|boiler|warmwasser|scaldabagno|calentador|termoacumulador/],
  ['oven', /\bfour\b|oven|backofen|forno|horno/],
  ['fridge', /frigo|refrigerat|fridge|kuhlschrank|frigorifero|nevera|frigorifico/],
  ['chest_freezer', /congelateur|freezer|gefrier|congelatore|congelador/],
  ['tv', /\btv\b|\btele|televis|fernseh/],
  ['av_receiver', /hi.?fi|ampli|av.?receiver|home.?cinema|enceinte|stereo/],
  ['coffee_maker', /cafe|coffee|kaffee|caffe/],
  ['kettle', /bouilloire|kettle|wasserkocher|bollitore|hervidor|chaleira/],
  ['microwave', /micro.?onde|microwave|mikrowelle|microonde|microondas/],
  ['dehumidifier', /deshumidificateur|dehumidifier|entfeuchter|deumidificatore|deshumidificador|desumidificador/],
  ['radiator', /radiateur|radiator|heizkorper|termosifone|radiador/],
];

function ucNorm(s) {
  return String(s || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
}

/* Cartes de la vue, regroupées par pièce : [{ piece, cartes: [{ type: 'custom:ucaness-appareil-card', … }] }].
 * Fonction pure : ne lit que hass.devices, hass.entities, hass.areas et hass.states. */
function ucAppareilsCartes(hass, cfg = {}) {
  const devices = (hass && hass.devices) || {};
  const regs = (hass && hass.entities) || {};
  const states = (hass && hass.states) || {};
  const areas = (hass && hass.areas) || {};
  const exclure = new Set((cfg.exclure || []).map(ucNorm));
  const reglages = {};
  for (const [k, v] of Object.entries(cfg.appareils || {})) reglages[ucNorm(k)] = v;
  const parAppareil = {};
  for (const [id, r] of Object.entries(regs)) {
    if (!r || !r.device_id || r.hidden || r.hidden_by || r.entity_category || !states[id]) continue;
    (parAppareil[r.device_id] = parAppareil[r.device_id] || []).push(id);
  }
  const groupes = {};
  for (const dev of Object.values(devices)) {
    if (!dev || dev.entry_type === 'service' || dev.disabled_by) continue;
    const nom = (dev.name_by_user || dev.name || '').trim();
    if (exclure.has(ucNorm(nom)) || exclure.has(ucNorm(dev.id))) continue;
    const reglage = reglages[ucNorm(nom)] ?? reglages[ucNorm(dev.id)];
    if (reglage === false) continue;
    const ents = (parAppareil[dev.id] || []).sort();
    const carte = ucAppareilCarte(dev, nom, ents, states, cfg);
    if (!carte) continue;
    const { plus, ...auto } = carte;
    const card = { ...auto, ...(reglage && typeof reglage === 'object' ? reglage : {}), name: (reglage && reglage.name) || nom };
    const piece = (dev.area_id && areas[dev.area_id] && areas[dev.area_id].name) || '';
    (groupes[piece] = groupes[piece] || []).push({ type: 'custom:ucaness-appareil-card', plus: card.entity || plus, nom, card });
  }
  return Object.keys(groupes)
    .sort((a, b) => (a === '') - (b === '') || a.localeCompare(b))
    .map((piece) => ({ piece, cartes: groupes[piece].sort((a, b) => a.nom.localeCompare(b.nom)) }));
}

/* Carte d'un appareil d'après ses entités, ou null si rien d'utile à montrer. Toujours sans commande. */
function ucAppareilCarte(dev, nom, ents, states, cfg) {
  const dc = (e) => (states[e] && states[e].attributes && states[e].attributes.device_class) || '';
  const dom = (e) => e.split('.')[0];
  const une = (d, classes, motif) => ents.find((e) => dom(e) === d && (!classes || classes.includes(dc(e))) && (!motif || motif.test(e)));
  const texte = ucNorm(`${nom} ${dev.model || ''} ${dev.manufacturer || ''}`);
  const ro = { show_controls: false, show_toggle: false, show_modes: false, tap_action: { action: 'none' }, hold_action: { action: 'none' } };
  const puissance = une('sensor', ['power']);
  const energie = une('sensor', ['energy']);
  const cout = cfg.prix ? { price_per_kwh: cfg.prix } : {};

  // Volets, porte de garage, portail motorisé (entité cover)
  const volet = une('cover');
  if (volet) {
    const c = dc(volet);
    if (c === 'garage') return { type: 'custom:appliance-garage-door-card', entity: volet, plus: volet, ...ro };
    if (c === 'gate') return { type: 'custom:appliance-swing-gate-card', entity: volet, plus: volet, ...ro };
    return { type: 'custom:appliance-roller-shutter-card', entity: volet, plus: volet, show_slider: false, ...ro };
  }
  // Sonnette vidéo, caméra
  const camera = une('camera', null, /(?<!_vignette)$/) || une('camera');
  const mouvement = une('binary_sensor', ['motion'], /mouvement|motion/) || une('binary_sensor', ['motion']);
  if (/sonnette|doorbell|klingel|campanello|timbre|campainha/.test(texte) && (camera || mouvement)) {
    const visiteur = une('binary_sensor', null, /visiteur|visitor|ring|sonnerie/);
    return { type: 'custom:appliance-video-doorbell-card', entity_camera: camera, entity_ring: visiteur, entity_motion: mouvement, plus: camera || mouvement, ...ro };
  }
  if (camera) return { type: 'custom:appliance-camera-card', entity_camera: camera, entity_motion: mouvement, plus: camera, ...ro };
  if (/camera/.test(texte) && mouvement) return { type: 'custom:appliance-motion-sensor-card', entity: mouvement, plus: mouvement, ...ro };
  // Borne de recharge
  if (/wallbox|borne|charg(eur|er|ing)|wallbox|ladestation|colonnina|cargador|carregador/.test(texte) && puissance) {
    const etat = une('sensor', null, /etat|status|description/);
    return { type: 'custom:appliance-ev-charger-card', entity_status: etat, entity_power: puissance, plus: etat || puissance, ...ro };
  }
  // Compteur Linky
  if (/linky|zlinky|teleinfo|\btic\b/.test(texte)) {
    const app = une('sensor', ['apparent_power']) || puissance;
    return { type: 'custom:appliance-linky-card', entity_power: app, plus: app, ...ro };
  }
  // Batterie domestique (charge en %, puissance de la batterie)
  const soc = une('sensor', ['battery'], /soc|niveau|level/);
  const pBat = une('sensor', ['power'], /batter/);
  if (soc && pBat) return { type: 'custom:appliance-battery-card', entity_soc: soc, entity_power: pBat, plus: soc, ...ro };
  // Téléviseur, box, lecteur
  const media = une('media_player');
  if (media) return { type: 'custom:appliance-tv-box-card', entity: media, plus: media, ...ro };
  // Ouvrants (contact de porte ou de fenêtre)
  const ouvrant = une('binary_sensor', ['door', 'window', 'garage_door', 'opening']);
  if (ouvrant) {
    const model = /fenetre|window|baie|fenster|finestra|ventana|janela/.test(texte) ? 'window'
      : /service|garage|cellier|buanderie/.test(texte) ? 'service_door' : 'front_door';
    return { type: 'custom:appliance-door-sensor-card', entity: ouvrant, model, plus: ouvrant, ...ro };
  }
  // Sonde de température (et d'humidité)
  const temp = une('sensor', ['temperature']);
  const hum = une('sensor', ['humidity']);
  if (temp && (hum || !puissance)) {
    return { type: 'custom:appliance-room-climate-card', entity_temperature: temp, entity_humidity: hum, plus: temp, ...ro };
  }
  // Portail commandé par un relais (sans position) : état du relais seulement
  if (/portail|gate|\btor\b|cancello|porton|portao/.test(texte)) {
    const relais = une('switch') || une('binary_sensor');
    if (relais) return { type: 'custom:appliance-swing-gate-card', entity: relais, plus: relais, ...ro };
  }
  // Appareil branché sur une prise qui mesure (famille d'après le nom), sinon prise connectée
  if (puissance) {
    const famille = (UC_APP_NOYAU.find(([, motif]) => motif.test(texte)) || ['smart_plug'])[0];
    const prise = une('switch');
    const base = { power: puissance, plus: prise || puissance, ...ro, ...cout };
    if (energie) Object.assign(base, { energy: energie, energy_period: 'day' });
    if (famille === 'smart_plug') return { type: 'custom:appliance-smart-plug-card', ...base, entity: prise };
    return { type: `custom:appliance-${famille.replace('_', '-')}-card`, ...base };
  }
  return null;
}

/* Stratégie de vue : custom:ucaness-appareils */
class UcanessAppareilsStrategy extends HTMLElement {
  static async generate(config, hass) {
    const groupes = ucAppareilsCartes(hass, config);
    const sections = groupes.map(({ piece, cartes }) => ({
      type: 'grid',
      cards: [{ type: 'heading', heading: piece || ucT(hass, 'appareils_sans_piece') }, ...cartes],
    }));
    if (!sections.length) sections.push({ type: 'grid', cards: [{ type: 'markdown', content: ucT(hass, 'appareils_vide') }] });
    const vue = { type: 'sections', title: config.title || ucT(hass, 'appareils_titre'), path: config.path || 'appareils', max_columns: config.max_columns || 3, sections };
    if (config.theme) vue.theme = config.theme;
    return vue;
  }
}

/* custom:ucaness-appareil-card : une carte rendue inerte (aucune commande) ; un appui ouvre la fiche de l'appareil. */
class UcanessAppareilCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: 'open' });
    this.shadowRoot.innerHTML = `<style>
      :host { display: block; position: relative; }
      .l { pointer-events: none; user-select: none; }
      .voile { position: absolute; inset: 0; z-index: 1; display: block; width: 100%; height: 100%; margin: 0; padding: 0;
        border: 0; background: transparent; cursor: pointer; border-radius: var(--ha-card-border-radius, 12px); }
      .voile:focus-visible { outline: 2px solid var(--primary-color, #00D1D6); outline-offset: 2px; }
    </style><div class="l" inert></div><button class="voile" type="button"></button>`;
    this._l = this.shadowRoot.querySelector('.l');
    this._voile = this.shadowRoot.querySelector('.voile');
    this._voile.addEventListener('click', () => {
      if (!this._c.plus) return;
      this.dispatchEvent(new CustomEvent('hass-more-info', { detail: { entityId: this._c.plus }, bubbles: true, composed: true }));
    });
  }

  setConfig(config) {
    if (!config || !config.card || !config.card.type) throw new Error('ucaness-appareil-card : « card » manquant');
    this._c = config;
    this._carte = null;
    this._l.textContent = '';
    this._creer();
  }

  async _creer() {
    const c = this._c;
    let el;
    try {
      const aides = window.loadCardHelpers ? await window.loadCardHelpers() : null;
      el = aides ? aides.createCardElement(c.card) : document.createElement(c.card.type.replace(/^custom:/, ''));
      if (!aides && el.setConfig) el.setConfig(c.card);
    } catch (err) {
      el = document.createElement('div');
      el.textContent = String(err && err.message || err);
    }
    if (c !== this._c) return;
    this._l.appendChild(el);
    // Les Appliance Électroménager Cards chargent leurs fonctions communes (window.appliancePrice…) juste après
    // leur module : attendre qu'elles soient là avant le premier rendu (3 s au plus).
    if (/^custom:appliance-/.test(c.card.type)) {
      for (let i = 0; i < 30 && typeof window.appliancePrice !== 'function'; i += 1) await new Promise((r) => setTimeout(r, 100));
      if (c !== this._c) return;
    }
    this._carte = el;
    if (this._hass) el.hass = this._hass;
    this._majLibelle();
  }

  _majLibelle() {
    this._voile.setAttribute('aria-label', ucT(this._hass, 'appareils_ouvrir', { nom: (this._c && (this._c.card.name || this._c.nom)) || '' }));
  }

  set hass(hass) {
    this._hass = hass;
    if (this._carte) this._carte.hass = hass;
    if (this._c) this._majLibelle();
  }

  getCardSize() {
    return (this._carte && this._carte.getCardSize && this._carte.getCardSize()) || 5;
  }

  getGridOptions() {
    return { columns: 12, rows: 'auto' };
  }
}

/* custom:ucaness-appareils-card : la même liste automatique, dans n'importe quelle page (colonne d'un
 * ucaness-layout-card, écran de téléphone ucaness-app-card…). Un panneau UCANESS par pièce ; la liste se refait
 * quand un appareil est ajouté ou retiré. Options : celles de la stratégie (prix, exclure, appareils), et
 * replie: true (chaque pièce et chaque appareil réduits, dépliés d'un appui sur leur titre). */
class UcanessAppareilsCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: 'open' });
    this.shadowRoot.innerHTML = `<style>
      :host { display: block; }
      .grille { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, var(--uc-appareils-largeur, 320px)), 1fr)); gap: 10px; align-items: start; }
    </style><div class="grille"></div>`;
    this._grille = this.shadowRoot.querySelector('.grille');
    this._cle = null;
    this._cartes = [];
  }

  setConfig(config) {
    this._c = { ...(config || {}) };
    this.style.setProperty('--uc-appareils-largeur', this._c.largeur || '320px');
    this._cle = null;
    if (this._hass) this._construire();
  }

  set hass(hass) {
    this._hass = hass;
    const cle = `${Object.keys(hass.devices || {}).length}/${Object.keys(hass.entities || {}).length}/${ucLang(hass)}`;
    if (cle !== this._cle) {
      this._cle = cle;
      this._construire();
    } else {
      for (const el of this._cartes) el.hass = hass;
    }
  }

  async _construire() {
    const hass = this._hass;
    const groupes = ucAppareilsCartes(hass, this._c);
    // replie: true : chaque pièce et chaque appareil réduits ; un appui sur un titre les déplie.
    const replie = this._c.replie === true;
    const configs = groupes.map(({ piece, cartes }) => ({
      type: 'custom:ucaness-panel-card',
      title: piece || ucT(hass, 'appareils_sans_piece'),
      ...(replie ? { collapsed_default: true, collapse_id: `piece:${piece}` } : {}),
      cards: replie ? cartes.map((x) => ({ type: 'custom:ucaness-panel-card', title: (x.card && x.card.name) || x.nom,
        collapsed_default: true, collapse_id: `appareil:${x.nom}`, cards: [x] })) : cartes,
    }));
    if (!configs.length) configs.push({ type: 'markdown', content: ucT(hass, 'appareils_vide') });
    const els = await ucCreateCards(configs, hass, this);
    this._cartes = els;
    this._grille.replaceChildren(...els);
  }

  getCardSize() {
    return 12;
  }

  getGridOptions() {
    return { columns: 12, rows: 'auto' };
  }
}

if (!customElements.get('ll-strategy-view-ucaness-appareils')) customElements.define('ll-strategy-view-ucaness-appareils', UcanessAppareilsStrategy);

/* custom:ucaness-commandes-card : les appareils pilotés par Ucan (routage du surplus et recharge du véhicule).
 *   routage: sensor.ucaness_routage (par défaut), recharge: sensor.ucan_recharge_simulee (par défaut), title: …,
 *   show_title: false (titre masqué, par exemple dans un ucaness-panel-card qui a déjà le sien),
 *   fonctions: sensor.ucaness_fonctions (par défaut), catalogue: false (masque la liste de ce qu'Ucan peut piloter).
 *   Sous les appareils pilotés : tout ce qu'Ucan sait piloter, « Activé » ou « Non activé » avec ce qui manque, et
 *   un bouton « Activer » qui ouvre la fenêtre d'activation (questionnaire des options dans le tableau de bord).
 *   Par appareil : état, puissance, priorité, mode, motif de la décision, prochaine action ; dérogation de 2, 4 ou
 *   10 h (marche ou arrêt imposés) avec compte à rebours, et « Reprendre le mode ». Service ucaness.deroger.
 *   Tant que le pilotage est en simulation, la carte le dit : rien n'est commandé. */
/* Textes produits par l'intégration (motifs, prochaine action, fonctions…) : code + valeurs, traduits ici
 * (clés « t_… », copie de custom_components/ucaness/donnees/textes.json). Sans code ou clé inconnue : le texte
 * français reçu tel quel. */
function ucTexte(hass, code, repli) {
  if (!code || !code.cle || !UC_I18N.fr[`t_${code.cle}`]) return repli || '';
  const p = {};
  for (const [k, v] of Object.entries(code.params || {})) {
    if (v && typeof v === 'object' && v.cle) p[k] = ucTexte(hass, v, '');              // texte imbriqué (titre…)
    else if (v && typeof v === 'object' && typeof v.n === 'number') p[k] = ucNumber(hass, v.n, v.d);  // nombre à décimales fixes
    else p[k] = typeof v === 'number' ? ucNumber(hass, v, Number.isInteger(v) ? 0 : 1) : v;
  }
  return ucT(hass, `t_${code.cle}`, p);
}

/* Nom d'une fonction d'Ucan et ce qui lui manque, dans la langue de l'écran. */
function ucFonctionTitre(hass, f) {
  return UC_I18N.fr[`t_fonction_${f.cle}`] ? ucT(hass, `t_fonction_${f.cle}`) : f.titre;
}

function ucManques(hass, f) {
  const brut = f.manquants || [];
  if (!brut.length || brut.some((m) => m.split('|').some((a) => !UC_I18N.fr[`t_apport_${a}`]))) return f.il_manque || f.manque || [];
  return brut.map((m) => m.split('|').map((a) => ucT(hass, `t_apport_${a}`)).reduce((a, b) => ucT(hass, 't_ou', { a, b })));
}

const UC_CMD_MODES = { surplus: 'cmd_mode_surplus', programme: 'cmd_mode_programme', manuel: 'cmd_mode_manuel', arret: 'cmd_mode_arret' };
const UC_CMD_FONCTIONS = ['pilotage_nuit', 'chauffe_eau', 'piscine', 'pac', 'recharge_ve', 'limite_phase', 'mode_alerte'];
const UC_CMD_OPTIONS = '/config/integrations/integration/ucaness';

function ucReste(hass, fin, maintenant) {
  const s = Math.max(0, (Date.parse(fin) - (maintenant || Date.now())) / 1000);
  return ucT(hass, 'cmd_reste', { h: Math.floor(s / 3600), m: Math.floor((s % 3600) / 60) });
}

/* Suivi après l'ajout d'un module (lot 4.8) : lignes de texte, estimation d'avant puis mesure. */
function ucSuiviLignes(hass, sv) {
  const out = [ucT(hass, 'sv_titre')];
  const est = sv.estimation && sv.estimation.euros_an;
  if (est) out.push(ucT(hass, 'sv_estime', { bas: ucNumber(hass, est.bas, 0), haut: ucNumber(hass, est.haut, 0) }));
  if (sv.statut === 'en_cours') out.push(ucT(hass, 'sv_en_cours', { n: sv.jours_ecoules || 0, total: sv.jours_suivi || 30 }));
  else if (sv.statut === 'donnees_insuffisantes') out.push(ucT(hass, 'sv_insuffisant'));
  else if (sv.mesure) {
    const prov = sv.provenance === 'simule' ? ` · ${ucT(hass, 'prov_simule')}` : '';
    out.push(ucT(hass, 'sv_mesure', { euros: ucNumber(hass, sv.mesure.euros_an, 0), kwh: ucNumber(hass, sv.mesure.kwh_an, 0) }) + prov);
    const pct = sv.ecart_pct == null ? '' : ucNumber(hass, Math.abs(sv.ecart_pct), 0);
    out.push(sv.position === 'dans' ? ucT(hass, 'sv_dans') : sv.position === 'en_dessous' ? ucT(hass, 'sv_en_dessous', { pct: `−${pct}` })
      : sv.position === 'au_dessus' ? ucT(hass, 'sv_au_dessus', { pct }) : ucT(hass, 'sv_sans_estimation'));
  }
  if (!est && sv.statut !== 'termine') out.push(ucT(hass, 'sv_sans_estimation'));
  return out;
}

function ucCommandes(hass, c) {
  const rt = hass && hass.states[c.routage || 'sensor.ucaness_routage'];
  const ve = hass && hass.states[c.recharge || 'sensor.ucan_recharge_simulee'];
  const lignes = [];
  const simulation = (rt && rt.attributes.mode === 'simulation') || (ve && ve.attributes.mode === 'simulation');
  // Suivi après l'ajout d'un module (sensor.ucan_suggestions, attribut suivis) : estimation d'avant face au mesuré.
  const sg = hass && hass.states[c.suggestions || 'sensor.ucan_suggestions'];
  const suivis = {};
  for (const sv of (sg && sg.attributes.suivis) || []) suivis[sv.fonction] = sv;
  for (const ch of (rt && rt.state !== 'unavailable' && rt.attributes.charges) || []) {
    lignes.push({ id: ch.id, nom: ch.nom || ch.id, marche: !!ch.en_marche_simule, puissance: ch.en_marche_simule ? ch.puissance_w : 0,
      priorite: ch.priorite, mode: ch.mode, motif: ucTexte(hass, ch.motif_code, ch.motif), prochaine: ucTexte(hass, ch.prochaine_action_code, ch.prochaine_action),
      derogation: ch.derogation === 'marche' ? 'marche' : ch.derogation === 'arret' ? 'arret' : null, fin: ch.derogation_fin, vehicule: false,
      suivi: suivis[ch.usage] || null });
  }
  if (ve && ve.state !== 'unavailable') {
    const a = ve.attributes;
    lignes.push({ id: 'recharge_vehicule', nom: ucT(hass, 'cmd_vehicule'), marche: !!a.en_charge_simule, puissance: Number(ve.state) || 0,
      priorite: a.priorite, mode: null, motif: ucTexte(hass, a.motif_code, a.motif), prochaine: ucTexte(hass, a.prochaine_action_code, a.prochaine_action),
      derogation: a.derogation === 'recharge' ? 'marche' : a.derogation === 'arret' ? 'arret' : null, fin: a.derogation_fin, vehicule: true });
  }
  lignes.sort((x, y) => (x.priorite || 9) - (y.priorite || 9));
  // Tout ce qu'Ucan sait piloter (sensor.ucaness_fonctions) : ce qui n'a pas de ligne ci-dessus est listé avec son
  // statut, pour montrer à l'utilisateur ce que le système peut faire pour lui.
  const fo = hass && hass.states[c.fonctions || 'sensor.ucaness_fonctions'];
  const usages = new Set(((rt && rt.attributes.charges) || []).map((ch) => ch.usage).filter(Boolean));
  const presents = new Set(lignes.map((l) => l.id));
  const dejaLa = (f) => (f.cle === 'recharge_ve' && presents.has('recharge_vehicule')) || usages.has(f.cle);
  const capacites = c.catalogue === false ? [] : ((fo && fo.attributes.fonctions) || [])
    .filter((f) => (f.commande === undefined ? UC_CMD_FONCTIONS.includes(f.cle) : f.commande) && !dejaLa(f))
    .map((f) => ({ cle: f.cle, titre: ucFonctionTitre(hass, f), statut: f.statut, active: f.statut === 'active', manque: ucManques(hass, f), manquants: f.manquants || [] }));
  return { lignes, simulation, capacites };
}

class UcanessCommandesCard extends HTMLElement {
  setConfig(config) {
    this._config = Object.assign({}, config || {});
    this._duree = {};
    if (!this.shadowRoot) this.attachShadow({ mode: 'open' });
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    const c = this._config || {};
    if (ucChanged(this, hass, [c.routage || 'sensor.ucaness_routage', c.recharge || 'sensor.ucan_recharge_simulee'])) this._render();
  }

  connectedCallback() {
    this._minuterie = setInterval(() => this._render(), 30000);
  }

  disconnectedCallback() {
    clearInterval(this._minuterie);
  }

  getCardSize() { return 4; }

  getGridOptions() { return { columns: 12, rows: 'auto' }; }

  async _deroger(charge, etat, heures) {
    try {
      await this._hass.callService('ucaness', 'deroger', etat === 'lever' ? { charge, etat } : { charge, etat, heures });
      this._erreur = null;
    } catch (err) {
      this._erreur = ucT(this._hass, 'cmd_erreur', { message: (err && err.message) || String(err) });
      this._render();
    }
  }

  _render() {
    if (!this.shadowRoot || !this._config) return;
    const h = this._hass;
    const c = this._config;
    const { lignes, simulation, capacites } = ucCommandes(h, c);
    const watts = (w) => `${ucNombre(h, w || 0, 0)} W`;
    const ligne = (l) => {
      const duree = this._duree[l.id] || 2;
      const etiquettes = [l.priorite ? ucT(h, 'cmd_priorite', { n: l.priorite }) : '', l.mode ? ucT(h, UC_CMD_MODES[l.mode] || 'cmd_mode_surplus') : '']
        .filter(Boolean).join(' · ');
      const derog = l.derogation ? `<div class="dg">${esc(ucT(h, l.derogation === 'marche' ? 'cmd_derogation_marche' : 'cmd_derogation_arret', { reste: ucReste(h, l.fin) }))}
          <button type="button" class="bt" data-id="${esc(l.id)}" data-etat="lever">${esc(ucT(h, 'cmd_lever'))}</button></div>`
        : `<div class="ac"><span class="du" role="group" aria-label="${esc(ucT(h, 'cmd_duree'))}">${[2, 4, 10].map((n) =>
            `<button type="button" class="ch${n === duree ? ' on' : ''}" aria-pressed="${n === duree}" data-id="${esc(l.id)}" data-duree="${n}">${esc(ucT(h, 'cmd_heures', { n }))}</button>`).join('')}</span>
          <button type="button" class="bt" data-id="${esc(l.id)}" data-etat="marche">${esc(ucT(h, l.vehicule ? 'cmd_recharger' : 'cmd_forcer_marche'))}</button>
          <button type="button" class="bt" data-id="${esc(l.id)}" data-etat="arret">${esc(ucT(h, l.vehicule ? 'cmd_suspendre' : 'cmd_forcer_arret'))}</button></div>`;
      return `<li class="li">
          <div class="hd"><span class="pt ${l.marche ? 'm' : 'a'}" aria-hidden="true"></span><span class="nm">${esc(l.nom)}</span>
            <span class="et">${esc(ucT(h, l.marche ? 'cmd_marche' : 'cmd_arret'))} · ${esc(watts(l.puissance))}</span></div>
          ${etiquettes ? `<div class="tg">${esc(etiquettes)}</div>` : ''}
          ${l.motif ? `<div class="mo">${esc(l.motif)}</div>` : ''}
          ${l.prochaine ? `<div class="pr">${esc(ucT(h, 'cmd_prochaine', { action: l.prochaine }))}</div>` : ''}
          ${l.suivi ? `<div class="sv">${ucSuiviLignes(h, l.suivi).map((x) => `<span>${esc(x)}</span>`).join('')}</div>` : ''}
          ${derog}</li>`;
    };
    this.shadowRoot.innerHTML = `<style>${UC_BASE_CSS}
        :host { display: block; }
        .ti { display: flex; align-items: baseline; justify-content: space-between; gap: 8px; flex-wrap: wrap; margin: 0 0 8px; }
        .ti h2 { margin: 0; font: 700 18px var(--uc-font); color: var(--uc-value); }
        .sim { font-size: 12px; color: #F5C542; }
        ul { list-style: none; margin: 0; padding: 0; display: grid; gap: 8px; }
        .li { padding: 8px 10px; border: 1px solid var(--uc-tab-border); border-radius: 10px; background: rgba(6, 27, 61, .55); }
        .hd { display: flex; align-items: center; gap: 8px; }
        .pt { flex: 0 0 10px; width: 10px; height: 10px; border-radius: 5px; background: #5B6F8F; }
        .pt.m { background: #2ECC71; }
        .nm { flex: 1 1 auto; font-weight: 700; color: var(--uc-text); min-width: 0; }
        .et { font-size: 14px; color: #9CC9F5; white-space: nowrap; }
        .tg { margin-top: 2px; font-size: 12px; color: var(--uc-label); }
        .mo { margin-top: 4px; font-size: 14px; color: #CFE6FF; }
        .pr { margin-top: 2px; font-size: 12px; color: var(--uc-muted); }
        .sv { margin-top: 6px; padding: 6px 8px; border-left: 2px solid #F5A623; font-size: 12px; display: flex; flex-direction: column; gap: 2px; }
        .sv span:first-child { font-weight: 700; }
        .ac, .dg { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; margin-top: 8px; }
        .dg { color: #F5C542; font-size: 14px; }
        .du { display: inline-flex; gap: 4px; }
        button { min-height: 44px; min-width: 44px; padding: 0 10px; border-radius: 8px; border: 1px solid var(--uc-tab-border);
          background: rgba(11, 79, 143, .35); color: var(--uc-text); font: inherit; font-size: 14px; cursor: pointer; }
        .ch.on { border-color: #00D1D6; background: rgba(0, 209, 214, .18); }
        button:focus-visible { outline: 2px solid var(--primary-color, #00D1D6); outline-offset: 2px; }
        .er { margin-top: 8px; color: #E5484D; font-size: 14px; }
        .vi { color: var(--uc-muted); font-size: 14px; }
        .ca { margin: 14px 0 8px; font: 700 16px var(--uc-font); color: var(--uc-value); }
        .cp .li { padding: 6px 10px; }
        .st { font-size: 13px; color: #F5C542; white-space: nowrap; }
        .st.on { color: #2ECC71; }
        .act { border-color: #00D1D6; background: rgba(0, 209, 214, .16); }
        .lk { display: inline-flex; align-items: center; min-height: 44px; margin-top: 6px; color: var(--uc-muted); font-size: 13px; }
        .lk:focus-visible { outline: 2px solid var(--primary-color, #00D1D6); outline-offset: 2px; }
      </style>
      ${c.show_title === false && !simulation ? '' : `<div class="ti">${c.show_title === false ? '<span></span>' : `<h2>${esc(c.title || ucT(h, 'commandes_titre'))}</h2>`}${simulation ? `<span class="sim">${esc(ucT(h, 'commandes_simulation'))}</span>` : ''}</div>`}
      ${lignes.length ? `<ul>${lignes.map(ligne).join('')}</ul>` : (capacites.length ? '' : `<p class="vi">${esc(ucT(h, 'commandes_vide'))}</p>`)}
      ${capacites.length ? `<h3 class="ca">${esc(ucT(h, 'cmd_capacites'))}</h3><ul class="cp">${capacites.map((f) => `<li class="li">
          <div class="hd"><span class="pt${f.active ? ' m' : ''}" aria-hidden="true"></span><span class="nm">${esc(f.titre)}</span>
            <span class="st${f.active ? ' on' : ''}">${esc(ucT(h, f.active ? 'cmd_active' : 'cmd_non_active'))}</span></div>
          ${!f.active && f.manque.length ? `<div class="pr">${esc(ucT(h, 'cmd_il_manque', { liste: f.manque.join(', ') }))}</div>` : ''}
          ${f.active ? '' : `<div class="ac"><button type="button" class="act" data-f="${esc(f.cle)}">${esc(ucT(h, 'cmd_activer'))}</button></div>`}</li>`).join('')}</ul>
        <a class="lk" href="${UC_CMD_OPTIONS}">${esc(ucT(h, 'act_avance'))}</a>` : ''}
      ${this._erreur ? `<p class="er" role="alert">${esc(this._erreur)}</p>` : ''}`;
    this.shadowRoot.querySelectorAll('.ch').forEach((el) => el.addEventListener('click', () => {
      this._duree[el.dataset.id] = Number(el.dataset.duree);
      this._render();
    }));
    const lien = this.shadowRoot.querySelector('.lk');
    if (lien) lien.addEventListener('click', (ev) => { ev.preventDefault(); ucNavigate(UC_CMD_OPTIONS); });
    this.shadowRoot.querySelectorAll('.act').forEach((el) => el.addEventListener('click', () => {
      const f = ucCommandes(this._hass, this._config).capacites.find((x) => x.cle === el.dataset.f);
      if (f) ucActiver(this._hass, f);
    }));
    this.shadowRoot.querySelectorAll('.bt').forEach((el) => el.addEventListener('click', () => {
      this._deroger(el.dataset.id, el.dataset.etat, this._duree[el.dataset.id] || 2);
    }));
  }
}

/* Fenêtre « Activer » (cartes 0.17.0) : active une fonction d'Ucan sans quitter le tableau de bord. Elle explique
 * la fonction et ce qu'il faut installer, puis déroule le questionnaire des options de l'intégration (même flux que
 * Paramètres > Appareils et services > UCANESS > Configurer, par l'API config_entries/options/flow), une étape à la
 * fois, aux couleurs UCANESS. L'écran technique de départ (fréquence, clé d'application) est rempli avec ses valeurs
 * actuelles et passé. Rien d'autre n'est modifié. */
const UC_ACT = {
  chauffe_eau: { cas: 'configurer_routage', usage: 'chauffe_eau', texte: 'act_chauffe_eau' },
  piscine: { cas: 'configurer_routage', usage: 'piscine', texte: 'act_piscine' },
  pac: { cas: 'configurer_routage', usage: 'pac', texte: 'act_pac' },
  recharge_ve: { cas: 'configurer_recharge', texte: 'act_recharge_ve' },
  limite_phase: { cas: 'configurer_recharge', texte: 'act_limite_phase' },
  pilotage_nuit: { cas: null, texte: 'act_pilotage_nuit' },
  mode_alerte: { cas: null, texte: 'act_mode_alerte' },
};
const UC_ACT_CSS = `
  :host { position: fixed; inset: 0; z-index: 9999; display: flex; align-items: center; justify-content: center; }
  .fond { position: absolute; inset: 0; background: rgba(2, 10, 24, .72); }
  .fe { position: relative; width: min(560px, 100vw); max-height: min(92vh, 100%); overflow: auto; box-sizing: border-box;
    padding: 18px 18px 14px; border: 1px solid var(--uc-panel-border); border-radius: 14px; background: var(--uc-panel-bg);
    box-shadow: 0 18px 48px rgba(0,0,0,.55); color: var(--uc-text); font-family: var(--uc-font); }
  h2 { margin: 0 44px 6px 0; font: 700 20px var(--uc-font); color: var(--uc-value); }
  .x { position: absolute; top: 8px; right: 8px; }
  .tx, .tx p { margin: 6px 0; font-size: 15px; color: #CFE6FF; }
  .tx ul { margin: 4px 0; padding-left: 1.2em; } .tx b { color: #fff; }
  .mq { margin: 10px 0; padding: 8px 10px; border-radius: 8px; border: 1px solid #8A5A12; background: rgba(243,156,18,.10); font-size: 14px; }
  .mq ul { margin: 4px 0 0; padding-left: 1.2em; }
  .ch { display: grid; gap: 4px; margin: 12px 0; }
  .ch > label, .ch > .lb { font-size: 14px; color: var(--uc-label); }
  .ch .ob { color: #F5C542; }
  input, select { min-height: 44px; box-sizing: border-box; width: 100%; padding: 6px 10px; border-radius: 8px; border: 1px solid var(--uc-tab-border);
    background: #0A2448; color: var(--uc-text); font: inherit; font-size: 16px; }
  select[multiple] { min-height: 120px; }
  .ra { display: grid; gap: 6px; }
  .ra label, .cb { display: flex; align-items: center; gap: 10px; min-height: 44px; padding: 0 10px; border-radius: 8px;
    border: 1px solid var(--uc-tab-border); background: rgba(6,27,61,.55); font-size: 15px; cursor: pointer; }
  .ra input, .cb input { width: 20px; min-height: 20px; margin: 0; }
  .er { color: #FF8A8E; font-size: 14px; }
  .bas { display: flex; flex-wrap: wrap; gap: 8px; justify-content: flex-end; margin-top: 14px; }
  button { min-height: 44px; min-width: 44px; padding: 0 16px; border-radius: 8px; border: 1px solid var(--uc-tab-border);
    background: rgba(11,79,143,.35); color: var(--uc-text); font: inherit; font-size: 15px; cursor: pointer; }
  button.pr { border-color: #00D1D6; background: rgba(0,209,214,.22); font-weight: 700; }
  button:disabled { opacity: .5; cursor: default; }
  button:focus-visible, input:focus-visible, select:focus-visible { outline: 2px solid #00D1D6; outline-offset: 2px; }
  .av { display: inline-block; margin-top: 10px; font-size: 13px; color: var(--uc-muted); }
  .ok { font-size: 15px; color: #2ECC71; }
  @media (max-width: 600px) { .fe { width: 100vw; height: 100%; max-height: 100%; border-radius: 0; } }
`;

/* Texte traduit de l'intégration ; '' s'il manque. `loc` : fonction de traduction renvoyée par
 * hass.loadBackendTranslation (celle de l'objet hass reçu plus tôt ne connaît pas encore ces textes). */
function ucActTexte(loc, cle, params) {
  const v = loc ? loc(cle, params || {}) : '';
  return v && v !== cle ? v : '';
}

function ucActNom(loc, cle, nom, suffixe) {
  return ucActTexte(loc, `component.ucaness.options.${cle}.${nom}${suffixe ? `.${suffixe}` : ''}`);
}

/* Valeurs d'un formulaire de flux : par défaut, la valeur actuelle, puis la valeur suggérée. */
function ucActDefauts(schema) {
  const out = {};
  for (const ch of schema || []) {
    const v = ch.default !== undefined ? ch.default : ch.description && ch.description.suggested_value;
    if (v !== undefined && v !== null && v !== '') out[ch.name] = v;
  }
  return out;
}

class UcanessActivation extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: 'open' });
    this._flux = null;
  }

  ouvrir(hass, fonction) {
    this._hass = hass;
    this._f = fonction;
    this._act = UC_ACT[fonction.cle] || { cas: null, texte: null };
    this._etape = null;
    this._message = null;
    document.body.appendChild(this);
    this._intro();
  }

  async _fermer() {
    if (this._flux) {
      try { await this._hass.callApi('DELETE', `config/config_entries/options/flow/${this._flux}`); } catch (e) { /* déjà terminé */ }
      this._flux = null;
    }
    this.remove();
  }

  _cadre(titre, corps, boutons) {
    const h = this._hass;
    this.shadowRoot.innerHTML = `<style>${UC_BASE_CSS}${UC_ACT_CSS}</style><div class="fond"></div>
      <div class="fe" role="dialog" aria-modal="true" aria-labelledby="t">
        <button type="button" class="x" aria-label="${esc(ucT(h, 'act_fermer'))}">✕</button>
        <h2 id="t">${esc(titre)}</h2>${corps}<div class="bas">${boutons}</div>
        <a class="av" href="${UC_CMD_OPTIONS}">${esc(ucT(h, 'act_avance'))}</a></div>`;
    const r = this.shadowRoot;
    r.querySelector('.x').addEventListener('click', () => this._fermer());
    r.querySelector('.fond').addEventListener('click', () => this._fermer());
    r.querySelector('.av').addEventListener('click', (ev) => { ev.preventDefault(); this._fermer(); ucNavigate(UC_CMD_OPTIONS); });
    this.addEventListener('keydown', this._echap = this._echap || ((ev) => { if (ev.key === 'Escape') this._fermer(); }));
    const premier = r.querySelector('input, select, button.pr') || r.querySelector('button');
    if (premier) premier.focus();
  }

  _intro() {
    const h = this._hass;
    const f = this._f;
    const manque = (f.manque || []).length
      ? `<div class="mq">${esc(ucT(h, 'act_il_faut'))}<ul>${f.manque.map((m) => `<li>${esc(m)}</li>`).join('')}</ul></div>` : '';
    // Sans parcours de réglage : le texte suit le statut (équipement absent, détecté, ou fonction en service).
    const detecte = !(f.manque || []).length && f.statut && f.statut !== 'en_attente';
    const suite = this._act.cas ? ucT(h, 'act_suite')
      : !detecte ? ucT(h, 'act_installateur')
      : ucT(h, f.active || f.statut === 'active' ? 'act_en_service' : 'act_detectee_attente');
    this._cadre(f.titre, `<div class="tx"><p>${esc(this._act.texte ? ucT(h, this._act.texte) : '')}</p></div>${manque}
        <div class="tx"><p>${esc(suite)}</p></div>`,
      `${this._act.cas ? `<button type="button" class="pr" data-a="go">${esc(ucT(h, 'act_commencer'))}</button>` : ''}
       <button type="button" data-a="non">${esc(ucT(h, this._act.cas ? 'act_plus_tard' : 'act_fermer'))}</button>`);
    const r = this.shadowRoot;
    r.querySelector('[data-a="non"]').addEventListener('click', () => this._fermer());
    const go = r.querySelector('[data-a="go"]');
    if (go) go.addEventListener('click', () => this._demarrer());
  }

  async _poster(donnees) {
    return this._hass.callApi('POST', `config/config_entries/options/flow/${this._flux}`, donnees);
  }

  async _demarrer() {
    const h = this._hass;
    this._cadre(this._f.titre, `<p class="tx">${esc(ucT(h, 'act_chargement'))}</p>`, '');
    try {
      this._loc = h.localize;
      if (h.loadBackendTranslation) {
        await h.loadBackendTranslation('options', 'ucaness');
        this._loc = (await h.loadBackendTranslation('selector', 'ucaness')) || h.localize;
      }
      const entrees = await h.callWS({ type: 'config_entries/get', domain: 'ucaness' });
      const entree = entrees.find((e) => e.state === 'loaded') || entrees[0];
      if (!entree) throw new Error(ucT(h, 'act_introuvable'));
      let r = await h.callApi('POST', 'config/config_entries/options/flow', { handler: entree.entry_id, show_advanced_options: false });
      this._flux = r.flow_id;
      // Écran technique de départ : valeurs actuelles, et seule la case de la fonction cochée.
      if (r.type === 'form' && r.step_id === 'init') {
        const v = ucActDefauts(r.data_schema);
        for (const ch of r.data_schema) if (/^configurer_/.test(ch.name)) v[ch.name] = false;
        v[this._act.cas] = true;
        if ((this._f.manquants || []).includes('mesure_reseau') && r.data_schema.some((ch) => ch.name === 'configurer_mesure')) v.configurer_mesure = true;
        r = await this._poster(v);
      }
      // Usage déjà connu (chauffe-eau, piscine, PAC) : la question est passée.
      if (r.type === 'form' && r.step_id === 'routage_usage' && this._act.usage) r = await this._poster({ usage: this._act.usage });
      this._resultat(r);
    } catch (err) {
      this._erreur(err);
    }
  }

  _erreur(err) {
    const h = this._hass;
    this._cadre(this._f.titre, `<p class="er" role="alert">${esc(ucT(h, 'act_erreur', { message: (err && (err.body && err.body.message || err.message)) || String(err) }))}</p>`,
      `<button type="button" data-a="non">${esc(ucT(h, 'act_fermer'))}</button>`);
    this.shadowRoot.querySelector('[data-a="non"]').addEventListener('click', () => this._fermer());
  }

  _resultat(r) {
    const h = this._hass;
    if (r.type === 'create_entry') {
      this._flux = null;
      this._cadre(this._f.titre, `<p class="ok">${esc(ucT(h, 'act_fini'))}</p>`, `<button type="button" class="pr" data-a="non">${esc(ucT(h, 'act_fermer'))}</button>`);
      this.shadowRoot.querySelector('[data-a="non"]').addEventListener('click', () => this._fermer());
      return;
    }
    if (r.type !== 'form') {
      this._flux = null;
      this._erreur(new Error(r.reason || r.type));
      return;
    }
    this._formulaire(r);
  }

  _champ(etape, ch, valeur) {
    const h = this._hass;
    const id = `c_${ch.name}`;
    const loc = this._loc;
    const nom = ucActNom(loc, `step.${etape}.data`, ch.name) || ch.name;
    const ob = ch.required ? ' <span class="ob" aria-hidden="true">*</span>' : '';
    const sel = ch.selector || {};
    const lab = `<label for="${id}">${esc(nom)}${ob}</label>`;
    if (sel.select) {
      const cle = sel.select.translation_key;
      const opts = (sel.select.options || []).map((o) => (typeof o === 'string' ? { value: o, label: o } : o))
        .map((o) => {
          const t = cle ? ucActTexte(loc, `component.ucaness.selector.${cle}.options.${o.value}`) : '';
          return { value: o.value, label: t || o.label };
        });
      if (sel.select.mode === 'list' && opts.length <= 6) {
        return `<div class="ch" role="radiogroup" aria-labelledby="${id}"><span class="lb" id="${id}">${esc(nom)}${ob}</span><div class="ra">${opts.map((o) =>
          `<label><input type="radio" name="${esc(ch.name)}" value="${esc(o.value)}"${String(valeur) === String(o.value) ? ' checked' : ''}> ${esc(o.label)}</label>`).join('')}</div></div>`;
      }
      return `<div class="ch">${lab}<select id="${id}" name="${esc(ch.name)}">${ch.required ? '' : '<option value=""></option>'}${opts.map((o) =>
        `<option value="${esc(o.value)}"${String(valeur) === String(o.value) ? ' selected' : ''}>${esc(o.label)}</option>`).join('')}</select></div>`;
    }
    if (sel.entity) {
      const domaines = [].concat(sel.entity.domain || []);
      const classe = sel.entity.device_class;
      const choix = Object.values(h.states || {}).filter((e) => (!domaines.length || domaines.includes(e.entity_id.split('.')[0]))
        && (!classe || [].concat(classe).includes(e.attributes.device_class)))
        .map((e) => ({ id: e.entity_id, nom: e.attributes.friendly_name || e.entity_id }))
        .sort((a, b) => a.nom.localeCompare(b.nom));
      const pris = new Set([].concat(valeur || []));
      return `<div class="ch">${lab}<select id="${id}" name="${esc(ch.name)}"${sel.entity.multiple ? ' multiple' : ''}>${sel.entity.multiple ? '' : '<option value=""></option>'}${choix.map((e) =>
        `<option value="${esc(e.id)}"${pris.has(e.id) ? ' selected' : ''}>${esc(e.nom)}</option>`).join('')}</select></div>`;
    }
    if (sel.boolean || ch.type === 'boolean') {
      return `<div class="ch"><label class="cb"><input type="checkbox" id="${id}" name="${esc(ch.name)}"${valeur ? ' checked' : ''}> ${esc(nom)}</label></div>`;
    }
    if (sel.time) {
      return `<div class="ch">${lab}<input type="time" id="${id}" name="${esc(ch.name)}" value="${esc(valeur ? String(valeur).slice(0, 5) : '')}"></div>`;
    }
    if (sel.number || ch.type === 'integer' || ch.type === 'float') {
      const n = sel.number || {};
      const unite = n.unit_of_measurement ? ` (${n.unit_of_measurement})` : '';
      return `<div class="ch"><label for="${id}">${esc(nom + unite)}${ob}</label><input type="number" inputmode="decimal" id="${id}" name="${esc(ch.name)}"
        ${n.min !== undefined ? `min="${n.min}"` : ''} ${n.max !== undefined ? `max="${n.max}"` : ''} step="${n.step || 'any'}" value="${valeur !== undefined && valeur !== null ? esc(valeur) : ''}"></div>`;
    }
    const type = sel.text && sel.text.type === 'password' ? 'password' : 'text';
    return `<div class="ch">${lab}<input type="${type}" id="${id}" name="${esc(ch.name)}" value="${type === 'password' ? '' : esc(valeur || '')}"></div>`;
  }

  _formulaire(r) {
    const h = this._hass;
    this._etape = r;
    const etape = r.step_id;
    const loc = this._loc;
    const titre = ucActNom(loc, `step.${etape}`, 'title') || this._f.titre;
    const desc = ucActTexte(loc, `component.ucaness.options.step.${etape}.description`, r.description_placeholders);
    const defauts = ucActDefauts(r.data_schema);
    const erreurs = Object.entries(r.errors || {}).map(([champ, cle]) =>
      `<p class="er" role="alert">${esc(ucActNom(loc, 'error', cle) || cle)}${champ !== 'base' ? ` (${esc(ucActNom(loc, `step.${etape}.data`, champ) || champ)})` : ''}</p>`).join('');
    this._cadre(titre, `${desc ? `<div class="tx">${ucMiniMarkdown(desc)}</div>` : ''}${erreurs}
        <form novalidate>${(r.data_schema || []).map((ch) => this._champ(etape, ch, defauts[ch.name])).join('')}</form>`,
      `<button type="button" data-a="non">${esc(ucT(h, 'act_annuler'))}</button>
       <button type="button" class="pr" data-a="ok">${esc(ucT(h, 'act_valider'))}</button>`);
    const root = this.shadowRoot;
    root.querySelector('[data-a="non"]').addEventListener('click', () => this._fermer());
    const envoyer = async () => {
      const bouton = root.querySelector('[data-a="ok"]');
      bouton.disabled = true;
      try { this._resultat(await this._poster(this._valeurs(r.data_schema))); } catch (err) { this._erreur(err); }
    };
    root.querySelector('[data-a="ok"]').addEventListener('click', envoyer);
    root.querySelector('form').addEventListener('submit', (ev) => { ev.preventDefault(); envoyer(); });
  }

  _valeurs(schema) {
    const root = this.shadowRoot;
    const out = {};
    for (const ch of schema || []) {
      const sel = ch.selector || {};
      if (sel.boolean || ch.type === 'boolean') { out[ch.name] = !!root.querySelector(`[name="${ch.name}"]`).checked; continue; }
      if (sel.select && root.querySelector(`input[type="radio"][name="${ch.name}"]`)) {
        const c = root.querySelector(`input[type="radio"][name="${ch.name}"]:checked`);
        if (c) out[ch.name] = c.value;
        continue;
      }
      const el = root.querySelector(`[name="${ch.name}"]`);
      if (!el) continue;
      if (el.multiple) { const v = [...el.selectedOptions].map((o) => o.value); if (v.length || ch.required) out[ch.name] = v; continue; }
      const v = el.value;
      if (v === '') { if (ch.required && ch.default !== undefined) out[ch.name] = ch.default; continue; }
      if (sel.time) out[ch.name] = `${v.slice(0, 5)}:00`;
      else if (sel.number || ch.type === 'integer' || ch.type === 'float') out[ch.name] = Number(v);
      else out[ch.name] = v;
    }
    return out;
  }
}
if (!customElements.get('ucaness-activation')) customElements.define('ucaness-activation', UcanessActivation);

function ucActiver(hass, fonction) {
  const el = document.createElement('ucaness-activation');
  el.ouvrir(hass, fonction);
  return el;
}

/* custom:ucaness-bilan-periode-card (lot 4) : bilan d'énergie du jour, de la semaine, du mois ou d'une période
 * choisie, depuis les statistiques longues de Home Assistant (compteurs totaux de l'UHome, variation par heure ou
 * par jour). Solaire, maison, achat, revente, batterie chargée (dont part venue du réseau) et déchargée séparés ;
 * autoproduction = 1 − achat / maison ; autoconsommation = 1 − revente / solaire ; contrôle du bilan
 * (solaire + achat + décharge = maison + revente + charge, aux pertes près).
 *   Entités trouvées seules sur l'intégration ucaness ; sinon solaire, achat, revente, maison, charge, decharge. */
const UC_BILAN_CLES = {
  solaire: 'energy_solar_total', achat: 'energy_grid_import_total', revente: 'energy_grid_export_total',
  maison: 'energy_load_total', charge: 'energy_battery_charge_total', decharge: 'energy_battery_discharge_total',
};
const UC_BILAN_PERIODES = ['jour', 'semaine', 'mois', 'periode'];
const UC_BILAN_LIBELLES = { jour: 'bp_jour', semaine: 'bp_semaine', mois: 'bp_mois', periode: 'bp_periode' };

function ucBilanEntites(hass, c) {
  const out = {};
  const reg = Object.values((hass && hass.entities) || {});
  for (const [role, cle] of Object.entries(UC_BILAN_CLES)) {
    out[role] = c[role] || (reg.find((e) => e.platform === 'ucaness' && e.translation_key === cle) || {}).entity_id || null;
  }
  return out;
}

/* Bornes [début, fin[ de la période qui contient `ref` (décalée de `pas` périodes), en heure locale. */
function ucBilanBornes(type, ref, pas, debutPerso, finPerso) {
  const d = new Date(ref);
  d.setHours(0, 0, 0, 0);
  if (type === 'periode') {
    const a = new Date(debutPerso); a.setHours(0, 0, 0, 0);
    const b = new Date(finPerso); b.setHours(0, 0, 0, 0); b.setDate(b.getDate() + 1);
    return [a, b];
  }
  if (type === 'jour') {
    d.setDate(d.getDate() + pas);
    const f = new Date(d); f.setDate(f.getDate() + 1);
    return [d, f];
  }
  if (type === 'semaine') {
    d.setDate(d.getDate() - ((d.getDay() + 6) % 7) + 7 * pas);
    const f = new Date(d); f.setDate(f.getDate() + 7);
    return [d, f];
  }
  d.setDate(1);
  d.setMonth(d.getMonth() + pas);
  const f = new Date(d); f.setMonth(f.getMonth() + 1);
  return [d, f];
}

/* Bilan à partir des variations horaires (ou journalières) : { role: [{start, change}] }. Pur, testé à part. */
function ucBilanCalcul(series) {
  const somme = (role) => (series[role] || []).reduce((t, p) => t + (Number(p.change) || 0), 0);
  const b = { solaire: somme('solaire'), achat: somme('achat'), revente: somme('revente'), maison: somme('maison'),
    charge: somme('charge'), decharge: somme('decharge') };
  // Part de la charge venue du réseau, pas par pas : ce que le solaire non revendu ne couvre pas, au plus l'achat
  // du pas. Exacte sans soleil (charge de nuit) ; borne basse sinon (marquée estimée).
  const parPas = {};
  for (const [role, pts] of Object.entries(series)) {
    for (const p of pts || []) {
      const k = String(p.start);
      parPas[k] = parPas[k] || {};
      parPas[k][role] = (parPas[k][role] || 0) + (Number(p.change) || 0);
    }
  }
  b.chargeReseau = Object.values(parPas).reduce((t, x) =>
    t + Math.min(x.achat || 0, Math.max(0, (x.charge || 0) - Math.max(0, (x.solaire || 0) - (x.revente || 0)))), 0);
  b.autoproduction = b.maison > 0 ? Math.max(0, Math.min(1, 1 - b.achat / b.maison)) : null;
  b.autoconsommation = b.solaire > 0 ? Math.max(0, Math.min(1, 1 - b.revente / b.solaire)) : null;
  const entrees = b.solaire + b.achat + b.decharge;
  const sorties = b.maison + b.revente + b.charge;
  b.ecart = entrees > 0 ? (entrees - sorties) / entrees : null;     // pertes de conversion et arrondis
  b.pas = Object.keys(parPas).sort().map((k) => ({ start: k, solaire: parPas[k].solaire || 0, achat: parPas[k].achat || 0 }));
  return b;
}

/* Barres : au-delà de `seuil` pas horaires (semaine, mois), regroupées par jour local ; seuil 0 : jamais. */
function ucBilanParJour(pas, seuil) {
  if (!seuil || pas.length <= seuil) return pas;
  const jours = new Map();
  for (const x of pas) {
    const d = new Date(Number(x.start) || x.start);
    const cle = `${d.getFullYear()}-${d.getMonth()}-${d.getDate()}`;
    const j = jours.get(cle) || { start: cle, solaire: 0, achat: 0 };
    j.solaire += x.solaire;
    j.achat += x.achat;
    jours.set(cle, j);
  }
  return [...jours.values()];
}

class UcanessBilanPeriodeCard extends HTMLElement {
  setConfig(config) {
    this._config = Object.assign({ periode: 'jour' }, config || {});
    this._type = UC_BILAN_PERIODES.includes(this._config.periode) ? this._config.periode : 'jour';
    this._pas = 0;
    const auj = new Date();
    const iso = (x) => `${x.getFullYear()}-${String(x.getMonth() + 1).padStart(2, '0')}-${String(x.getDate()).padStart(2, '0')}`;
    const il7 = new Date(auj); il7.setDate(il7.getDate() - 6);
    this._perso = [iso(il7), iso(auj)];
    if (!this.shadowRoot) this.attachShadow({ mode: 'open' });
    this._bilan = null;
    this._charger();
  }

  set hass(hass) {
    const premier = !this._hass;
    this._hass = hass;
    if (premier) this._charger();
  }

  getCardSize() { return 6; }

  getGridOptions() { return { columns: 12, rows: 'auto' }; }

  async _charger() {
    const h = this._hass;
    if (!h || !h.callWS || !this._config) { this._render(); return; }
    const ent = ucBilanEntites(h, this._config);
    const [debut, fin] = ucBilanBornes(this._type, new Date(), this._pas, this._perso[0], this._perso[1]);
    this._bornes = [debut, fin];
    const ids = Object.values(ent).filter(Boolean);
    if (!ids.length) { this._bilan = null; this._erreur = ucT(h, 'bp_sans_entite'); this._render(); return; }
    const jours = (fin - debut) / 86400000;
    const jeton = (this._jeton = (this._jeton || 0) + 1);
    this._chargement = true;
    this._render();
    try {
      const r = await h.callWS({ type: 'recorder/statistics_during_period', start_time: debut.toISOString(), end_time: fin.toISOString(),
        statistic_ids: ids, period: jours > 62 ? 'day' : 'hour', types: ['change'], units: { energy: 'kWh' } });
      if (jeton !== this._jeton) return;
      const series = {};
      for (const [role, id] of Object.entries(ent)) series[role] = id ? (r[id] || []) : [];
      this._bilan = ucBilanCalcul(series);
      this._sansMaison = !ent.maison;
      this._erreur = null;
    } catch (err) {
      this._bilan = null;
      this._erreur = ucT(h, 'bp_erreur', { message: (err && err.message) || String(err) });
    }
    this._chargement = false;
    this._render();
  }

  _titrePeriode() {
    const h = this._hass;
    const [d, f] = this._bornes || ucBilanBornes(this._type, new Date(), this._pas, this._perso[0], this._perso[1]);
    const lang = ucLang(h);
    const fmt = (x, o) => x.toLocaleDateString(lang, o);
    const dernier = new Date(f); dernier.setDate(dernier.getDate() - 1);
    if (this._type === 'jour') return fmt(d, { weekday: 'long', day: 'numeric', month: 'long' });
    if (this._type === 'mois') return fmt(d, { month: 'long', year: 'numeric' });
    return `${fmt(d, { day: 'numeric', month: 'short' })} – ${fmt(dernier, { day: 'numeric', month: 'short', year: 'numeric' })}`;
  }

  _render() {
    if (!this.shadowRoot || !this._config) return;
    const h = this._hass;
    const b = this._bilan;
    const kwh = (v) => `${ucNombre(h, v, v >= 100 ? 0 : 1)} kWh`;
    const pct = (v) => (v === null || v === undefined ? '—' : `${Math.round(v * 100)} %`);
    const onglets = UC_BILAN_PERIODES.map((p) => `<button type="button" class="og${p === this._type ? ' on' : ''}" aria-pressed="${p === this._type}" data-p="${p}">${esc(ucT(h, UC_BILAN_LIBELLES[p]))}</button>`).join('');
    const nav = this._type === 'periode'
      ? `<div class="pe"><label>${esc(ucT(h, 'bp_du'))} <input type="date" data-i="0" value="${esc(this._perso[0])}"></label>
         <label>${esc(ucT(h, 'bp_au'))} <input type="date" data-i="1" value="${esc(this._perso[1])}"></label></div>`
      : `<div class="nv"><button type="button" class="fl" data-n="-1" aria-label="${esc(ucT(h, 'bp_precedent'))}">‹</button>
         <span class="tp">${esc(this._titrePeriode())}</span>
         <button type="button" class="fl" data-n="1" aria-label="${esc(ucT(h, 'bp_suivant'))}"${this._pas >= 0 ? ' disabled' : ''}>›</button></div>`;
    const tuile = (cle, val, sous, couleur) => `<div class="tu"><span class="l">${esc(ucT(h, cle))}</span><span class="v" style="color:${couleur}">${esc(val)}</span>${sous ? `<span class="s">${esc(sous)}</span>` : ''}</div>`;
    let corps = '';
    if (this._erreur) corps = `<p class="er" role="alert">${esc(this._erreur)}</p>`;
    else if (!b) corps = `<p class="vi">${esc(ucT(h, 'bp_chargement'))}</p>`;
    else {
      const pas = ucBilanParJour(b.pas, this._type === 'jour' ? 0 : 48);
      const max = Math.max(0.001, ...pas.map((x) => Math.max(x.solaire, x.achat)));
      const barres = pas.length > 1 && pas.length <= 62 ? `<div class="gr" role="img" aria-label="${esc(ucT(h, 'bp_graphique'))}">${pas.map((x) =>
        `<div class="co"><i class="so" style="height:${(x.solaire / max) * 100}%"></i><i class="ac" style="height:${(x.achat / max) * 100}%"></i></div>`).join('')}</div>
        <div class="lg"><span><i class="so"></i>${esc(ucT(h, 'bp_solaire'))}</span><span><i class="ac"></i>${esc(ucT(h, 'bp_achat'))}</span></div>` : '';
      corps = `<div class="ta">
          <div class="gd"><span class="p">${esc(pct(b.autoproduction))}</span><span class="k">${esc(ucT(h, 'bp_autoproduction'))}</span><span class="x">${esc(ucT(h, 'bp_autoproduction_aide'))}</span></div>
          <div class="gd"><span class="p">${esc(pct(b.autoconsommation))}</span><span class="k">${esc(ucT(h, 'bp_autoconsommation'))}</span><span class="x">${esc(ucT(h, 'bp_autoconsommation_aide'))}</span></div>
        </div>
        <div class="tus">
          ${tuile('bp_solaire', kwh(b.solaire), '', '#F5C542')}
          ${tuile('bp_maison', this._sansMaison ? '—' : kwh(b.maison), '', '#00FFFF')}
          ${tuile('bp_achat', kwh(b.achat), '', '#9CC9F5')}
          ${tuile('bp_revente', kwh(b.revente), '', '#2ECC71')}
          ${tuile('bp_charge', kwh(b.charge), ucT(h, 'bp_dont_reseau', { kwh: `≈ ${kwh(b.chargeReseau)}` }), '#7FE3A0')}
          ${tuile('bp_decharge', kwh(b.decharge), '', '#7FE3A0')}
        </div>
        ${barres}
        ${b.ecart === null ? '' : `<p class="bo">${esc(ucT(h, Math.abs(b.ecart) <= 0.05 ? 'bp_boucle' : 'bp_boucle_ecart', { pct: ucNombre(h, Math.abs(b.ecart) * 100, 1) }))}</p>`}`;
    }
    this.shadowRoot.innerHTML = `<style>${UC_BASE_CSS}
        :host { display: block; }
        .ogs { display: flex; flex-wrap: wrap; gap: 6px; }
        button { min-height: 44px; min-width: 44px; padding: 0 12px; border-radius: 8px; border: 1px solid var(--uc-tab-border);
          background: rgba(11, 79, 143, .35); color: var(--uc-text); font: inherit; font-size: 14px; cursor: pointer; }
        button.on { border-color: #00D1D6; background: rgba(0, 209, 214, .22); }
        button:disabled { opacity: .4; cursor: default; }
        button:focus-visible, input:focus-visible { outline: 2px solid #00D1D6; outline-offset: 2px; }
        .nv { display: flex; align-items: center; justify-content: space-between; gap: 8px; margin: 10px 0; }
        .tp { font-weight: 700; color: var(--uc-value); text-transform: capitalize; text-align: center; }
        .pe { display: flex; flex-wrap: wrap; gap: 10px; margin: 10px 0; font-size: 14px; color: var(--uc-label); }
        .pe input { min-height: 44px; padding: 0 8px; border-radius: 8px; border: 1px solid var(--uc-tab-border); background: #0A2448; color: var(--uc-text); font: inherit; font-size: 16px; }
        .ta { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
        .gd { display: flex; flex-direction: column; align-items: center; padding: 8px; border-radius: 10px; border: 1px solid var(--uc-tab-border); background: rgba(6, 27, 61, .55); text-align: center; }
        .gd .p { font: 700 28px var(--uc-font); color: var(--uc-value); }
        .gd .k { font-size: 13px; color: var(--uc-label); }
        .gd .x { font-size: 11px; color: var(--uc-muted); }
        .tus { display: grid; grid-template-columns: repeat(auto-fill, minmax(140px, 1fr)); gap: 6px; margin-top: 8px; }
        .tu { display: flex; flex-direction: column; gap: 2px; padding: 6px 8px; border: 1px solid var(--uc-tab-border); border-radius: 8px; background: rgba(6, 27, 61, .55); }
        .tu .l { font-size: 12px; color: var(--uc-label); }
        .tu .v { font: 700 18px var(--uc-font); }
        .tu .s { font-size: 11px; color: var(--uc-muted); }
        .gr { display: flex; align-items: flex-end; gap: 2px; height: 90px; margin-top: 10px; }
        .co { flex: 1 1 0; display: flex; align-items: flex-end; gap: 1px; height: 100%; }
        .co i, .lg i { display: block; flex: 1 1 0; border-radius: 2px 2px 0 0; }
        .so { background: #F5C542; } .ac { background: #4A90D9; }
        .lg { display: flex; gap: 14px; margin-top: 4px; font-size: 12px; color: var(--uc-muted); }
        .lg span { display: inline-flex; align-items: center; gap: 4px; } .lg i { width: 10px; height: 10px; flex: none; border-radius: 2px; }
        .bo { margin: 8px 0 0; font-size: 12px; color: var(--uc-muted); }
        .er { color: #FF8A8E; font-size: 14px; } .vi { color: var(--uc-muted); font-size: 14px; }
        @media (prefers-reduced-motion: no-preference) { .co i { transition: height .4s ease; } }
      </style>
      <div class="ogs" role="group" aria-label="${esc(ucT(h, 'bp_titre'))}">${onglets}</div>${nav}${corps}`;
    const r = this.shadowRoot;
    r.querySelectorAll('.og').forEach((el) => el.addEventListener('click', () => { this._type = el.dataset.p; this._pas = 0; this._charger(); }));
    r.querySelectorAll('.fl').forEach((el) => el.addEventListener('click', () => { this._pas = Math.min(0, this._pas + Number(el.dataset.n)); this._charger(); }));
    r.querySelectorAll('input[type="date"]').forEach((el) => el.addEventListener('change', () => {
      if (!el.value) return;
      this._perso[Number(el.dataset.i)] = el.value;
      if (this._perso[0] > this._perso[1]) this._perso.reverse();
      this._charger();
    }));
  }
}

/* ------------------------------------------------------------------ enregistrement */

/* custom:ucaness-regle-card (lot 4) : objectif d'usage et simulateur d'une règle sur l'historique.
 *   Choisir un appareil (charges déclarées dans le routage, véhicule, ou autre), sa puissance, l'objectif du jour
 *   (« 3 kWh avant 18 h ») et le mode ; « Simuler » rejoue la règle heure par heure sur le surplus réellement injecté
 *   les jours passés (service ucaness.simuler_regle) : objectif tenu jour par jour, part de soleil, coût et gain.
 *   Calcul seul : rien n'est commandé. Options : title, show_title: false, routage (sensor.ucaness_routage),
 *   recommandation (sensor.ucan_recharge_recommandee). */
const UC_RG_MODES = { surplus: 'rg_mode_surplus', surplus_puis_creuses: 'rg_mode_surplus_puis_creuses', creuses: 'rg_mode_creuses', programme: 'rg_mode_programme' };
const UC_RG_DEFAUTS = {           // objectif proposé par usage (modifiable)
  chauffe_eau: { besoin: 3, avant: '18:00', part: 1 },
  piscine: { besoin: 6, avant: '20:00', part: 0.8 },
  pac: { besoin: 4, avant: '20:00', part: 0.8 },
  recharge_ve: { besoin: 8, avant: '07:30', part: 1, modulable: true, mode: 'surplus_puis_creuses' },
  autre: { besoin: 2, avant: '', part: 1 },
};

function ucRegleAppareils(hass, c) {
  const out = [];
  const rt = hass && hass.states[c.routage || 'sensor.ucaness_routage'];
  for (const ch of (rt && rt.state !== 'unavailable' && rt.attributes.charges) || [])
    out.push({ id: ch.id, nom: ch.nom || ch.id, puissance: Number(ch.puissance_w) || 1000, usage: ch.usage || 'autre' });
  const rc = hass && hass.states[c.recommandation || 'sensor.ucan_recharge_recommandee'];
  if (rc && rc.state !== 'unavailable' && rc.attributes.puissance_max_w)
    out.push({ id: 'recharge_vehicule', nom: ucT(hass, 'rg_vehicule'), puissance: Number(rc.attributes.puissance_max_w),
      usage: 'recharge_ve', besoin: Number(rc.attributes.besoin_kwh_j) || null, avant: rc.attributes.depart || null });
  out.push({ id: 'autre', nom: ucT(hass, 'rg_autre'), puissance: 2000, usage: 'autre' });
  return out;
}

class UcanessRegleCard extends HTMLElement {
  setConfig(config) {
    this._config = Object.assign({}, config || {});
    this._f = null;
    if (!this.shadowRoot) this.attachShadow({ mode: 'open' });
    this._render();
  }

  set hass(hass) {
    const premier = !this._hass;
    this._hass = hass;
    if (premier) { this._f = null; this._render(); }    // appareils connus seulement avec hass
  }

  getCardSize() { return 6; }

  getGridOptions() { return { columns: 12, rows: 'auto' }; }

  _choisir(app) {
    const d = Object.assign({}, UC_RG_DEFAUTS[app.usage] || UC_RG_DEFAUTS.autre);
    this._f = { app: app.id, puissance: app.puissance / 1000, besoin: app.besoin || d.besoin, avant: app.avant || d.avant,
      mode: d.mode || 'surplus_puis_creuses', part: d.part, modulable: !!d.modulable, jours: (this._f && this._f.jours) || 30 };
    this._res = null;
  }

  _lire() {
    const r = this.shadowRoot;
    const v = (id) => r.querySelector('#' + id);
    Object.assign(this._f, { puissance: Number(v('pu').value), besoin: Number(v('be').value), avant: v('av').value,
      mode: v('mo').value, part: Number(v('pa').value) / 100, modulable: v('md').checked, jours: Number(v('jo').value) });
  }

  async _simuler() {
    this._lire();
    const f = this._f;
    const data = { puissance_w: Math.round(f.puissance * 1000), besoin_kwh: f.besoin, mode: f.mode, part_solaire: f.part,
      modulable: f.modulable, jours: f.jours };
    if (f.avant) data.heure_limite = f.avant.length === 5 ? `${f.avant}:00` : f.avant;
    this._res = { attente: true };
    this._render();
    try {
      const r = await this._hass.callWS({ type: 'call_service', domain: 'ucaness', service: 'simuler_regle', service_data: data, return_response: true });
      this._res = r.response || {};
    } catch (err) {
      this._res = { erreur: ucT(this._hass, 'rg_erreur', { message: (err && err.message) || String(err) }) };
    }
    this._render();
  }

  _resultat() {
    const h = this._hass;
    const r = this._res;
    if (!r) return '';
    if (r.attente) return `<p class="mu">${esc(ucT(h, 'rg_calcul'))}</p>`;
    if (r.erreur) return `<p class="er">${esc(r.erreur)}</p>`;
    const co = r.codes || {};
    const liste = (brut, codes) => (brut || []).map((x, i) => ucTexte(h, (codes || [])[i], x));
    const eur = (x) => `${ucNumber(h, x || 0, 2)} €`;
    const det = r.detail || [];
    const maxi = Math.max(0.1, ...det.map((j) => j.solaire_kwh + j.reseau_kwh));
    const barres = det.map((j) => {
      const s = (j.solaire_kwh / maxi) * 100, g = (j.reseau_kwh / maxi) * 100;
      return `<span class="b${j.atteint ? '' : ' ko'}" title="${esc(j.jour)} · ${esc(ucNumber(h, j.solaire_kwh, 1))} + ${esc(ucNumber(h, j.reseau_kwh, 1))} kWh"><i class="g" style="height:${g}%"></i><i class="s" style="height:${s}%"></i></span>`;
    }).join('');
    return `<div class="rs">
        <div class="kp"><b>${esc(ucT(h, 'rg_tenu', { a: r.jours_atteints, n: r.jours }))}</b>
          ${r.part_solaire !== null && r.part_solaire !== undefined ? `<span>${esc(ucT(h, 'rg_soleil', { p: ucNumber(h, Math.round(r.part_solaire * 100), 0) }))}</span>` : ''}</div>
        <div class="li">${esc(ucT(h, 'rg_energie', { s: ucNumber(h, r.solaire_kwh, 1), g: ucNumber(h, r.reseau_kwh, 1) }))}</div>
        <div class="li">${esc(ucT(h, 'rg_cout', { c: eur(r.cout_eur) }))} · ${esc(ucT(h, 'rg_gain', { g: eur(r.gain_eur) }))}${r.gain_eur_an !== null && r.gain_eur_an !== undefined ? ` · ${esc(ucT(h, 'rg_gain_an', { g: ucNumber(h, r.gain_eur_an, 0) }))}` : ''}</div>
        <div class="ba" role="img" aria-label="${esc(ucT(h, 'rg_legende'))}">${barres}</div>
        <div class="lg"><span class="ls">${esc(ucT(h, 'rg_legende_solaire'))}</span><span class="lr">${esc(ucT(h, 'rg_legende_reseau'))}</span><span class="lk">${esc(ucT(h, 'rg_manque'))}</span></div>
        <details><summary>${esc(ucT(h, 'rg_details'))}</summary>
          <div class="t3">${esc(ucT(h, 'rg_hypotheses'))}</div><ul>${liste(r.hypotheses, co.hypotheses).map((x) => `<li>${esc(x)}</li>`).join('')}</ul>
          <div class="t3">${esc(ucT(h, 'rg_limites'))}</div><ul>${liste(r.limites, co.limites).map((x) => `<li>${esc(x)}</li>`).join('')}</ul>
        </details></div>`;
  }

  _render() {
    if (!this.shadowRoot || !this._config) return;
    const h = this._hass || { states: {} };
    const c = this._config;
    const apps = ucRegleAppareils(h, c);
    if (!this._f || !apps.some((a) => a.id === this._f.app)) this._choisir(apps[0]);
    const f = this._f;
    const opt = (v, l, sel) => `<option value="${esc(v)}"${sel ? ' selected' : ''}>${esc(l)}</option>`;
    this.shadowRoot.innerHTML = `<style>${UC_BASE_CSS}
        :host { display: block; }
        .bx { padding: 12px; border: 1px solid var(--uc-card-border); border-radius: 14px; background: var(--uc-card-bg); display: grid; gap: 10px; }
        h2 { margin: 0; font: 700 18px var(--uc-font); color: var(--uc-value); }
        .mu { margin: 0; font-size: 13px; color: var(--uc-muted); }
        .er { margin: 0; font-size: 13px; color: #F5A3A3; }
        .fm { display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 8px; }
        label { display: grid; gap: 3px; font-size: 12px; color: var(--uc-label); }
        input, select { box-sizing: border-box; width: 100%; min-width: 0; font: inherit; font-size: 14px; color: var(--uc-text); background: rgba(6, 27, 61, .7); border: 1px solid var(--uc-tab-border); border-radius: 8px; padding: 5px 7px; }
        label.ck input { width: auto; }
        .btn { padding: 8px 14px; border: 1px solid #2AB7E2; border-radius: 10px; background: linear-gradient(180deg, #154B84, #0B2C55); color: #fff; font: inherit; font-size: 14px; cursor: pointer; }
        label.ck { grid-auto-flow: column; justify-content: start; align-items: center; gap: 6px; }
        .go { justify-self: start; }
        .rs { display: grid; gap: 6px; padding: 10px; border: 1px solid var(--uc-tab-border); border-radius: 10px; background: rgba(6, 27, 61, .55); }
        .kp { display: flex; flex-wrap: wrap; gap: 6px 14px; align-items: baseline; color: var(--uc-value); }
        .kp b { font-size: 16px; } .kp span { font-size: 13px; color: #FFD27A; }
        .li { font-size: 13px; color: #CFE6FF; }
        .ba { display: flex; align-items: flex-end; gap: 2px; height: 80px; padding-top: 4px; }
        .ba .b { flex: 1; height: 100%; display: flex; flex-direction: column-reverse; position: relative; }
        .ba i { display: block; } .ba .s { background: #F5C542; } .ba .g { background: #4A90D9; }
        .ba .ko::after { content: ''; position: absolute; left: 50%; bottom: -6px; width: 4px; height: 4px; margin-left: -2px; border-radius: 50%; background: #F5A3A3; }
        .lg { display: flex; flex-wrap: wrap; gap: 4px 12px; font-size: 12px; color: var(--uc-muted); margin-top: 4px; }
        .ls::before, .lr::before, .lk::before { content: ''; display: inline-block; width: 9px; height: 9px; margin-right: 4px; border-radius: 2px; }
        .ls::before { background: #F5C542; } .lr::before { background: #4A90D9; } .lk::before { background: #F5A3A3; border-radius: 50%; }
        details summary { cursor: pointer; font-size: 13px; color: var(--uc-label); }
        details ul { margin: 4px 0; padding-left: 18px; font-size: 12px; color: var(--uc-muted); }
        .t3 { font-size: 12px; color: var(--uc-label); margin-top: 4px; }
      </style>
      <div class="bx">
        ${c.show_title === false ? '' : `<h2>${esc(c.title || ucT(h, 'rg_titre'))}</h2>`}
        <p class="mu">${esc(ucT(h, 'rg_note'))}</p>
        <div class="fm">
          <label>${esc(ucT(h, 'rg_appareil'))}<select id="ap">${apps.map((a) => opt(a.id, a.nom, a.id === f.app)).join('')}</select></label>
          <label>${esc(ucT(h, 'rg_puissance'))}<input id="pu" type="number" min="0.05" max="50" step="0.05" value="${esc(f.puissance)}"></label>
          <label>${esc(ucT(h, 'rg_besoin'))}<input id="be" type="number" min="0.1" max="200" step="0.1" value="${esc(f.besoin)}"></label>
          <label>${esc(ucT(h, 'rg_avant'))}<input id="av" type="time" value="${esc(f.avant || '')}"></label>
          <label>${esc(ucT(h, 'rg_mode'))}<select id="mo">${Object.keys(UC_RG_MODES).map((m) => opt(m, ucT(h, UC_RG_MODES[m]), m === f.mode)).join('')}</select></label>
          <label>${esc(ucT(h, 'rg_part'))}<input id="pa" type="number" min="10" max="100" step="5" value="${esc(Math.round(f.part * 100))}"></label>
          <label>${esc(ucT(h, 'rg_jours'))}<select id="jo">${[7, 14, 30, 60].map((n) => opt(n, ucT(h, 'rg_n_jours', { n }), n === f.jours)).join('')}</select></label>
          <label class="ck"><input id="md" type="checkbox"${f.modulable ? ' checked' : ''}>${esc(ucT(h, 'rg_modulable'))}</label>
        </div>
        <button type="button" class="uc-key btn go" id="go">${esc(ucT(h, 'rg_simuler'))}</button>
        ${this._resultat()}
      </div>`;
    const r = this.shadowRoot;
    r.querySelector('#ap').addEventListener('change', (ev) => { this._choisir(apps.find((a) => a.id === ev.target.value) || apps[0]); this._render(); });
    r.querySelector('#go').addEventListener('click', () => this._simuler());
  }
}

/* custom:ucaness-boucles-card : électricité partagée. Recherche, par commune, des opérations d'autoconsommation
 *   collective publiées par les plateformes branchées (service ucaness.chercher_boucles, contrat d'API Ucan).
 *   Aucune liste tenue à la main : chaque fiche cite sa plateforme et sa date. L'adhésion se fait chez la plateforme
 *   (bouton « Rejoindre ») ; l'éligibilité est toujours à vérifier auprès de l'organisateur (PMO).
 *   Vue « Liste » ou « Carte » (fond Plan IGN, un repère par boucle à sa position publiée) sous « Chercher ».
 *   Options : title, show_title (true), rayon_km (20), recrute_seulement (false), vue (liste ou carte). */
/* Fond de carte : Plan IGN v2 (Géoplateforme de l'IGN, licence ouverte Etalab 2.0, sans clé ; couvre la France).
 * Les serveurs d'OpenStreetMap refusent les tuiles demandées depuis Home Assistant (politique d'usage). */
const UC_FOND_IGN = 'https://data.geopf.fr/wmts?SERVICE=WMTS&REQUEST=GetTile&VERSION=1.0.0&LAYER=GEOGRAPHICALGRIDSYSTEMS.PLANIGNV2&STYLE=normal&TILEMATRIXSET=PM&FORMAT=image/png';

class UcanessBouclesCard extends HTMLElement {
  setConfig(config) {
    this._config = Object.assign({}, config || {});
    this._f = { commune: '', rayon: Number(this._config.rayon_km) || 20, recrute: !!this._config.recrute_seulement };
    this._vue = this._config.vue === 'carte' ? 'carte' : 'liste';
    this._choisie = null;                     // fiche mise en avant (appui sur un repère de la carte)
    this._res = null;
    if (!this.shadowRoot) this.attachShadow({ mode: 'open' });
    this._render();
  }

  set hass(hass) {
    const premier = !this._hass;
    this._hass = hass;
    if (premier) { this._render(); this._chercher(); }    // première recherche : la commune de Home Assistant
  }

  getCardSize() { return 6; }

  getGridOptions() { return { columns: 12, rows: 'auto' }; }

  _lire() {
    const r = this.shadowRoot;
    if (!r.querySelector('#co')) return;
    this._f = { commune: r.querySelector('#co').value.trim(), rayon: Number(r.querySelector('#ra').value), recrute: r.querySelector('#rc').checked };
  }

  async _chercher() {
    if (!this._hass) return;
    this._lire();
    const f = this._f;
    const data = { rayon_km: f.rayon, recrute_seulement: f.recrute };
    if (f.commune) data.commune = f.commune;
    this._res = { attente: true };
    this._render();
    try {
      const r = await this._hass.callWS({ type: 'call_service', domain: 'ucaness', service: 'chercher_boucles', service_data: data, return_response: true });
      this._res = r.response || {};
      if (!f.commune && this._res.commune) this._f.commune = this._res.commune.nom || '';
    } catch (err) {
      this._res = { erreur: ucT(this._hass, 'bcl_erreur', { message: (err && err.message) || String(err) }) };
    }
    this._render();
  }

  _fiche(o) {
    const h = this._hass;
    const badge = { oui: ['ok', 'bcl_recrute'], a_confirmer: ['ac', 'bcl_a_confirmer'], non: ['no', 'bcl_ne_recrute_pas'] }[o.recrutement] || ['ac', 'bcl_a_confirmer'];
    const lieu = o.distance_km === null || o.distance_km === undefined ? esc(o.commune)
      : esc(ucT(h, 'bcl_distance', { km: ucNumber(h, o.distance_km, 1), commune: o.commune }));
    const t = o.tarif;
    const tarif = t ? esc(ucT(h, 'bcl_tarif', { prix: ucNumber(h, t.prix_kwh_ttc, Number.isInteger(Math.round(t.prix_kwh_ttc * 1e6) / 1e4) ? 2 : 4) }))
        + (t.ecart_hp_pct !== null && t.ecart_hp_pct !== undefined ? ` · ${esc(ucT(h, 'bcl_ecart_hp', { pct: ucNumber(h, t.ecart_hp_pct, 0) }))}` : '')
      : esc(ucT(h, 'bcl_tarif_a_demander'));
    const prod = o.production && o.production.puissance_kwc ? ` · ${esc(ucT(h, 'bcl_puissance', { kwc: ucNumber(h, o.production.puissance_kwc, 0) }))}` : '';
    const date = String(o.mis_a_jour || '').slice(0, 10);
    return `<li class="fi${this._choisie === o.id ? ' sel' : ''}" data-id="${esc(o.id)}">
        <div class="tt"><b>${esc(o.nom)}</b><span class="bd ${badge[0]}">${esc(ucT(h, badge[1]))}</span></div>
        <div class="li">${lieu} · ${esc(ucT(h, { en_projet: 'bcl_etat_en_projet', en_service: 'bcl_etat_en_service', complete: 'bcl_etat_complete', terminee: 'bcl_etat_terminee' }[o.etat] || 'bcl_etat_en_service'))}${prod}</div>
        <div class="li">${esc(ucT(h, 'bcl_pmo', { nom: (o.pmo && o.pmo.nom) || '' }))}</div>
        <div class="li">${tarif}</div>
        <div class="mu">${esc(ucT(h, 'bcl_eligibilite'))}</div>
        <div class="mu">${esc(ucT(h, 'bcl_source', { plateformes: (o.sources || []).join(', '), date }))}</div>
        <a class="uc-key btn" href="${esc(o.adhesion_url)}" target="_blank" rel="noopener noreferrer">${esc(ucT(h, 'bcl_rejoindre'))}</a>
      </li>`;
  }

  _resultat() {
    const h = this._hass;
    const r = this._res;
    if (!r) return '';
    if (r.attente) return `<p class="mu">${esc(ucT(h, 'bcl_recherche'))}</p>`;
    if (r.erreur === 'commune_introuvable' || (!r.erreur && !r.commune)) return `<p class="er">${esc(ucT(h, 'bcl_commune_introuvable'))}</p>`;
    if (r.erreur) return `<p class="er">${esc(r.erreur)}</p>`;
    const pl = r.plateformes || [];
    const muettes = pl.filter((p) => p.statut !== 'ok');
    const entete = `<p class="mu">${esc(ucT(h, 'bcl_autour', { commune: r.commune.nom, km: r.rayon_km }))}${pl.length ? '' : ` · ${esc(ucT(h, 'bcl_aucune_plateforme'))}`}</p>`
      + (r.demonstration ? `<p class="dm">${esc(ucT(h, 'bcl_demonstration'))}</p>` : '')
      + muettes.map((p) => `<p class="mu">${esc(ucT(h, p.statut === 'cache' ? 'bcl_cache' : 'bcl_muette', { nom: p.nom }))}</p>`).join('');
    const ops = r.operations || [];
    if (!ops.length) {
      const liens = (r.liens || []).map((l) => `<a href="${esc(l.url)}" target="_blank" rel="noopener noreferrer">${esc(l.nom)}</a>`).join(' · ');
      return `${entete}<p class="li">${esc(ucT(h, 'bcl_aucune'))}</p>${liens ? `<p class="li">${esc(ucT(h, 'bcl_ailleurs'))} ${liens}</p>` : ''}`;
    }
    const onglets = `<div class="vu" role="tablist">${['liste', 'carte'].map((v) => `<button type="button" role="tab" class="ov${this._vue === v ? ' on' : ''}" data-vue="${v}" aria-selected="${this._vue === v}">${esc(ucT(h, v === 'liste' ? 'bcl_vue_liste' : 'bcl_vue_carte'))}</button>`).join('')}</div>`;
    if (this._vue === 'carte') {
      const choisie = ops.find((o) => o.id === this._choisie);
      return `${entete}${onglets}${this._carte(r, ops)}${choisie ? `<ul class="ls">${this._fiche(choisie)}</ul>` : `<p class="mu">${esc(ucT(h, 'bcl_carte_aide'))}</p>`}`;
    }
    return `${entete}${onglets}<ul class="ls">${ops.map((o) => this._fiche(o)).join('')}</ul>`;
  }

  /* Carte : fond Plan IGN de la Géoplateforme (licence ouverte Etalab, tuiles 256 px, projection Web Mercator), la commune au centre, le cercle du rayon
   * cherché et un repère par boucle à sa position publiée (couleur selon le recrutement). Sans position, la boucle
   * n'est pas placée (« sans position » en légende). Aucune bibliothèque : quelques images et un SVG. */
  _carte(r, ops) {
    const h = this._hass;
    const centre = (r.commune && r.commune.centre) || ((ops.find((o) => o.position) || {}).position);
    if (!centre) return `<p class="mu">${esc(ucT(h, 'bcl_carte_sans_centre'))}</p>`;
    const W = Math.max(280, Math.round((this.shadowRoot.host.clientWidth || 600) - 26)), H = 300;
    const z = { 2: 13, 10: 11, 20: 10 }[r.rayon_km] || 10;
    const px = (lat, lon) => {
      const n = 256 * 2 ** z, s = Math.sin((lat * Math.PI) / 180);
      return [((lon + 180) / 360) * n, (0.5 - Math.log((1 + s) / (1 - s)) / (4 * Math.PI)) * n];
    };
    const [cx, cy] = px(centre[0], centre[1]);
    const x0 = cx - W / 2, y0 = cy - H / 2;
    const tuiles = [];
    for (let tx = Math.floor(x0 / 256); tx <= Math.floor((x0 + W) / 256); tx++) {
      for (let ty = Math.floor(y0 / 256); ty <= Math.floor((y0 + H) / 256); ty++) {
        const m = 2 ** z;
        tuiles.push(`<img alt="" src="${UC_FOND_IGN}&TILEMATRIX=${z}&TILEROW=${ty}&TILECOL=${((tx % m) + m) % m}" style="left:${Math.round(tx * 256 - x0)}px;top:${Math.round(ty * 256 - y0)}px">`);
      }
    }
    const mParPx = (156543.03392 * Math.cos((centre[0] * Math.PI) / 180)) / 2 ** z;
    const rayonPx = (r.rayon_km * 1000) / mParPx;
    const couleur = { oui: '#2ECC71', a_confirmer: '#F5A623', non: '#9AA7B8' };
    let sansPos = 0;
    const reperes = ops.map((o, i) => {
      if (!o.position) { sansPos += 1; return ''; }
      const [x, y] = px(o.position[0], o.position[1]);
      const X = x - x0, Y = y - y0;
      if (X < -10 || Y < -10 || X > W + 10 || Y > H + 10) return '';
      const sel = this._choisie === o.id;
      return `<g class="rp" data-id="${esc(o.id)}" transform="translate(${X.toFixed(1)} ${Y.toFixed(1)})" tabindex="0" role="button" aria-label="${esc(o.nom)}">
          <title>${esc(o.nom)}${o.pmo && o.pmo.nom ? ` · ${esc(o.pmo.nom)}` : ''}</title>
          <path d="M0 0 C -9 -12 -9 -24 0 -24 C 9 -24 9 -12 0 0 Z" fill="${couleur[o.recrutement] || couleur.a_confirmer}" stroke="${sel ? '#fff' : '#061B3D'}" stroke-width="${sel ? 2.5 : 1.5}"/>
          <text x="0" y="-12" text-anchor="middle" font-size="10" font-weight="700" fill="#061B3D">${i + 1}</text></g>`;
    }).join('');
    const legende = [['oui', 'bcl_recrute'], ['a_confirmer', 'bcl_a_confirmer'], ['non', 'bcl_ne_recrute_pas']]
      .map(([k, cle]) => `<span><i style="background:${couleur[k]}"></i>${esc(ucT(h, cle))}</span>`).join('')
      + (sansPos ? `<span>${esc(ucT(h, 'bcl_sans_position', { n: sansPos }))}</span>` : '');
    return `<div class="ca" style="height:${H}px">${tuiles.join('')}
        <svg width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">
          <circle cx="${W / 2}" cy="${H / 2}" r="${rayonPx.toFixed(1)}" fill="rgba(42,183,226,.08)" stroke="#2AB7E2" stroke-dasharray="6 4"/>
          <circle cx="${W / 2}" cy="${H / 2}" r="5" fill="#2AB7E2" stroke="#fff" stroke-width="2"><title>${esc(r.commune.nom)}</title></circle>
          ${reperes}</svg>
        <a class="osm" href="https://geoservices.ign.fr/cgu-licences" target="_blank" rel="noopener noreferrer">© IGN – Géoplateforme</a></div>
      <div class="lg">${legende}</div>`;
  }

  _render() {
    if (!this.shadowRoot || !this._config) return;
    const h = this._hass || { states: {} };
    const c = this._config;
    const f = this._f;
    this.shadowRoot.innerHTML = `<style>${UC_BASE_CSS}
        :host { display: block; }
        .bx { padding: 12px; border: 1px solid var(--uc-card-border); border-radius: 14px; background: var(--uc-card-bg); display: grid; gap: 10px; }
        h2 { margin: 0; font: 700 18px var(--uc-font); color: var(--uc-value); }
        .mu { margin: 0; font-size: 12px; color: var(--uc-muted); }
        .er { margin: 0; font-size: 13px; color: #F5A3A3; }
        .dm { margin: 0; font-size: 12px; color: #FFD27A; }
        .fm { display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 8px; align-items: end; }
        label { display: grid; gap: 3px; font-size: 12px; color: var(--uc-label); }
        input, select { box-sizing: border-box; width: 100%; min-width: 0; font: inherit; font-size: 14px; color: var(--uc-text); background: rgba(6, 27, 61, .7); border: 1px solid var(--uc-tab-border); border-radius: 8px; padding: 5px 7px; }
        label.ck { grid-auto-flow: column; justify-content: start; align-items: center; gap: 6px; }
        label.ck input { width: auto; }
        .btn { display: inline-block; padding: 7px 13px; border: 1px solid #2AB7E2; border-radius: 10px; background: linear-gradient(180deg, #154B84, #0B2C55); color: #fff; font: inherit; font-size: 14px; cursor: pointer; text-decoration: none; justify-self: start; }
        .ls { list-style: none; margin: 0; padding: 0; display: grid; gap: 8px; }
        .fi { display: grid; gap: 4px; padding: 10px; border: 1px solid var(--uc-tab-border); border-radius: 10px; background: rgba(6, 27, 61, .55); }
        .tt { display: flex; flex-wrap: wrap; gap: 6px 10px; align-items: baseline; color: var(--uc-value); }
        .bd { font-size: 11px; padding: 1px 8px; border-radius: 999px; border: 1px solid; }
        .bd.ok { color: #7EE2A8; border-color: #2E8B57; } .bd.ac { color: #FFD27A; border-color: #B8860B; } .bd.no { color: var(--uc-muted); border-color: var(--uc-tab-border); }
        .li { font-size: 13px; color: #CFE6FF; }
        .li a { color: #7FD3F7; }
        .fi.sel { border-color: #2AB7E2; }
        .vu { display: flex; gap: 6px; }
        .ov { padding: 5px 12px; border: 1px solid var(--uc-tab-border); border-radius: 999px; background: transparent; color: var(--uc-label); font: inherit; font-size: 13px; cursor: pointer; }
        .ov.on { border-color: #2AB7E2; color: #fff; background: rgba(42, 183, 226, .18); }
        .ca { position: relative; overflow: hidden; border-radius: 10px; border: 1px solid var(--uc-tab-border); background: #0B2C55; }
        .ca img { position: absolute; width: 256px; height: 256px; }
        .ca svg { position: absolute; left: 0; top: 0; }
        .ca .rp { cursor: pointer; }
        .osm { position: absolute; right: 4px; bottom: 3px; font-size: 10px; color: #061B3D; background: rgba(255, 255, 255, .8); padding: 0 4px; border-radius: 3px; text-decoration: none; }
        .lg { display: flex; flex-wrap: wrap; gap: 4px 12px; font-size: 12px; color: var(--uc-muted); }
        .lg i { display: inline-block; width: 9px; height: 9px; border-radius: 50%; margin-right: 4px; }
      </style>
      <div class="bx">
        ${c.show_title === false ? '' : `<h2>${esc(c.title || ucT(h, 'bcl_titre'))}</h2>`}
        <p class="mu">${esc(ucT(h, 'bcl_note'))}</p>
        <div class="fm">
          <label>${esc(ucT(h, 'bcl_commune'))}<input id="co" type="text" value="${esc(f.commune)}" placeholder="${esc(ucT(h, 'bcl_commune_aide'))}"></label>
          <label>${esc(ucT(h, 'bcl_rayon'))}<select id="ra">${[2, 10, 20].map((n) => `<option value="${n}"${n === f.rayon ? ' selected' : ''}>${esc(ucT(h, 'bcl_km', { km: n }))}</option>`).join('')}</select></label>
          <label class="ck"><input id="rc" type="checkbox"${f.recrute ? ' checked' : ''}>${esc(ucT(h, 'bcl_filtre_recrute'))}</label>
          <button type="button" class="uc-key btn" id="go">${esc(ucT(h, 'bcl_chercher'))}</button>
        </div>
        ${this._resultat()}
      </div>`;
    const r = this.shadowRoot;
    r.querySelector('#go').addEventListener('click', () => this._chercher());
    r.querySelector('#co').addEventListener('keydown', (ev) => { if (ev.key === 'Enter') this._chercher(); });
    r.querySelectorAll('.ov').forEach((b) => b.addEventListener('click', () => { this._lire(); this._vue = b.dataset.vue; this._render(); }));
    r.querySelectorAll('.rp').forEach((g) => {
      const choisir = () => { this._lire(); this._choisie = g.dataset.id; this._render(); };
      g.addEventListener('click', choisir);
      g.addEventListener('keydown', (ev) => { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); choisir(); } });
    });
  }
}

/* custom:ucaness-superpose-card (lot 4) : historique superposé par appareil sur une journée.
 *   La production solaire en fond (aire jaune), la consommation de la maison (trait cyan) et la puissance de chaque
 *   appareil (un trait par appareil), au pas de 5 minutes (statistiques longues de Home Assistant, moyenne, en W).
 *   Navigation jour par jour ; un appareil se masque en touchant sa légende ; le survol (ou l'appui) affiche les
 *   valeurs de l'instant. Sous le graphique : énergie du jour et durée de marche de chaque appareil.
 *   Options : appareils: [{entity, name, color}], solaire (sensor.uhome_6k_puissance_solaire),
 *   maison (sensor.uhome_puissance_maison, false pour la masquer), seuil_marche_w (20), title, show_title. */
const UC_SUP_COULEURS = ['#FF8A65', '#7FE3A0', '#B39DDB', '#4FC3F7', '#F48FB1', '#FFF176', '#A1887F', '#90A4AE'];
const UC_SUP_PAS = 5 * 60000;
const ucDeuxChiffres = (n) => (n < 10 ? `0${n}` : `${n}`);

/* Séries alignées au pas de 5 min entre debut et fin (null quand rien n'est relevé), énergie (kWh) et durée de marche. */
function ucSuperposeSeries(stats, ids, debutMs, finMs, seuilW) {
  const n = Math.max(0, Math.ceil((finMs - debutMs) / UC_SUP_PAS));
  const out = {};
  for (const id of ids) {
    const v = new Array(n).fill(null);
    for (const p of (stats && stats[id]) || []) {
      const t = typeof p.start === 'number' ? p.start : Date.parse(p.start);
      const i = Math.floor((t - debutMs) / UC_SUP_PAS);
      if (i >= 0 && i < n && typeof p.mean === 'number') v[i] = p.mean;
    }
    let wh = 0, marche = 0;
    for (const x of v) if (x !== null) { wh += x * (UC_SUP_PAS / 3600000); if (x >= seuilW) marche += 1; }
    out[id] = { v, kwh: wh / 1000, marche_min: marche * 5 };
  }
  return { n, series: out };
}

class UcanessSuperposeCard extends HTMLElement {
  setConfig(config) {
    this._config = Object.assign({ solaire: 'sensor.uhome_6k_puissance_solaire', maison: 'sensor.uhome_puissance_maison', seuil_marche_w: 20 }, config || {});
    this._jour = 0;            // 0 = aujourd'hui, -1 = hier…
    this._caches = new Set();
    this._data = null;
    if (!this.shadowRoot) this.attachShadow({ mode: 'open' });
    this._render();
  }

  set hass(hass) {
    const premier = !this._hass;
    this._hass = hass;
    if (premier) this._charger();
  }

  getCardSize() { return 6; }

  getGridOptions() { return { columns: 12, rows: 'auto' }; }

  _appareils() {
    return (this._config.appareils || []).map((a, i) => (typeof a === 'string' ? { entity: a } : a))
      .filter((a) => a && a.entity)
      .map((a, i) => ({ entity: a.entity, color: a.color || UC_SUP_COULEURS[i % UC_SUP_COULEURS.length],
        name: a.name || ((this._hass && this._hass.states[a.entity] && this._hass.states[a.entity].attributes.friendly_name) || a.entity) }));
  }

  _bornes() {
    const d = new Date(); d.setHours(0, 0, 0, 0); d.setDate(d.getDate() + this._jour);
    const f = new Date(d); f.setDate(f.getDate() + 1);
    return { debut: d.getTime(), fin: Math.min(f.getTime(), Date.now()), finJour: f.getTime() };
  }

  async _charger() {
    const h = this._hass;
    if (!h || typeof h.callWS !== 'function') { this._render(); return; }
    const c = this._config;
    const ids = [c.solaire, c.maison || null, ...this._appareils().map((a) => a.entity)].filter(Boolean);
    const b = this._bornes();
    this._data = { attente: true };
    this._render();
    try {
      const stats = await h.callWS({ type: 'recorder/statistics_during_period', start_time: new Date(b.debut).toISOString(),
        end_time: new Date(b.fin).toISOString(), period: '5minute', statistic_ids: ids, types: ['mean'], units: { power: 'W' } }) || {};
      this._data = { b, ...ucSuperposeSeries(stats, ids, b.debut, b.finJour, Number(c.seuil_marche_w) || 20) };
    } catch (err) {
      this._data = { erreur: (err && err.message) || String(err) };
    }
    this._render();
  }

  _graphique() {
    const h = this._hass;
    const c = this._config;
    const d = this._data;
    const W = 720, H = 240, g = 44, dr = 12, ht = 14, bas = 26;
    const n = d.n;
    const visibles = [c.solaire, c.maison, ...this._appareils().map((a) => a.entity)].filter((id) => id && !this._caches.has(id));
    let maxi = 100;
    for (const id of visibles) for (const x of d.series[id].v) if (x !== null && x > maxi) maxi = x;
    const pasAxe = [100, 200, 250, 500, 1000, 2000, 2500, 5000, 10000].find((p) => maxi / p <= 5) || 20000;
    maxi = Math.ceil(maxi / pasAxe) * pasAxe;
    const X = (i) => g + (i / n) * (W - g - dr);
    const Y = (w) => ht + (1 - w / maxi) * (H - ht - bas);
    const trace = (v) => {
      let p = '', ouvert = false;
      v.forEach((x, i) => { if (x === null) { ouvert = false; return; } p += `${ouvert ? 'L' : 'M'}${X(i + 0.5).toFixed(1)},${Y(x).toFixed(1)}`; ouvert = true; });
      return p;
    };
    const aire = (v) => {
      let p = '';
      let seg = [];
      const ferme = () => { if (seg.length) { p += `M${X(seg[0][0] + 0.5).toFixed(1)},${Y(0)}` + seg.map(([i, x]) => `L${X(i + 0.5).toFixed(1)},${Y(x).toFixed(1)}`).join('') + `L${X(seg[seg.length - 1][0] + 0.5).toFixed(1)},${Y(0)}Z`; seg = []; } };
      v.forEach((x, i) => { if (x === null) ferme(); else seg.push([i, x]); });
      ferme();
      return p;
    };
    const graduations = Array.from({ length: Math.round(maxi / pasAxe) + 1 }, (_, k) => k * pasAxe);
    const heures = [0, 3, 6, 9, 12, 15, 18, 21, 24];
    let svg = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(ucT(h, 'sup_aria'))}">`;
    svg += graduations.map((w) => `<line x1="${g}" x2="${W - dr}" y1="${Y(w)}" y2="${Y(w)}" class="gr"/><text x="${g - 6}" y="${Y(w) + 4}" class="ax" text-anchor="end">${esc(w >= 1000 ? ucNumber(h, w / 1000, 1) + ' kW' : w + ' W')}</text>`).join('');
    svg += heures.map((hh) => `<text x="${X(hh * 12)}" y="${H - 8}" class="ax" text-anchor="middle">${hh} h</text>`).join('');
    if (!this._caches.has(c.solaire)) svg += `<path d="${aire(d.series[c.solaire].v)}" class="sol"/>`;
    if (c.maison && !this._caches.has(c.maison)) svg += `<path d="${trace(d.series[c.maison].v)}" class="mai"/>`;
    for (const a of this._appareils()) if (!this._caches.has(a.entity)) svg += `<path d="${trace(d.series[a.entity].v)}" fill="none" stroke="${esc(a.color)}" stroke-width="2"/>`;
    svg += `<line class="cur" x1="0" x2="0" y1="${ht}" y2="${H - bas}" visibility="hidden"/><rect class="zone" x="${g}" y="${ht}" width="${W - g - dr}" height="${H - ht - bas}" fill="transparent"/></svg>`;
    return svg;
  }

  _render() {
    if (!this.shadowRoot || !this._config) return;
    const h = this._hass || { states: {} };
    const c = this._config;
    const d = this._data;
    const apps = this._appareils();
    const lang = ucLang(h);
    const b = this._bornes();
    const titreJour = this._jour === 0 ? ucT(h, 'sup_aujourdhui') : this._jour === -1 ? ucT(h, 'sup_hier')
      : new Date(b.debut).toLocaleDateString(lang, { weekday: 'long', day: 'numeric', month: 'long' });
    const legende = [[c.solaire, ucT(h, 'sup_solaire'), '#F5C542'], ...(c.maison ? [[c.maison, ucT(h, 'sup_maison'), '#00D1D6']] : []),
      ...apps.map((a) => [a.entity, a.name, a.color])];
    let corps;
    if (!d || d.attente) corps = `<p class="mu">${esc(ucT(h, 'sup_chargement'))}</p>`;
    else if (d.erreur) corps = `<p class="er">${esc(ucT(h, 'sup_erreur', { message: d.erreur }))}</p>`;
    else if (!apps.length) corps = `<p class="mu">${esc(ucT(h, 'sup_aucun'))}</p>`;
    else {
      corps = `<div class="gf">${this._graphique()}<div class="bulle" hidden></div></div>
        <ul class="tb">${apps.map((a) => { const s = d.series[a.entity]; return `<li><span class="pt" style="background:${esc(a.color)}"></span><span class="nm">${esc(a.name)}</span>
          <span>${esc(ucT(h, 'sup_energie', { e: ucNumber(h, s.kwh, 2) }))}</span><span class="mu">${esc(ucT(h, 'sup_marche', { h: Math.floor(s.marche_min / 60), m: ucDeuxChiffres(s.marche_min % 60) }))}</span></li>`; }).join('')}</ul>`;
    }
    this.shadowRoot.innerHTML = `<style>${UC_BASE_CSS}
        :host { display: block; }
        .bx { padding: 12px; border: 1px solid var(--uc-card-border); border-radius: 14px; background: var(--uc-card-bg); display: grid; gap: 8px; }
        .hd { display: flex; align-items: center; justify-content: space-between; gap: 8px; flex-wrap: wrap; }
        h2 { margin: 0; font: 700 18px var(--uc-font); color: var(--uc-value); }
        .nav { display: flex; align-items: center; gap: 6px; color: #CFE6FF; font-size: 14px; }
        .nav button { background: none; border: 1px solid var(--uc-tab-border); border-radius: 8px; color: #CFE6FF; font: inherit; padding: 2px 10px; cursor: pointer; }
        .nav button:disabled { opacity: .35; cursor: default; }
        .lg { display: flex; flex-wrap: wrap; gap: 6px; }
        .lg button { display: inline-flex; align-items: center; gap: 5px; background: none; border: 1px solid var(--uc-tab-border); border-radius: 12px; padding: 2px 9px; color: #CFE6FF; font: inherit; font-size: 12px; cursor: pointer; }
        .lg button[aria-pressed="false"] { opacity: .4; }
        .lg i { width: 10px; height: 10px; border-radius: 2px; display: inline-block; }
        .gf { position: relative; }
        svg { width: 100%; height: auto; display: block; touch-action: pan-y; }
        .gr { stroke: rgba(125, 171, 205, .18); } .ax { fill: var(--uc-muted); font-size: 11px; }
        .sol { fill: rgba(245, 197, 66, .35); stroke: #F5C542; stroke-width: 1; }
        .mai { fill: none; stroke: #00D1D6; stroke-width: 1.5; stroke-dasharray: 4 3; }
        .cur { stroke: rgba(255, 255, 255, .5); }
        .bulle { position: absolute; top: 4px; padding: 6px 8px; border: 1px solid var(--uc-tab-border); border-radius: 8px; background: rgba(6, 27, 61, .92); font-size: 12px; color: #CFE6FF; pointer-events: none; white-space: nowrap; }
        .tb { list-style: none; margin: 0; padding: 0; display: grid; gap: 4px; font-size: 13px; color: #CFE6FF; }
        .tb li { display: grid; grid-template-columns: 12px 1fr auto auto; gap: 8px; align-items: center; }
        .pt { width: 10px; height: 10px; border-radius: 50%; }
        .mu { color: var(--uc-muted); margin: 0; font-size: 13px; } .er { color: #F5A3A3; margin: 0; font-size: 13px; }
      </style>
      <div class="bx">
        <div class="hd">${c.show_title === false ? '<span></span>' : `<h2>${esc(c.title || ucT(h, 'sup_titre'))}</h2>`}
          <div class="nav"><button type="button" id="av" aria-label="${esc(ucT(h, 'sup_precedent'))}">‹</button><span>${esc(titreJour)}</span>
            <button type="button" id="ap" aria-label="${esc(ucT(h, 'sup_suivant'))}"${this._jour >= 0 ? ' disabled' : ''}>›</button></div></div>
        <div class="lg">${legende.map(([id, nom, coul]) => `<button type="button" data-id="${esc(id)}" aria-pressed="${!this._caches.has(id)}"><i style="background:${esc(coul)}"></i>${esc(nom)}</button>`).join('')}</div>
        ${corps}
      </div>`;
    const r = this.shadowRoot;
    r.querySelector('#av').addEventListener('click', () => { this._jour -= 1; this._charger(); });
    r.querySelector('#ap').addEventListener('click', () => { if (this._jour < 0) { this._jour += 1; this._charger(); } });
    r.querySelectorAll('.lg button').forEach((bt) => bt.addEventListener('click', () => {
      const id = bt.dataset.id;
      if (this._caches.has(id)) this._caches.delete(id); else this._caches.add(id);
      this._render();
    }));
    const zone = r.querySelector('.zone');
    if (zone && d && d.series) {
      const svg = r.querySelector('svg'), cur = r.querySelector('.cur'), bulle = r.querySelector('.bulle');
      const montrer = (ev) => {
        const box = svg.getBoundingClientRect();
        const x = ((ev.clientX - box.left) / box.width) * 720;
        const i = Math.max(0, Math.min(d.n - 1, Math.floor(((x - 44) / (720 - 44 - 12)) * d.n)));
        cur.setAttribute('x1', x); cur.setAttribute('x2', x); cur.setAttribute('visibility', 'visible');
        const t = new Date(d.b.debut + i * UC_SUP_PAS);
        const val = (id) => { const v = d.series[id] && d.series[id].v[i]; return v === null || v === undefined ? '—' : `${ucNumber(h, Math.round(v), 0)} W`; };
        bulle.innerHTML = `<b>${esc(t.toLocaleTimeString(lang, { hour: '2-digit', minute: '2-digit' }))}</b><br>` +
          legende.filter(([id]) => !this._caches.has(id)).map(([id, nom]) => `${esc(nom)} : ${esc(val(id))}`).join('<br>');
        bulle.hidden = false;
        bulle.style.left = `${Math.min(box.width - 160, Math.max(0, ev.clientX - box.left + 10))}px`;
      };
      zone.addEventListener('pointermove', montrer);
      zone.addEventListener('pointerdown', montrer);
      zone.addEventListener('pointerleave', () => { cur.setAttribute('visibility', 'hidden'); bulle.hidden = true; });
    }
  }
}

const UC_CARDS = [
  ['ucaness-layout-card', UcanessLayoutCard, ucT(null, 'carte_layout_nom'), ucT(null, 'carte_layout_desc')],
  ['ucaness-header-card', UcanessHeaderCard, ucT(null, 'carte_header_nom'), ucT(null, 'carte_header_desc')],
  ['ucaness-panel-card', UcanessPanelCard, ucT(null, 'carte_panel_nom'), ucT(null, 'carte_panel_desc')],
  ['ucaness-flow-card', UcanessFlowCard, ucT(null, 'carte_flow_nom'), ucT(null, 'carte_flow_desc')],
  ['ucaness-note-card', UcanessNoteCard, ucT(null, 'carte_note_nom'), ucT(null, 'carte_note_desc')],
  ['ucaness-soc-card', UcanessSocCard, ucT(null, 'carte_soc_nom'), ucT(null, 'carte_soc_desc')],
  ['ucaness-app-card', UcanessAppCard, ucT(null, 'carte_app_nom'), ucT(null, 'carte_app_desc')],
  ['ucaness-status-card', UcanessStatusCard, ucT(null, 'carte_status_nom'), ucT(null, 'carte_status_desc')],
  ['ucaness-stats-card', UcanessStatsCard, ucT(null, 'carte_stats_nom'), ucT(null, 'carte_stats_desc')],
  ['ucaness-info-card', UcanessInfoCard, ucT(null, 'carte_info_nom'), ucT(null, 'carte_info_desc')],
  ['ucaness-shortcuts-card', UcanessShortcutsCard, ucT(null, 'carte_shortcuts_nom'), ucT(null, 'carte_shortcuts_desc')],
  ['ucaness-detail-card', UcanessDetailCard, ucT(null, 'carte_detail_nom'), ucT(null, 'carte_detail_desc')],
  ['ucaness-ucan-card', UcanessUcanCard, ucT(null, 'carte_ucan_nom'), ucT(null, 'carte_ucan_desc')],
  ['ucaness-hours-card', UcanessHoursCard, ucT(null, 'carte_hours_nom'), ucT(null, 'carte_hours_desc')],
  ['ucaness-vehicle-card', UcanessVehicleCard, ucT(null, 'carte_vehicle_nom'), ucT(null, 'carte_vehicle_desc')],
  ['ucaness-appareil-card', UcanessAppareilCard, ucT(null, 'carte_appareil_nom'), ucT(null, 'carte_appareil_desc')],
  ['ucaness-appareils-card', UcanessAppareilsCard, ucT(null, 'carte_appareils_nom'), ucT(null, 'carte_appareils_desc')],
  ['ucaness-bilan-card', UcanessBilanCard, ucT(null, 'carte_bilan_nom'), ucT(null, 'carte_bilan_desc')],
  ['ucaness-forecast-card', UcanessForecastCard, ucT(null, 'carte_forecast_nom'), ucT(null, 'carte_forecast_desc')],
  ['ucaness-gauge-card', UcanessGaugeCard, ucT(null, 'carte_gauge_nom'), ucT(null, 'carte_gauge_desc')],
  ['ucaness-trophees-card', UcanessTropheesCard, ucT(null, 'carte_trophees_nom'), ucT(null, 'carte_trophees_desc')],
  ['ucaness-bilan-periode-card', UcanessBilanPeriodeCard, ucT(null, 'carte_bilan_periode_nom'), ucT(null, 'carte_bilan_periode_desc')],
  ['ucaness-regle-card', UcanessRegleCard, ucT(null, 'carte_regle_nom'), ucT(null, 'carte_regle_desc')],
  ['ucaness-boucles-card', UcanessBouclesCard, ucT(null, 'carte_boucles_nom'), ucT(null, 'carte_boucles_desc')],
  ['ucaness-superpose-card', UcanessSuperposeCard, ucT(null, 'carte_superpose_nom'), ucT(null, 'carte_superpose_desc')],
  ['ucaness-commandes-card', UcanessCommandesCard, ucT(null, 'carte_commandes_nom'), ucT(null, 'carte_commandes_desc')],
];

for (const [tag, cls, name, description] of UC_CARDS) {
  if (!customElements.get(tag)) customElements.define(tag, cls);
  window.customCards = window.customCards || [];
  if (!window.customCards.some((c) => c.type === tag)) {
    window.customCards.push({ type: tag, name, description, preview: false });
  }
}

console.info(`%c UCANESS HOME ASSISTANT %c ${UC_VERSION} `, 'background:#0B4F8F;color:#fff;font-weight:700', 'background:#00D1D6;color:#06203F');

export { UcanessSuperposeCard, ucSuperposeSeries, UcanessRegleCard, ucRegleAppareils, UC_SILHOUETTES_ABSENTES, ucVehiculePilotage, ucBilanParJour, UcanessBilanPeriodeCard, ucBilanCalcul, ucBilanBornes, ucBilanEntites, ucProv, ucApprox, ucProvTitre, ucDisplay, ucTexte, UcanessCommandesCard, UcanessActivation, ucActiver, ucActDefauts, ucCommandes, ucReste, UcanessFlowCard, UcanessNoteCard, UcanessPanelCard, UcanessLayoutCard, UcanessHeaderCard, UcanessSocCard, UcanessAppCard, UcanessStatusCard, UcanessStatsCard, UcanessInfoCard, UcanessShortcutsCard, UcanessDetailCard, UcanessHoursCard, UcanessUcanCard, UcanessVehicleCard, UcanessAppareilCard, UcanessAppareilsCard, UcanessBilanCard, UcanessForecastCard, UcanessGaugeCard, ucBilanJour, ucVoisin, ucPhoto, ucAssist, ucSoleil, ucReplayFrames, ucTrophees, UcanessTropheesCard, UcanessAppareilsStrategy, ucAppareilsCartes, ucCarSvg, ucMasqueFondUni, ucUcanSvg, ucMiniMarkdown, ucWatts, ucNum, ucChanged, ucFormat, UC_LIGHT, UC_VERSION };
