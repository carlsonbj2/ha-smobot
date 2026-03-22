"""Binary sensor platform for SMOBOT."""

from __future__ import annotations
from typing import Literal

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.core import HomeAssistant
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .coordinator import SmoBotDataUpdateCoordinator
from .entity import BaseEntity


class SBBinarySensorEntityDescription(BinarySensorEntityDescription):
    """Describes SMOBOT binary sensor entity."""

    key: Literal["lid",]
    entity_category = EntityCategory.DIAGNOSTIC


ENTITY_DESCRIPTIONS = (
    SBBinarySensorEntityDescription(
        key="lid",
        name="Lid Open",
        device_class=BinarySensorDeviceClass.OPENING,
        icon="mdi:door",
    ),
)


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
):
    """Setup binary_sensor platform."""
    coordiantor: SmoBotDataUpdateCoordinator = hass.data[DOMAIN][entry.entry_id]
    entities: list[BinarySensor] = []

    for entity_description in ENTITY_DESCRIPTIONS:
        entities.append(BinarySensor(coordiantor, entity_description))

    async_add_entities(entities)


class BinarySensor(BaseEntity, BinarySensorEntity):
    """SMOBOT binary_sensor class."""

    entity_description: SBBinarySensorEntityDescription

    def __init__(
        self,
        coordinator: SmoBotDataUpdateCoordinator,
        entity_description: SBBinarySensorEntityDescription,
    ) -> None:
        super().__init__(coordinator)
        self.entity_description = entity_description
        self._attr_unique_id = f"{entity_description.key}"

    @property
    def is_on(self) -> bool | None:
        if data := self.coordinator.data:
            return getattr(data, self.entity_description.key)
        return None
