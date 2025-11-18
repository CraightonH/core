"""SleepMe API client."""

from __future__ import annotations

from dataclasses import dataclass
import logging
from typing import Any

from aiohttp import ClientError, ClientSession

_LOGGER = logging.getLogger(__name__)

API_BASE_URL = "https://api.developer.sleep.me/v1"


@dataclass
class SleepMeDeviceAbout:
    """Device about information."""

    firmware_version: str | None
    ip_address: str | None
    lan_address: str | None
    mac_address: str | None
    model: str | None
    serial_number: str | None


@dataclass
class SleepMeDeviceControl:
    """Device control information."""

    display_temperature_unit: str | None
    set_temperature_c: float | None
    set_temperature_f: float | None
    thermal_control_status: str | None
    time_zone: str | None


@dataclass
class SleepMeDeviceStatus:
    """Device status information."""

    is_connected: bool
    is_water_low: bool
    water_level: float | None
    water_temperature_f: float | None
    water_temperature_c: float | None


@dataclass
class SleepMeDevice:
    """SleepMe device data."""

    id: str
    name: str
    attachments: list[str]
    about: SleepMeDeviceAbout | None = None
    control: SleepMeDeviceControl | None = None
    status: SleepMeDeviceStatus | None = None


class SleepMeAPIError(Exception):
    """Base exception for SleepMe API errors."""


class SleepMeAuthError(SleepMeAPIError):
    """Authentication error."""


class SleepMeConnectionError(SleepMeAPIError):
    """Connection error."""


class SleepMeAPI:
    """SleepMe API client."""

    def __init__(self, api_key: str, session: ClientSession) -> None:
        """Initialize the API client."""
        self._api_key = api_key
        self._session = session

    async def _request(
        self,
        method: str,
        endpoint: str,
        data: dict[str, Any] | None = None,
    ) -> Any:
        """Make an API request."""
        url = f"{API_BASE_URL}{endpoint}"
        headers = {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
        }

        try:
            async with self._session.request(
                method, url, headers=headers, json=data
            ) as response:
                if response.status == 401:
                    raise SleepMeAuthError("Invalid API key")
                if response.status == 403:
                    raise SleepMeAuthError("Forbidden access")
                if response.status == 404:
                    raise SleepMeAPIError("Resource not found")
                if response.status >= 500:
                    raise SleepMeAPIError(f"Server error: {response.status}")

                response.raise_for_status()
                return await response.json()

        except ClientError as err:
            raise SleepMeConnectionError(f"Connection error: {err}") from err

    async def get_devices(self) -> list[SleepMeDevice]:
        """Get list of devices."""
        response = await self._request("GET", "/devices")

        return [
            SleepMeDevice(
                id=device_data["id"],
                name=device_data["name"],
                attachments=device_data.get("attachments", []),
            )
            for device_data in response
        ]

    async def get_device_status(self, device_id: str) -> SleepMeDevice:
        """Get device status."""
        response = await self._request("GET", f"/devices/{device_id}")

        about_data = response.get("about", {})
        control_data = response.get("control", {})
        status_data = response.get("status", {})

        return SleepMeDevice(
            id=device_id,
            name="",  # Name is not returned in status endpoint
            attachments=[],
            about=SleepMeDeviceAbout(
                firmware_version=about_data.get("firmware_version"),
                ip_address=about_data.get("ip_address"),
                lan_address=about_data.get("lan_address"),
                mac_address=about_data.get("mac_address"),
                model=about_data.get("model"),
                serial_number=about_data.get("serial_number"),
            ),
            control=SleepMeDeviceControl(
                display_temperature_unit=control_data.get("display_temperature_unit"),
                set_temperature_c=control_data.get("set_temperature_c"),
                set_temperature_f=control_data.get("set_temperature_f"),
                thermal_control_status=control_data.get("thermal_control_status"),
                time_zone=control_data.get("time_zone"),
            ),
            status=SleepMeDeviceStatus(
                is_connected=status_data.get("is_connected", False),
                is_water_low=status_data.get("is_water_low", False),
                water_level=status_data.get("water_level"),
                water_temperature_f=status_data.get("water_temperature_f"),
                water_temperature_c=status_data.get("water_temperature_c"),
            ),
        )

    async def update_device(self, device_id: str, **kwargs: Any) -> dict[str, Any]:
        """Update device settings."""
        return await self._request("PATCH", f"/devices/{device_id}", data=kwargs)
