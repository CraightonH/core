"""Base entity for SleepMe integration."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import SleepMeCoordinator


class SleepMeEntity(CoordinatorEntity[SleepMeCoordinator]):
    """Base entity for SleepMe devices."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: SleepMeCoordinator) -> None:
        """Initialize the entity."""
        super().__init__(coordinator)
        device = coordinator.data
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, coordinator.device_id)},
            name=device.name if device.name else f"SleepMe {coordinator.device_id}",
            manufacturer="SleepMe",
            model=device.about.model if device.about else None,
            sw_version=device.about.firmware_version if device.about else None,
            serial_number=device.about.serial_number if device.about else None,
        )
