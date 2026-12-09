"""Einrichtung: Zentrale (automatisch) und je Jalousie ein Eintrag."""
from __future__ import annotations

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.data_entry_flow import section
from homeassistant.helpers import selector

from .const import (
    CONF_CONTACT_CLOSE_DELAY,
    CONF_CONTACTS,
    CONF_COVER_ENTITY,
    CONF_KIND,
    CONF_LUX_DELAY,
    CONF_FREE_CALENDARS,
    CONF_FREE_DAY_PLAN,
    CONF_INVERT,
    CONF_PROFILE_CALENDAR,
    DEFAULT_FREE_DAY_PLAN,
    CONF_LUX_SENSOR,
    CONF_NAME,
    CONF_OWN_PRESETS,
    CONF_PRESETS,
    CONF_VENT_POSITION,
    DEFAULT_CONTACT_CLOSE_DELAY,
    DEFAULT_LUX_DELAY,
    DEFAULT_PRESETS,
    DEFAULT_VENT_POSITION,
    DOMAIN,
    HUB_UNIQUE_ID,
    KIND_HUB,
)
from .coordinator import normalize_presets

PRESET_SELECTOR = selector.ObjectSelector(
    selector.ObjectSelectorConfig(
        multiple=True,
        label_field="position",
        description_field="name",
        translation_key="presets",
        fields={
            "position": {
                "required": True,
                "selector": {"number": {"min": 0, "max": 100, "step": 1, "mode": "box", "unit_of_measurement": "%"}},
            },
            "name": {"required": False, "selector": {"text": {}}},
            "icon": {"required": False, "selector": {"icon": {}}},
        },
    )
)


def _german(hass) -> bool:
    return (hass.config.language or "").startswith("de")


def _configured_covers(hass) -> set[str]:
    return {
        e.data.get(CONF_COVER_ENTITY)
        for e in hass.config_entries.async_entries(DOMAIN)
        if e.data.get(CONF_KIND) != KIND_HUB
    }


class CoverScheduleConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        if config_entry.data.get(CONF_KIND) == KIND_HUB:
            return HubOptionsFlow()
        return CoverOptionsFlow()

    async def async_step_import(self, import_data=None):
        """Zentrale, wird beim ersten Laden automatisch angelegt."""
        await self.async_set_unique_id(HUB_UNIQUE_ID)
        self._abort_if_unique_id_configured()
        return self.async_create_entry(
            title="Cover Control & Schedule – Zentrale" if _german(self.hass) else "Cover Control & Schedule – Hub",
            data={CONF_KIND: KIND_HUB},
            options={CONF_PRESETS: DEFAULT_PRESETS},
        )

    async def async_step_user(self, user_input=None):
        errors: dict[str, str] = {}
        taken = _configured_covers(self.hass)
        if user_input is not None:
            cover = user_input[CONF_COVER_ENTITY]
            if cover in taken:
                errors["base"] = "already_configured"
            else:
                await self.async_set_unique_id(cover)
                self._abort_if_unique_id_configured()
                state = self.hass.states.get(cover)
                friendly = state.attributes.get("friendly_name") if state else cover.split(".")[-1]
                suffix = "Zeitplan" if _german(self.hass) else "Schedule"
                title = (user_input.get(CONF_NAME) or "").strip() or f"{friendly} {suffix}"
                return self.async_create_entry(
                    title=title,
                    data={CONF_COVER_ENTITY: cover, CONF_NAME: title},
                    options={},
                )
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_COVER_ENTITY): selector.EntitySelector(
                        selector.EntitySelectorConfig(domain="cover", exclude_entities=sorted(t for t in taken if t))
                    ),
                    vol.Optional(CONF_NAME): selector.TextSelector(),
                }
            ),
            errors=errors,
        )


def _suggested(options: dict, key: str) -> dict:
    value = options.get(key)
    return {"suggested_value": value} if value not in (None, "", []) else {}


# Einklappbare Abschnitte im Dialog einer Jalousie. Gespeichert wird trotzdem flach.
SECTIONS = {
    "contacts_section": (CONF_CONTACTS, CONF_CONTACT_CLOSE_DELAY, CONF_VENT_POSITION),
    "lux_section": (CONF_LUX_SENSOR, CONF_LUX_DELAY),
    "calendar_section": (CONF_FREE_CALENDARS, CONF_FREE_DAY_PLAN, CONF_PROFILE_CALENDAR),
    "display_section": (CONF_INVERT,),
    "presets_section": (CONF_OWN_PRESETS, CONF_PRESETS),
}
# Felder, die leer bleiben dürfen und dann ganz aus den Optionen verschwinden
_OPTIONAL_ENTITIES = (CONF_LUX_SENSOR, CONF_PROFILE_CALENDAR)


def _flatten(user_input: dict, previous: dict) -> dict:
    """Abschnitte auflösen. Fehlt ein Abschnitt ganz, bleiben seine bisherigen Werte erhalten."""
    flat: dict = {}
    for key, value in user_input.items():
        if key in SECTIONS and isinstance(value, dict):
            flat.update(value)
        else:
            flat[key] = value
    for name, keys in SECTIONS.items():
        if name not in user_input:
            for key in keys:
                if key in previous and key not in flat:
                    flat[key] = previous[key]
    return flat


class CoverOptionsFlow(config_entries.OptionsFlow):
    """Kontakte, Helligkeit, Kalender, Anzeige und Positions-Taster einer Jalousie."""

    async def async_step_init(self, user_input=None):
        opts = self.config_entry.options
        if user_input is not None:
            data = _flatten(user_input, dict(opts))
            data[CONF_PRESETS] = normalize_presets(data.get(CONF_PRESETS))
            for key in _OPTIONAL_ENTITIES:
                if not data.get(key):
                    data.pop(key, None)
            return self.async_create_entry(title="", data=data)

        def _section(name: str, fields: dict, collapsed: bool = True):
            return vol.Required(name), section(vol.Schema(fields), {"collapsed": collapsed})

        contacts = {
            vol.Optional(CONF_CONTACTS, **_suggested(opts, CONF_CONTACTS)): selector.EntitySelector(
                selector.EntitySelectorConfig(domain="binary_sensor", multiple=True)
            ),
            vol.Optional(
                CONF_CONTACT_CLOSE_DELAY, default=opts.get(CONF_CONTACT_CLOSE_DELAY, DEFAULT_CONTACT_CLOSE_DELAY)
            ): selector.NumberSelector(
                selector.NumberSelectorConfig(min=0, max=3600, step=1, unit_of_measurement="s", mode="box")
            ),
            vol.Optional(
                CONF_VENT_POSITION, default=opts.get(CONF_VENT_POSITION, DEFAULT_VENT_POSITION)
            ): selector.NumberSelector(
                selector.NumberSelectorConfig(min=0, max=100, step=1, unit_of_measurement="%", mode="box")
            ),
        }
        lux = {
            vol.Optional(CONF_LUX_SENSOR, **_suggested(opts, CONF_LUX_SENSOR)): selector.EntitySelector(
                selector.EntitySelectorConfig(domain="sensor", device_class="illuminance")
            ),
            vol.Optional(CONF_LUX_DELAY, default=opts.get(CONF_LUX_DELAY, DEFAULT_LUX_DELAY)): selector.NumberSelector(
                selector.NumberSelectorConfig(min=0, max=360, step=1, unit_of_measurement="min", mode="box")
            ),
        }
        calendars = {
            vol.Optional(CONF_FREE_CALENDARS, **_suggested(opts, CONF_FREE_CALENDARS)): selector.EntitySelector(
                selector.EntitySelectorConfig(domain="calendar", multiple=True)
            ),
            vol.Optional(
                CONF_FREE_DAY_PLAN, default=str(opts.get(CONF_FREE_DAY_PLAN, DEFAULT_FREE_DAY_PLAN))
            ): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=[str(i) for i in range(7)], translation_key="weekday", mode="dropdown"
                )
            ),
            vol.Optional(CONF_PROFILE_CALENDAR, **_suggested(opts, CONF_PROFILE_CALENDAR)): selector.EntitySelector(
                selector.EntitySelectorConfig(domain="calendar")
            ),
        }
        display = {
            vol.Optional(CONF_INVERT, default=bool(opts.get(CONF_INVERT, False))): selector.BooleanSelector(),
        }
        presets = {
            vol.Optional(CONF_OWN_PRESETS, default=bool(opts.get(CONF_OWN_PRESETS, False))): selector.BooleanSelector(),
            vol.Optional(CONF_PRESETS, **_suggested(opts, CONF_PRESETS)): PRESET_SELECTOR,
        }
        # Abschnitte mit Inhalt aufgeklappt, sonst eingeklappt
        schema = vol.Schema(
            dict(
                [
                    _section("contacts_section", contacts, collapsed=not opts.get(CONF_CONTACTS)),
                    _section("lux_section", lux, collapsed=not opts.get(CONF_LUX_SENSOR)),
                    _section(
                        "calendar_section",
                        calendars,
                        collapsed=not (opts.get(CONF_FREE_CALENDARS) or opts.get(CONF_PROFILE_CALENDAR)),
                    ),
                    _section("display_section", display, collapsed=not opts.get(CONF_INVERT)),
                    _section("presets_section", presets, collapsed=not opts.get(CONF_OWN_PRESETS)),
                ]
            )
        )
        return self.async_show_form(step_id="init", data_schema=schema)


class HubOptionsFlow(config_entries.OptionsFlow):
    """Positions-Taster für alle Jalousien (eigener Dialog der Zentrale)."""

    async def async_step_init(self, user_input=None):
        return await self.async_step_hub(user_input)

    async def async_step_hub(self, user_input=None):
        opts = self.config_entry.options
        if user_input is not None:
            return self.async_create_entry(
                title="", data={**opts, CONF_PRESETS: normalize_presets(user_input.get(CONF_PRESETS))}
            )
        return self.async_show_form(
            step_id="hub",
            data_schema=vol.Schema(
                {
                    vol.Optional(
                        CONF_PRESETS, default=opts.get(CONF_PRESETS, DEFAULT_PRESETS)
                    ): PRESET_SELECTOR,
                }
            ),
        )
