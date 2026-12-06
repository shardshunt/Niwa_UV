"""Smoke tests against the supported Home Assistant runtime."""

from __future__ import annotations

import importlib
import json
import unittest
from importlib.metadata import version
from pathlib import Path

from packaging.version import Version

from homeassistant.config_entries import OptionsFlow

from custom_components.niwa_uv.config_flow import NiwaUvConfigFlow

ROOT = Path(__file__).resolve().parents[1]


class HomeAssistantCompatibilityTests(unittest.TestCase):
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


if __name__ == "__main__":
    unittest.main()
