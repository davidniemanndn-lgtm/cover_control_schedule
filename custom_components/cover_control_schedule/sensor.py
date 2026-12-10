"""Sensor „Nächste Fahrt“ (mit allen Daten für die Karte) und Sensor der Zentrale."""
from __future__ import annotations

from datetime import datetime

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import CONF_KIND, DOMAIN, KIND_HUB
from .coordinator import hub_options, hub_presets
from .entity import CoverScheduleEntity, HubEntity

# Große Attribute nicht in der Datenbank speichern
_BIG = frozenset(
    {
        "profiles",
        "week",
        "today",
        "done",
        "presets",
        "contacts",
        "contacts_open",
        "last_action",
        "covers",
    }
)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    if entry.data.get(CONF_KIND) == KIND_HUB:
        async_add_entities([HubSensor(hass, entry, "hub")])
        return
    async_add_entities([NextActionSensor(hass.data[DOMAIN][entry.entry_id], "next_action")])


class NextActionSensor(CoverScheduleEntity, SensorEntity):
    _attr_device_class = SensorDeviceClass.TIMESTAMP
    _attr_icon = "mdi:calendar-arrow-right"
    _unrecorded_attributes = _BIG

    @property
    def native_value(self) -> datetime | None:
        nxt = self.coordinator.next_action()
        return nxt[1] if nxt else None

    @property
    def extra_state_attributes(self) -> dict:
        return self.coordinator.card_attributes()


class HubSensor(HubEntity, SensorEntity):
    """Anzahl der Zeitpläne; Attribute: Positions-Taster und Liste der Jalousien."""

    _attr_icon = "mdi:window-shutter-cog"
    _unrecorded_attributes = _BIG

    def _coords(self):
        from . import coordinators  # noqa: PLC0415

        return coordinators(self.hass)

    @property
    def native_value(self) -> int:
        return len(self._coords())

    @property
    def extra_state_attributes(self) -> dict:
        return {
            "cover_control_schedule_hub": True,
            "presets": hub_presets(self.hass),
            "covers": [c.cover_entity for c in self._coords()],
            # globale Kartenfarben (leer = Standard blau/weiß)
            "icon_color": hub_options(self.hass).get("icon_color"),
            "text_color": hub_options(self.hass).get("text_color"),
        }
