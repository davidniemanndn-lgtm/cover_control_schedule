"""Gemeinsame Basis der Entitäten."""
from __future__ import annotations

from homeassistant.core import callback
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity import Entity

from .const import DOMAIN, HUB_UNIQUE_ID, SIGNAL_HUB_UPDATE
from .coordinator import CoverScheduleCoordinator


class CoverScheduleEntity(Entity):
    """Entität eines Jalousie-Zeitplans (ein Gerät pro Jalousie)."""

    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, coordinator: CoverScheduleCoordinator, key: str) -> None:
        self.coordinator = coordinator
        self._attr_translation_key = key
        self._attr_unique_id = f"{coordinator.entry.entry_id}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, coordinator.entry.entry_id)},
            name=coordinator.name,
            manufacturer="Cover Control & Schedule",
            model="Zeitplan",
            entry_type=DeviceEntryType.SERVICE,
        )

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(self.coordinator.add_listener(self._handle_update))

    @callback
    def _handle_update(self) -> None:
        self.async_write_ha_state()


def hub_device_info(german: bool) -> DeviceInfo:
    return DeviceInfo(
        identifiers={(DOMAIN, HUB_UNIQUE_ID)},
        name="Cover Control & Schedule – Zentrale" if german else "Cover Control & Schedule – Hub",
        manufacturer="Cover Control & Schedule",
        model="Zentrale" if german else "Hub",
        entry_type=DeviceEntryType.SERVICE,
    )


class HubEntity(Entity):
    """Entität der Zentrale."""

    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, hass, entry, key: str) -> None:
        self.hass = hass
        self.entry = entry
        self._attr_translation_key = key
        self._attr_unique_id = f"{HUB_UNIQUE_ID}_{key}"
        self._attr_device_info = hub_device_info((hass.config.language or "").startswith("de"))

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(
            async_dispatcher_connect(self.hass, SIGNAL_HUB_UPDATE, self._handle_update)
        )

    @callback
    def _handle_update(self) -> None:
        self.async_write_ha_state()
