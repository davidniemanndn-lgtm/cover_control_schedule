"""Cover Control & Schedule – Steuerung und Zeitpläne für Rollläden und Jalousien."""
from __future__ import annotations

import logging
from pathlib import Path

import voluptuous as vol

from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import SOURCE_IMPORT, ConfigEntry
from homeassistant.core import HomeAssistant, ServiceCall, ServiceResponse, SupportsResponse
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import config_validation as cv, entity_registry as er, issue_registry as ir
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.typing import ConfigType
from homeassistant.loader import async_get_integration

from .const import (
    ALL_GROUPS,
    CONF_GROUPS,
    CONF_KIND,
    DOMAIN,
    HUB_PLATFORMS,
    KIND_HUB,
    MODES,
    PLATFORMS,
    SIGNAL_HUB_UPDATE,
    CALENDAR_MODE,
    TRIGGERS,
)
from .coordinator import CoverScheduleCoordinator
from . import websocket as ccs_websocket

_LOGGER = logging.getLogger(__name__)

URL_BASE = "/cover_control_schedule_static"
JS_FILENAME = "cover-control-schedule-card.js"

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

_TARGET = {vol.Required("entity_id"): cv.entity_ids}


def coordinators(hass: HomeAssistant) -> list[CoverScheduleCoordinator]:
    return [c for c in hass.data.get(DOMAIN, {}).values() if isinstance(c, CoverScheduleCoordinator)]


def _resolve(hass: HomeAssistant, entity_ids: list[str]) -> list[CoverScheduleCoordinator]:
    """Jalousien (cover.*) oder Entitäten dieser Integration → Zeitpläne."""
    reg = er.async_get(hass)
    found: list[CoverScheduleCoordinator] = []
    all_coords = coordinators(hass)
    for eid in entity_ids:
        hit = next((c for c in all_coords if c.cover_entity == eid), None)
        if hit is None and (entry := reg.async_get(eid)) and entry.platform == DOMAIN:
            hit = next((c for c in all_coords if c.entry.entry_id == entry.config_entry_id), None)
        if hit is None:
            raise ServiceValidationError(f"{eid} hat keinen Zeitplan von Cover Control & Schedule.")
        if hit not in found:
            found.append(hit)
    return found


def _guarded(hass: HomeAssistant, func):
    """Alle Dienste ändern etwas: vor jedem die Berechtigung prüfen."""

    async def handle(call: ServiceCall):
        await ccs_websocket.async_require_edit(hass, call.context)
        return await func(call)

    return handle


def _register_services(hass: HomeAssistant) -> None:
    def _each(call: ServiceCall) -> list[CoverScheduleCoordinator]:
        return _resolve(hass, call.data["entity_id"])

    async def set_automation(call: ServiceCall) -> None:
        for c in _each(call):
            c.set_automation(call.data["enabled"])

    async def set_profile(call: ServiceCall) -> ServiceResponse:
        done, skipped = [], []
        for c in _each(call):
            # „Kalenderbasiert“ (auch als Text „calendar“ / „Kalenderbasiert“) oder ein festes Profil
            name = call.data["profile"]
            if name.strip().lower() in ("calendar", "kalenderbasiert", "calendar-based", CALENDAR_MODE):
                name = CALENDAR_MODE
            if name == CALENDAR_MODE or name in c.profiles:
                c.set_base_profile(name)
                done.append(c.cover_entity)
            else:
                skipped.append(c.cover_entity)
        return {"done": done, "skipped": skipped}

    async def save_profile(call: ServiceCall) -> None:
        for c in _each(call):
            c.save_profile(call.data["profile"], call.data["data"])

    async def create_profile(call: ServiceCall) -> None:
        for c in _each(call):
            c.create_profile(call.data["name"], call.data.get("copy_from"))

    async def rename_profile(call: ServiceCall) -> ServiceResponse:
        done, skipped = [], []
        for c in _each(call):
            if call.data["name"] in c.profiles:
                c.rename_profile(call.data["name"], call.data["new_name"])
                done.append(c.cover_entity)
            else:
                skipped.append(c.cover_entity)
        return {"done": done, "skipped": skipped}

    async def delete_profile(call: ServiceCall) -> ServiceResponse:
        done, skipped = [], []
        for c in _each(call):
            if call.data["name"] in c.profiles and call.data["name"] != c.base_profile and len(c.profiles) > 1:
                c.delete_profile(call.data["name"])
                done.append(c.cover_entity)
            else:
                skipped.append(c.cover_entity)
        return {"done": done, "skipped": skipped}

    async def set_period(call: ServiceCall) -> ServiceResponse:
        done, skipped = [], []
        for c in _each(call):
            name = call.data["profile"]
            if name in c.profiles and (name != c.base_profile or not call.data.get("start")):
                c.set_period(name, call.data.get("start"), call.data.get("end"))
                done.append(c.cover_entity)
            else:
                skipped.append(c.cover_entity)
        return {"done": done, "skipped": skipped}

    async def set_mode(call: ServiceCall) -> None:
        for c in _each(call):
            c.set_mode(call.data["mode"], call.data.get("profile"))

    async def set_times(call: ServiceCall) -> None:
        for c in _each(call):
            c.set_times(
                call.data["groups"],
                call.data.get("open"),
                call.data.get("close"),
                call.data.get("profile"),
                call.data.get("open_trigger"),
                call.data.get("close_trigger"),
                call.data.get("open_offset"),
                call.data.get("close_offset"),
            )

    async def copy_plan(call: ServiceCall) -> ServiceResponse:
        src = _resolve(hass, [call.data["source"]])[0]
        src_name = call.data.get("source_profile") or src.active_profile_name()
        if src_name not in src.profiles:
            raise ServiceValidationError(f"{src.name}: Profil „{src_name}“ gibt es nicht.")
        plan = dict(src.profiles[src_name])
        plan.pop("period", None)
        target = call.data.get("target_profile") or None
        done = []
        for c in _each(call):
            if c is src and (target or src.active_profile_name()) == src_name:
                continue
            c.apply_plan(plan, target)
            done.append(c.cover_entity)
        return {"done": done}

    async def run_event(call: ServiceCall) -> None:
        for c in _each(call):
            await c.async_run_event(call.data["event"])

    hm = cv.matches_regex(r"^([01]?\d|2[0-3]):[0-5]\d(:[0-5]\d)?$")
    services = {
        "set_automation": (set_automation, {**_TARGET, vol.Required("enabled"): cv.boolean}, False),
        "set_profile": (set_profile, {**_TARGET, vol.Required("profile"): cv.string}, True),
        "save_profile": (save_profile, {**_TARGET, vol.Required("profile"): cv.string, vol.Required("data"): dict}, False),
        "create_profile": (create_profile, {**_TARGET, vol.Required("name"): cv.string, vol.Optional("copy_from"): cv.string}, False),
        "rename_profile": (rename_profile, {**_TARGET, vol.Required("name"): cv.string, vol.Required("new_name"): cv.string}, True),
        "delete_profile": (delete_profile, {**_TARGET, vol.Required("name"): cv.string}, True),
        "set_period": (
            set_period,
            {**_TARGET, vol.Required("profile"): cv.string, vol.Optional("start"): vol.Any(None, "", cv.date), vol.Optional("end"): vol.Any(None, "", cv.date)},
            True,
        ),
        "set_mode": (set_mode, {**_TARGET, vol.Required("mode"): vol.In(MODES), vol.Optional("profile"): cv.string}, False),
        "set_times": (
            set_times,
            {
                **_TARGET,
                vol.Required("groups"): vol.All(cv.ensure_list, [vol.In(ALL_GROUPS)]),
                vol.Optional("open"): vol.Any(None, "", hm),
                vol.Optional("close"): vol.Any(None, "", hm),
                vol.Optional("open_trigger"): vol.In(TRIGGERS),
                vol.Optional("close_trigger"): vol.In(TRIGGERS),
                vol.Optional("open_offset"): vol.All(vol.Coerce(int), vol.Range(min=-360, max=360)),
                vol.Optional("close_offset"): vol.All(vol.Coerce(int), vol.Range(min=-360, max=360)),
                vol.Optional("profile"): cv.string,
            },
            False,
        ),
        "copy_plan": (
            copy_plan,
            {**_TARGET, vol.Required("source"): cv.entity_id, vol.Optional("source_profile"): cv.string, vol.Optional("target_profile"): cv.string},
            True,
        ),
        "run_event": (run_event, {**_TARGET, vol.Required("event"): vol.In(["open", "close"])}, False),
    }
    for name, (func, schema, response) in services.items():
        hass.services.async_register(
            DOMAIN,
            name,
            _guarded(hass, func),
            schema=vol.Schema(schema),
            supports_response=SupportsResponse.OPTIONAL if response else SupportsResponse.NONE,
        )


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Karten-Pfad registrieren, Dienste anlegen, Zentrale einmalig erzeugen."""
    hass.data.setdefault(DOMAIN, {})
    www_path = Path(__file__).parent / "www"
    if www_path.is_dir():
        integration = await async_get_integration(hass, DOMAIN)
        version = integration.version or "0"
        await hass.http.async_register_static_paths(
            [StaticPathConfig(URL_BASE, str(www_path), cache_headers=False)]
        )
        add_extra_js_url(hass, f"{URL_BASE}/{JS_FILENAME}?v={version}")

    _register_services(hass)
    ccs_websocket.async_setup(hass)

    if not any(e.data.get(CONF_KIND) == KIND_HUB for e in hass.config_entries.async_entries(DOMAIN)):
        hass.async_create_task(
            hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_IMPORT}, data={})
        )
    return True


def _is_hub(entry: ConfigEntry) -> bool:
    return entry.data.get(CONF_KIND) == KIND_HUB


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    hass.data.setdefault(DOMAIN, {})
    entry.async_on_unload(entry.add_update_listener(_async_options_updated))
    if _is_hub(entry):
        hass.data[DOMAIN]["_hub_groups"] = entry.options.get(CONF_GROUPS) or []
        await hass.config_entries.async_forward_entry_setups(entry, HUB_PLATFORMS)
        return True
    coordinator = CoverScheduleCoordinator(hass, entry)
    await coordinator.async_start()
    hass.data[DOMAIN][entry.entry_id] = coordinator
    entry.async_on_unload(coordinator.async_stop)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    async_dispatcher_send(hass, SIGNAL_HUB_UPDATE)
    return True


async def _async_options_updated(hass: HomeAssistant, entry: ConfigEntry) -> None:
    if _is_hub(entry):
        # Gruppen geändert: Zentrale neu laden (Gruppen-Jalousien anlegen/entfernen)
        if (entry.options.get(CONF_GROUPS) or []) != hass.data[DOMAIN].get("_hub_groups", []):
            await hass.config_entries.async_reload(entry.entry_id)
            return
        # Positions-Taster der Zentrale anzeigen; Kalender-Regeln schreibt der Dialog der
        # Zentrale selbst in die Jalousien (die laden dabei neu)
        for c in list(coordinators(hass)):
            c.changed(save=False)
        async_dispatcher_send(hass, SIGNAL_HUB_UPDATE)
        return
    await hass.config_entries.async_reload(entry.entry_id)


async def async_remove_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Eintrag gelöscht: seine Ausfall-Meldung mit entfernen."""
    ir.async_delete_issue(hass, DOMAIN, f"outage_{entry.entry_id}")


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    if _is_hub(entry):
        return await hass.config_entries.async_unload_platforms(entry, HUB_PLATFORMS)
    ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if ok:
        hass.data[DOMAIN].pop(entry.entry_id, None)
        async_dispatcher_send(hass, SIGNAL_HUB_UPDATE)
    return ok
