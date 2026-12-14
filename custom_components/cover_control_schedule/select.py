"""Auswahl, welches Profil gilt: „Kalenderbasiert“ oder ein festes Profil."""
from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import CALENDAR_MODE, CALENDAR_MODE_LABEL, DOMAIN
from .entity import CoverScheduleEntity
from .websocket import async_require_edit


def calendar_label(hass: HomeAssistant) -> str:
    return CALENDAR_MODE_LABEL["de" if (hass.config.language or "").startswith("de") else "en"]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    async_add_entities([ProfileSelect(hass.data[DOMAIN][entry.entry_id], "profile")])


class ProfileSelect(CoverScheduleEntity, SelectEntity):
    _attr_icon = "mdi:calendar-star"

    @property
    def options(self) -> list[str]:
        return [calendar_label(self.hass), *self.coordinator.profiles]

    @property
    def current_option(self) -> str:
        base = self.coordinator.base_profile
        return calendar_label(self.hass) if base == CALENDAR_MODE else base

    @property
    def extra_state_attributes(self) -> dict:
        return {
            "active_profile": self.coordinator.active_profile_name(),
            "calendar_mode": self.coordinator.calendar_mode,
            "periods": {
                name: p["period"] for name, p in self.coordinator.profiles.items() if p.get("period")
            },
        }

    async def async_select_option(self, option: str) -> None:
        await async_require_edit(self.hass, self._context)
        self.coordinator.set_base_profile(CALENDAR_MODE if option == calendar_label(self.hass) else option)
