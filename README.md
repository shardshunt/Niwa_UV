<p align="center">
  <img src="custom_components/niwa_uv/brand/logo.svg" alt="NIWA UV" width="160">
</p>

# NIWA UV for Home Assistant

[![HACS: Custom repository](https://img.shields.io/badge/HACS-Custom-orange.svg)](https://hacs.xyz/)
[![Latest release](https://img.shields.io/github/v/release/shardshunt/Niwa_UV?display_name=tag)](https://github.com/shardshunt/Niwa_UV/releases)
[![Tests](https://github.com/shardshunt/Niwa_UV/actions/workflows/tests.yml/badge.svg)](https://github.com/shardshunt/Niwa_UV/actions/workflows/tests.yml)

View NIWA UV forecasts in Home Assistant, including current UV Index, clear-sky
comparison, daily peak, risk category, and the sun-protection window.

> **HACS availability:** The integration is not yet in the HACS default store.
> Install it as a custom repository for now.

## Install with HACS

[![Open your Home Assistant instance and find NIWA UV in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=shardshunt&repository=Niwa_UV&category=integration)

Or add it manually:

1. In HACS, open **Integrations** and select **⋮ → Custom repositories**.
2. Add `https://github.com/shardshunt/Niwa_UV` with category **Integration**.
3. Find **NIWA UV**, select **Download**, and restart Home Assistant.

## Set up

1. In Home Assistant, open **Settings → Devices & services → Add integration**.
2. Search for **NIWA UV**.
3. Create an account at the [NIWA Developer Portal](https://developer.niwa.co.nz/),
   sign in, open **Apps**, create an app, enable the **UV API**, and copy its API
   key into the form.
4. Choose a name and forecast location. Latitude and longitude start with your
   Home Assistant home location and can be changed.

The integration refreshes every **30 minutes** by default. Change the interval
or the sun-protection threshold in the integration's **Configure** options.

## What you get

The **UV Index** sensor remains the overview entity and keeps the detailed
cloudy- and clear-sky forecast arrays in its attributes. Separate entities are
also created for:

- Clear-sky UV Index and UV risk level
- Cloudy-sky and clear-sky daily peaks, with their peak times
- Cloud attenuation
- Sun-protection start and end times
- **Sun Protection Required** binary sensor, which turns on when the configured
  UV threshold is reached

UV forecasts are estimates. Follow local health guidance and use your own
judgment when making sun-safety decisions.

## Troubleshooting

- **Setup or authentication fails:** confirm the API key is copied correctly
  and that the **UV API** is enabled for its app.
- **No forecast or the sensor is unavailable:** check the HA logs for `niwa_uv`
  errors and confirm the location is supported by NIWA's UV API.
- **HTTP 429 / rate limit:** leave the polling interval at its 30-minute
  default; repeated requests may be limited by NIWA.

Data is provided by [NIWA](https://www.niwa.co.nz/).

## AI disclosure

AI tools assisted with development and documentation. The project maintainer is
responsible for reviewing and releasing changes.

## License

MIT. See [LICENSE](LICENSE).
