"""Einrichtung: Zentrale (automatisch) und je Jalousie ein Eintrag."""
from __future__ import annotations


import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.data_entry_flow import section
from homeassistant.helpers import entity_registry as er, selector

from .const import (
    CONF_CONTACT_CLOSE_DELAY,
    CONF_CONTACTS,
    CONF_COVER_ENTITY,
    CONF_KIND,
    CONF_LUX_DELAY,
    CONF_CALENDAR_RULES,
    CONF_OWN_CALENDAR_RULES,
    CONF_FREE_CALENDARS,
    CONF_FREE_DAY_PLAN,
    CONF_INVERT,
    CONF_LOCK_POSITION,
    CONF_SHADE,
    CONF_SHADE_AZIMUTH,
    CONF_SHADE_DELAY,
    CONF_SHADE_ELEV_MAX,
    CONF_SHADE_ELEV_MIN,
    CONF_SHADE_LUX,
    CONF_SHADE_LUX_SENSOR,
    CONF_SHADE_LUX_SUMMER,
    CONF_SHADE_POSITION,
    CONF_SHADE_RANGE_LEFT,
    CONF_SHADE_RANGE_RIGHT,
    CONF_SHADE_RETURN,
    DEFAULT_SHADE_AZIMUTH,
    DEFAULT_SHADE_DELAY,
    DEFAULT_SHADE_ELEV_MAX,
    DEFAULT_SHADE_ELEV_MIN,
    DEFAULT_SHADE_LUX,
    DEFAULT_SHADE_POSITION,
    DEFAULT_SHADE_RANGE,
    DEFAULT_SHADE_RETURN,
    CONF_OUTAGE_ISSUE,
    CONF_OUTAGE_MINUTES,
    DEFAULT_OUTAGE_MINUTES,
    CONF_PROFILE_CALENDAR,
    DEFAULT_FREE_DAY_PLAN,
    CONF_LUX_SENSOR,
    CONF_NAME,
    CONF_OWN_PRESETS,
    CONF_GROUPS,
    CONF_SETTINGS_USERS,
    CTX_ADMIN,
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
from .coordinator import hub_options, normalize_groups, normalize_presets, normalize_rules

WEEKDAYS_DE = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]
WEEKDAYS_EN = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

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


def _own_covers(hass) -> set[str]:
    """Jalousien, die diese Integration selbst anlegt (Gruppen, „Alle Jalousien“)."""
    return {
        e.entity_id
        for e in er.async_get(hass).entities.values()
        if e.platform == DOMAIN and e.domain == "cover"
    }


def _group_selector(hass, groups: list[dict]) -> selector.ObjectSelector:
    """Gruppen ohne eigene Jalousien zur Auswahl; bereits verschachtelte bleiben speicherbar."""
    used = {c for g in groups for c in g["covers"]}
    return selector.ObjectSelector(
        selector.ObjectSelectorConfig(
            multiple=True,
            label_field="name",
            translation_key="groups",
            fields={
                "name": {"required": True, "selector": {"text": {}}},
                "covers": {
                    "required": True,
                    "selector": {
                        "entity": {
                            "domain": "cover",
                            "multiple": True,
                            "exclude_entities": sorted(_own_covers(hass) - used),
                        }
                    },
                },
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
                        selector.EntitySelectorConfig(
                            domain="cover",
                            exclude_entities=sorted({t for t in taken if t} | _own_covers(self.hass)),
                        )
                    ),
                    vol.Optional(CONF_NAME): selector.TextSelector(),
                }
            ),
            errors=errors,
        )


def _suggested(options: dict, key: str) -> dict:
    value = options.get(key)
    # als „description“ übergeben, sonst lehnt voluptuous den Wert ab
    return {"description": {"suggested_value": value}} if value not in (None, "", []) else {}


# Einklappbare Abschnitte im Dialog einer Jalousie. Gespeichert wird trotzdem flach.
SECTIONS = {
    "contacts_section": (CONF_CONTACTS, CONF_CONTACT_CLOSE_DELAY, CONF_VENT_POSITION),
    "lux_section": (CONF_LUX_SENSOR, CONF_LUX_DELAY),
    "calendar_section": (CONF_CALENDAR_RULES, CONF_PROFILE_CALENDAR),
    "display_section": (CONF_INVERT,),
    "notify_section": (CONF_OUTAGE_ISSUE, CONF_OUTAGE_MINUTES),
    "shade_section": (
        CONF_SHADE, CONF_SHADE_AZIMUTH, CONF_SHADE_RANGE_LEFT, CONF_SHADE_RANGE_RIGHT, CONF_SHADE_ELEV_MIN,
        CONF_SHADE_ELEV_MAX, CONF_SHADE_LUX_SENSOR, CONF_SHADE_LUX, CONF_SHADE_LUX_SUMMER, CONF_SHADE_DELAY,
        CONF_SHADE_RETURN, CONF_SHADE_POSITION,
    ),
    "lock_section": (CONF_LOCK_POSITION,),
    "presets_section": (CONF_OWN_PRESETS, CONF_PRESETS),
}
# Felder, die leer bleiben dürfen und dann ganz aus den Optionen verschwinden
_OPTIONAL_ENTITIES = (CONF_LUX_SENSOR, CONF_PROFILE_CALENDAR, CONF_SHADE_LUX_SENSOR)
# Zahlen der Beschattung als ganze Zahlen speichern
_SHADE_INTS = (
    CONF_SHADE_AZIMUTH, CONF_SHADE_RANGE_LEFT, CONF_SHADE_RANGE_RIGHT, CONF_SHADE_ELEV_MIN, CONF_SHADE_ELEV_MAX,
    CONF_SHADE_LUX, CONF_SHADE_LUX_SUMMER, CONF_SHADE_DELAY, CONF_SHADE_RETURN, CONF_SHADE_POSITION,
)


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


def _section(name: str, fields: dict, collapsed: bool = True):
    return vol.Required(name), section(vol.Schema(fields), {"collapsed": collapsed})


def _rule_selector(hass, profiles: list[str]) -> selector.ObjectSelector:
    """Liste der Kalender-Regeln: Kalender → Profil oder Plan eines Wochentags."""
    de = _german(hass)
    options = [{"value": f"profile:{n}", "label": f"Profil: {n}" if de else f"Profile: {n}"} for n in profiles]
    for n in (["Ferien", "Feiertag", "Urlaub"] if de else ["School holidays", "Holiday", "Vacation"]):
        if n not in profiles:
            options.append({"value": f"profile:{n}", "label": f"Profil: {n} (neu)" if de else f"Profile: {n} (new)"})
    days = WEEKDAYS_DE if de else WEEKDAYS_EN
    options += [{"value": f"weekday:{i}", "label": (f"Plan von {d}" if de else f"Plan of {d}")} for i, d in enumerate(days)]
    return selector.ObjectSelector(
        selector.ObjectSelectorConfig(
            multiple=True,
            label_field="calendar",
            description_field="target",
            translation_key="calendar_rules",
            fields={
                "calendar": {"required": True, "selector": {"entity": {"domain": "calendar"}}},
                "target": {
                    "required": True,
                    "selector": {"select": {"options": options, "custom_value": True, "mode": "dropdown"}},
                },
                "icon": {"required": False, "selector": {"icon": {}}},
            },
        )
    )


def _rules_key(rules: list[dict]) -> list[tuple[str, str]]:
    """Regeln zum Vergleichen (ohne Symbol)."""
    return [(r["calendar"], r["target"]) for r in rules or []]


def _rules_text(hass, rules: list[dict]) -> str:
    """Regeln lesbar für Rückfragen, z. B. „Schulferien → Ferien“."""
    if not rules:
        return "–"
    lines = []
    for r in rules:
        st = hass.states.get(r["calendar"])
        cal = st.attributes.get("friendly_name", r["calendar"]) if st else r["calendar"]
        target = r["target"].split(":", 1)[1] if r["target"].startswith("profile:") else r["target"]
        if r["target"].startswith("weekday:"):
            days = WEEKDAYS_DE if _german(hass) else WEEKDAYS_EN
            target = days[int(target.split(":")[1])] if target.split(":")[1].isdigit() else target
        lines.append(f"• {cal} → {target}")
    return "\n".join(lines)


def _profile_names(hass) -> list[str]:
    """Profile aller Jalousien (für die Regeln der Zentrale)."""
    names: list[str] = []
    for c in hass.data.get(DOMAIN, {}).values():
        for n in getattr(c, "profiles", {}) or {}:
            if n not in names:
                names.append(n)
    return names


class CoverOptionsFlow(config_entries.OptionsFlow):
    """Kontakte, Helligkeit, Kalender, Anzeige und Positions-Taster einer Jalousie."""

    async def async_step_init(self, user_input=None):
        opts = self.config_entry.options
        coord = self.hass.data.get(DOMAIN, {}).get(self.config_entry.entry_id)
        if user_input is not None:
            data = _flatten(user_input, dict(opts))
            data[CONF_PRESETS] = normalize_presets(data.get(CONF_PRESETS))
            for key in _OPTIONAL_ENTITIES:
                if not data.get(key):
                    data.pop(key, None)
            # alte Einstellung „freie Tage → Wochentag“ ist in den Kalender-Regeln aufgegangen
            data[CONF_CALENDAR_RULES] = normalize_rules(data.get(CONF_CALENDAR_RULES))
            data.pop(CONF_FREE_CALENDARS, None)
            data.pop(CONF_FREE_DAY_PLAN, None)
            data[CONF_OUTAGE_ISSUE] = bool(data.get(CONF_OUTAGE_ISSUE, True))
            data[CONF_OUTAGE_MINUTES] = int(data.get(CONF_OUTAGE_MINUTES, DEFAULT_OUTAGE_MINUTES))
            data.pop(CONF_OWN_CALENDAR_RULES, None)
            # Beschattung (standardmäßig aus) und Sperre
            data[CONF_SHADE] = bool(data.get(CONF_SHADE, False))
            for key in _SHADE_INTS:
                if data.get(key) is not None:
                    data[key] = int(data[key])
            if data.get(CONF_LOCK_POSITION) in (None, ""):
                data.pop(CONF_LOCK_POSITION, None)
            else:
                data[CONF_LOCK_POSITION] = int(data[CONF_LOCK_POSITION])
            self._pending = data
            # Weicht die Jalousie dadurch neu von der Zentrale ab? Dann erst nachfragen.
            hub = hub_options(self.hass)
            before = coord.calendar_rules if coord else normalize_rules(opts.get(CONF_CALENDAR_RULES))
            if _rules_key(data[CONF_CALENDAR_RULES]) != _rules_key(before) and _rules_key(
                data[CONF_CALENDAR_RULES]
            ) != _rules_key(normalize_rules(hub.get(CONF_CALENDAR_RULES))):
                return await self.async_step_deviation()
            return await self._async_finish()

        return self._show_init(opts, coord)

    async def async_step_deviation(self, user_input=None):
        """Rückfrage: Kalender-Regeln dieser Jalousie weichen dann von der Zentrale ab."""
        return self.async_show_menu(
            step_id="deviation",
            menu_options=["deviation_keep", "deviation_hub"],
            description_placeholders={
                "rules": _rules_text(self.hass, self._pending[CONF_CALENDAR_RULES]),
                "hub": _rules_text(self.hass, normalize_rules(hub_options(self.hass).get(CONF_CALENDAR_RULES))),
            },
        )

    async def async_step_deviation_keep(self, user_input=None):
        return await self._async_finish()

    async def async_step_deviation_hub(self, user_input=None):
        hub = hub_options(self.hass)
        self._pending[CONF_CALENDAR_RULES] = normalize_rules(hub.get(CONF_CALENDAR_RULES))
        if hub.get(CONF_PROFILE_CALENDAR):
            self._pending[CONF_PROFILE_CALENDAR] = hub[CONF_PROFILE_CALENDAR]
        else:
            self._pending.pop(CONF_PROFILE_CALENDAR, None)
        return await self._async_finish()

    async def _async_finish(self):
        data = self._pending
        coord = self.hass.data.get(DOMAIN, {}).get(self.config_entry.entry_id)
        if coord:
            # fehlende Profile aus den Regeln gleich anlegen (Kopie des Grundprofils)
            await coord.async_ensure_profiles(
                [r["target"].split(":", 1)[1] for r in data[CONF_CALENDAR_RULES] if r["target"].startswith("profile:")]
            )
        return self.async_create_entry(title="", data=data)

    def _show_init(self, opts, coord):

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
        # Kalender: Regeln dieser Jalousie (die Zentrale trägt ihre hier ein; abweichen ist möglich)
        rules_now = coord.calendar_rules if coord else normalize_rules(opts.get(CONF_CALENDAR_RULES))
        cal_now = coord.profile_calendar if coord else opts.get(CONF_PROFILE_CALENDAR)
        calendars = {
            vol.Optional(CONF_CALENDAR_RULES, **_suggested({CONF_CALENDAR_RULES: rules_now}, CONF_CALENDAR_RULES)): _rule_selector(
                self.hass, list(coord.profiles) if coord else []
            ),
            vol.Optional(CONF_PROFILE_CALENDAR, **_suggested({CONF_PROFILE_CALENDAR: cal_now}, CONF_PROFILE_CALENDAR)): selector.EntitySelector(
                selector.EntitySelectorConfig(domain="calendar")
            ),
        }
        display = {
            vol.Optional(CONF_INVERT, default=bool(opts.get(CONF_INVERT, False))): selector.BooleanSelector(),
        }
        # Meldungen (gemeinsamer Ausfall-Standard): Reparaturmeldung standardmäßig an
        notify = {
            vol.Optional(CONF_OUTAGE_ISSUE, default=bool(opts.get(CONF_OUTAGE_ISSUE, True))): selector.BooleanSelector(),
            vol.Optional(
                CONF_OUTAGE_MINUTES, default=int(opts.get(CONF_OUTAGE_MINUTES, DEFAULT_OUTAGE_MINUTES))
            ): selector.NumberSelector(
                selector.NumberSelectorConfig(min=1, max=1440, step=1, unit_of_measurement="min", mode="box")
            ),
        }
        presets = {
            vol.Optional(CONF_OWN_PRESETS, default=bool(opts.get(CONF_OWN_PRESETS, False))): selector.BooleanSelector(),
            vol.Optional(CONF_PRESETS, **_suggested(opts, CONF_PRESETS)): PRESET_SELECTOR,
        }
        def _num(key: str, default: int, lo: int, hi: int, step: int, unit: str):
            return vol.Optional(key, default=int(opts.get(key, default))), selector.NumberSelector(
                selector.NumberSelectorConfig(min=lo, max=hi, step=step, unit_of_measurement=unit, mode="box")
            )

        # Beschattung tagsüber (standardmäßig aus)
        shade = dict(
            [
                (vol.Optional(CONF_SHADE, default=bool(opts.get(CONF_SHADE, False))), selector.BooleanSelector()),
                _num(CONF_SHADE_AZIMUTH, DEFAULT_SHADE_AZIMUTH, 0, 359, 1, "°"),
                _num(CONF_SHADE_RANGE_LEFT, DEFAULT_SHADE_RANGE, 0, 90, 1, "°"),
                _num(CONF_SHADE_RANGE_RIGHT, DEFAULT_SHADE_RANGE, 0, 90, 1, "°"),
                _num(CONF_SHADE_ELEV_MIN, DEFAULT_SHADE_ELEV_MIN, 0, 90, 1, "°"),
                _num(CONF_SHADE_ELEV_MAX, DEFAULT_SHADE_ELEV_MAX, 0, 90, 1, "°"),
                (
                    vol.Optional(CONF_SHADE_LUX_SENSOR, **_suggested(opts, CONF_SHADE_LUX_SENSOR)),
                    selector.EntitySelector(selector.EntitySelectorConfig(domain="sensor", device_class="illuminance")),
                ),
                _num(CONF_SHADE_LUX, DEFAULT_SHADE_LUX, 0, 200000, 500, "lx"),
                _num(CONF_SHADE_LUX_SUMMER, 0, 0, 200000, 500, "lx"),
                _num(CONF_SHADE_DELAY, DEFAULT_SHADE_DELAY, 0, 7200, 10, "s"),
                _num(CONF_SHADE_RETURN, DEFAULT_SHADE_RETURN, 0, 14400, 10, "s"),
                _num(CONF_SHADE_POSITION, DEFAULT_SHADE_POSITION, 0, 100, 1, "%"),
            ]
        )
        # Sperre: leer = stehen bleiben
        lock = {
            vol.Optional(CONF_LOCK_POSITION, **_suggested(opts, CONF_LOCK_POSITION)): selector.NumberSelector(
                selector.NumberSelectorConfig(min=0, max=100, step=1, unit_of_measurement="%", mode="box")
            ),
        }
        # Abschnitte mit Inhalt aufgeklappt, sonst eingeklappt
        schema = vol.Schema(
            dict(
                [
                    _section("contacts_section", contacts, collapsed=not opts.get(CONF_CONTACTS)),
                    _section("lux_section", lux, collapsed=not opts.get(CONF_LUX_SENSOR)),
                    _section("calendar_section", calendars, collapsed=not rules_now),
                    _section("shade_section", shade, collapsed=not opts.get(CONF_SHADE)),
                    _section("lock_section", lock, collapsed=opts.get(CONF_LOCK_POSITION) is None),
                    _section("display_section", display, collapsed=not opts.get(CONF_INVERT)),
                    _section("presets_section", presets, collapsed=not opts.get(CONF_OWN_PRESETS)),
                    _section("notify_section", notify, collapsed=True),
                ]
            )
        )
        return self.async_show_form(step_id="init", data_schema=schema)


HUB_SECTIONS = {
    "hub_groups_section": (CONF_GROUPS,),
    "hub_presets_section": (CONF_PRESETS,),
    "hub_calendar_section": (CONF_CALENDAR_RULES, CONF_PROFILE_CALENDAR),
    "hub_colors_section": ("icon_color", "text_color"),
    "hub_access_section": (CONF_SETTINGS_USERS,),
}

async def _user_options(hass) -> list[dict]:
    """Benutzer ohne Admin-Rechte (Admins dürfen ohnehin alles)."""
    users = await hass.auth.async_get_users()
    return sorted(
        (
            {"value": u.id, "label": u.name or u.id}
            for u in users
            if not u.system_generated and u.is_active and not u.is_admin
        ),
        key=lambda o: o["label"].lower(),
    )


class HubOptionsFlow(config_entries.OptionsFlow):
    """Zentrale: Positions-Taster und Kalender-Regeln. Die Regeln werden beim Speichern in alle
    Jalousien geschrieben; weicht eine Jalousie bisher ab, wird vorher gefragt."""

    async def async_step_init(self, user_input=None):
        return await self.async_step_hub(user_input)

    @property
    def _admin(self) -> bool:
        """Der normale Dialog ist nur für Admins; aus der Karte steht es im Kontext."""
        return bool(self.context.get(CTX_ADMIN, True))

    def _cover_entries(self):
        return [
            e for e in self.hass.config_entries.async_entries(DOMAIN) if e.data.get(CONF_KIND) != KIND_HUB
        ]

    async def async_step_hub(self, user_input=None):
        opts = self.config_entry.options
        if user_input is not None:
            flat: dict = {}
            for name, keys in HUB_SECTIONS.items():
                values = user_input.get(name)
                if isinstance(values, dict):
                    flat.update(values)
                else:
                    flat.update({k: opts[k] for k in keys if k in opts})
            data = {
                **opts,
                CONF_PRESETS: normalize_presets(flat.get(CONF_PRESETS)),
                CONF_GROUPS: [{"name": g["name"], "covers": g["covers"]} for g in normalize_groups(flat.get(CONF_GROUPS))],
                CONF_CALENDAR_RULES: normalize_rules(flat.get(CONF_CALENDAR_RULES)),
            }
            if flat.get(CONF_PROFILE_CALENDAR):
                data[CONF_PROFILE_CALENDAR] = flat[CONF_PROFILE_CALENDAR]
            else:
                data.pop(CONF_PROFILE_CALENDAR, None)
            # globale Kartenfarben; „zurücksetzen“ = Standard (Symbole blau, Text weiß)
            colors = user_input.get("hub_colors_section")
            reset = isinstance(colors, dict) and colors.get("reset_colors")
            for key in ("icon_color", "text_color"):
                value = flat.get(key)
                if reset or not value:
                    data.pop(key, None)
                else:
                    data[key] = [int(v) for v in value][:3]
            # „Wer darf Einstellungen ändern“: nur Admins; fehlt der Abschnitt, bleibt die Liste
            access = user_input.get("hub_access_section")
            if self._admin and isinstance(access, dict):
                users = [u for u in access.get(CONF_SETTINGS_USERS) or [] if isinstance(u, str) and u]
                if users:
                    data[CONF_SETTINGS_USERS] = users
                else:
                    data.pop(CONF_SETTINGS_USERS, None)
            self._pending = data
            old_rules = normalize_rules(opts.get(CONF_CALENDAR_RULES))
            changed = _rules_key(data[CONF_CALENDAR_RULES]) != _rules_key(old_rules) or data.get(
                CONF_PROFILE_CALENDAR
            ) != opts.get(CONF_PROFILE_CALENDAR)
            # Jalousien, deren Regeln vom bisherigen Stand der Zentrale abweichen
            self._deviating = []
            if changed:
                for entry in self._cover_entries():
                    coord = self.hass.data.get(DOMAIN, {}).get(entry.entry_id)
                    rules = coord.calendar_rules if coord else normalize_rules(entry.options.get(CONF_CALENDAR_RULES))
                    if _rules_key(rules) != _rules_key(old_rules):
                        self._deviating.append((entry, rules))
            if changed and self._deviating:
                return await self.async_step_hub_confirm()
            return await self._async_finish(overwrite=changed)

        rules = normalize_rules(opts.get(CONF_CALENDAR_RULES))
        presets = {
            vol.Optional(CONF_PRESETS, default=opts.get(CONF_PRESETS, DEFAULT_PRESETS)): PRESET_SELECTOR,
        }
        calendars = {
            vol.Optional(CONF_CALENDAR_RULES, **_suggested({CONF_CALENDAR_RULES: rules}, CONF_CALENDAR_RULES)): _rule_selector(
                self.hass, _profile_names(self.hass)
            ),
            vol.Optional(CONF_PROFILE_CALENDAR, **_suggested(opts, CONF_PROFILE_CALENDAR)): selector.EntitySelector(
                selector.EntitySelectorConfig(domain="calendar")
            ),
        }
        groups = {
            vol.Optional(CONF_GROUPS, **_suggested(opts, CONF_GROUPS)): _group_selector(
                self.hass, normalize_groups(opts.get(CONF_GROUPS))
            ),
        }
        colors = {
            vol.Optional("icon_color", **_suggested(opts, "icon_color")): selector.ColorRGBSelector(),
            vol.Optional("text_color", **_suggested(opts, "text_color")): selector.ColorRGBSelector(),
            vol.Optional("reset_colors", default=False): selector.BooleanSelector(),
        }
        sections = [
            _section("hub_calendar_section", calendars, collapsed=False),
            _section("hub_groups_section", groups, collapsed=False),
            _section("hub_presets_section", presets, collapsed=True),
            _section("hub_colors_section", colors, collapsed=True),
        ]
        if self._admin:
            # Standard: leer = nur Administratoren. Gelöschte oder inzwischen Admin gewordene
            # Benutzer fallen aus der Vorbelegung, sonst ließe sich der Dialog nicht speichern.
            user_opts = await _user_options(self.hass)
            known = {o["value"] for o in user_opts}
            access = {
                vol.Optional(
                    CONF_SETTINGS_USERS, default=[u for u in opts.get(CONF_SETTINGS_USERS) or [] if u in known]
                ): selector.SelectSelector(
                    selector.SelectSelectorConfig(options=user_opts, multiple=True, mode=selector.SelectSelectorMode.LIST)
                ),
            }
            sections.append(_section("hub_access_section", access, collapsed=not opts.get(CONF_SETTINGS_USERS)))
        schema = vol.Schema(dict(sections))
        return self.async_show_form(step_id="hub", data_schema=schema)

    async def async_step_hub_confirm(self, user_input=None):
        """Rückfrage: einzelne Jalousien haben andere Kalender als die Zentrale bisher."""
        lines = [f"**{e.title}**\n{_rules_text(self.hass, rules)}" for e, rules in self._deviating]
        return self.async_show_menu(
            step_id="hub_confirm",
            menu_options=["hub_overwrite_all", "hub_keep_deviations"],
            description_placeholders={
                "covers": "\n\n".join(lines),
                "new": _rules_text(self.hass, self._pending[CONF_CALENDAR_RULES]),
            },
        )

    async def async_step_hub_overwrite_all(self, user_input=None):
        return await self._async_finish(overwrite=True, keep=set())

    async def async_step_hub_keep_deviations(self, user_input=None):
        return await self._async_finish(overwrite=True, keep={e.entry_id for e, _ in self._deviating})

    async def _async_finish(self, overwrite: bool, keep: set | None = None):
        """Regeln der Zentrale in die Jalousien schreiben (außer den behaltenen Abweichungen)."""
        data = self._pending
        if overwrite:
            keep = keep or set()
            for entry in self._cover_entries():
                if entry.entry_id in keep:
                    continue
                new_opts = {**entry.options, CONF_CALENDAR_RULES: data[CONF_CALENDAR_RULES]}
                new_opts.pop(CONF_OWN_CALENDAR_RULES, None)
                if data.get(CONF_PROFILE_CALENDAR):
                    new_opts[CONF_PROFILE_CALENDAR] = data[CONF_PROFILE_CALENDAR]
                else:
                    new_opts.pop(CONF_PROFILE_CALENDAR, None)
                # löst das Neuladen der Jalousie aus (fehlende Profile werden dabei angelegt)
                self.hass.config_entries.async_update_entry(entry, options=new_opts)
        return self.async_create_entry(title="", data=data)
