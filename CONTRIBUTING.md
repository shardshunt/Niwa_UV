# Maintainer notes

## Tests

Run the unit and Home Assistant compatibility tests in an environment with the
Home Assistant version listed in `hacs.json` installed:

```bash
python -m unittest discover -s tests -v
```

GitHub Actions also runs the test suite, Hassfest, and HACS repository
validation.

## Releases

1. Update `version` in `custom_components/niwa_uv/manifest.json` using
   `MAJOR.MINOR.PATCH` versioning.
2. Push a matching `vMAJOR.MINOR.PATCH` tag, for example:

   ```bash
   git tag v0.1.0
   git push origin v0.1.0
   ```

3. GitHub Actions verifies the tag and manifest versions, runs tests and
   Hassfest, then publishes a GitHub Release with generated notes. HACS uses
   published releases to offer versions to users.

Before requesting inclusion in the HACS default store, ensure the public GitHub
repository has a description and searchable topics (for example
`home-assistant`, `hacs`, `integration`, `niwa`, and `uv`), then follow the
[HACS default repository submission guide](https://www.hacs.xyz/docs/publish/include/).
