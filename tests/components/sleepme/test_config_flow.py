"""Test the SleepMe config flow."""

from unittest.mock import AsyncMock, MagicMock

from homeassistant import config_entries
from homeassistant.components.sleepme.api import (
    SleepMeAuthError,
    SleepMeConnectionError,
)
from homeassistant.components.sleepme.const import CONF_API_KEY, DOMAIN
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType

from .conftest import MOCK_API_KEY


async def test_form(
    hass: HomeAssistant, mock_setup_entry: AsyncMock, mock_sleepme_api: MagicMock
) -> None:
    """Test we get the form."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {}

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {CONF_API_KEY: MOCK_API_KEY},
    )
    await hass.async_block_till_done()

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "SleepMe"
    assert result["data"] == {CONF_API_KEY: MOCK_API_KEY}
    assert len(mock_setup_entry.mock_calls) == 1


async def test_form_invalid_auth(
    hass: HomeAssistant, mock_setup_entry: AsyncMock, mock_sleepme_api: MagicMock
) -> None:
    """Test we handle invalid auth."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )

    mock_sleepme_api.get_devices.side_effect = SleepMeAuthError("Invalid API key")

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {CONF_API_KEY: MOCK_API_KEY},
    )

    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "invalid_auth"}

    mock_sleepme_api.get_devices.side_effect = None
    mock_sleepme_api.get_devices.return_value = [
        MagicMock(
            id="device_123",
            name="My Dock Pro",
            attachments=["CHILIPAD_PRO"],
        )
    ]

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {CONF_API_KEY: MOCK_API_KEY},
    )
    await hass.async_block_till_done()

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "SleepMe"
    assert result["data"] == {CONF_API_KEY: MOCK_API_KEY}
    assert len(mock_setup_entry.mock_calls) == 1


async def test_form_cannot_connect(
    hass: HomeAssistant, mock_setup_entry: AsyncMock, mock_sleepme_api: MagicMock
) -> None:
    """Test we handle cannot connect error."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )

    mock_sleepme_api.get_devices.side_effect = SleepMeConnectionError(
        "Connection failed"
    )

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {CONF_API_KEY: MOCK_API_KEY},
    )

    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "cannot_connect"}

    mock_sleepme_api.get_devices.side_effect = None
    mock_sleepme_api.get_devices.return_value = [
        MagicMock(
            id="device_123",
            name="My Dock Pro",
            attachments=["CHILIPAD_PRO"],
        )
    ]

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {CONF_API_KEY: MOCK_API_KEY},
    )
    await hass.async_block_till_done()

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "SleepMe"
    assert result["data"] == {CONF_API_KEY: MOCK_API_KEY}
    assert len(mock_setup_entry.mock_calls) == 1


async def test_form_no_devices(
    hass: HomeAssistant, mock_setup_entry: AsyncMock, mock_sleepme_api: MagicMock
) -> None:
    """Test we handle no devices found."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )

    mock_sleepme_api.get_devices.return_value = []

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {CONF_API_KEY: MOCK_API_KEY},
    )

    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "no_devices"}


async def test_form_already_configured(
    hass: HomeAssistant, mock_config_entry, mock_sleepme_api: MagicMock
) -> None:
    """Test we handle already configured."""
    mock_config_entry.add_to_hass(hass)

    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"],
        {CONF_API_KEY: MOCK_API_KEY},
    )

    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_configured"
