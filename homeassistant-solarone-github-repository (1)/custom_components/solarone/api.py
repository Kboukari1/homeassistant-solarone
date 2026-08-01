"""API client for Solar One."""

from __future__ import annotations

from typing import Any

from aiohttp import ClientError, ClientSession, ClientTimeout


class SolarOneApiError(Exception):
    """Base Solar One API error."""


class SolarOneAuthError(SolarOneApiError):
    """Solar One authentication error."""


class SolarOneApi:
    """Client for the Solar One User API v2."""

    def __init__(
        self,
        session: ClientSession,
        base_url: str,
        token_id: str,
    ) -> None:
        self._session = session
        self._base_url = base_url.rstrip("/")
        self._token_id = token_id

    async def async_get_realtime(self, wifi_sn: str) -> dict[str, Any]:
        """Return real-time data for one Wi-Fi dongle."""
        url = f"{self._base_url}/api/v2/dataAccess/realtimeInfo/get"
        headers = {
            "Content-Type": "application/json",
            "tokenId": self._token_id,
        }

        try:
            async with self._session.post(
                url,
                headers=headers,
                json={"wifiSn": wifi_sn},
                timeout=ClientTimeout(total=30),
            ) as response:
                if response.status in (401, 403):
                    raise SolarOneAuthError("Solar One rejected the token")
                response.raise_for_status()
                payload = await response.json(content_type=None)
        except SolarOneAuthError:
            raise
        except (ClientError, TimeoutError, ValueError) as err:
            raise SolarOneApiError(
                f"Solar One communication error: {err}"
            ) from err

        if not isinstance(payload, dict):
            raise SolarOneApiError("Invalid Solar One response")

        if not payload.get("success"):
            code = payload.get("code")
            message = payload.get("exception") or "Request rejected"
            if code == 1001:
                raise SolarOneAuthError(message)
            raise SolarOneApiError(f"{message} (code {code})")

        result = payload.get("result")
        if not isinstance(result, dict):
            raise SolarOneApiError("Solar One returned no device data")

        return result
