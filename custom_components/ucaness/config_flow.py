"""Assistant de configuration : identifiants UCANESS + ID EMS de l'appareil."""
from __future__ import annotations

import time
from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.const import CONF_EMAIL, CONF_PASSWORD
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    ColorRGBSelector,
    EntitySelector,
    EntitySelectorConfig,
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
    TimeSelector,
)

from .api import UcanessApiError, UcanessAuthError, UcanessClient, UcanessError, hash_password
from . import vehicules
from .reglages import CONF_REGLAGES
from .mesure_ha import CONF_MESURE, candidats as candidats_compteur, config as config_mesure
from .routage_ha import CONF_ROUTAGE
from .boucles_ha import CONF_BOUCLES, plateformes as plateformes_boucles
from .couplage_ac_ha import CONF_COUPLAGE, candidats as candidats_passerelle, config as config_couplage
from . import couplage_ac
from .routage import MODES as MODES_ROUTAGE
from . import ballon, recharge
from .reglages import valeur as valeur_reglage
from .recharge_ha import CONF_RECHARGE, reperer as reperer_recharge, reperer_branche
from .vehicule_ha import CONF_VEHICULE, DEFAUTS as DEFAUTS_VEHICULE, couleur_hex, couleur_rgb
from .const import (
    CONF_APP_KEY,
    CONF_APP_SECRET,
    CONF_DEV_SN,
    CONF_DEVICE_CODE,
    CONF_PASSWORD_MD5,
    CONF_SCAN_INTERVAL,
    CONF_WRITE_ENABLED,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    MIN_SCAN_INTERVAL,
)


# Mot de passe du portail : saisie masquée (connexion et réauthentification).
CHAMP_MOT_DE_PASSE = TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD))


async def _validate(hass: HomeAssistant, email: str, password_md5: str, device_code: str) -> dict[str, Any]:
    client = UcanessClient(async_get_clientsession(hass), email, password_md5)
    try:
        await client.login()
    except UcanessApiError as err:
        # Panne du service à la connexion : ni un mauvais mot de passe, ni un appareil introuvable.
        raise UcanessError(str(err)) from err
    detail = await client.get_detail(device_code)
    info = detail.get("device_info") or {}
    return {"name": info.get("device_name") or f"UHome {device_code}", "dev_sn": info.get("dev_sn")}


class UcanessConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None):
        errors: dict[str, str] = {}
        if user_input is not None:
            email = user_input[CONF_EMAIL].strip()
            code = user_input[CONF_DEVICE_CODE].strip()
            password_md5 = hash_password(user_input[CONF_PASSWORD])
            try:
                info = await _validate(self.hass, email, password_md5, code)
            except UcanessAuthError:
                errors["base"] = "invalid_auth"
            except UcanessApiError:
                errors["base"] = "device_not_found"
            except UcanessError:
                errors["base"] = "cannot_connect"
            else:
                await self.async_set_unique_id(code)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=info["name"],
                    data={
                        CONF_EMAIL: email,
                        CONF_PASSWORD_MD5: password_md5,
                        CONF_DEVICE_CODE: code,
                        CONF_DEV_SN: info["dev_sn"],
                    },
                )
        schema = vol.Schema(
            {
                vol.Required(CONF_EMAIL): str,
                vol.Required(CONF_PASSWORD): CHAMP_MOT_DE_PASSE,
                vol.Required(CONF_DEVICE_CODE): str,
            }
        )
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)

    async def async_step_reauth(self, entry_data: dict[str, Any]):
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(self, user_input: dict[str, Any] | None = None):
        entry = self.hass.config_entries.async_get_entry(self.context["entry_id"])
        errors: dict[str, str] = {}
        if user_input is not None and entry is not None:
            password_md5 = hash_password(user_input[CONF_PASSWORD])
            try:
                await _validate(self.hass, entry.data[CONF_EMAIL], password_md5, entry.data[CONF_DEVICE_CODE])
            except UcanessAuthError:
                errors["base"] = "invalid_auth"
            except UcanessError:
                errors["base"] = "cannot_connect"
            else:
                self.hass.config_entries.async_update_entry(entry, data={**entry.data, CONF_PASSWORD_MD5: password_md5})
                await self.hass.config_entries.async_reload(entry.entry_id)
                return self.async_abort(reason="reauth_successful")
        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=vol.Schema({vol.Required(CONF_PASSWORD): CHAMP_MOT_DE_PASSE}),
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: config_entries.ConfigEntry):
        return UcanessOptionsFlow()


class UcanessOptionsFlow(config_entries.OptionsFlow):
    """Options : fréquence d'interrogation, clé d'application UCanpower, écriture autorisée."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None):
        options = self.config_entry.options
        if user_input is not None:
            data = {
                CONF_SCAN_INTERVAL: user_input[CONF_SCAN_INTERVAL],
                CONF_APP_KEY: (user_input.get(CONF_APP_KEY) or "").strip(),
                # Champ laissé vide : on garde le secret déjà enregistré.
                CONF_APP_SECRET: (user_input.get(CONF_APP_SECRET) or "").strip() or options.get(CONF_APP_SECRET, ""),
                CONF_WRITE_ENABLED: bool(user_input.get(CONF_WRITE_ENABLED, False)),
            }
            # Les réglages du pilotage (reglages.py) et le véhicule vivent aussi dans les options : on les garde.
            for cle in (CONF_REGLAGES, CONF_VEHICULE, CONF_MESURE, CONF_ROUTAGE, CONF_RECHARGE, CONF_BOUCLES, CONF_COUPLAGE):
                if cle in options:
                    data[cle] = options[cle]
            self._data = data
            # Étapes cochées, dans cet ordre ; le véhicule (qui crée l'entrée) vient toujours en dernier.
            self._etapes = [etape for case, etape in (
                ("configurer_mesure", self.async_step_mesure_reseau),
                ("configurer_passerelle", self.async_step_passerelle_pv),
                ("configurer_routage", self.async_step_routage_usage),
                ("configurer_recharge", self.async_step_recharge_equipement),
                ("configurer_boucles", self.async_step_boucles),
                ("configurer_vehicule", self.async_step_vehicule_marque),
            ) if user_input.get(case)]
            return await self._suivante()
        schema = vol.Schema(
            {
                vol.Required(
                    CONF_SCAN_INTERVAL, default=options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)
                ): vol.All(vol.Coerce(int), vol.Range(min=MIN_SCAN_INTERVAL, max=3600)),
                vol.Optional(CONF_APP_KEY, default=options.get(CONF_APP_KEY, "")): str,
                vol.Optional(CONF_APP_SECRET, default=""): TextSelector(
                    TextSelectorConfig(type=TextSelectorType.PASSWORD)
                ),
                vol.Required(CONF_WRITE_ENABLED, default=options.get(CONF_WRITE_ENABLED, False)): bool,
                vol.Optional("configurer_mesure", default=False): bool,
                vol.Optional("configurer_passerelle", default=False): bool,
                vol.Optional("configurer_routage", default=False): bool,
                vol.Optional("configurer_recharge", default=False): bool,
                vol.Optional("configurer_boucles", default=False): bool,
                vol.Optional("configurer_vehicule", default=False): bool,
            }
        )
        return self.async_show_form(step_id="init", data_schema=schema)

    # ---------------------------------------------------------------- électricité partagée (plateformes)

    async def async_step_boucles(self, user_input: dict[str, Any] | None = None):
        """Plateformes qui exposent le contrat d'API Ucan : une par passage ; démonstration (données fictives)."""
        actuel = dict(self._data.get(CONF_BOUCLES) or {})
        liste = plateformes_boucles(self._data)
        erreurs: dict[str, str] = {}
        if user_input is not None:
            if user_input.get("retirer"):
                liste = []
            nom, url = (user_input.get("nom") or "").strip(), (user_input.get("url") or "").strip().rstrip("/")
            if nom or url:
                if not nom or not url.startswith("https://"):
                    erreurs["url"] = "adresse_invalide"
                else:
                    liste = [p for p in liste if p["nom"] != nom] + [
                        {"nom": nom, "url": url, "cle": (user_input.get("cle") or "").strip()}]
            if not erreurs:
                self._data[CONF_BOUCLES] = {**actuel, "plateformes": liste,
                                            "demonstration": bool(user_input.get("demonstration"))}
                return await self._suivante()
        schema = vol.Schema({
            vol.Optional("nom", default=""): str,
            vol.Optional("url", default=""): str,
            vol.Optional("cle", default=""): TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD)),
            vol.Optional("retirer", default=False): bool,
            vol.Optional("demonstration", default=bool(actuel.get("demonstration"))): bool,
        })
        return self.async_show_form(
            step_id="boucles", data_schema=schema, errors=erreurs,
            description_placeholders={"plateformes": ", ".join(p["nom"] for p in liste) or "—"})

    async def _suivante(self):
        """Étape cochée suivante, ou enregistrement des options."""
        etapes = getattr(self, "_etapes", [])
        if etapes:
            return await etapes.pop(0)()
        return self.async_create_entry(title="", data=self._data)

    # ---------------------------------------------------------------- recharge du véhicule (profil neutre)

    def _profil(self) -> recharge.Profil:
        if not hasattr(self, "_profil_recharge"):
            self._profil_recharge = recharge.Profil.depuis_dict(self._data.get(CONF_RECHARGE))
        return self._profil_recharge

    async def async_step_recharge_equipement(self, user_input: dict[str, Any] | None = None):
        """Question 1 : comment le véhicule est-il rechargé ? Les équipements repérés sont proposés."""
        candidats = {f"repere_{i}": c for i, c in enumerate(reperer_recharge(self.hass))}
        p = self._profil()
        if user_input is not None:
            choix = user_input["equipement"]
            p.phases = int(user_input.get("phases", p.phases))
            p.puissance_souscrite_kva = user_input.get("puissance_souscrite_kva") or None
            if choix in candidats:
                self._profil_recharge = p = recharge.depuis_candidat(candidats[choix], p)
            else:
                p.type = choix
            if p.type == recharge.AUCUN:
                return await self._enregistrer_recharge()
            return await getattr(self, f"async_step_recharge_{p.type}")()
        options = [{"value": cle, "label": f"{c.nom} ({c.type})"} for cle, c in candidats.items()]
        options += [{"value": t, "label": t} for t in (recharge.BORNE, recharge.PRISE, recharge.SUIVI, recharge.AUCUN)]
        defaut = next(iter(candidats), None) or (p.type if p.type != recharge.AUCUN else recharge.BORNE)
        schema = vol.Schema({
            vol.Required("equipement", default=defaut): SelectSelector(SelectSelectorConfig(
                options=options, translation_key="equipement_recharge", mode=SelectSelectorMode.LIST)),
            vol.Required("phases", default=str(p.phases)): SelectSelector(SelectSelectorConfig(
                options=["1", "3"], translation_key="phases", mode=SelectSelectorMode.LIST)),
            vol.Optional("puissance_souscrite_kva", description={"suggested_value": p.puissance_souscrite_kva}): NumberSelector(
                NumberSelectorConfig(min=3, max=36, step=1, unit_of_measurement="kVA", mode=NumberSelectorMode.BOX)),
        })
        return self.async_show_form(step_id="recharge_equipement", data_schema=schema, description_placeholders={
            "reperes": ", ".join(c.nom for c in candidats.values()) or "—"})

    async def async_step_recharge_borne(self, user_input: dict[str, Any] | None = None):
        """Borne pilotable : consigne d'intensité (et/ou marche-arrêt), mesures, plage d'intensité."""
        p = self._profil()
        errors: dict[str, str] = {}
        if user_input is not None:
            p.intensite = user_input.get("intensite") or None
            p.commande = user_input.get("commande") or None
            p.puissance = user_input.get("puissance") or None
            p.energie = user_input.get("energie") or None
            p.branche = user_input.get("branche") or None
            p.intensite_min_a = int(user_input["intensite_min_a"])
            p.intensite_max_a = int(user_input["intensite_max_a"])
            errors = recharge.valider(p)
            if not errors:
                return await self._enregistrer_recharge()
        schema = vol.Schema({
            vol.Optional("intensite", description={"suggested_value": p.intensite}): EntitySelector(
                EntitySelectorConfig(domain="number")),
            vol.Optional("commande", description={"suggested_value": p.commande}): EntitySelector(
                EntitySelectorConfig(domain=["switch", "button", "input_boolean"])),
            vol.Optional("puissance", description={"suggested_value": p.puissance}): EntitySelector(
                EntitySelectorConfig(domain="sensor", device_class="power")),
            vol.Optional("energie", description={"suggested_value": p.energie}): EntitySelector(
                EntitySelectorConfig(domain="sensor", device_class="energy")),
            vol.Optional("branche", description={"suggested_value": p.branche or next(iter(reperer_branche(self.hass)), None)}): EntitySelector(
                EntitySelectorConfig(domain=["binary_sensor", "sensor", "select"])),
            vol.Required("intensite_min_a", default=p.intensite_min_a): NumberSelector(NumberSelectorConfig(
                min=recharge.INTENSITE_MIN_A, max=recharge.INTENSITE_MAX_A, step=1, unit_of_measurement="A", mode=NumberSelectorMode.BOX)),
            vol.Required("intensite_max_a", default=p.intensite_max_a): NumberSelector(NumberSelectorConfig(
                min=recharge.INTENSITE_MIN_A, max=recharge.INTENSITE_MAX_A, step=1, unit_of_measurement="A", mode=NumberSelectorMode.BOX)),
        })
        return self.async_show_form(step_id="recharge_borne", data_schema=schema, errors=errors)

    async def async_step_recharge_prise(self, user_input: dict[str, Any] | None = None):
        """Prise ou circuit en tout-ou-rien : commande, mesure, puissance, reprise après coupure."""
        p = self._profil()
        errors: dict[str, str] = {}
        if user_input is not None:
            p.commande = user_input.get("commande") or None
            p.puissance = user_input.get("puissance") or None
            ancien_type, p.type_prise = p.type_prise, user_input["type_prise"]
            p.puissance_prise_w = float(user_input["puissance_prise_w"])
            if p.type_prise != ancien_type and p.puissance_prise_w == recharge.PRISE_DEFAUT_W.get(ancien_type):
                p.puissance_prise_w = recharge.PRISE_DEFAUT_W[p.type_prise]    # valeur par défaut du nouveau type
            p.intensite_vehicule = user_input.get("intensite_vehicule") or None
            p.branche = user_input.get("branche") or None
            p.reprise_apres_coupure = {"oui": True, "non": False}.get(user_input.get("reprise"))
            errors = recharge.valider(p)
            if not errors:
                return await self._enregistrer_recharge()
        reprise = {True: "oui", False: "non"}.get(p.reprise_apres_coupure, "inconnu")
        schema = vol.Schema({
            vol.Optional("commande", description={"suggested_value": p.commande}): EntitySelector(
                EntitySelectorConfig(domain=["switch", "input_boolean"])),
            vol.Optional("puissance", description={"suggested_value": p.puissance}): EntitySelector(
                EntitySelectorConfig(domain="sensor", device_class="power")),
            vol.Required("type_prise", default=p.type_prise): SelectSelector(SelectSelectorConfig(
                options=list(recharge.TYPES_PRISE), translation_key="type_prise", mode=SelectSelectorMode.LIST)),
            vol.Optional("intensite_vehicule", description={"suggested_value": p.intensite_vehicule}): EntitySelector(
                EntitySelectorConfig(domain="number")),
            vol.Optional("branche", description={"suggested_value": p.branche or next(iter(reperer_branche(self.hass)), None)}): EntitySelector(
                EntitySelectorConfig(domain=["binary_sensor", "sensor", "select"])),
            vol.Required("puissance_prise_w", default=p.puissance_prise_w): NumberSelector(NumberSelectorConfig(
                min=500, max=3700, step=50, unit_of_measurement="W", mode=NumberSelectorMode.BOX)),
            vol.Required("reprise", default=reprise): SelectSelector(SelectSelectorConfig(
                options=["oui", "non", "inconnu"], translation_key="reprise_recharge", mode=SelectSelectorMode.LIST)),
        })
        return self.async_show_form(step_id="recharge_prise", data_schema=schema, errors=errors)

    async def async_step_recharge_suivi(self, user_input: dict[str, Any] | None = None):
        """Recharge observée seulement : mesure de puissance (et d'énergie)."""
        p = self._profil()
        errors: dict[str, str] = {}
        if user_input is not None:
            p.puissance = user_input.get("puissance") or None
            p.energie = user_input.get("energie") or None
            errors = recharge.valider(p)
            if not errors:
                return await self._enregistrer_recharge()
        schema = vol.Schema({
            vol.Optional("puissance", description={"suggested_value": p.puissance}): EntitySelector(
                EntitySelectorConfig(domain="sensor", device_class="power")),
            vol.Optional("energie", description={"suggested_value": p.energie}): EntitySelector(
                EntitySelectorConfig(domain="sensor", device_class="energy")),
        })
        return self.async_show_form(step_id="recharge_suivi", data_schema=schema, errors=errors)

    async def async_step_recharge_usage(self, user_input: dict[str, Any] | None = None):
        """Habitudes : kilomètres par jour, présence de la voiture en journée, heure de départ."""
        p = self._profil()
        if user_input is not None:
            p.km_jour = user_input.get("km_jour") or None
            p.presence = user_input.get("presence") or None
            p.depart = str(user_input["depart"])[:5] if user_input.get("depart") else None
            p.priorite = int(user_input.get("priorite") or p.priorite)
            return await self._enregistrer_recharge(usage_fait=True)
        schema = vol.Schema({
            vol.Optional("km_jour", description={"suggested_value": p.km_jour}): NumberSelector(NumberSelectorConfig(
                min=0, max=500, step=1, unit_of_measurement="km", mode=NumberSelectorMode.BOX)),
            vol.Optional("presence", description={"suggested_value": p.presence}): SelectSelector(SelectSelectorConfig(
                options=["journee", "soir", "variable"], translation_key="presence_vehicule", mode=SelectSelectorMode.LIST)),
            vol.Optional("depart", description={"suggested_value": f"{p.depart}:00" if p.depart else None}): TimeSelector(),
            vol.Required("priorite", default=p.priorite): NumberSelector(NumberSelectorConfig(
                min=1, max=9, step=1, mode=NumberSelectorMode.BOX)),
        })
        return self.async_show_form(step_id="recharge_usage", data_schema=schema)

    async def _enregistrer_recharge(self, usage_fait: bool = False):
        p = self._profil()
        if p.type in (recharge.BORNE, recharge.PRISE, recharge.SUIVI) and not usage_fait:
            return await self.async_step_recharge_usage()
        p.notes = recharge.remarques(p)
        self._data[CONF_RECHARGE] = p.vers_dict()
        return await self._suivante()

    # ---------------------------------------------------------------- routage du surplus (simulation)

    async def async_step_routage_usage(self, user_input: dict[str, Any] | None = None):
        """Usage de la charge : un chauffe-eau passe par le questionnaire du ballon (ballon.py)."""
        if user_input is not None:
            self._usage = user_input["usage"]
            if self._usage == "chauffe_eau":
                return await self.async_step_routage_ballon()
            self._conseil = None
            return await self.async_step_routage_charge()
        schema = vol.Schema({
            vol.Required("usage", default="chauffe_eau"): SelectSelector(SelectSelectorConfig(
                options=["chauffe_eau", "piscine", "pac", "autre"], translation_key="usage_charge",
                mode=SelectSelectorMode.LIST)),
        })
        return self.async_show_form(step_id="routage_usage", data_schema=schema)

    async def async_step_routage_ballon(self, user_input: dict[str, Any] | None = None):
        """Questionnaire du chauffe-eau : technologie, commande actuelle, plaque, capteurs facultatifs."""
        if user_input is not None:
            mesure_locale = bool((self._data.get(CONF_MESURE) or config_mesure(self.config_entry)).get("entites"))
            self._ballon = {
                "technologie": user_input["technologie"], "commande": user_input["commande"],
                "volume_l": float(user_input["volume_l"]) if user_input.get("volume_l") else None,
                "consigne_c": float(user_input.get("consigne_c") or 55),
                "mesure": user_input.get("mesure") or None, "sonde": user_input.get("sonde") or None,
                "compteur_eau": user_input.get("compteur_eau") or None,
            }
            self._conseil = ballon.conseiller(
                user_input["technologie"], user_input["commande"],
                float(user_input["puissance_w"]) if user_input.get("puissance_w") else None, mesure_locale)
            return await self.async_step_routage_charge()

        def nombre(mini, maxi, pas, unite):
            return NumberSelector(NumberSelectorConfig(min=mini, max=maxi, step=pas, unit_of_measurement=unite,
                                                       mode=NumberSelectorMode.BOX))
        schema = vol.Schema({
            vol.Required("technologie", default=ballon.INCONNU): SelectSelector(SelectSelectorConfig(
                options=list(ballon.TECHNOLOGIES), translation_key="technologie_ballon", mode=SelectSelectorMode.LIST)),
            vol.Required("commande", default=ballon.INCONNU): SelectSelector(SelectSelectorConfig(
                options=list(ballon.COMMANDES), translation_key="commande_ballon", mode=SelectSelectorMode.LIST)),
            vol.Optional("puissance_w"): nombre(100, 6000, 50, "W"),
            vol.Optional("volume_l"): nombre(30, 500, 10, "L"),
            vol.Optional("consigne_c", default=55): nombre(40, 75, 1, "°C"),
            vol.Optional("mesure"): EntitySelector(EntitySelectorConfig(domain="sensor", device_class="power")),
            vol.Optional("sonde"): EntitySelector(EntitySelectorConfig(domain="sensor", device_class="temperature")),
            vol.Optional("compteur_eau"): EntitySelector(EntitySelectorConfig(domain="sensor", device_class="water")),
        })
        return self.async_show_form(step_id="routage_ballon", data_schema=schema)

    def _complement_hc(self) -> list[str] | None:
        """Créneau heures creuses des réglages du contrat, pour le complément du ballon."""
        debut, fin = (valeur_reglage(self.hass, self.config_entry, c) for c in ("hc_debut", "hc_fin"))
        if isinstance(debut, str) and isinstance(fin, str):
            return [debut[:5], fin[:5]]
        return None

    async def async_step_routage_charge(self, user_input: dict[str, Any] | None = None):
        """Une charge sur le surplus (chauffe-eau d'abord). Simulation seulement : rien n'est commandé.

        Une charge déjà déclarée avec la même entité est remplacée ; « Retirer » la supprime."""
        existantes = list((self._data.get(CONF_ROUTAGE) or {}).get("charges") or [])
        if user_input is not None:
            entite = user_input["entite"]
            reste = [c for c in existantes if c.get("id") != entite]
            if not user_input.get("retirer"):
                plage = None
                if user_input.get("plage_debut") and user_input.get("plage_fin"):
                    plage = [str(user_input["plage_debut"])[:5], str(user_input["plage_fin"])[:5]]
                reste.append({
                    "id": entite, "nom": (user_input.get("nom") or "").strip() or entite,
                    "usage": user_input.get("usage", "autre"),
                    "type": user_input.get("type", "resistif"), "priorite": int(user_input["priorite"]),
                    "puissance_w": float(user_input["puissance_w"]), "mode": user_input["mode"],
                    "part_solaire": float(user_input["part_solaire"]) / 100, "plage": plage,
                })
                conseil = getattr(self, "_conseil", None)
                if conseil is not None and reste[-1]["usage"] == "chauffe_eau":
                    reste[-1].update({k: v for k, v in (getattr(self, "_ballon", None) or {}).items() if v is not None})
                    reste[-1]["marche_min_s"] = conseil.marche_min_s
                    if conseil.complement and conseil.objectif_h:
                        reste[-1]["complement"] = self._complement_hc()
                        reste[-1]["objectif_s"] = conseil.objectif_h * 3600
            self._data[CONF_ROUTAGE] = {"charges": sorted(reste, key=lambda c: (c["priorite"], c["id"]))}
            return await self._suivante()
        actuelle = existantes[0] if len(existantes) == 1 else {}
        conseil = getattr(self, "_conseil", None)
        usage = getattr(self, "_usage", None)
        if usage:
            actuelle = next((c for c in existantes if c.get("usage") == usage), {"usage": usage})
        if conseil is not None and conseil.type_charge:
            actuelle = {**actuelle, "usage": "chauffe_eau", "type": conseil.type_charge,
                        "puissance_w": conseil.puissance_w, "part_solaire": conseil.part_solaire,
                        "mode": actuelle.get("mode", "surplus")}

        def nombre(mini, maxi, pas, unite=None):
            cfg = NumberSelectorConfig(min=mini, max=maxi, step=pas, mode=NumberSelectorMode.BOX)
            if unite:
                cfg["unit_of_measurement"] = unite
            return NumberSelector(cfg)
        schema = vol.Schema({
            vol.Required("entite", description={"suggested_value": actuelle.get("id")}): EntitySelector(
                EntitySelectorConfig(domain=["switch", "input_boolean"])),
            vol.Optional("nom", default=actuelle.get("nom", "")): str,
            vol.Required("usage", default=actuelle.get("usage", "chauffe_eau")): SelectSelector(
                SelectSelectorConfig(options=["chauffe_eau", "piscine", "pac", "autre"], translation_key="usage_charge",
                                     mode=SelectSelectorMode.DROPDOWN)),
            vol.Required("type", default=actuelle.get("type", "resistif")): SelectSelector(
                SelectSelectorConfig(options=["resistif", "pac"], translation_key="type_charge", mode=SelectSelectorMode.LIST)),
            vol.Required("puissance_w", default=actuelle.get("puissance_w", 2000)): nombre(100, 11000, 50, "W"),
            vol.Required("priorite", default=actuelle.get("priorite", len(existantes) + 1)): nombre(1, 9, 1),
            vol.Required("mode", default=actuelle.get("mode", "surplus")): SelectSelector(
                SelectSelectorConfig(options=list(MODES_ROUTAGE), translation_key="mode_charge", mode=SelectSelectorMode.DROPDOWN)),
            vol.Required("part_solaire", default=round(100 * actuelle.get("part_solaire", 1.0))): nombre(0, 100, 5, "%"),
            vol.Optional("plage_debut"): TimeSelector(),
            vol.Optional("plage_fin"): TimeSelector(),
            vol.Optional("retirer", default=False): bool,
        })
        return self.async_show_form(step_id="routage_charge", data_schema=schema,
                                    description_placeholders={
                                        "charges": ", ".join(c.get("nom", c.get("id")) for c in existantes) or "—",
                                        "conseil": conseil.texte(self.hass.config.language) if conseil is not None else ""})

    # ---------------------------------------------------------------- compteur au point de raccordement

    async def async_step_mesure_reseau(self, user_input: dict[str, Any] | None = None):
        """Compteur au point de raccordement : une entité totale, ou une par phase (3 au plus).

        Aucune entité : la puissance réseau de l'UHome sert de repli (suivi seulement)."""
        actuel = config_mesure(self.config_entry)
        errors: dict[str, str] = {}
        if user_input is not None:
            entites = list(user_input.get("entites") or [])
            if len(entites) > 3:
                errors["entites"] = "trois_phases_au_plus"
            else:
                self._data[CONF_MESURE] = {"entites": entites, "sens": -1 if user_input.get("sens") == "inverse" else 1}
                return await self._suivante()
        proposees = actuel["entites"] or candidats_compteur(self.hass)[:1]
        schema = vol.Schema({
            vol.Optional("entites", description={"suggested_value": proposees}): EntitySelector(
                EntitySelectorConfig(domain="sensor", device_class="power", multiple=True)),
            vol.Required("sens", default="inverse" if actuel["sens"] == -1 else "normal"): SelectSelector(
                SelectSelectorConfig(options=["normal", "inverse"], translation_key="sens_mesure",
                                     mode=SelectSelectorMode.LIST)),
        })
        return self.async_show_form(step_id="mesure_reseau", data_schema=schema, errors=errors,
                                    description_placeholders={"candidats": ", ".join(candidats_compteur(self.hass)[:5]) or "—"})

    # ---------------------------------------------------------------- passerelle solaire (couplage AC)

    async def async_step_passerelle_pv(self, user_input: dict[str, Any] | None = None):
        """Passerelle des micro-onduleurs déjà présente dans Home Assistant, et type d'installation.

        Lecture seule : l'entité choisie est lue telle quelle (rien n'est recopié ni commandé).
        La connexion est testée avant d'enregistrer : valeur lisible, unité en W ou kW, mesure récente."""
        actuel = config_couplage(dict(self.config_entry.options))
        errors: dict[str, str] = {}
        placeholders = {"candidats": ", ".join(candidats_passerelle(self.hass)[:5]) or "—", "test": "—"}
        if user_input is not None:
            entite = user_input.get("passerelle") or None
            if entite:
                etat = self.hass.states.get(entite)
                test = couplage_ac.etat_passerelle(
                    entite, etat.state if etat else None,
                    etat.attributes.get("unit_of_measurement") if etat else None,
                    etat.last_updated.timestamp() if etat else None, time.time(), None)
                if not test.connectee and not user_input.get("garder_si_muette"):
                    errors["passerelle"] = "passerelle_muette"
                    placeholders["test"] = test.message
            if not errors:
                self._data[CONF_COUPLAGE] = {"passerelle": entite, "topologie": user_input.get("topologie", "auto")}
                return await self._suivante()
        proposee = actuel["passerelle"] or (candidats_passerelle(self.hass)[:1] or [None])[0]
        schema = vol.Schema({
            vol.Optional("passerelle", description={"suggested_value": proposee}): EntitySelector(
                EntitySelectorConfig(domain="sensor", device_class="power")),
            vol.Required("topologie", default=actuel["topologie"]): SelectSelector(
                SelectSelectorConfig(options=list(couplage_ac.CHOIX), translation_key="topologie_solaire",
                                     mode=SelectSelectorMode.LIST)),
            vol.Optional("garder_si_muette", default=False): bool,
        })
        return self.async_show_form(step_id="passerelle_pv", data_schema=schema, errors=errors,
                                    description_placeholders=placeholders)

    # ---------------------------------------------------------------- votre véhicule

    async def _catalogue(self) -> tuple[vehicules.Vehicule, ...]:
        return await self.hass.async_add_executor_job(vehicules.charger_catalogue)

    async def async_step_vehicule_marque(self, user_input: dict[str, Any] | None = None):
        """Les modèles les plus vendus du pays d'abord, puis les marques du catalogue (OpenEV Data),
        « hors catalogue » ou retrait du véhicule."""
        cat = await self._catalogue()
        ventes = await self.hass.async_add_executor_job(vehicules.meilleures_ventes, cat, self.hass.config.country)
        self._preset = {}
        if user_input is not None:
            choix = user_input["marque"]
            if choix == "retirer":
                self._data.pop(CONF_VEHICULE, None)
                return self.async_create_entry(title="", data=self._data)
            if choix == "autre":
                self._modele = None
                return await self.async_step_vehicule_details()
            if choix.startswith("top:"):
                vente = ventes[int(choix[4:])]
                self._preset = {"nom": vente.nom, "gabarit": vente.gabarit}
                if not vente.versions:            # modèle récent, absent du catalogue : valeurs à saisir
                    self._modele = None
                    return await self.async_step_vehicule_details()
                self._marque, self._versions = vente.versions[0].marque, vente.versions
                return await self.async_step_vehicule_modele()
            self._marque, self._versions = choix, None
            return await self.async_step_vehicule_modele()
        actuel = self._data.get(CONF_VEHICULE) or {}
        options = [{"value": f"top:{i}", "label": f"★ {m.nom}"} for i, m in enumerate(ventes)]
        options += [{"value": m, "label": m} for m in vehicules.marques(cat)]
        options.append({"value": "autre", "label": "—"})
        if actuel:
            options.append({"value": "retirer", "label": "×"})
        schema = vol.Schema({vol.Required("marque", default=actuel.get("marque") or vol.UNDEFINED): SelectSelector(
            SelectSelectorConfig(options=options, mode=SelectSelectorMode.DROPDOWN, translation_key="marque_vehicule")
        )})
        source = await self.hass.async_add_executor_job(vehicules.source_ventes, self.hass.config.country)
        return self.async_show_form(step_id="vehicule_marque", data_schema=schema,
                                    description_placeholders={"source": source or "—"})

    async def async_step_vehicule_modele(self, user_input: dict[str, Any] | None = None):
        cat = await self._catalogue()
        if user_input is not None:
            self._modele = vehicules.par_id(cat, user_input["modele"])
            return await self.async_step_vehicule_details()
        liste = list(getattr(self, "_versions", None) or vehicules.de_la_marque(cat, self._marque))
        actuel = (self._data.get(CONF_VEHICULE) or {}).get("id")
        schema = vol.Schema({vol.Required("modele", default=actuel if any(v.id == actuel for v in liste) else vol.UNDEFINED): SelectSelector(
            SelectSelectorConfig(options=[{"value": v.id, "label": f"{v.modele} {v.version} ({v.annee}) · {v.capacite_kwh:g} kWh".replace("  ", " ")} for v in liste],
                                 mode=SelectSelectorMode.DROPDOWN)
        )})
        return self.async_show_form(step_id="vehicule_modele", data_schema=schema,
                                    description_placeholders={"marque": self._marque})

    async def async_step_vehicule_details(self, user_input: dict[str, Any] | None = None):
        """Valeurs proposées par le catalogue, à confirmer ou corriger (la fiche peut se tromper)."""
        actuel = self._data.get(CONF_VEHICULE) or {}
        v = self._modele
        preset = getattr(self, "_preset", None) or {}
        if user_input is not None:
            cfg = {
                "id": v.id if v else None,
                "marque": v.marque if v else None,
                "modele": v.modele if v else None,
                "nom": (user_input.get("nom") or "").strip() or preset.get("nom") or (v.libelle if v else "Véhicule"),
                "gabarit": user_input["gabarit"],
                "couleur": couleur_hex(user_input.get("couleur")),
                "capacite_kwh": float(user_input["capacite_kwh"]),
                "ac_kw": float(user_input["ac_kw"]),
                "phases": int(user_input["phases"]),
                "conso_kwh_100km": float(user_input["conso_kwh_100km"]),
                "soc_cible": float(user_input["soc_cible"]),
                "puissance_borne_kw": float(user_input["puissance_borne_kw"]),
                "entite_soc": user_input.get("entite_soc") or None,
                "image": actuel.get("image", ""),     # photo détourée gardée si le véhicule change
            }
            return self.async_create_entry(title="", data={**self._data, CONF_VEHICULE: cfg})
        meme = actuel if (not v or actuel.get("id") == v.id) else {}
        def defaut(cle, cat):
            return meme.get(cle) if meme.get(cle) is not None else cat
        nombre = lambda mini, maxi, pas, unite: NumberSelector(NumberSelectorConfig(min=mini, max=maxi, step=pas, unit_of_measurement=unite, mode=NumberSelectorMode.BOX))
        schema = vol.Schema({
            vol.Optional("nom", default=defaut("nom", preset.get("nom") or (v.libelle if v else ""))): str,
            vol.Required("gabarit", default=defaut("gabarit", preset.get("gabarit") or (v.gabarit if v else "citadine"))): SelectSelector(
                SelectSelectorConfig(options=list(vehicules.GABARITS), translation_key="gabarit")),
            vol.Required("couleur", default=couleur_rgb(actuel.get("couleur") or DEFAUTS_VEHICULE["couleur"])): ColorRGBSelector(),
            vol.Required("capacite_kwh", default=defaut("capacite_kwh", v.capacite_kwh if v else 50.0)): nombre(5, 250, 0.1, "kWh"),
            vol.Required("ac_kw", default=defaut("ac_kw", v.ac_kw if v else 7.4)): nombre(1, 43, 0.1, "kW"),
            vol.Required("phases", default=str(defaut("phases", v.phases if v else 1))): SelectSelector(
                SelectSelectorConfig(options=["1", "3"], translation_key="phases")),
            vol.Required("conso_kwh_100km", default=defaut("conso_kwh_100km", (v.conso_kwh_100km if v else None) or 17.0)): nombre(5, 60, 0.1, "kWh/100 km"),
            vol.Required("soc_cible", default=actuel.get("soc_cible", DEFAUTS_VEHICULE["soc_cible"])): nombre(20, 100, 5, "%"),
            vol.Required("puissance_borne_kw", default=actuel.get("puissance_borne_kw", DEFAUTS_VEHICULE["puissance_borne_kw"])): nombre(1.4, 22, 0.1, "kW"),
            vol.Optional("entite_soc", description={"suggested_value": actuel.get("entite_soc")}): EntitySelector(
                EntitySelectorConfig(domain="sensor", device_class="battery")),
        })
        return self.async_show_form(step_id="vehicule_details", data_schema=schema,
                                    description_placeholders={"vehicule": v.libelle if v else preset.get("nom") or "—"})
