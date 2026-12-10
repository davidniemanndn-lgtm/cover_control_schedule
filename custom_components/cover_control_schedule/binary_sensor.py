"""Binärsensoren je Jalousie: „Verbindung“ (Jalousie erreichbar) und „Problem“ (Ausfall oder
geplante Fahrt nicht ausgeführt) – für Automationen, nach dem gemeinsamen Ausfall-Standard."""
from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import CONF_KIND, DOMAIN, KIND_HUB
from .entity import CoverScheduleEntity


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    if entry.data.get(CONF_KIND) == KIND_HUB:
        return
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([ConnectivitySensor(coordinator, "connection"), ProblemSensor(coordinator, "problem")])


class ConnectivitySensor(CoverScheduleEntity, BinarySensorEntity):
    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def is_on(self) -> bool:
        return self.coordinator.cover_available

    @property
    def extra_state_attributes(self) -> dict:
        since = self.coordinator.unavailable_since
        return {"cover_entity": self.coordinator.cover_entity, "unavailable_since": since.isoformat() if since else None}


class ProblemSensor(CoverScheduleEntity, BinarySensorEntity):
    _attr_device_class = BinarySensorDeviceClass.PROBLEM
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    @property
    def is_on(self) -> bool:
        return self.coordinator.problem

    @property
    def extra_state_attributes(self) -> dict:
        return {
            "outage": self.coordinator.outage,
            "failed_move": (self.coordinator.failed_move or {}).get("time"),
            "outage_minutes": self.coordinator.outage_minutes,
        }
