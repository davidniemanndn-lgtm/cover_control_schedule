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
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import config_validation as cv

from .const import (
    CONF_COVER_ENTITY,
    CONF_KIND,
    CONF_SETTINGS_USERS,
    CONF_SHADE,
    CONF_SHADE_AZIMUTH,
    CONF_SHADE_ELEV_MAX,
    CONF_SHADE_ELEV_MIN,
    CONF_SHADE_HORIZON,
    CONF_SHADE_RANGE_LEFT,
    CONF_SHADE_RANGE_RIGHT,
    CTX_ADMIN,
    CTX_CARD,
    DOMAIN,
    KIND_HUB,
)
from .coordinator import normalize_horizon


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


async def async_require_edit(hass: HomeAssistant, context) -> None:
    """Ändernde Aufrufe mit Benutzer nur für Admins und „Wer darf Einstellungen ändern“.
    Ohne Benutzer (Automationen, Zeitauslöser) wie bisher erlaubt."""
    if context is None or not context.user_id:
        return
    if not may_edit(hass, await hass.auth.async_get_user(context.user_id)):
        raise ServiceValidationError(
            "Keine Berechtigung: Zeitpläne ändern dürfen nur Administratoren und die in der "
            "Zentrale unter „Wer darf Einstellungen ändern“ gewählten Benutzer."
        )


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


# ------------------------------------------------------------ Beschattungs-Assistent
# Hilft beim Einstellen von Fensterrichtung, Sonnenbereich und Horizont. Er fährt nie eine
# Jalousie; „Übernehmen“ schreibt nur die Beschattungs-Optionen (danach lädt der Eintrag neu).
def _coordinator(hass: HomeAssistant, entry: ConfigEntry):
    return hass.data.get(DOMAIN, {}).get(entry.entry_id)


def _shade_state(coord) -> dict:
    return {
        "shade": coord.shade,
        "azimuth": coord.shade_azimuth,
        "left": coord.shade_left,
        "right": coord.shade_right,
        "elev_min": coord.shade_elev_min,
        "elev_max": coord.shade_elev_max,
        "horizon": coord.shade_horizon,
        "teach": coord.teach_points(),
    }


async def _shade_target(hass: HomeAssistant, connection, msg: dict):
    if not may_edit(hass, connection.user):
        connection.send_error(msg["id"], websocket_api.ERR_UNAUTHORIZED, "Keine Berechtigung für die Einstellungen.")
        return None, None
    entry = _target(hass, msg)
    coord = _coordinator(hass, entry) if entry and not msg.get("hub") else None
    if coord is None:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_FOUND, "Jalousie nicht gefunden oder nicht geladen.")
        return None, None
    return entry, coord


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/shade/get", vol.Required("entity_id"): cv.entity_id})
@websocket_api.async_response
async def ws_shade_get(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    entry, coord = await _shade_target(hass, connection, msg)
    if coord:
        connection.send_result(msg["id"], _shade_state(coord))


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/shade/teach",
        vol.Required("entity_id"): cv.entity_id,
        vol.Required("kind"): vol.In(["in", "out", "remove", "clear"]),
        vol.Optional("index"): vol.Coerce(int),
    }
)
@websocket_api.async_response
async def ws_shade_teach(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Messpunkt merken („in“/„out“) oder löschen. Fährt nichts."""
    entry, coord = await _shade_target(hass, connection, msg)
    if not coord:
        return
    try:
        if msg["kind"] in ("in", "out"):
            coord.teach_add(msg["kind"])
        else:
            coord.teach_remove(msg.get("index") if msg["kind"] == "remove" else None)
    except ServiceValidationError as err:
        connection.send_error(msg["id"], websocket_api.ERR_NOT_SUPPORTED, str(err))
        return
    connection.send_result(msg["id"], _shade_state(coord))


_DEG = vol.All(vol.Coerce(int), vol.Range(min=0, max=359))
_SIDE = vol.All(vol.Coerce(int), vol.Range(min=0, max=90))


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/shade/apply",
        vol.Required("entity_id"): cv.entity_id,
        vol.Optional("azimuth"): _DEG,
        vol.Optional("left"): _SIDE,
        vol.Optional("right"): _SIDE,
        vol.Optional("elev_min"): _SIDE,
        vol.Optional("elev_max"): _SIDE,
        vol.Optional("horizon"): vol.Any(None, [list]),
        vol.Optional("shade"): bool,
    }
)
@websocket_api.async_response
async def ws_shade_apply(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict) -> None:
    """Vorschlag des Assistenten in die Optionen schreiben. Nur genannte Werte ändern sich;
    `horizon: null` löscht die Horizontlinie."""
    entry, coord = await _shade_target(hass, connection, msg)
    if not coord:
        return
    opts = dict(entry.options)
    for key, conf in (
        ("azimuth", CONF_SHADE_AZIMUTH),
        ("left", CONF_SHADE_RANGE_LEFT),
        ("right", CONF_SHADE_RANGE_RIGHT),
        ("elev_min", CONF_SHADE_ELEV_MIN),
        ("elev_max", CONF_SHADE_ELEV_MAX),
    ):
        if key in msg:
            opts[conf] = msg[key]
    if opts.get(CONF_SHADE_ELEV_MAX) is not None and opts.get(CONF_SHADE_ELEV_MIN) is not None:
        opts[CONF_SHADE_ELEV_MAX] = max(opts[CONF_SHADE_ELEV_MIN], opts[CONF_SHADE_ELEV_MAX])
    if "horizon" in msg:
        horizon = normalize_horizon(msg["horizon"])
        if horizon:
            opts[CONF_SHADE_HORIZON] = horizon
        else:
            opts.pop(CONF_SHADE_HORIZON, None)
    if "shade" in msg:
        opts[CONF_SHADE] = msg["shade"]
    hass.config_entries.async_update_entry(entry, options=opts)
    connection.send_result(msg["id"], {"result": "saved"})


@callback
def async_setup(hass: HomeAssistant) -> None:
    websocket_api.async_register_command(hass, ws_settings_get)
    websocket_api.async_register_command(hass, ws_settings_set)
    websocket_api.async_register_command(hass, ws_shade_get)
    websocket_api.async_register_command(hass, ws_shade_teach)
    websocket_api.async_register_command(hass, ws_shade_apply)
