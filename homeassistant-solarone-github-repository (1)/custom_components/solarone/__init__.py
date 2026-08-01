"""Solar One integration."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import SolarOneApi
from .const import (
    CONF_BASE_URL,
    CONF_TOKEN_ID,
    CONF_WIFI_SN_1,
    CONF_WIFI_SN_2,
)
from .coordinator import SolarOneCoordinator

PLATFORMS: list[Platform] = [Platform.SENSOR]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Solar One from a config entry."""
    session = async_get_clientsession(hass)
    api = SolarOneApi(
        session=session,
        base_url=entry.data[CONF_BASE_URL],
        token_id=entry.data[CONF_TOKEN_ID],
    )

    wifi_sns = [
        value.strip()
        for value in (
            entry.data.get(CONF_WIFI_SN_1),
            entry.data.get(CONF_WIFI_SN_2),
        )
        if value and value.strip()
    ]

    coordinator = SolarOneCoordinator(hass, api, wifi_sns, entry)
    await coordinator.async_config_entry_first_refresh()

    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a Solar One config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
