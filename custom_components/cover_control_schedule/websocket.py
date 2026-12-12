"""Einstellungen in der Karte (gemeinsamer Benutzerrechte-Standard).

Die Karte liest und schreibt die Optionen eines Eintrags über diese WebSocket-Befehle.
Dahinter läuft der normale Optionen-Dialog der Integration: gleiche Felder, gleiche Prüfung,
gleiche Rückfragen, danach lädt der Eintrag neu. Erlaubt ist das Admins und den Benutzern in
`settings_users` (Optionen der Zentrale). Die Karte blendet das Zahnrad nur aus; geprüft wird hier.
"""
from __future__ import annotations

import voluptuous as vol

from homeassistant import data_entry_flow
from homeassistant.components import websocket_api
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import config_validation as cv

from .const import CONF_COVER_ENTITY, CONF_KIND, CONF_SETTINGS_USERS, CTX_ADMIN, CTX_CARD, DOMAIN, KIND_HUB


def hub_entry(hass: HomeAssistant) -> ConfigEntry | None:
    return next((e for e in hass.config_entries.async_entries(DOMAIN) if e.data.get(CONF_KIND) == KIND_HUB), None)


def may_edit(hass: HomeAssistant, user) -> bool:
    """Admin oder in der Liste der Zentrale."""
    if user is None:
        return False
    if user.is_admin:
        return True
    hub = hub_entry(hass)
    return bool(hub and user.id in (hub.options.get(CONF_SETTINGS_USERS) or []))


def _target(hass: HomeAssistant, msg: dict) -> ConfigEntry | None:
    if msg.get("hub"):
        return hub_entry(hass)
    eid = msg.get("entity_id")
    for e in hass.config_entries.async_entries(DOMAIN):
        if e.data.get(CONF_KIND) != KIND_HUB and e.data.get(CONF_COVER_ENTITY) == eid:
            return e
    return None


def _context(user) -> dict:
    return {"source": "user", CTX_CARD: True, CTX_ADMIN: bool(user and user.is_admin)}


def _serialize(schema: vol.Schema) -> list[dict]:
    """Formular des Optionen-Dialogs für ha-form, wie Home Assistant es selbst an die Oberfläche
    schickt: Felder mit Selektor, Abschnitte als „expandable“. Ohne Fremdmodul, damit die
    Integration nicht von einer Bibliothek abhängt, die nicht jede Version mitbringt."""
    out: list[dict] = []
    for key, value in schema.schema.items():
        name = str(key.schema) if isinstance(key, vol.Marker) else str(key)
        if isinstance(value, data_entry_flow.section):
            item: dict = {
                "type": "expandable",
                "name": name,
                "expanded": not value.options.get("collapsed", False),
                "schema": _serialize(value.schema),
            }
        elif hasattr(value, "serialize"):
            item = {"name": name, **value.serialize()}
        else:
            item = {"name": name}
        if isinstance(key, vol.Required):
            item["required"] = True
        elif isinstance(key, vol.Optional):
            item["optional"] = True
        if isinstance(key, vol.Marker):
            default = key.default
            if default is not vol.UNDEFINED:
                item["default"] = default() if callable(default) else default
            if key.description:
                item["description"] = key.description
        out.append(item)
    return out


@callback
def _abort(hass: HomeAssistant, flow_id: str) -> None:
    try:
        hass.config_entries.options.async_abort(flow_id)
    except data_entry_flow.UnknownFlow:
        pass


_TARGET_SCHEMA = {vol.Optional("entity_id"): cv.entity_id, vol.Optional("hub"): bool}


@websocket_api.websocket_command(
    {vol.Required("type"): f"{DOMAIN}/settings/get", vol.Optional("schema", default=True): bool, **_TARGET_SCHEMA}
)
@websocket_api.async_response
async def ws_settings_get(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Darf der Benutzer? Auf Wunsch zusätzlich das Formular des Optionen-Dialogs."""
    entry = _target(hass, msg)
    if entry is None:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "Kein Eintrag von Cover Control & Schedule gefunden.")
        return
    allowed = may_edit(hass, connection.user)
    result = {"allowed": allowed, "admin": bool(connection.user and connection.user.is_admin), "entry_id": entry.entry_id, "title": entry.title}
    if not allowed or not msg["schema"]:
        connection.send_result(msg["id"], result)
        return
    flow = await hass.config_entries.options.async_init(entry.entry_id, context=_context(connection.user))
    try:
        result["step_id"] = flow.get("step_id")
        schema = flow.get("data_schema")
        result["data_schema"] = _serialize(schema) if schema is not None else []
    finally:
        _abort(hass, flow["flow_id"])
    connection.send_result(msg["id"], result)


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/settings/set",
        vol.Required("data"): dict,
        vol.Optional("choice"): str,
        **_TARGET_SCHEMA,
    }
)
@websocket_api.async_response
async def ws_settings_set(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Speichern wie im Optionen-Dialog. Stellt der Dialog eine Rückfrage, geht sie an die Karte
    zurück; die Karte schickt dieselben Daten noch einmal mit der gewählten Antwort (`choice`)."""
    if not may_edit(hass, connection.user):
        connection.send_error(msg["id"], websocket_api.ERR_UNAUTHORIZED, "Keine Berechtigung für die Einstellungen.")
        return
    entry = _target(hass, msg)
    if entry is None:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "Kein Eintrag von Cover Control & Schedule gefunden.")
        return
    mgr = hass.config_entries.options
    flow = await mgr.async_init(entry.entry_id, context=_context(connection.user))
    flow_id = flow["flow_id"]
    try:
        res = await mgr.async_configure(flow_id, msg["data"])
        if res["type"] == data_entry_flow.FlowResultType.MENU:
            options = list(res.get("menu_options") or [])
            choice = msg.get("choice")
            if not choice:
                connection.send_result(
                    msg["id"],
                    {
                        "result": "confirm",
                        "step_id": res.get("step_id"),
                        "menu_options": options,
                        "placeholders": res.get("description_placeholders") or {},
                    },
                )
                return
            if choice not in options:
                connection.send_error(msg["id"], websocket_api.ERR_INVALID_FORMAT, f"Unbekannte Auswahl: {choice}")
                return
            res = await mgr.async_configure(flow_id, {"next_step_id": choice})
        if res["type"] == data_entry_flow.FlowResultType.CREATE_ENTRY:
            connection.send_result(msg["id"], {"result": "saved"})
        elif res["type"] == data_entry_flow.FlowResultType.FORM:
            connection.send_result(msg["id"], {"result": "errors", "errors": res.get("errors") or {}})
        else:
            connection.send_error(msg["id"], websocket_api.ERR_UNKNOWN_ERROR, f"Unerwartetes Ergebnis: {res['type']}")
    except (data_entry_flow.InvalidData, vol.Invalid) as err:
        connection.send_error(msg["id"], websocket_api.ERR_INVALID_FORMAT, str(err))
    finally:
        _abort(hass, flow_id)


@callback
def async_setup(hass: HomeAssistant) -> None:
    websocket_api.async_register_command(hass, ws_settings_get)
    websocket_api.async_register_command(hass, ws_settings_set)
