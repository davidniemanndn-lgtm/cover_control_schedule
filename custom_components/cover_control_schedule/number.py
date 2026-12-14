"""Helligkeits-Schwellen (nur mit Helligkeitssensor), gelten für das aktive Profil."""
from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import LIGHT_LUX, EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .entity import CoverScheduleEntity
from .websocket import async_require_edit


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    coordinator = hass.data[DOMAIN][entry.entry_id]
    if coordinator.lux_sensor:
        async_add_entities([LuxNumber(coordinator, "open_lux"), LuxNumber(coordinator, "close_lux")])


class LuxNumber(CoverScheduleEntity, NumberEntity):
    _attr_native_min_value = 0
    _attr_native_max_value = 100000
    _attr_native_step = 1
    _attr_mode = NumberMode.BOX
    _attr_native_unit_of_measurement = LIGHT_LUX
    _attr_entity_category = EntityCategory.CONFIG
    _attr_icon = "mdi:brightness-5"

    def __init__(self, coordinator, key: str) -> None:
        super().__init__(coordinator, key)
        self._key = key

    @property
    def native_value(self) -> float:
        return self.coordinator.active_profile[self._key]

    async def async_set_native_value(self, value: float) -> None:
        await async_require_edit(self.hass, self._context)
        name = self.coordinator.active_profile_name()
        self.coordinator.save_profile(name, {self._key: int(value)})
