"""Bounded, read-only status polling through an existing BESTIN 2.0 hub."""
import asyncio
import logging
from time import monotonic

_LOGGER = logging.getLogger(__name__)
LIGHTS = {"livinglight", "light", "smartlight"}


def targets(api):
    if getattr(api, "version", None) != "Smart Home 2.0":
        return
    if not all(callable(getattr(api, k, None)) for k in ("read_due", "_fetch_feature_status")):
        return
    for feature in getattr(api, "features_list", None) or ():
        if not isinstance(feature, dict):
            continue
        name, count = feature.get("name"), feature.get("quantity")
        if name not in LIGHTS or not isinstance(count, int) or count <= 0:
            continue
        for room in range(1, 1 + (1 if name == "livinglight" else min(count, 64))):
            yield name, room


class LightSync:
    """One read per tick across all hubs. Failed rooms wait longer."""
    def __init__(self, hass, entry):
        self.hass, self.entry = hass, entry
        self.due = {}
        self.busy = False
        self.stopped = False

    def stop(self):
        self.stopped = True

    async def tick(self, _now):
        interval = self.entry.options.get("light_seconds", 30)
        if self.stopped or self.busy or not interval:
            return
        self.busy = True
        try:
            await self.read_one(interval)
        finally:
            self.busy = False

    async def read_one(self, interval):
        hubs = self.hass.data.get("bestin", {})
        if not isinstance(hubs, dict):
            return
        now = monotonic()
        choices = {}
        for uid, hub in list(hubs.items()):
            api = getattr(hub, "api", None)
            for name, room in targets(api):
                key = (uid, name, room)
                if self.due.get(key, 0) <= now and api.read_due(f"{name}/{room}"):
                    choices[key] = api
        if not choices:
            return
        key = min(choices, key=lambda k: self.due.get(k, 0))
        api = choices[key]
        _, name, room = key
        try:
            async with asyncio.timeout(15):
                success = await api._fetch_feature_status(name, room)
        except Exception as exc:
            _LOGGER.debug("BESTIN light read failed (%s)", type(exc).__name__)
            success = False
        self.due[key] = now + interval if success else monotonic() + max(interval, 300)
