"""Climate platform for SMOBOT."""

from __future__ import annotations

from homeassistant.components.climate import (
    ClimateEntity,
    ClimateEntityDescription,
)
from homeassistant.components.climate.const import (
    ClimateEntityFeature,
    HVACAction,
    HVACMode,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import ATTR_TEMPERATURE, UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.util.unit_conversion import TemperatureConverter

from .const import DEFAULT_MAX_TEMP, DEFAULT_MIN_TEMP, DOMAIN, LOGGER
from .coordinator import SmoBotDataUpdateCoordinator
from .entity import BaseEntity

from smobot import Smobot, SmobotStatus, DeviceState


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
):
    """Setup binary_sensor platform."""
    coordinator: SmoBotDataUpdateCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([GrillClimate(coordinator)])


class GrillClimate(BaseEntity, ClimateEntity):
    """SMOBOT climate class for the grill."""

    _attr_hvac_modes = [HVACMode.HEAT, HVACMode.OFF]
    _attr_supported_features = (
        ClimateEntityFeature.TARGET_TEMPERATURE | ClimateEntityFeature.TURN_OFF
    )

    def __init__(
        self,
        coordinator: SmoBotDataUpdateCoordinator,
    ) -> None:
        super().__init__(coordinator)
        self.entity_description = ClimateEntityDescription(
            key="grill_temp",
            name="Grill Temperature",
        )
        self._attr_unique_id = f"{self.entity_description.key}"

    @property
    def target_temperature_step(self) -> float:
        if self.temperature_unit == UnitOfTemperature.FAHRENHEIT:
            return 5.0
        else:
            return 1.0

    @property
    def min_temp(self) -> float:
        from_unit = UnitOfTemperature.FAHRENHEIT
        to_unit = self.temperature_unit
        if (min_temp := self.coordinator.api.MIN_SETPOINT) is None:
            from_unit = UnitOfTemperature.CELSIUS
            min_temp = DEFAULT_MIN_TEMP
        return TemperatureConverter.convert(min_temp, from_unit, to_unit)

    @property
    def max_temp(self) -> float:
        from_unit = UnitOfTemperature.FAHRENHEIT
        to_unit = self.temperature_unit
        if (max_temp := self.coordinator.api.MAX_SETPOINT) is None:
            from_unit = UnitOfTemperature.CELSIUS
            max_temp = DEFAULT_MAX_TEMP
        return TemperatureConverter.convert(max_temp, from_unit, to_unit)

    @property
    def temperature_unit(self) -> str:
        return UnitOfTemperature.FAHRENHEIT

    @property
    def current_temperature(self) -> float | None:
        if data := self.coordinator.data:
            return float(data.grill_temp)
        return None

    @property
    def target_temperature(self) -> float | None:
        if data := self.coordinator.data:
            return float(data.setpoint)
        return None

    async def async_set_temperature(self, **kwargs) -> None:
        if (temp := kwargs.get(ATTR_TEMPERATURE)) is None:
            return
        await self.coordinator.api.post_setpoint(temp)

    async def async_turn_off(self) -> None:
        """Turn off the grill."""
        # await self.coordinator.api.turn_grill_off()
        await self.async_set_temperature(temperature=self.coordinator.api.MIN_SETPOINT)

    async def async_set_hvac_mode(self, hvac_mode: HVACMode) -> None:
        """Set the HVAC mode."""
        if hvac_mode == HVACMode.OFF:
            await self.async_turn_off()
        elif hvac_mode == HVACMode.HEAT:
            LOGGER.warn("For safety reasons, the grill cannot be turned on remotely.")

    @property
    def hvac_mode(self) -> HVACMode | None:
        if data := self.coordinator.data:
            if data.state == DeviceState.ACTIVE:
                return HVACMode.HEAT
            else:
                return HVACMode.OFF
        return None

    @property
    def hvac_action(self) -> HVACAction | None:
        return HVACAction.HEATING
        # if data := self.coordinator.data:
        #     if data.get("hotState", False):
        #         return HVACAction.HEATING
        #     elif not data.get("moduleIsOn", False) and data.get("fanState", False):
        #         return HVACAction.COOLING
        #     elif data.get("fanState", False):
        #         return HVACAction.FAN
        #     elif not data.get("moduleIsOn", False):
        #         return HVACAction.OFF
        #     else:
        #         return HVACAction.IDLE
        return None
