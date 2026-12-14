"""Schalter: Automatik und Kontakt-Sperre je Jalousie, Automatik (alle) in der Zentrale."""
from __future__ import annotations

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import CONF_KIND, DOMAIN, KIND_HUB
from .entity import CoverScheduleEntity, HubEntity
from .websocket import async_require_edit


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    if entry.data.get(CONF_KIND) == KIND_HUB:
        async_add_entities([HubAutomationSwitch(hass, entry, "automation_all")])
        return
    coordinator = hass.data[DOMAIN][entry.entry_id]
    entities: list[SwitchEntity] = [AutomationSwitch(coordinator, "automation"), LockSwitch(coordinator, "lock")]
    if coordinator.contacts:
        entities.append(ContactLockSwitch(coordinator, "contact_lock"))
    async_add_entities(entities)


class AutomationSwitch(CoverScheduleEntity, SwitchEntity):
    _attr_icon = "mdi:calendar-clock"

    @property
    def is_on(self) -> bool:
        return self.coordinator.automation

    @property
    def extra_state_attributes(self) -> dict:
        return {"cover_entity": self.coordinator.cover_entity}

    async def async_turn_on(self, **kwargs) -> None:
        await async_require_edit(self.hass, self._context)
        self.coordinator.set_automation(True)

    async def async_turn_off(self, **kwargs) -> None:
        await async_require_edit(self.hass, self._context)
        self.coordinator.set_automation(False)


class ContactLockSwitch(CoverScheduleEntity, SwitchEntity):
    _attr_icon = "mdi:window-open-variant"
    _attr_entity_category = EntityCategory.CONFIG

    @property
    def is_on(self) -> bool:
        return self.coordinator.contact_lock

    @property
    def extra_state_attributes(self) -> dict:
        return {
            "contacts": self.coordinator.contacts,
            "contacts_open": self.coordinator.contacts_open(),
            "pending_close": bool(self.coordinator.data.get("pending_close")),
        }

    async def async_turn_on(self, **kwargs) -> None:
        await async_require_edit(self.hass, self._context)
        self.coordinator.set_contact_lock(True)

    async def async_turn_off(self, **kwargs) -> None:
        await async_require_edit(self.hass, self._context)
        self.coordinator.set_contact_lock(False)


class HubAutomationSwitch(HubEntity, SwitchEntity):
    """An, wenn die Automatik aller Jalousien an ist. Schaltet alle auf einmal."""

    _attr_icon = "mdi:calendar-clock"

    def _coords(self):
        from . import coordinators  # noqa: PLC0415

        return coordinators(self.hass)

    @property
    def is_on(self) -> bool:
        coords = self._coords()
        return bool(coords) and all(c.automation for c in coords)

    @property
    def extra_state_attributes(self) -> dict:
        coords = self._coords()
        return {"on": sum(c.automation for c in coords), "total": len(coords)}

    async def async_turn_on(self, **kwargs) -> None:
        await async_require_edit(self.hass, self._context)
        for c in self._coords():
            c.set_automation(True)

    async def async_turn_off(self, **kwargs) -> None:
        await async_require_edit(self.hass, self._context)
        for c in self._coords():
            c.set_automation(False)


class LockSwitch(CoverScheduleEntity, SwitchEntity):
    """Sperre: Zeitplan und Beschattung fahren nicht; optional einmal auf „Position bei Sperre“."""

    _attr_icon = "mdi:lock-outline"

    @property
    def is_on(self) -> bool:
        return self.coordinator.locked

    @property
    def extra_state_attributes(self) -> dict:
        return {"lock_position": self.coordinator.lock_position}

    async def async_turn_on(self, **kwargs) -> None:
        await async_require_edit(self.hass, self._context)
        self.coordinator.set_lock(True)

    async def async_turn_off(self, **kwargs) -> None:
        await async_require_edit(self.hass, self._context)
        self.coordinator.set_lock(False)
