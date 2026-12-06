"""DataUpdateCoordinator for the NIWA UV integration."""

from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone
from typing import Any
from zoneinfo import ZoneInfo

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_API_KEY, CONF_LATITUDE, CONF_LONGITUDE
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import (
    NiwaUvApiClient,
    NiwaUvApiError,
    NiwaUvAuthError,
    NiwaUvConnectionError,
)
from .const import (
    CONF_PROTECTION_THRESHOLD,
    CONF_SCAN_INTERVAL,
    DEFAULT_PROTECTION_THRESHOLD,
    DEFAULT_SCAN_INTERVAL_MINUTES,
    DOMAIN,
)
from .parser import build_uv_snapshot

_LOGGER = logging.getLogger(__name__)

NiwaUvConfigEntry = ConfigEntry[Any]


class NiwaUvDataUpdateCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Coordinator to manage fetching NIWA UV data."""

    config_entry: NiwaUvConfigEntry

    def __init__(self, hass: HomeAssistant, config_entry: NiwaUvConfigEntry) -> None:
        """Initialize the coordinator."""
        self.api = NiwaUvApiClient(
            async_get_clientsession(hass),
            config_entry.data[CONF_API_KEY],
        )
        self.latitude = float(config_entry.data[CONF_LATITUDE])
        self.longitude = float(config_entry.data[CONF_LONGITUDE])
        minutes = int(
            config_entry.options.get(
                CONF_SCAN_INTERVAL,
                DEFAULT_SCAN_INTERVAL_MINUTES,
            )
        )
        super().__init__(
            hass,
            _LOGGER,
            config_entry=config_entry,
            name=DOMAIN,
            update_interval=timedelta(minutes=minutes),
        )

    async def _async_update_data(self) -> dict[str, Any]:
        """Fetch data from the NIWA UV data source."""
        try:
            cloudy, clear = await self.api.async_fetch_uv(
                self.latitude,
                self.longitude,
            )
            try:
                local_tz = ZoneInfo(self.hass.config.time_zone)
            except Exception:
                local_tz = timezone.utc

            threshold = float(
                self.config_entry.options.get(
                    CONF_PROTECTION_THRESHOLD,
                    DEFAULT_PROTECTION_THRESHOLD,
                )
            )
            return build_uv_snapshot(
                cloudy,
                clear,
                datetime.now(timezone.utc),
                local_tz,
                protection_threshold=threshold,
            )
        except NiwaUvAuthError as err:
            raise UpdateFailed("Invalid or unauthorized NIWA API key") from err
        except NiwaUvConnectionError as err:
            raise UpdateFailed(str(err)) from err
        except NiwaUvApiError as err:
            raise UpdateFailed(str(err)) from err
