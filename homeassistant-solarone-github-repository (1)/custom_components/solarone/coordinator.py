"""Data coordinator for Solar One."""

from __future__ import annotations

from datetime import timedelta
import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import SolarOneApi, SolarOneApiError, SolarOneAuthError
from .const import DEFAULT_SCAN_INTERVAL, DOMAIN

_LOGGER = logging.getLogger(__name__)


class SolarOneCoordinator(DataUpdateCoordinator[dict[str, dict[str, Any]]]):
    """Fetch all configured Solar One dongles."""

    def __init__(
        self,
        hass: HomeAssistant,
        api: SolarOneApi,
        wifi_sns: list[str],
        entry: ConfigEntry,
    ) -> None:
        super().__init__(
            hass,
            logger=_LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=DEFAULT_SCAN_INTERVAL),
            config_entry=entry,
        )
        self.api = api
        self.wifi_sns = wifi_sns

    async def _async_update_data(self) -> dict[str, dict[str, Any]]:
        data: dict[str, dict[str, Any]] = {}

        try:
            for wifi_sn in self.wifi_sns:
                data[wifi_sn] = await self.api.async_get_realtime(wifi_sn)
        except SolarOneAuthError as err:
            raise UpdateFailed("Solar One authentication failed") from err
        except SolarOneApiError as err:
            raise UpdateFailed(str(err)) from err

        return data
