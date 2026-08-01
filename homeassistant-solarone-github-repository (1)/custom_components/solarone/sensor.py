"""Sensors for Solar One."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import PERCENTAGE, UnitOfEnergy, UnitOfPower
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import SolarOneCoordinator

PARALLEL_UPDATES = 0


@dataclass(frozen=True, kw_only=True)
class SolarOneSensorDescription(SensorEntityDescription):
    """Describe a Solar One sensor."""

    api_key: str
    value_fn: Callable[[Any], Any] | None = None


SENSORS: tuple[SolarOneSensorDescription, ...] = (
    SolarOneSensorDescription(
        key="acpower",
        api_key="acpower",
        translation_key="ac_power",
        native_unit_of_measurement=UnitOfPower.WATT,
        device_class=SensorDeviceClass.POWER,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SolarOneSensorDescription(
        key="yieldtoday",
        api_key="yieldtoday",
        translation_key="yield_today",
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        device_class=SensorDeviceClass.ENERGY,
        state_class=SensorStateClass.TOTAL_INCREASING,
    ),
    SolarOneSensorDescription(
        key="yieldtotal",
        api_key="yieldtotal",
        translation_key="yield_total",
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        device_class=SensorDeviceClass.ENERGY,
        state_class=SensorStateClass.TOTAL_INCREASING,
    ),
    SolarOneSensorDescription(
        key="soc",
        api_key="soc",
        translation_key="battery_soc",
        native_unit_of_measurement=PERCENTAGE,
        device_class=SensorDeviceClass.BATTERY,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SolarOneSensorDescription(
        key="batPower",
        api_key="batPower",
        translation_key="battery_power",
        native_unit_of_measurement=UnitOfPower.WATT,
        device_class=SensorDeviceClass.POWER,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SolarOneSensorDescription(
        key="feedinpower",
        api_key="feedinpower",
        translation_key="grid_export_power",
        native_unit_of_measurement=UnitOfPower.WATT,
        device_class=SensorDeviceClass.POWER,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SolarOneSensorDescription(
        key="feedinenergy",
        api_key="feedinenergy",
        translation_key="grid_export_energy",
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        device_class=SensorDeviceClass.ENERGY,
        state_class=SensorStateClass.TOTAL_INCREASING,
    ),
    SolarOneSensorDescription(
        key="consumeenergy",
        api_key="consumeenergy",
        translation_key="grid_import_energy",
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        device_class=SensorDeviceClass.ENERGY,
        state_class=SensorStateClass.TOTAL_INCREASING,
    ),
    SolarOneSensorDescription(
        key="powerdc1",
        api_key="powerdc1",
        translation_key="pv1_power",
        native_unit_of_measurement=UnitOfPower.WATT,
        device_class=SensorDeviceClass.POWER,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SolarOneSensorDescription(
        key="powerdc2",
        api_key="powerdc2",
        translation_key="pv2_power",
        native_unit_of_measurement=UnitOfPower.WATT,
        device_class=SensorDeviceClass.POWER,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SolarOneSensorDescription(
        key="powerdc3",
        api_key="powerdc3",
        translation_key="pv3_power",
        native_unit_of_measurement=UnitOfPower.WATT,
        device_class=SensorDeviceClass.POWER,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SolarOneSensorDescription(
        key="powerdc4",
        api_key="powerdc4",
        translation_key="pv4_power",
        native_unit_of_measurement=UnitOfPower.WATT,
        device_class=SensorDeviceClass.POWER,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    SolarOneSensorDescription(
        key="inverterStatus",
        api_key="inverterStatus",
        translation_key="inverter_status",
        value_fn=lambda value: {
            "100": "Waiting",
            "101": "Self-test",
            "102": "Normal",
            "103": "Recoverable fault",
            "104": "Permanent fault",
            "105": "Firmware upgrade",
            "106": "EPS detection",
            "107": "Off-grid",
            "108": "Italian self-test",
            "109": "Sleep",
            "110": "Standby",
            "111": "PV battery wake-up",
            "112": "Generator detection",
            "113": "Generator mode",
            "114": "Fast shutdown standby",
            "130": "VPP mode",
            "131": "TOU self-use",
            "132": "TOU charging",
            "133": "TOU discharging",
        }.get(str(value), f"Code {value}"),
    ),
    SolarOneSensorDescription(
        key="batStatus",
        api_key="batStatus",
        translation_key="battery_status",
        value_fn=lambda value: {
            "0": "Normal",
            "1": "Fault",
            "2": "Disconnected",
        }.get(str(value), f"Code {value}"),
    ),
    SolarOneSensorDescription(
        key="uploadTime",
        api_key="uploadTime",
        translation_key="last_upload",
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up Solar One sensors."""
    coordinator: SolarOneCoordinator = entry.runtime_data
    entities: list[SolarOneSensor] = []

    for wifi_sn in coordinator.wifi_sns:
        for description in SENSORS:
            entities.append(SolarOneSensor(coordinator, wifi_sn, description))

    async_add_entities(entities)


class SolarOneSensor(
    CoordinatorEntity[SolarOneCoordinator],
    SensorEntity,
):
    """Representation of a Solar One sensor."""

    entity_description: SolarOneSensorDescription
    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: SolarOneCoordinator,
        wifi_sn: str,
        description: SolarOneSensorDescription,
    ) -> None:
        super().__init__(coordinator)
        self.wifi_sn = wifi_sn
        self.entity_description = description
        self._attr_unique_id = f"{wifi_sn}_{description.key}"

    @property
    def device_info(self) -> DeviceInfo:
        """Return device information."""
        data = self.coordinator.data.get(self.wifi_sn, {})
        inverter_sn = data.get("inverterSN") or self.wifi_sn
        return DeviceInfo(
            identifiers={(DOMAIN, self.wifi_sn)},
            name=f"Solar One {inverter_sn}",
            manufacturer="Solar One",
            model=f"Inverter type {data.get('inverterType', 'unknown')}",
            serial_number=str(inverter_sn),
        )

    @property
    def available(self) -> bool:
        """Return availability."""
        return super().available and self.wifi_sn in self.coordinator.data

    @property
    def native_value(self) -> Any:
        """Return sensor value."""
        data = self.coordinator.data.get(self.wifi_sn, {})
        value = data.get(self.entity_description.api_key)

        if value is None:
            return None

        if self.entity_description.value_fn is not None:
            return self.entity_description.value_fn(value)

        return value

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Expose selected identifiers."""
        data = self.coordinator.data.get(self.wifi_sn, {})
        return {
            "wifi_sn": self.wifi_sn,
            "inverter_sn": data.get("inverterSN"),
            "api_upload_time": data.get("uploadTime"),
        }
