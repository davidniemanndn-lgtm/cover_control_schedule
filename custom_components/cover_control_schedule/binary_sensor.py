"""Binärsensoren je Jalousie: „Verbindung“ (Jalousie erreichbar) und „Problem“ (Ausfall oder
geplante Fahrt nicht ausgeführt) – für Automationen, nach dem gemeinsamen Ausfall-Standard."""
from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import CONF_KIND, DOMAIN, KIND_HUB
from .entity import CoverScheduleEntity


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    if entry.data.get(CONF_KIND) == KIND_HUB:
        return
    coordinator = hass.data[DOMAIN][entry.entry_id]
    entities: list[BinarySensorEntity] = [ConnectivitySensor(coordinator, "connection"), ProblemSensor(coordinator, "problem")]
    if coordinator.shade:
        entities.append(SunOnWindowSensor(coordinator, "sun_on_window"))
    else:
        # Beschattung aus: alten Sensor „Sonne auf dem Fenster“ entfernen, statt ihn „nicht verfügbar“ stehen zu lassen
        reg = er.async_get(hass)
        if old := reg.async_get_entity_id("binary_sensor", DOMAIN, f"{entry.entry_id}_sun_on_window"):
            reg.async_remove(old)
    async_add_entities(entities)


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


class SunOnWindowSensor(CoverScheduleEntity, BinarySensorEntity):
    """Sonne im eingestellten Bereich des Fensters (Richtung und Höhe); nur mit Beschattung."""

    _attr_icon = "mdi:sun-angle-outline"

    @property
    def is_on(self) -> bool:
        return self.coordinator.sun_on_window()

    @property
    def extra_state_attributes(self) -> dict:
        c = self.coordinator
        sun = c.sun_position()
        lux = c.shade_lux_value()
        return {
            "sun_azimuth": round(sun[0], 1) if sun else None,
            "sun_elevation": round(sun[1], 1) if sun else None,
            "window_azimuth": c.shade_azimuth,
            "azimuth_from": (c.shade_azimuth - c.shade_left) % 360,
            "azimuth_to": (c.shade_azimuth + c.shade_right) % 360,
            "elevation_min": c.shade_elev_min,
            "elevation_max": c.shade_elev_max,
            "horizon": (
                None if not sun or (h := c.horizon_at(sun[0])) is None else round(h, 1)
            ),
            "brightness": round(lux) if lux is not None else None,
            "threshold": c.shade_threshold(),
            "shading": c.shade_phase,
        }
