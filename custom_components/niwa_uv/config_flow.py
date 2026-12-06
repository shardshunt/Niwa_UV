"""Config flow for the NIWA UV integration."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.const import (
    CONF_API_KEY,
    CONF_LATITUDE,
    CONF_LONGITUDE,
    CONF_NAME,
)
from homeassistant.helpers.selector import (
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
)

from .const import (
    CONF_PROTECTION_THRESHOLD,
    CONF_SCAN_INTERVAL,
    DEFAULT_NAME,
    DEFAULT_PROTECTION_THRESHOLD,
    DEFAULT_SCAN_INTERVAL_MINUTES,
    DOMAIN,
)


class NiwaUvConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for NIWA UV."""

    VERSION = 1

    @staticmethod
    def async_get_options_flow(config_entry: ConfigEntry) -> NiwaUvOptionsFlow:
        """Return the options flow."""
        return NiwaUvOptionsFlow()

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the initial step."""
        errors: dict[str, str] = {}

        if user_input is not None:
            name = user_input[CONF_NAME].strip() or DEFAULT_NAME
            latitude = user_input[CONF_LATITUDE]
            longitude = user_input[CONF_LONGITUDE]

            if not -90 <= latitude <= 90:
                errors[CONF_LATITUDE] = "invalid_latitude"
            elif not -180 <= longitude <= 180:
                errors[CONF_LONGITUDE] = "invalid_longitude"
            else:
                api_key = user_input[CONF_API_KEY].strip()
                if not api_key:
                    errors[CONF_API_KEY] = "invalid_api_key"
                else:
                    unique_id = f"{latitude:.6f},{longitude:.6f}"
                    await self.async_set_unique_id(unique_id)
                    self._abort_if_unique_id_configured()

                    return self.async_create_entry(
                        title=name,
                        data={
                            CONF_NAME: name,
                            CONF_API_KEY: api_key,
                            CONF_LATITUDE: latitude,
                            CONF_LONGITUDE: longitude,
                        },
                    )

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_NAME, default=DEFAULT_NAME): str,
                    vol.Required(CONF_API_KEY): str,
                    vol.Required(
                        CONF_LATITUDE,
                        default=self.hass.config.latitude,
                    ): vol.Coerce(float),
                    vol.Required(
                        CONF_LONGITUDE,
                        default=self.hass.config.longitude,
                    ): vol.Coerce(float),
                }
            ),
            errors=errors,
            description_placeholders={
                "developer_portal_url": "https://developer.niwa.co.nz/"
            },
        )


class NiwaUvOptionsFlow(OptionsFlow):
    """Handle NIWA UV options."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Manage NIWA UV options."""
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Optional(
                        CONF_PROTECTION_THRESHOLD,
                        default=self.config_entry.options.get(
                            CONF_PROTECTION_THRESHOLD,
                            DEFAULT_PROTECTION_THRESHOLD,
                        ),
                    ): NumberSelector(
                        NumberSelectorConfig(
                            min=1.0,
                            max=15.0,
                            step=0.1,
                            mode=NumberSelectorMode.BOX,
                        )
                    ),
                    vol.Optional(
                        CONF_SCAN_INTERVAL,
                        default=self.config_entry.options.get(
                            CONF_SCAN_INTERVAL,
                            DEFAULT_SCAN_INTERVAL_MINUTES,
                        ),
                    ): NumberSelector(
                        NumberSelectorConfig(
                            min=10,
                            max=180,
                            step=5,
                            mode=NumberSelectorMode.BOX,
                            unit_of_measurement="min",
                        )
                    ),
                }
            ),
        )
