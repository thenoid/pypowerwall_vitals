import logging
from datetime import timedelta

import aiohttp
from homeassistant.components.sensor import SensorEntity
from homeassistant.helpers.update_coordinator import (
    DataUpdateCoordinator,
    UpdateFailed,
)
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .const import DOMAIN, DEFAULT_SCAN_INTERVAL

_LOGGER = logging.getLogger(__name__)

HOME_DEVICE_KEY = "HOME_VIRTUAL"
HOME_SENSORS = [
    {
        "name": "Grid Imported",
        "field": "grid_imported_energy",
        "icon": "mdi:transmission-tower-import",
        "device_class": "energy",
        "state_class": "total_increasing",
        "unit": "kWh",
        "json_path": ["TESYNC----", "METER_X_LifetimeEnergyImport"]
    },
    {
        "name": "Grid Exported",
        "field": "grid_exported_energy",
        "icon": "mdi:transmission-tower-export",
        "device_class": "energy",
        "state_class": "total_increasing",
        "unit": "kWh",
        "json_path": ["TESYNC----", "METER_X_LifetimeEnergyExport"]
    },
    {
        "name": "Solar Generated",
        "field": "solar_generated_energy",
        "icon": "mdi:solar-power",
        "device_class": "energy",
        "state_class": "total_increasing",
        "unit": "kWh",
        "json_path": ["PVAC--1707000-11-J--TG1240700020SL", "PVAC_Pout"] # <-- Replace with cumulative field if available!
    },
    {
        "name": "Battery Charged",
        "field": "battery_charged_energy",
        "icon": "mdi:battery-arrow-up",
        "device_class": "energy",
        "state_class": "total_increasing",
        "unit": "kWh",
        "json_path": ["TEPOD--1707000-11-J--TG1240700020SL", "POD_nom_energy_to_be_charged"] # <-- Replace if you have a true cumulative field!
    },
    {
        "name": "Battery Discharged",
        "field": "battery_discharged_energy",
        "icon": "mdi:battery-arrow-down",
        "device_class": "energy",
        "state_class": "total_increasing",
        "unit": "kWh",
        "json_path": ["TEPOD--1707000-11-J--TG1240700020SL", "POD_nom_energy_remaining"] # <-- Replace if you have a true cumulative field!
    },
    {
        "name": "Grid Status",
        "field": "grid_status",
        "icon": "mdi:transmission-tower",
        "device_class": None,
        "state_class": None,
        "unit": None,
        "json_path": ["TESYNC----", "ISLAND_GridConnected"],
        "status_map": {
            "ISLAND_GridConnected_Connected": "Connected",
            "ISLAND_GridConnected_Disconnected": "Disconnected",
            "ISLAND_GridConnected_Partial": "Partial"
        }
    }
]

def get_from_json_path(data, path):
    """Helper to walk the JSON dict using a list of keys."""
    try:
        for key in path:
            data = data[key]
        return data
    except Exception:
        return None

async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback):
    """Set up pypowerwall_vitals sensors from config entry."""
    url = entry.data["url"]
    scan_interval = entry.data.get("scan_interval", DEFAULT_SCAN_INTERVAL)

    async def async_update_data():
        async with aiohttp.ClientSession() as session:
            try:
                async with session.get(url, timeout=10) as resp:
                    if resp.status != 200:
                        raise UpdateFailed(f"HTTP error {resp.status}")
                    return await resp.json()
            except Exception as e:
                raise UpdateFailed(str(e))

    coordinator = DataUpdateCoordinator(
        hass,
        _LOGGER,
        name="pypowerwall_vitals",
        update_method=async_update_data,
        update_interval=timedelta(seconds=scan_interval),
    )

    await coordinator.async_config_entry_first_refresh()

    entities = []
    # Main device sensors
    for device_key, fields in coordinator.data.items():
        if isinstance(fields, dict):
            for field, value in fields.items():
                if isinstance(value, (int, float, str, bool)):
                    entities.append(
                        PypowerwallVitalsMetricSensor(
                            coordinator,
                            device_key,
                            field,
                            fields,
                        )
                    )
    # Virtual home energy sensors
    for sensor_def in HOME_SENSORS:
        entities.append(HomeEnergySensor(coordinator, sensor_def))
    async_add_entities(entities)

def get_unit_and_class(attr):
    attr_lower = attr.lower()
    if "current" in attr_lower or attr_lower.endswith("_i"):
        return "A", "current"
    if "power" in attr_lower or attr_lower.endswith("_pout"):
        return "W", "power"
    if "voltage" in attr_lower or attr_lower.startswith("v"):
        return "V", "voltage"
    if "energy" in attr_lower:
        return "Wh", "energy"
    if "freq" in attr_lower:
        return "Hz", "frequency"
    if "percent" in attr_lower or "state_of_charge" in attr_lower:
        return "%", "battery"
    return None, None

class PypowerwallVitalsMetricSensor(SensorEntity):
    def __init__(self, coordinator, device_key, field, device_fields):
        self.coordinator = coordinator
        self._device_key = device_key
        self._field = field
        self._device_fields = device_fields

    @property
    def name(self):
        return f"{self._device_key} {self._field}".replace("_", " ")

    @property
    def unique_id(self):
        return f"{self._device_key}_{self._field}".lower().replace("-", "_").replace(" ", "_")

    @property
    def extra_state_attributes(self):
        return self._device_fields

    @property
    def state(self):
        fields = self.coordinator.data.get(self._device_key, {})
        return fields.get(self._field, None)

    @property
    def unit_of_measurement(self):
        unit, _ = get_unit_and_class(self._field)
        return unit

    @property
    def device_class(self):
        _, dclass = get_unit_and_class(self._field)
        return dclass

    @property
    def device_info(self):
        serial = (
            self._device_fields.get("serialNumber")
            or self._device_fields.get("componentParentDin")
            or self._device_key
        )
        manufacturer = self._device_fields.get("manufacturer", "Tesla")
        model = self._device_key.split("--")[0]
        name = self._device_fields.get("partNumber", model)
        sw_version = self._device_fields.get("firmwareVersion") or None
        return {
            "identifiers": {(DOMAIN, self._device_key)},
            "name": name,
            "manufacturer": manufacturer,
            "model": model,
            "sw_version": sw_version,
            "serial_number": serial,
        }

    async def async_update(self):
        await self.coordinator.async_request_refresh()

    async def async_added_to_hass(self):
        self.async_on_remove(self.coordinator.async_add_listener(self.async_write_ha_state))

class HomeEnergySensor(SensorEntity):
    def __init__(self, coordinator, definition):
        self.coordinator = coordinator
        self.definition = definition

    @property
    def name(self):
        return f"pypowerwall Home {self.definition['name']}"

    @property
    def unique_id(self):
        return f"{HOME_DEVICE_KEY}_{self.definition['field']}"

    @property
    def icon(self):
        return self.definition.get("icon")

    @property
    def device_class(self):
        return self.definition.get("device_class")

    @property
    def state_class(self):
        return self.definition.get("state_class")

    @property
    def unit_of_measurement(self):
        return self.definition.get("unit")

    @property
    def state(self):
        value = get_from_json_path(self.coordinator.data, self.definition["json_path"])
        # Friendly status mapping for grid_status
        if self.definition["field"] == "grid_status":
            status_map = self.definition.get("status_map", {})
            return status_map.get(value, value)
        if value is None:
            return None
        # Convert Wh -> kWh if needed
        if self.unit_of_measurement == "kWh" and isinstance(value, (int, float)) and value > 1000:
            return round(value / 1000, 3)
        return value

    @property
    def device_info(self):
        return {
            "identifiers": {("pypowerwall_vitals", HOME_DEVICE_KEY)},
            "name": "pypowerwall Home",
            "manufacturer": "Tesla",
            "model": "Virtual Home Energy",
        }
