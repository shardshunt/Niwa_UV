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

from custom_components.niwa_uv.config_flow import NiwaUvConfigFlow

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
            "custom_components.niwa_uv.config_flow",
            "custom_components.niwa_uv.coordinator",
            "custom_components.niwa_uv.parser",
            "custom_components.niwa_uv.sensor",
        ):
            with self.subTest(module=module):
                importlib.import_module(module)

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
        for translation_file in (
            ROOT / "custom_components/niwa_uv/strings.json",
            ROOT / "custom_components/niwa_uv/translations/en.json",
        ):
            with self.subTest(translation_file=translation_file.name):
                strings = json.loads(translation_file.read_text())
                self.assertIn(
                    "https://developer.niwa.co.nz/",
                    strings["config"]["step"]["user"]["data_description"][
                        "api_key"
                    ],
                )


if __name__ == "__main__":
    unittest.main()
