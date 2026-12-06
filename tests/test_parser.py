"""Tests for NIWA UV response parsing and forecast calculations."""

from __future__ import annotations

import unittest
from datetime import datetime, timedelta, timezone

from custom_components.niwa_uv.parser import (
    UvDataPoint,
    build_uv_snapshot,
    classify_uv_risk,
    interpolate_uv,
    parse_uv_response,
)


class NiwaUvParserTests(unittest.TestCase):
    """Check parsing, UV bands, and snapshot edge cases."""

    def test_parses_products_and_sorts_points(self) -> None:
        cloudy, clear = parse_uv_response(
            {
                "products": [
                    {
                        "name": "clear",
                        "values": [
                            {"time": "2026-12-07T11:00:00Z", "value": 4},
                            {"time": "2026-12-07T10:00:00Z", "value": 2},
                        ],
                    },
                    {
                        "name": "cloud",
                        "values": [{"time": "2026-12-07T10:00:00Z", "value": 1}],
                    },
                ]
            }
        )

        self.assertEqual([point.value for point in cloudy], [1])
        self.assertEqual([point.value for point in clear], [2, 4])

    def test_interpolates_and_rejects_stale_edges(self) -> None:
        start = datetime(2026, 12, 7, 10, tzinfo=timezone.utc)
        points = [
            UvDataPoint(start, 2),
            UvDataPoint(start + timedelta(hours=1), 6),
        ]

        self.assertEqual(interpolate_uv(points, start + timedelta(minutes=30)), 4)
        self.assertIsNone(interpolate_uv(points, start - timedelta(hours=2)))

    def test_classifies_uv_risk_boundaries(self) -> None:
        self.assertEqual(classify_uv_risk(2.9), "low")
        self.assertEqual(classify_uv_risk(3), "moderate")
        self.assertEqual(classify_uv_risk(6), "high")
        self.assertEqual(classify_uv_risk(8), "very_high")
        self.assertEqual(classify_uv_risk(11), "extreme")
        self.assertIsNone(classify_uv_risk(None))

    def test_builds_peak_and_protection_window(self) -> None:
        local_tz = timezone.utc
        times = [datetime(2026, 12, 7, hour, tzinfo=timezone.utc) for hour in range(9, 13)]
        cloudy = [
            UvDataPoint(time, value)
            for time, value in zip(times, [1, 4, 6, 2], strict=True)
        ]
        clear = [
            UvDataPoint(time, value)
            for time, value in zip(times, [1, 5, 7, 2], strict=True)
        ]

        snapshot = build_uv_snapshot(
            cloudy,
            clear,
            datetime(2026, 12, 7, 12, tzinfo=timezone.utc),
            local_tz,
        )

        self.assertEqual(snapshot["uv_peak_today"], 6)
        self.assertEqual(snapshot["uv_peak_clear_sky_today"], 7)
        self.assertEqual(snapshot["uv_protection_start"].hour, 9)
        self.assertEqual(snapshot["uv_protection_start"].minute, 30)
        self.assertEqual(snapshot["uv_protection_end"].hour, 11)
        self.assertEqual(snapshot["uv_protection_end"].minute, 48)
        self.assertEqual(snapshot["protection_window_basis"], "clear_sky")


if __name__ == "__main__":
    unittest.main()
