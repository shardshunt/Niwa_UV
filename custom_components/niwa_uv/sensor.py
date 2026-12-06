"""Sensor platform for the NIWA UV integration."""

from __future__ import annotations

from homeassistant.components.sensor import (
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import CONF_NAME, UV_INDEX
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.typing import StateType
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import ATTRIBUTION, DEFAULT_NAME, DOMAIN
from .coordinator import NiwaUvConfigEntry, NiwaUvDataUpdateCoordinator

SENSOR_DESCRIPTIONS: tuple[SensorEntityDescription, ...] = (
    SensorEntityDescription(
        key="uv_index",
        translation_key="uv_index",
        native_unit_of_measurement=UV_INDEX,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: NiwaUvConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up NIWA UV sensor entities from a config entry."""
    coordinator = entry.runtime_data

    async_add_entities(
        NiwaUvSensor(coordinator, entry, description)
        for description in SENSOR_DESCRIPTIONS
    )


class NiwaUvSensor(CoordinatorEntity[NiwaUvDataUpdateCoordinator], SensorEntity):
    """Representation of a NIWA UV sensor."""

    _attr_has_entity_name = True
    _attr_attribution = ATTRIBUTION

    def __init__(
        self,
        coordinator: NiwaUvDataUpdateCoordinator,
        entry: NiwaUvConfigEntry,
        description: SensorEntityDescription,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.data.get(CONF_NAME, DEFAULT_NAME),
            manufacturer="NIWA",
            entry_type=DeviceEntryType.SERVICE,
        )

    @property
    def native_value(self) -> StateType:
        """Return the state of the sensor."""
        return self.coordinator.data.get(self.entity_description.key)

    @property
    def extra_state_attributes(self) -> dict[str, StateType]:
        """Return additional UV forecast and protection attributes."""
        data = self.coordinator.data
        return {
            "uv_index_clear_sky": data.get("uv_index_clear_sky"),
            "risk_level": data.get("uv_risk_level"),
            "peak_today": data.get("uv_peak_today"),
            "peak_today_time": data.get("uv_peak_today_time"),
            "peak_clear_sky_today": data.get("uv_peak_clear_sky_today"),
            "peak_clear_sky_today_time": data.get("uv_peak_clear_sky_today_time"),
            "protection_start": data.get("uv_protection_start"),
            "protection_end": data.get("uv_protection_end"),
            "cloud_attenuation_percent": data.get("uv_cloud_attenuation"),
            "sun_protection_required": data.get("sun_protection_required"),
            "protection_threshold": data.get("protection_threshold"),
            "protection_window_basis": data.get("protection_window_basis"),
            "cloudy_forecast": data.get("cloudy_forecast"),
            "clear_sky_forecast": data.get("clear_sky_forecast"),
            "last_updated": data.get("last_updated"),
        }
