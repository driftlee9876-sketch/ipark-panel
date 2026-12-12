"""Enable the frontend card without collecting account information."""
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback
from . import DOMAIN


class IParkFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()
        if user_input is not None:
            return self.async_create_entry(title="IPARK Panel", data={})
        return self.async_show_form(step_id="user", data_schema=vol.Schema({}))

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return PanelOptions()


class PanelOptions(config_entries.OptionsFlow):
    async def async_step_init(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(title="", data={"light_seconds": int(user_input["light_seconds"])})
        current = self.config_entry.options.get("light_seconds", 30)
        return self.async_show_form(step_id="init", data_schema=vol.Schema({
            vol.Required("light_seconds", default=str(current)): vol.In(["0", "15", "30", "60", "120"])
        }))
