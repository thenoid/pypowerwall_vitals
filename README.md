# pypowerwall Vitals Home Assistant Integration

A custom [Home Assistant](https://www.home-assistant.io/) integration that ingests live Tesla Powerwall system vitals from a local HTTP endpoint (such as one provided by [pypowerwall](https://github.com/jrester/pypowerwall) or Powerwall Dashboard).

- Creates a separate sensor for every numeric, boolean, or string value reported for every detected device (battery, inverter, meter, etc).
- Adds a virtual "Home" device with 6 energy/status sensors: Grid Imported, Grid Exported, Solar Generated, Battery Charged, Battery Discharged, and Grid Status (Energy Dashboard compatible).
- Automatically assigns correct units and device classes for power, current, and voltage readings.
- Groups sensors by physical device in the Home Assistant device registry.

---

## Features

- **Local**: No cloud polling, direct from your Powerwall proxy.
- **Comprehensive**: All values are available as separate sensors.
- **Auto-unit**: Amps, Volts, Watts, and other units assigned where appropriate.
- **HA device support**: All metrics from the same hardware grouped in HA UI.
- **Zero coding required**: Configuration via the Home Assistant UI (Config Flow) or HACS.
- **Energy Dashboard Ready**: 6 main sensors for Home Assistant's Energy dashboard.

---

## Installation

### Option 1: **HACS (Recommended)**
1. In Home Assistant, go to **HACS > Integrations**.
2. Click the three dots in the top right, select **Custom repositories**.
3. Add your repository URL (e.g., `https://github.com/YOUR_GITHUB/pypowerwall_vitals`) as a **Integration**.
4. Find "pypowerwall Vitals" in HACS, click **Install**.
5. Restart Home Assistant.

> **Tip:** HACS will let you know when updates are available and help manage this integration.

### Option 2: **Manual**
1. Download/copy the `pypowerwall_vitals` folder into your Home Assistant `custom_components` directory.


2. Restart Home Assistant to detect the new integration.

---

## Configuration

You can add the integration from **Settings → Devices & Services → Add Integration → "pypowerwall Vitals"** and enter your endpoint URL and scan interval.

---

## Usage

After restarting Home Assistant and adding the integration:

- Each metric from your Powerwall system will appear as a separate sensor entity (e.g., `sensor.pvac_1707000_11_j_tg1240700020sl_pvac_pvmeasuredpower_a`).
- The "pypowerwall Home" device will have 6 energy/status sensors that you can select in Home Assistant Energy dashboard:
- Grid Imported
- Grid Exported
- Solar Generated
- Battery Charged
- Battery Discharged
- Grid Status (friendly)
- Units and device classes will be set for sensors measuring power (W), voltage (V), current (A), energy (Wh), frequency (Hz), etc.
- Sensors are grouped by device (battery, inverter, etc.) in the Devices section of HA.

You can use these sensors in automations, dashboards, the energy panel, and more.

---

## Requirements

- Home Assistant (core or supervised).
- A local HTTP endpoint exposing Tesla Powerwall vitals in JSON format.
- For example: [`pypowerwall` in proxy mode](https://github.com/jrester/pypowerwall).
- Python package: `requests` (will be installed automatically).

---

## Support & Contributions

- Pull requests are welcome! Please submit bug reports, feature requests, or improvements via [GitHub Issues](https://github.com/YOUR_GITHUB/pypowerwall_vitals/issues).

---

## Disclaimer

This integration is **not** affiliated with or endorsed by Tesla, Inc. Use at your own risk.

---

## License

[MIT](LICENSE)
