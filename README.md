# NIWA UV (Home Assistant Custom Integration)

A Home Assistant custom integration skeleton for NIWA UV data, structured for HACS.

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
