"""Select entities for Ecobee thermostats."""

import logging
from typing import override

from homeassistant.components.select import SelectEntity
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import EcobeeConfigEntry, EcobeeData
from ._vendor.pyecobee.errors import EcobeeApiError
from .entity import EcobeeBaseEntity

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: EcobeeConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up capability-gated fan-speed selects."""
    data = config_entry.runtime_data
    entities: list[EcobeeFanSpeedSelect] = []

    for index, thermostat in enumerate(data.ecobee.thermostats):
        options = data.ecobee.get_fan_speed_options(index)
        if len(options) < 2:
            _LOGGER.info(
                "%s does not advertise multispeed fan wiring; fan-speed control not added",
                thermostat["name"],
            )
            continue
        entities.append(EcobeeFanSpeedSelect(data, index, options))

    async_add_entities(entities, True)


class EcobeeFanSpeedSelect(EcobeeBaseEntity, SelectEntity):
    """Select the persistent Ecobee fan speed."""

    _attr_icon = "mdi:fan"
    _attr_translation_key = "fan_speed"

    def __init__(
        self, data: EcobeeData, thermostat_index: int, options: list[str]
    ) -> None:
        """Initialize the fan-speed select."""
        super().__init__(data, thermostat_index)
        self._attr_unique_id = f"{self.base_unique_id}_fan_speed"
        self._attr_options = options

    @property
    @override
    def current_option(self) -> str | None:
        """Return the current logical fan speed."""
        return self.data.ecobee.get_fan_speed(self.thermostat_index)

    @override
    def select_option(self, option: str) -> None:
        """Set the persistent fan speed."""
        try:
            self.data.ecobee.set_fan_speed(self.thermostat_index, option)
        except (EcobeeApiError, ValueError) as err:
            raise HomeAssistantError(
                translation_domain="ecobee",
                translation_key="fan_speed_rejected",
            ) from err
