"""Auswahl des Profils je Jalousie."""
from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .entity import CoverScheduleEntity


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    async_add_entities([ProfileSelect(hass.data[DOMAIN][entry.entry_id], "profile")])


class ProfileSelect(CoverScheduleEntity, SelectEntity):
    _attr_icon = "mdi:calendar-star"

    @property
    def options(self) -> list[str]:
        return list(self.coordinator.profiles)

    @property
    def current_option(self) -> str:
        return self.coordinator.base_profile

    @property
    def extra_state_attributes(self) -> dict:
        return {
            "active_profile": self.coordinator.active_profile_name(),
            "periods": {
                name: p["period"] for name, p in self.coordinator.profiles.items() if p.get("period")
            },
        }

    async def async_select_option(self, option: str) -> None:
        self.coordinator.set_base_profile(option)
