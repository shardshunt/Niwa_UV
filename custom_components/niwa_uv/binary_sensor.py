"""Binary sensor platform for the NIWA UV integration."""

from __future__ import annotations

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.const import CONF_NAME
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import ATTRIBUTION, DEFAULT_NAME, DOMAIN
from .coordinator import NiwaUvConfigEntry, NiwaUvDataUpdateCoordinator

BINARY_SENSOR_DESCRIPTION = BinarySensorEntityDescription(
    key="sun_protection_required",
    translation_key="sun_protection_required",
    device_class=BinarySensorDeviceClass.SAFETY,
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: NiwaUvConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up NIWA UV binary sensors from a config entry."""
    async_add_entities(
        [NiwaUvProtectionRequiredSensor(entry.runtime_data, entry)]
    )


class NiwaUvProtectionRequiredSensor(
    CoordinatorEntity[NiwaUvDataUpdateCoordinator],
    BinarySensorEntity,
):
    """Indicate whether sun protection is required at the current UV level."""

    _attr_has_entity_name = True
    _attr_attribution = ATTRIBUTION
    entity_description = BINARY_SENSOR_DESCRIPTION

    def __init__(
        self,
        coordinator: NiwaUvDataUpdateCoordinator,
        entry: NiwaUvConfigEntry,
    ) -> None:
        """Initialize the binary sensor."""
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_{BINARY_SENSOR_DESCRIPTION.key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.data.get(CONF_NAME, DEFAULT_NAME),
            manufacturer="NIWA",
            entry_type=DeviceEntryType.SERVICE,
        )

    @property
    def is_on(self) -> bool | None:
        """Return whether the current UV level exceeds the protection threshold."""
        value = self.coordinator.data.get("sun_protection_required")
        return value if isinstance(value, bool) else None
