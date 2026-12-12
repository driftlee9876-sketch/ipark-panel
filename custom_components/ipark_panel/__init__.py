"""Load the IPARK dashboard module once per HA process."""
from pathlib import Path
from datetime import timedelta
from homeassistant.helpers.event import async_track_time_interval
from .light_sync import LightSync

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
        add_extra_js_url(hass, URL + "?v=1.3.0")
        hass.data[DOMAIN] = True
    sync = LightSync(hass, entry)
    entry.async_on_unload(sync.stop)
    entry.async_on_unload(async_track_time_interval(hass, sync.tick, timedelta(seconds=5)))
    return True


async def async_unload_entry(hass, entry):
    # Frontend assets persist until restart.
    return True

