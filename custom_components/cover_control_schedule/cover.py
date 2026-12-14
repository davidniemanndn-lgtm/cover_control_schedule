"""Jalousie-Entität der Zentrale: steuert alle Jalousien mit Zeitplan gemeinsam (z. B. für Alexa)."""
from __future__ import annotations

from typing import Any

from homeassistant.components.cover import (
    ATTR_POSITION,
    CoverDeviceClass,
    CoverEntity,
    CoverEntityFeature,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import STATE_CLOSING, STATE_OPENING, STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.helpers import device_registry as dr, entity_registry as er
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.event import async_track_state_change_event

from .const import CONF_GROUPS, CONF_KIND, DOMAIN, HUB_UNIQUE_ID, KIND_HUB
from .coordinator import normalize_groups
from .entity import HubEntity


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    if entry.data.get(CONF_KIND) != KIND_HUB:
        return
    groups = normalize_groups(entry.options.get(CONF_GROUPS))
    _remove_old_groups(hass, entry, {f"{HUB_UNIQUE_ID}_group_{g['key']}" for g in groups})
    async_add_entities(
        [AllCoversEntity(hass, entry, "all_covers")] + [GroupCoverEntity(hass, entry, g) for g in groups]
    )


def _remove_old_groups(hass: HomeAssistant, entry: ConfigEntry, keep: set[str]) -> None:
    """Gelöschte oder umbenannte Gruppen samt Gerät entfernen."""
    ent_reg = er.async_get(hass)
    dev_reg = dr.async_get(hass)
    prefix = f"{HUB_UNIQUE_ID}_group_"
    for ent in er.async_entries_for_config_entry(ent_reg, entry.entry_id):
        if ent.platform == DOMAIN and ent.domain == "cover" and ent.unique_id.startswith(prefix) and ent.unique_id not in keep:
            ent_reg.async_remove(ent.entity_id)
    for dev in dr.async_entries_for_config_entry(dev_reg, entry.entry_id):
        ids = {i for d, i in dev.identifiers if d == DOMAIN}
        if any(i.startswith(prefix) for i in ids) and not ids & keep:
            dev_reg.async_remove_device(dev.id)


def _own_members(hass: HomeAssistant, unique_id: str) -> list[str]:
    """Eingestellte Mitglieder einer selbst angelegten Jalousie (Gruppe oder „Alle Jalousien“)."""
    from . import coordinators  # noqa: PLC0415

    if unique_id == f"{HUB_UNIQUE_ID}_all_covers":
        return [c.cover_entity for c in coordinators(hass)]
    for entry in hass.config_entries.async_entries(DOMAIN):
        if entry.data.get(CONF_KIND) == KIND_HUB:
            for group in normalize_groups(entry.options.get(CONF_GROUPS)):
                if unique_id == f"{HUB_UNIQUE_ID}_group_{group['key']}":
                    return group["covers"]
    return []


def real_members(hass: HomeAssistant, ids: list[str], self_id: str | None) -> list[str]:
    """Mitglieder ohne die eigenen Jalousien dieser Integration.

    Eine Gruppe, die sich selbst ansteuert (direkt oder über weitere Gruppen), läuft endlos.
    Eigene Jalousien werden deshalb nie angesprochen, sondern durch die echten Jalousien darin
    ersetzt; so bleiben verschachtelte Gruppen erhalten. Dasselbe gilt für fremde
    Cover-Gruppen, die zu dieser Jalousie zurückführen.
    """
    registry = er.async_get(hass)

    def children(eid: str) -> tuple[bool, list[str]]:
        entry = registry.async_get(eid)
        if entry and entry.platform == DOMAIN:
            return True, _own_members(hass, entry.unique_id)
        state = hass.states.get(eid)
        sub_ids = state.attributes.get("entity_id") if state else None
        if not isinstance(sub_ids, (list, tuple)):
            return False, []
        return False, [e for e in sub_ids if str(e).startswith("cover.")]

    def leads_back(eid: str, seen: set[str]) -> bool:
        if eid == self_id:
            return True
        if eid in seen:
            return False
        seen.add(eid)
        return any(leads_back(e, seen) for e in children(eid)[1])

    result: list[str] = []
    visited: set[str] = set()

    def walk(eid: str) -> None:
        if eid in visited:
            return
        visited.add(eid)
        own, sub_ids = children(eid)
        if own or (sub_ids and leads_back(eid, set())):
            for e in sub_ids:
                walk(e)
        elif eid != self_id:
            result.append(eid)

    for eid in ids:
        walk(eid)
    return result


class AllCoversEntity(HubEntity, CoverEntity):
    """Alle Jalousien mit Zeitplan: auf, zu, stopp und Position; meldet den Durchschnitt."""

    # eigenes, einfaches Gerät „Alle Jalousien“; die Entität trägt
    # den Gerätenamen, damit Alexa & Co. sie kurz „Alle Jalousien“ nennen
    _attr_name = None
    _attr_device_class = CoverDeviceClass.SHUTTER
    _attr_supported_features = (
        CoverEntityFeature.OPEN | CoverEntityFeature.CLOSE | CoverEntityFeature.STOP | CoverEntityFeature.SET_POSITION
    )

    def __init__(self, hass, entry, key: str) -> None:
        super().__init__(hass, entry, key)
        self._unsub_members = None
        self._attr_translation_key = None
        german = (hass.config.language or "").startswith("de")
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, f"{HUB_UNIQUE_ID}_{key}")},
            name="Alle Jalousien" if german else "All covers",
            manufacturer="Cover Control & Schedule",
            model="Alle Jalousien" if german else "All covers",
            entry_type=DeviceEntryType.SERVICE,
        )

    def _members(self) -> list[str]:
        from . import coordinators  # noqa: PLC0415

        return real_members(self.hass, [c.cover_entity for c in coordinators(self.hass)], self.entity_id)

    def _states(self):
        return [s for e in self._members() if (s := self.hass.states.get(e)) and s.state not in (STATE_UNAVAILABLE, STATE_UNKNOWN)]

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self._track()
        self.async_on_remove(self._untrack)

    @callback
    def _track(self) -> None:
        """Zustandsänderungen der Jalousien verfolgen (Liste ändert sich mit den Zeitplänen)."""
        self._untrack()
        members = self._members()
        if members:
            self._unsub_members = async_track_state_change_event(self.hass, members, self._on_member)
        self._tracked = members

    @callback
    def _untrack(self) -> None:
        if self._unsub_members:
            self._unsub_members()
            self._unsub_members = None

    @callback
    def _handle_update(self) -> None:
        if self._members() != getattr(self, "_tracked", None):
            self._track()
        self.async_write_ha_state()

    @callback
    def _on_member(self, event: Event) -> None:
        self.async_write_ha_state()

    @property
    def available(self) -> bool:
        return bool(self._states())

    @property
    def current_cover_position(self) -> int | None:
        pos = [s.attributes.get("current_position") for s in self._states()]
        pos = [p for p in pos if isinstance(p, (int, float))]
        return round(sum(pos) / len(pos)) if pos else None

    @property
    def is_closed(self) -> bool | None:
        states = self._states()
        if not states:
            return None
        return all(s.state == "closed" or s.attributes.get("current_position") == 0 for s in states)

    @property
    def is_opening(self) -> bool:
        return any(s.state == STATE_OPENING for s in self._states())

    @property
    def is_closing(self) -> bool:
        return any(s.state == STATE_CLOSING for s in self._states())

    @property
    def extra_state_attributes(self) -> dict:
        return {"entity_id": self._members()}

    async def _call(self, service: str, data: dict | None = None) -> None:
        members = self._members()
        if members:
            await self.hass.services.async_call("cover", service, {"entity_id": members, **(data or {})}, blocking=False)

    async def async_open_cover(self, **kwargs: Any) -> None:
        await self._call("open_cover")

    async def async_close_cover(self, **kwargs: Any) -> None:
        await self._call("close_cover")

    async def async_stop_cover(self, **kwargs: Any) -> None:
        await self._call("stop_cover")

    async def async_set_cover_position(self, **kwargs: Any) -> None:
        await self._call("set_cover_position", {"position": kwargs[ATTR_POSITION]})


class GroupCoverEntity(AllCoversEntity):
    """Jalousie-Gruppe aus der Zentrale: eigenes Gerät mit dem Gruppennamen, feste Mitglieder."""

    def __init__(self, hass, entry, group: dict) -> None:
        super().__init__(hass, entry, f"group_{group['key']}")
        self._group_covers = list(group["covers"])
        self._attr_icon = "mdi:window-shutter-settings"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, f"{HUB_UNIQUE_ID}_group_{group['key']}")},
            name=group["name"],
            manufacturer="Cover Control & Schedule",
            model="Jalousie-Gruppe" if (hass.config.language or "").startswith("de") else "Cover group",
            entry_type=DeviceEntryType.SERVICE,
        )

    def _members(self) -> list[str]:
        return real_members(self.hass, self._group_covers, self.entity_id)
