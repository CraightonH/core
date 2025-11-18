"""Data models for SleepMe integration."""

from __future__ import annotations

from dataclasses import dataclass

from .api import SleepMeAPI
from .coordinator import SleepMeCoordinator


@dataclass
class SleepMeData:
    """Runtime data for SleepMe integration."""

    api: SleepMeAPI
    coordinators: dict[str, SleepMeCoordinator]
