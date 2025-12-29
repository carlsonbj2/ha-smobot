"""BaseEntity class"""

from __future__ import annotations

from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .coordinator import SmoBotDataUpdateCoordinator


class BaseEntity(CoordinatorEntity[SmoBotDataUpdateCoordinator]):
    """Base entity class."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: SmoBotDataUpdateCoordinator) -> None:
        """Initialize."""
        super().__init__(coordinator)
        self._attr_device_info = coordinator.device_info

    @property
    def available(self) -> bool:
        """Return if entity is available."""
        return super().available
        # return super().available and bool(self.coordinator.api)
