"""API client for the NIWA UV API."""

from __future__ import annotations

import asyncio
from typing import Any

import aiohttp

from .const import NIWA_UV_API_URL
from .parser import UvDataPoint, parse_uv_response

REQUEST_TIMEOUT_SECONDS = 15


class NiwaUvApiError(Exception):
    """Base exception for NIWA UV API errors."""


class NiwaUvAuthError(NiwaUvApiError):
    """Raised when the NIWA API key is invalid or unauthorized."""


class NiwaUvConnectionError(NiwaUvApiError):
    """Raised on network, timeout, or upstream server errors."""


class NiwaUvApiClient:
    """Async HTTP client for https://api.niwa.co.nz/uv/data."""

    def __init__(self, session: aiohttp.ClientSession, api_key: str) -> None:
        """Initialize the client with an aiohttp session and NIWA API key."""
        self._session = session
        self._api_key = api_key

    async def _request_uv_data(
        self,
        latitude: float,
        longitude: float,
        sky: str | None = None,
    ) -> Any:
        """Execute a single GET request to the NIWA UV data endpoint."""
        params: dict[str, str] = {
            "lat": f"{latitude:.6f}",
            "long": f"{longitude:.6f}",
        }
        if sky is not None:
            params["sky"] = sky

        headers = {
            "x-apikey": self._api_key,
            "Accept": "application/json",
        }

        try:
            async with asyncio.timeout(REQUEST_TIMEOUT_SECONDS):
                async with self._session.get(
                    NIWA_UV_API_URL,
                    params=params,
                    headers=headers,
                ) as response:
                    if response.status in (401, 403):
                        raise NiwaUvAuthError("Invalid or unauthorized NIWA API key")
                    if response.status == 429:
                        raise NiwaUvApiError("NIWA API rate limit exceeded")
                    if response.status >= 500:
                        raise NiwaUvConnectionError(
                            f"NIWA API server error (HTTP {response.status})"
                        )
                    if response.status >= 400:
                        body = await response.text()
                        raise NiwaUvApiError(
                            f"NIWA API request rejected (HTTP {response.status}): {body}"
                        )
                    return await response.json(content_type=None)
        except (aiohttp.ClientError, TimeoutError, asyncio.TimeoutError) as err:
            raise NiwaUvConnectionError(
                f"Failed to communicate with NIWA UV API: {err}"
            ) from err
        except ValueError as err:
            raise NiwaUvApiError(f"Invalid JSON received from NIWA UV API: {err}") from err

    async def async_fetch_uv(
        self,
        latitude: float,
        longitude: float,
    ) -> tuple[list[UvDataPoint], list[UvDataPoint]]:
        """Fetch cloudy and clear-sky UVI forecast series for coordinates."""
        payload = await self._request_uv_data(latitude, longitude)
        cloudy, clear = parse_uv_response(payload)

        # If NIWA returned only a single series instead of both products, fetch the missing one.
        if not cloudy and clear:
            cloud_payload = await self._request_uv_data(latitude, longitude, sky="cloud")
            fetched_cloudy, _ = parse_uv_response(cloud_payload, default_sky="cloud")
            cloudy = fetched_cloudy
        elif cloudy and not clear:
            clear_payload = await self._request_uv_data(latitude, longitude, sky="clear")
            _, fetched_clear = parse_uv_response(clear_payload, default_sky="clear")
            clear = fetched_clear

        if not cloudy and not clear:
            raise NiwaUvApiError("NIWA UV API returned no forecast data points")

        return cloudy, clear
