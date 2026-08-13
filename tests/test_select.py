"""Tests for the Ecobee fan-speed select."""

from unittest.mock import MagicMock, patch

from homeassistant.components.select import DOMAIN as SELECT_DOMAIN
from homeassistant.const import CONF_API_KEY, Platform
from homeassistant.core import HomeAssistant

from custom_components.ecobee.const import CONF_REFRESH_TOKEN, DOMAIN

from pytest_homeassistant_custom_component.common import MockConfigEntry


def _ecobee(options):
    client = MagicMock()
    client.refresh_tokens.return_value = True
    client.update.return_value = True
    client.config = {"API_KEY": "key", "REFRESH_TOKEN": "token"}
    client.thermostats = [
        {
            "identifier": "8675309",
            "name": "Bedroom",
            "modelNumber": "aresSmart",
            "settings": {"fanSpeed": "low"},
            "runtime": {"connected": True},
        }
    ]
    client.get_thermostat.side_effect = lambda index: client.thermostats[index]
    client.get_fan_speed_options.return_value = options
    client.get_fan_speed.return_value = "low"
    return client


async def _setup(hass: HomeAssistant, client: MagicMock) -> None:
    entry = MockConfigEntry(
        title="Ecobee",
        domain=DOMAIN,
        data={CONF_API_KEY: "key", CONF_REFRESH_TOKEN: "token"},
    )
    entry.add_to_hass(hass)
    with (
        patch("custom_components.ecobee.Ecobee", return_value=client),
        patch("custom_components.ecobee.PLATFORMS", [Platform.SELECT]),
    ):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()


async def test_select_created_for_multispeed_thermostat(hass: HomeAssistant) -> None:
    """A multispeed capability produces an enabled select entity."""
    client = _ecobee(["low", "high"])
    await _setup(hass, client)

    state = hass.states.get("select.bedroom_fan_speed")
    assert state is not None
    assert state.state == "low"
    assert state.attributes["options"] == ["low", "high"]

    await hass.services.async_call(
        SELECT_DOMAIN,
        "select_option",
        {"entity_id": "select.bedroom_fan_speed", "option": "high"},
        blocking=True,
    )
    client.set_fan_speed.assert_called_once_with(0, "high")


async def test_select_omitted_without_multispeed_capability(
    hass: HomeAssistant,
) -> None:
    """A conventional G-wire thermostat does not expose a misleading control."""
    client = _ecobee([])
    await _setup(hass, client)

    assert hass.states.get("select.bedroom_fan_speed") is None
