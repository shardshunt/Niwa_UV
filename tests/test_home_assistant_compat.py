"""Smoke tests against the supported Home Assistant runtime."""

from __future__ import annotations

import importlib
import json
import unittest
from importlib.metadata import version
from pathlib import Path
from types import SimpleNamespace

from packaging.version import Version

from homeassistant.config_entries import OptionsFlow
from homeassistant.const import CONF_API_KEY, CONF_LATITUDE, CONF_LONGITUDE, CONF_NAME

from custom_components.niwa_uv.binary_sensor import BINARY_SENSOR_DESCRIPTION
from custom_components.niwa_uv.config_flow import NiwaUvConfigFlow
from custom_components.niwa_uv.sensor import SENSOR_DESCRIPTIONS

ROOT = Path(__file__).resolve().parents[1]


class HomeAssistantCompatibilityTests(unittest.IsolatedAsyncioTestCase):
    """Check integration metadata and current Home Assistant APIs."""

    def test_installed_home_assistant_meets_hacs_minimum(self) -> None:
        hacs = json.loads((ROOT / "hacs.json").read_text())

        self.assertGreaterEqual(
            Version(version("homeassistant")),
            Version(hacs["homeassistant"]),
        )

    def test_all_integration_modules_import(self) -> None:
        for module in (
            "custom_components.niwa_uv",
            "custom_components.niwa_uv.api",
            "custom_components.niwa_uv.binary_sensor",
            "custom_components.niwa_uv.config_flow",
            "custom_components.niwa_uv.coordinator",
            "custom_components.niwa_uv.parser",
            "custom_components.niwa_uv.sensor",
        ):
            with self.subTest(module=module):
                importlib.import_module(module)

    def test_forecast_values_have_individual_entities(self) -> None:
        sensor_keys = {description.key for description in SENSOR_DESCRIPTIONS}

        self.assertIn("uv_index", sensor_keys)
        self.assertTrue(
            {
                "uv_index_clear_sky",
                "uv_risk_level",
                "uv_peak_today",
                "uv_peak_today_time",
                "uv_peak_clear_sky_today",
                "uv_peak_clear_sky_today_time",
                "uv_cloud_attenuation",
                "uv_protection_start",
                "uv_protection_end",
            }.issubset(sensor_keys)
        )
        self.assertEqual(BINARY_SENSOR_DESCRIPTION.key, "sun_protection_required")

    def test_options_flow_uses_current_home_assistant_initialization(self) -> None:
        options_flow = NiwaUvConfigFlow.async_get_options_flow(None)

        self.assertIsInstance(options_flow, OptionsFlow)
        self.assertIsNone(options_flow.hass)

    async def test_config_flow_defaults_to_home_location(self) -> None:
        latitude = -41.2865
        longitude = 174.7762
        flow = NiwaUvConfigFlow()
        flow.hass = SimpleNamespace(
            config=SimpleNamespace(latitude=latitude, longitude=longitude)
        )

        result = await flow.async_step_user()
        values = result["data_schema"](
            {
                CONF_NAME: "NIWA UV",
                CONF_API_KEY: "test-key",
            }
        )

        self.assertEqual(values[CONF_LATITUDE], latitude)
        self.assertEqual(values[CONF_LONGITUDE], longitude)
        self.assertEqual(
            result["description_placeholders"]["developer_portal_url"],
            "https://developer.niwa.co.nz/",
        )
        for translation_file in (
            ROOT / "custom_components/niwa_uv/strings.json",
            ROOT / "custom_components/niwa_uv/translations/en.json",
        ):
            with self.subTest(translation_file=translation_file.name):
                strings = json.loads(translation_file.read_text())
                self.assertIn(
                    "{developer_portal_url}",
                    strings["config"]["step"]["user"]["data_description"][
                        "api_key"
                    ],
                )


if __name__ == "__main__":
    unittest.main()
