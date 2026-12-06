"""Constants for the NIWA UV integration."""

from __future__ import annotations

from datetime import timedelta

DOMAIN = "niwa_uv"
DEFAULT_NAME = "NIWA UV"
ATTRIBUTION = "Data provided by NIWA"

NIWA_UV_API_URL = "https://api.niwa.co.nz/uv/data"

CONF_API_KEY = "api_key"
CONF_LATITUDE = "latitude"
CONF_LONGITUDE = "longitude"
CONF_PROTECTION_THRESHOLD = "protection_threshold"
CONF_SCAN_INTERVAL = "scan_interval"

DEFAULT_SCAN_INTERVAL_MINUTES = 30
DEFAULT_SCAN_INTERVAL = timedelta(minutes=DEFAULT_SCAN_INTERVAL_MINUTES)
DEFAULT_PROTECTION_THRESHOLD = 3.0

MIN_SCAN_INTERVAL_MINUTES = 10
MAX_SCAN_INTERVAL_MINUTES = 180

UV_RISK_LOW = "low"
UV_RISK_MODERATE = "moderate"
UV_RISK_HIGH = "high"
UV_RISK_VERY_HIGH = "very_high"
UV_RISK_EXTREME = "extreme"

UV_RISK_OPTIONS: list[str] = [
    UV_RISK_LOW,
    UV_RISK_MODERATE,
    UV_RISK_HIGH,
    UV_RISK_VERY_HIGH,
    UV_RISK_EXTREME,
]
