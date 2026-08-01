"""Config flow for Solar One."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.const import CONF_NAME
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import SolarOneApi, SolarOneApiError, SolarOneAuthError
from .const import (
    CONF_BASE_URL,
    CONF_TOKEN_ID,
    CONF_WIFI_SN_1,
    CONF_WIFI_SN_2,
    DEFAULT_BASE_URL,
    DOMAIN,
)


class SolarOneConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Solar One."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Set up Solar One."""
        errors: dict[str, str] = {}

        if user_input is not None:
            wifi_1 = user_input[CONF_WIFI_SN_1].strip().upper()
            wifi_2 = user_input.get(CONF_WIFI_SN_2, "").strip().upper()
            base_url = user_input[CONF_BASE_URL].strip().rstrip("/")
            token_id = user_input[CONF_TOKEN_ID].strip()

            await self.async_set_unique_id(f"{wifi_1}:{wifi_2 or 'single'}")
            self._abort_if_unique_id_configured()

            api = SolarOneApi(
                async_get_clientsession(self.hass),
                base_url,
                token_id,
            )

            try:
                await api.async_get_realtime(wifi_1)
                if wifi_2:
                    await api.async_get_realtime(wifi_2)
            except SolarOneAuthError:
                errors["base"] = "invalid_auth"
            except SolarOneApiError:
                errors["base"] = "cannot_connect"
            else:
                return self.async_create_entry(
                    title=user_input.get(CONF_NAME) or "Solar One",
                    data={
                        CONF_BASE_URL: base_url,
                        CONF_TOKEN_ID: token_id,
                        CONF_WIFI_SN_1: wifi_1,
                        CONF_WIFI_SN_2: wifi_2,
                    },
                )

        schema = vol.Schema(
            {
                vol.Optional(CONF_NAME, default="Solar One"): str,
                vol.Required(CONF_BASE_URL, default=DEFAULT_BASE_URL): str,
                vol.Required(CONF_TOKEN_ID): str,
                vol.Required(CONF_WIFI_SN_1): str,
                vol.Optional(CONF_WIFI_SN_2, default=""): str,
            }
        )

        return self.async_show_form(
            step_id="user",
            data_schema=schema,
            errors=errors,
        )
