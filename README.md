# NIWA UV (Home Assistant Custom Integration)

A Home Assistant custom integration for NIWA UV data, structured for HACS.

## Setup

Add **NIWA UV** from the Home Assistant Integrations page. Enter:

- A name for the integration
- Your NIWA API key
- The latitude and longitude for the forecast location (pre-filled from your
  Home Assistant home location and editable)

The integration provides a UV Index sensor, clear-sky UV forecast, current risk
level, daily peak, cloud attenuation, and sun-protection window.

## Tests

Run the unit and Home Assistant compatibility checks in the Python environment
used by Home Assistant:

```bash
python -m unittest discover -s tests -v
```

For the Docker setup, run the tests against the installed Home Assistant runtime:

```bash
docker exec homeassistant python -m unittest discover -s /config/dev/Niwa_UV/tests -v
```

GitHub Actions installs the Home Assistant version declared as the HACS minimum,
then runs the same tests and syntax/metadata checks. These checks cover isolated
code behavior and API imports; they cannot guarantee that every HA installation,
custom integration, or external NIWA service will behave correctly at runtime.

## Structure

```text
.
├── .gitignore
├── README.md
├── hacs.json
└── custom_components/
    └── niwa_uv/
        ├── __init__.py
        ├── config_flow.py
        ├── const.py
        ├── coordinator.py
        ├── manifest.json
        ├── sensor.py
        ├── strings.json
        └── translations/
            └── en.json
```

## Local Development Note

Because this repository uses the HACS layout (`custom_components/niwa_uv/`), Home Assistant looks for `niwa_uv` directly inside `custom_components/`. This repo lives at `/DATA/AppData/homeassistant/dev/Niwa_UV` with a relative symlink so it resolves both on the host and inside Home Assistant's `/config` container mount:

```bash
ln -s ../dev/Niwa_UV/custom_components/niwa_uv /DATA/AppData/homeassistant/custom_components/niwa_uv
```
