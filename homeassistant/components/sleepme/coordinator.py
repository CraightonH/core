"""DataUpdateCoordinator for SleepMe integration."""

from __future__ import annotations

from datetime import timedelta
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import SleepMeAPI, SleepMeAPIError, SleepMeConnectionError, SleepMeDevice
from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)

SCAN_INTERVAL = timedelta(minutes=1)


class SleepMeCoordinator(DataUpdateCoordinator[SleepMeDevice]):
    """Class to manage fetching SleepMe data."""

    def __init__(
        self,
        hass: HomeAssistant,
        api: SleepMeAPI,
        device_id: str,
        config_entry: ConfigEntry,
    ) -> None:
        """Initialize coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            name=f"{DOMAIN}_{device_id}",
            update_interval=SCAN_INTERVAL,
            config_entry=config_entry,
        )
        self.api = api
        self.device_id = device_id

    async def _async_update_data(self) -> SleepMeDevice:
        """Fetch data from API."""
        try:
            return await self.api.get_device_status(self.device_id)
        except SleepMeConnectionError as err:
            raise UpdateFailed(f"Error communicating with API: {err}") from err
        except SleepMeAPIError as err:
            raise UpdateFailed(f"API error: {err}") from err
