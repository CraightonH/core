"""The SleepMe integration."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import SleepMeAPI, SleepMeConnectionError
from .const import CONF_API_KEY, PLATFORMS
from .coordinator import SleepMeCoordinator
from .models import SleepMeData

type SleepMeConfigEntry = ConfigEntry[SleepMeData]


async def async_setup_entry(hass: HomeAssistant, entry: SleepMeConfigEntry) -> bool:
    """Set up SleepMe from a config entry."""
    api_key = entry.data[CONF_API_KEY]
    session = async_get_clientsession(hass)
    api = SleepMeAPI(api_key, session)

    try:
        devices = await api.get_devices()
    except SleepMeConnectionError as err:
        raise ConfigEntryNotReady(f"Unable to connect to SleepMe API: {err}") from err

    coordinators: dict[str, SleepMeCoordinator] = {}
    for device in devices:
        coordinator = SleepMeCoordinator(hass, api, device.id, entry)
        await coordinator.async_config_entry_first_refresh()
        coordinators[device.id] = coordinator

    entry.runtime_data = SleepMeData(api=api, coordinators=coordinators)

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    return True


async def async_unload_entry(hass: HomeAssistant, entry: SleepMeConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
