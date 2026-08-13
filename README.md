# Ecobee Fan Speed for Home Assistant

HACS-managed override of Home Assistant's built-in `ecobee` integration that
adds capability-gated multispeed fan control.

## Behavior

- Preserves the existing Ecobee config entry, credentials, devices, and entity IDs.
- Adds `select.<thermostat>_fan_speed` only when Ecobee reports at least two
  values under `capabilities.fanCapabilities.speedOptions`.
- Keeps fan mode (`auto`/`on`) separate from fan speed.
- Uses the persistent Ecobee `settings.fanSpeed` API.
- Handles Ecobee's two-speed API quirk where the physical high output is set
  with the API value `medium` when only `LOW` and `HIGH` are advertised.

The integration is based on Home Assistant Core 2026.7.4 and vendors a pinned
snapshot of [`dltacube/python-ecobee-api`](https://github.com/dltacube/python-ecobee-api)
at commit `fff8f4c3ebad5cea454418b666cad641e2a2580b`.

## Installation

1. Add this repository to HACS as an **Integration** custom repository.
2. Download the latest release.
3. Check the Home Assistant configuration and restart.

Home Assistant prioritizes `custom_components/ecobee` over the built-in copy.
Do not add a second Ecobee integration; the existing config entry is reused.

## Rollback

Remove this repository through HACS and restart Home Assistant. Do not delete
the existing Ecobee config entry. Home Assistant will return to its built-in
integration.

## Operational notes

- A successful HTTP response does not prove the HVAC hardware changed speed.
  After wiring work, verify API read-back and physical airflow/noise.
- Ecobee cloud state can lag for up to the normal 180-second polling interval.
- If Ecobee web authentication lands on an Auth0 `custom-prompt` page, sign in
  to Ecobee directly and accept updated terms before retrying reauthentication.
- Before upgrading Home Assistant Core, compare the upstream Ecobee component
  with this override and publish a compatible release.

## License and provenance

Home Assistant Core and `python-ecobee-api` are MIT licensed. Their source
licenses and provenance are retained in this repository.
