"""Sensor platform for SleepMe integration."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import PERCENTAGE, UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import SleepMeConfigEntry
from .api import SleepMeDevice
from .entity import SleepMeEntity


@dataclass(frozen=True, kw_only=True)
class SleepMeSensorEntityDescription(SensorEntityDescription):
    """Describes SleepMe sensor entity."""

    value_fn: Callable[[SleepMeDevice], float | None]


SENSORS: tuple[SleepMeSensorEntityDescription, ...] = (
    SleepMeSensorEntityDescription(
        key="water_temperature_c",
        translation_key="water_temperature_c",
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        value_fn=lambda device: (
            device.status.water_temperature_c if device.status else None
        ),
    ),
    SleepMeSensorEntityDescription(
        key="water_temperature_f",
        translation_key="water_temperature_f",
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=UnitOfTemperature.FAHRENHEIT,
        value_fn=lambda device: (
            device.status.water_temperature_f if device.status else None
        ),
    ),
    SleepMeSensorEntityDescription(
        key="water_level",
        translation_key="water_level",
        state_class=SensorStateClass.MEASUREMENT,
        native_unit_of_measurement=PERCENTAGE,
        value_fn=lambda device: device.status.water_level if device.status else None,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: SleepMeConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up SleepMe sensor entities."""
    coordinators = entry.runtime_data.coordinators

    async_add_entities(
        SleepMeSensor(coordinator, description)
        for coordinator in coordinators.values()
        for description in SENSORS
    )


class SleepMeSensor(SleepMeEntity, SensorEntity):
    """Sensor entity for SleepMe device."""

    entity_description: SleepMeSensorEntityDescription

    def __init__(
        self, coordinator, description: SleepMeSensorEntityDescription
    ) -> None:
        """Initialize the sensor entity."""
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{coordinator.device_id}_{description.key}"

    @property
    def native_value(self) -> float | None:
        """Return the state of the sensor."""
        return self.entity_description.value_fn(self.coordinator.data)
