"""Load the IPARK dashboard module once per HA process."""
from pathlib import Path

from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig

DOMAIN = "ipark_panel"
URL = "/ipark_panel/ipark-panel.js"


async def async_setup_entry(hass, entry):
    if DOMAIN not in hass.data:
        path = Path(__file__).with_name("ipark-panel.js")
        await hass.http.async_register_static_paths(
            [StaticPathConfig(URL, str(path), False)]
        )
        add_extra_js_url(hass, URL + "?v=1.1.0")
        hass.data[DOMAIN] = True
    return True


async def async_unload_entry(hass, entry):
    # Frontend assets persist until restart.
    return True
