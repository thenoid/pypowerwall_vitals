import voluptuous as vol
from homeassistant import config_entries

from .const import DOMAIN, DEFAULT_URL, DEFAULT_SCAN_INTERVAL

class PypowerwallVitalsConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for pypowerwall_vitals."""

    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            return self.async_create_entry(title="pypowerwall Vitals", data=user_input)

        data_schema = vol.Schema({
            vol.Required("url", default=DEFAULT_URL): str,
            vol.Optional("scan_interval", default=DEFAULT_SCAN_INTERVAL): int,
        })

        return self.async_show_form(
            step_id="user", data_schema=data_schema, errors=errors
        )
