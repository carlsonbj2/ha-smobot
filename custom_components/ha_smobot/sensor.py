from dataclasses import dataclass
from typing import Literal
from homeassistant.components.sensor import SensorEntity, SensorEntityDescription
from homeassistant.components.sensor.const import SensorDeviceClass, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfTemperature, UnitOfTime, PERCENTAGE
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .coordinator import SmoBotDataUpdateCoordinator
from .entity import BaseEntity


@dataclass(frozen=True, kw_only=True)
class ProbeSensorEntityDescription(SensorEntityDescription):
    """Describes a SMOBOT probe sensor."""

    key: Literal["food_probe_1", "food_probe_2"]
    probe_number: int
    device_class: SensorDeviceClass = SensorDeviceClass.TEMPERATURE
    state_class: SensorStateClass = SensorStateClass.MEASUREMENT
    icon: str = "mdi:thermometer"


PROBE_ENTITY_DESCRIPTIONS = (
    ProbeSensorEntityDescription(
        key="food_probe_1",
        name="Food Probe 1",
        probe_number=1,
    ),
    ProbeSensorEntityDescription(
        key="food_probe_2",
        name="Food Probe 2",
        probe_number=2,
    ),
)


@dataclass(frozen=True, kw_only=True)
class DamperSensorEntityDescription(SensorEntityDescription):
    """Describes a SMOBOT probe sensor."""

    key: Literal["damper"]
    device_class: SensorDeviceClass | None = None
    state_class: SensorStateClass = SensorStateClass.MEASUREMENT
    icon: str = "mdi:air-filter"
    native_unit_of_measurement = PERCENTAGE


DAMPER_ENTITY_DESCRIPTION = DamperSensorEntityDescription(
    key="damper", name="Damper Position"
)


@dataclass(frozen=True, kw_only=True)
class PIDSensorEntityDescription(SensorEntityDescription):
    """Describe PID computed parameters for SMOBOT"""

    key: Literal["pid_p", "pid_i", "pid_d"]
    device_class: SensorDeviceClass | None = None
    state_class: SensorStateClass = SensorStateClass.MEASUREMENT
    icon: str = "mdi:calculator-variant"


PID_ENTITY_DESCRIPTIONS = (
    PIDSensorEntityDescription(key="pid_p", name="Proportional"),
    PIDSensorEntityDescription(key="pid_i", name="Integral"),
    PIDSensorEntityDescription(key="pid_d", name="Derivative"),
)

type SBSensorEntityDescription = (
    ProbeSensorEntityDescription
    | DamperSensorEntityDescription
    | PIDSensorEntityDescription
)


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
):
    """Setup sensor platform."""

    coordinator: SmoBotDataUpdateCoordinator = hass.data[DOMAIN][entry.entry_id]

    entities: list[BaseSensorEntity] = []
    entity_description: SBSensorEntityDescription

    for entity_description in PROBE_ENTITY_DESCRIPTIONS:
        entities.append(ProbeSensor(coordinator, entity_description))

    entities.append(DamperSensor(coordinator, DAMPER_ENTITY_DESCRIPTION))

    for entity_description in PID_ENTITY_DESCRIPTIONS:
        entities.append(PIDSensor(coordinator, entity_description))

    async_add_entities(entities)


class BaseSensorEntity(BaseEntity, SensorEntity):
    """Base class for SMOBOT sensor entities."""

    entity_description: SBSensorEntityDescription

    def __init__(
        self,
        coordinator: SmoBotDataUpdateCoordinator,
        entity_description: SBSensorEntityDescription,
    ) -> None:
        super().__init__(coordinator)
        self.entity_description = entity_description

    @property
    def native_value(self) -> int | None:
        """Return the native value of the sensor."""
        if data := self.coordinator.data:
            return getattr(data, self.entity_description.key)
        return None


class ProbeSensor(BaseSensorEntity):
    """SMOBOT probe Sensor class."""

    entity_description: ProbeSensorEntityDescription

    def __init__(
        self,
        coordinator: SmoBotDataUpdateCoordinator,
        entity_description: ProbeSensorEntityDescription,
    ) -> None:
        super().__init__(coordinator, entity_description)
        self.probe_number = self.entity_description.probe_number
        self._attr_unique_id = f"probe{self.probe_number}"

    @property
    def entity_registry_enabled_default(self) -> bool:
        """Return if the entity should be enabled when first added.

        This only applies with first added to the entity registry.
        """
        return True

    @property
    def native_unit_of_measurement(self) -> str | None:
        return UnitOfTemperature.FAHRENHEIT


class DamperSensor(BaseSensorEntity):
    """SMOBOT Damper Sensor class."""

    entity_description: DamperSensorEntityDescription

    def __init__(
        self,
        coordinator: SmoBotDataUpdateCoordinator,
        entity_description: DamperSensorEntityDescription,
    ) -> None:
        super().__init__(coordinator, entity_description)
        self._attr_unique_id = "damper"

    @property
    def entity_registry_enabled_default(self) -> bool:
        """Return if the entity should be enabled when first added.

        This only applies with first added to the entity registry.
        """
        return True


class PIDSensor(BaseSensorEntity):
    """SMOBOT Damper Sensor class."""

    entity_description: PIDSensorEntityDescription

    def __init__(
        self,
        coordinator: SmoBotDataUpdateCoordinator,
        entity_description: PIDSensorEntityDescription,
    ) -> None:
        super().__init__(coordinator, entity_description)
        self._attr_unique_id = f"pid_{self.entity_description.key}"

    @property
    def entity_registry_enabled_default(self) -> bool:
        """Return if the entity should be enabled when first added.

        This only applies with first added to the entity registry.
        """
        return True
