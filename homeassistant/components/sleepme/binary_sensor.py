"""Binary sensor platform for SleepMe integration."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import SleepMeConfigEntry
from .api import SleepMeDevice
from .entity import SleepMeEntity


@dataclass(frozen=True, kw_only=True)
class SleepMeBinarySensorEntityDescription(BinarySensorEntityDescription):
    """Describes SleepMe binary sensor entity."""

    value_fn: Callable[[SleepMeDevice], bool | None]


BINARY_SENSORS: tuple[SleepMeBinarySensorEntityDescription, ...] = (
    SleepMeBinarySensorEntityDescription(
        key="is_connected",
        translation_key="is_connected",
        device_class=BinarySensorDeviceClass.CONNECTIVITY,
        value_fn=lambda device: device.status.is_connected if device.status else None,
    ),
    SleepMeBinarySensorEntityDescription(
        key="is_water_low",
        translation_key="is_water_low",
        device_class=BinarySensorDeviceClass.PROBLEM,
        value_fn=lambda device: device.status.is_water_low if device.status else None,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: SleepMeConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up SleepMe binary sensor entities."""
    coordinators = entry.runtime_data.coordinators

    async_add_entities(
        SleepMeBinarySensor(coordinator, description)
        for coordinator in coordinators.values()
        for description in BINARY_SENSORS
    )


class SleepMeBinarySensor(SleepMeEntity, BinarySensorEntity):
    """Binary sensor entity for SleepMe device."""

    entity_description: SleepMeBinarySensorEntityDescription

    def __init__(
        self, coordinator, description: SleepMeBinarySensorEntityDescription
    ) -> None:
        """Initialize the binary sensor entity."""
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{coordinator.device_id}_{description.key}"

    @property
    def is_on(self) -> bool | None:
        """Return the state of the binary sensor."""
        return self.entity_description.value_fn(self.coordinator.data)
