"""Tests for the NIWA UV HTTP client."""

from __future__ import annotations

import unittest
from typing import Any

from custom_components.niwa_uv.api import (
    NiwaUvApiClient,
    NiwaUvApiError,
    NiwaUvAuthError,
    NiwaUvConnectionError,
)


class FakeResponse:
    """Small async response stub for API-client tests."""

    def __init__(self, status: int, payload: Any = None) -> None:
        self.status = status
        self.payload = payload

    async def __aenter__(self) -> FakeResponse:
        return self

    async def __aexit__(self, *_: object) -> None:
        return None

    async def json(self, **_: Any) -> Any:
        return self.payload

    async def text(self) -> str:
        return "request rejected"


class FakeSession:
    """Record requests and return queued responses."""

    def __init__(self, *responses: FakeResponse) -> None:
        self.responses = list(responses)
        self.requests: list[dict[str, Any]] = []

    def get(self, url: str, **kwargs: Any) -> FakeResponse:
        self.requests.append({"url": url, **kwargs})
        return self.responses.pop(0)


class NiwaUvApiClientTests(unittest.IsolatedAsyncioTestCase):
    """Exercise HTTP handling without contacting NIWA."""

    async def test_fetches_both_products_and_sends_credentials(self) -> None:
        session = FakeSession(
            FakeResponse(
                200,
                {
                    "products": [
                        {
                            "name": "cloud",
                            "values": [{"time": "2026-12-07T10:00:00Z", "value": 2}],
                        },
                        {
                            "name": "clear",
                            "values": [{"time": "2026-12-07T10:00:00Z", "value": 5}],
                        },
                    ]
                },
            )
        )

        cloudy, clear = await NiwaUvApiClient(session, "test-key").async_fetch_uv(
            -41.2865,
            174.7762,
        )

        self.assertEqual(cloudy[0].value, 2)
        self.assertEqual(clear[0].value, 5)
        self.assertEqual(len(session.requests), 1)
        request = session.requests[0]
        self.assertEqual(request["headers"]["x-apikey"], "test-key")
        self.assertEqual(request["params"], {"lat": "-41.286500", "long": "174.776200"})

    async def test_fetches_missing_sky_product(self) -> None:
        point = [{"time": "2026-12-07T10:00:00Z", "value": 3}]
        session = FakeSession(
            FakeResponse(200, {"values": point, "sky": "clear"}),
            FakeResponse(200, point),
        )

        cloudy, clear = await NiwaUvApiClient(session, "test-key").async_fetch_uv(
            0,
            0,
        )

        self.assertEqual(cloudy[0].value, 3)
        self.assertEqual(clear[0].value, 3)
        self.assertEqual(session.requests[1]["params"]["sky"], "cloud")

    async def test_rejects_unauthorized_api_key(self) -> None:
        client = NiwaUvApiClient(FakeSession(FakeResponse(401)), "bad-key")

        with self.assertRaises(NiwaUvAuthError):
            await client.async_fetch_uv(0, 0)

    async def test_maps_upstream_failures(self) -> None:
        rate_limited = NiwaUvApiClient(FakeSession(FakeResponse(429)), "test-key")
        unavailable = NiwaUvApiClient(FakeSession(FakeResponse(503)), "test-key")

        with self.assertRaisesRegex(NiwaUvApiError, "rate limit"):
            await rate_limited.async_fetch_uv(0, 0)
        with self.assertRaisesRegex(NiwaUvConnectionError, "server error"):
            await unavailable.async_fetch_uv(0, 0)

    async def test_rejects_empty_response(self) -> None:
        client = NiwaUvApiClient(FakeSession(FakeResponse(200, {})), "test-key")

        with self.assertRaisesRegex(NiwaUvApiError, "no forecast data"):
            await client.async_fetch_uv(0, 0)


if __name__ == "__main__":
    unittest.main()
