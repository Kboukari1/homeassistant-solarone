# Solar One for Home Assistant

Unofficial Home Assistant custom integration for the Solar One cloud API used by
`my-solarone.com`.

## Features

- UI configuration through **Settings → Devices & services**
- One or two Solar One Wi-Fi dongles per integration entry
- AC power
- Energy today and total energy
- Battery state of charge and battery power
- Grid import/export values exposed by the API
- PV1 to PV4 input power
- Inverter and battery status
- Cloud polling every 60 seconds
- Read-only operation

## HACS installation

1. Create a public GitHub repository from this project.
2. In HACS, open **Integrations → ⋮ → Custom repositories**.
3. Add the GitHub repository URL and select **Integration**.
4. Download **Solar One**.
5. Restart Home Assistant.
6. Go to **Settings → Devices & services → Add integration → Solar One**.

## Configuration

Enter:

- API server: `https://my-solarone.com`
- your Solar One `tokenId`
- one or two `wifiSn` serial numbers

The integration validates the token and dongles before saving the configuration.

## Security

This integration is read-only. It uses only:

`POST /api/v2/dataAccess/realtimeInfo/get`

No charge, discharge, operating-mode or battery-control command is implemented.

## Important limitation

The Solar One API response exposes one aggregated battery SOC and battery power value
per inverter/dongle. It does not expose each physical battery module separately.

## Disclaimer

This project is unofficial and is not affiliated with or endorsed by Solar One.
