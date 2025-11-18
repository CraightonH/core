"""Climate platform for SleepMe integration."""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.components.climate import (
    ClimateEntity,
    ClimateEntityFeature,
    HVACAction,
    HVACMode,
)
from homeassistant.const import ATTR_TEMPERATURE, UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import SleepMeConfigEntry
from .const import THERMAL_STATUS_ACTIVE, THERMAL_STATUS_STANDBY
from .entity import SleepMeEntity

_LOGGER = logging.getLogger(__name__)

# Temperature limits based on API documentation
TEMP_MIN_C = 13
TEMP_MAX_C = 46
TEMP_MIN_F = 55
TEMP_MAX_F = 115


async def async_setup_entry(
    hass: HomeAssistant,
    entry: SleepMeConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up SleepMe climate entities."""
    coordinators = entry.runtime_data.coordinators

    async_add_entities(
        SleepMeClimate(coordinator) for coordinator in coordinators.values()
    )


class SleepMeClimate(SleepMeEntity, ClimateEntity):
    """Climate entity for SleepMe device."""

    _attr_hvac_modes = [HVACMode.HEAT_COOL, HVACMode.OFF]
    _attr_supported_features = ClimateEntityFeature.TARGET_TEMPERATURE
    _attr_translation_key = "sleepme"

    def __init__(self, coordinator) -> None:
        """Initialize the climate entity."""
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.device_id}_climate"
        self._attr_name = None

    @property
    def temperature_unit(self) -> str:
        """Return the unit of measurement."""
        if (
            self.coordinator.data.control
            and self.coordinator.data.control.display_temperature_unit == "f"
        ):
            return UnitOfTemperature.FAHRENHEIT
        return UnitOfTemperature.CELSIUS

    @property
    def min_temp(self) -> float:
        """Return the minimum temperature."""
        if self.temperature_unit == UnitOfTemperature.FAHRENHEIT:
            return TEMP_MIN_F
        return TEMP_MIN_C

    @property
    def max_temp(self) -> float:
        """Return the maximum temperature."""
        if self.temperature_unit == UnitOfTemperature.FAHRENHEIT:
            return TEMP_MAX_F
        return TEMP_MAX_C

    @property
    def current_temperature(self) -> float | None:
        """Return the current temperature."""
        if not self.coordinator.data.status:
            return None

        if self.temperature_unit == UnitOfTemperature.FAHRENHEIT:
            return self.coordinator.data.status.water_temperature_f
        return self.coordinator.data.status.water_temperature_c

    @property
    def target_temperature(self) -> float | None:
        """Return the target temperature."""
        if not self.coordinator.data.control:
            return None

        if self.temperature_unit == UnitOfTemperature.FAHRENHEIT:
            return self.coordinator.data.control.set_temperature_f
        return self.coordinator.data.control.set_temperature_c

    @property
    def hvac_mode(self) -> HVACMode:
        """Return the current HVAC mode."""
        if not self.coordinator.data.control:
            return HVACMode.OFF

        status = self.coordinator.data.control.thermal_control_status
        if status == THERMAL_STATUS_ACTIVE:
            return HVACMode.HEAT_COOL
        return HVACMode.OFF

    @property
    def hvac_action(self) -> HVACAction | None:
        """Return the current HVAC action."""
        if not self.coordinator.data.control or not self.coordinator.data.status:
            return None

        if (
            self.coordinator.data.control.thermal_control_status
            != THERMAL_STATUS_ACTIVE
        ):
            return HVACAction.OFF

        current = self.current_temperature
        target = self.target_temperature

        if current is None or target is None:
            return HVACAction.IDLE

        if abs(current - target) < 0.5:
            return HVACAction.IDLE

        if current < target:
            return HVACAction.HEATING
        return HVACAction.COOLING

    async def async_set_temperature(self, **kwargs: Any) -> None:
        """Set new target temperature."""
        temperature = kwargs.get(ATTR_TEMPERATURE)
        if temperature is None:
            return

        try:
            if self.temperature_unit == UnitOfTemperature.FAHRENHEIT:
                await self.coordinator.api.update_device(
                    self.coordinator.device_id, set_temperature_f=temperature
                )
            else:
                await self.coordinator.api.update_device(
                    self.coordinator.device_id, set_temperature_c=temperature
                )
            await self.coordinator.async_request_refresh()
        except Exception as err:
            raise HomeAssistantError(f"Failed to set temperature: {err}") from err

    async def async_set_hvac_mode(self, hvac_mode: HVACMode) -> None:
        """Set new HVAC mode."""
        if hvac_mode == HVACMode.HEAT_COOL:
            thermal_status = THERMAL_STATUS_ACTIVE
        else:
            thermal_status = THERMAL_STATUS_STANDBY

        try:
            await self.coordinator.api.update_device(
                self.coordinator.device_id, thermal_control_status=thermal_status
            )
            await self.coordinator.async_request_refresh()
        except Exception as err:
            raise HomeAssistantError(f"Failed to set HVAC mode: {err}") from err
