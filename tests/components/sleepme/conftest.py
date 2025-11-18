"""Common fixtures for the SleepMe tests."""

from collections.abc import Generator
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from homeassistant.components.sleepme.const import CONF_API_KEY, DOMAIN

from tests.common import MockConfigEntry

MOCK_API_KEY = "test_api_key_12345"


@pytest.fixture
def mock_config_entry() -> MockConfigEntry:
    """Return a mock config entry."""
    return MockConfigEntry(
        domain=DOMAIN,
        title="SleepMe",
        data={CONF_API_KEY: MOCK_API_KEY},
        unique_id=MOCK_API_KEY,
    )


@pytest.fixture
def mock_sleepme_api() -> Generator[MagicMock]:
    """Mock the SleepMe API."""
    with (
        patch(
            "homeassistant.components.sleepme.config_flow.SleepMeAPI", autospec=True
        ) as mock_api_config_flow,
        patch("homeassistant.components.sleepme.SleepMeAPI", autospec=True) as mock_api,
    ):
        api_instance = mock_api.return_value
        config_flow_api_instance = mock_api_config_flow.return_value

        # Mock get_devices response
        devices_response = [
            MagicMock(
                id="device_123",
                name="My Dock Pro",
                attachments=["CHILIPAD_PRO"],
            )
        ]
        api_instance.get_devices = AsyncMock(return_value=devices_response)
        config_flow_api_instance.get_devices = AsyncMock(return_value=devices_response)

        # Mock get_device_status response
        device_status = MagicMock(
            id="device_123",
            name="My Dock Pro",
            attachments=["CHILIPAD_PRO"],
            about=MagicMock(
                firmware_version="1.0.0",
                ip_address="192.168.1.100",
                lan_address="192.168.1.100",
                mac_address="AA:BB:CC:DD:EE:FF",
                model="DP999NA",
                serial_number="1234567890",
            ),
            control=MagicMock(
                display_temperature_unit="f",
                set_temperature_c=22.0,
                set_temperature_f=72.0,
                thermal_control_status="active",
                time_zone="America/New_York",
            ),
            status=MagicMock(
                is_connected=True,
                is_water_low=False,
                water_level=100.0,
                water_temperature_f=70.0,
                water_temperature_c=21.0,
            ),
        )
        api_instance.get_device_status = AsyncMock(return_value=device_status)
        config_flow_api_instance.get_device_status = AsyncMock(
            return_value=device_status
        )

        # Mock update_device response
        api_instance.update_device = AsyncMock(return_value={})
        config_flow_api_instance.update_device = AsyncMock(return_value={})

        yield config_flow_api_instance


@pytest.fixture
def mock_setup_entry() -> Generator[AsyncMock]:
    """Override async_setup_entry."""
    with patch(
        "homeassistant.components.sleepme.async_setup_entry", return_value=True
    ) as mock_setup_entry:
        yield mock_setup_entry
