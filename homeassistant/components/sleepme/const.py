"""Constants for the Sleepme integration."""

from homeassistant.const import Platform

DOMAIN = "sleepme"

PLATFORMS = [
    Platform.BINARY_SENSOR,
    Platform.CLIMATE,
    Platform.SENSOR,
]

CONF_API_KEY = "api_key"

# Thermal control status
THERMAL_STATUS_ACTIVE = "active"
THERMAL_STATUS_STANDBY = "standby"
