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
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.event import async_track_state_change_event

from .const import CONF_KIND, KIND_HUB
from .entity import HubEntity


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    if entry.data.get(CONF_KIND) == KIND_HUB:
        async_add_entities([AllCoversEntity(hass, entry, "all_covers")])


class AllCoversEntity(HubEntity, CoverEntity):
    """Alle Jalousien mit Zeitplan: auf, zu, stopp und Position; meldet den Durchschnitt."""

    # eigener, kurzer Name (ohne Gerätenamen davor), damit Alexa ihn gut versteht
    _attr_has_entity_name = False
    _attr_name = "Alle Jalousien (Zentrale)"
    _attr_device_class = CoverDeviceClass.SHUTTER
    _attr_supported_features = (
        CoverEntityFeature.OPEN | CoverEntityFeature.CLOSE | CoverEntityFeature.STOP | CoverEntityFeature.SET_POSITION
    )

    def __init__(self, hass, entry, key: str) -> None:
        super().__init__(hass, entry, key)
        self._unsub_members = None
        # kein Übersetzungsname und kein Gerätename davor: der Name bleibt „Alle Jalousien (Zentrale)“
        self._attr_translation_key = None
        self._attr_has_entity_name = False

    def _members(self) -> list[str]:
        from . import coordinators  # noqa: PLC0415

        return [c.cover_entity for c in coordinators(self.hass)]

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
