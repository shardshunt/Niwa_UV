"""DataUpdateCoordinator for the NIWA UV integration."""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import DEFAULT_SCAN_INTERVAL, DOMAIN

_LOGGER = logging.getLogger(__name__)

type NiwaUvConfigEntry = ConfigEntry[NiwaUvDataUpdateCoordinator]


class NiwaUvDataUpdateCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Coordinator to manage fetching NIWA UV data."""

    config_entry: NiwaUvConfigEntry

    def __init__(self, hass: HomeAssistant, config_entry: NiwaUvConfigEntry) -> None:
        """Initialize the coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            config_entry=config_entry,
            name=DOMAIN,
            update_interval=DEFAULT_SCAN_INTERVAL,
        )

    async def _async_update_data(self) -> dict[str, Any]:
        """Fetch data from the NIWA UV data source."""
        try:
            # Replace with actual API client call when implementing data fetching.
            return {"uv_index": None}
        except Exception as err:
            raise UpdateFailed(f"Error communicating with API: {err}") from err
