from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    CONF_DEVICE_ID,
    CONF_HOST,
    CONF_MODEL,
    CONF_PASSWORD,
    CONF_PROTOCOL,
    Platform,
)

from smobot import Smobot

from .const import DOMAIN, MANUFACTURER
from .coordinator import SmoBotDataUpdateCoordinator

PLATFORMS: list[Platform] = [
    Platform.CLIMATE,
    Platform.BINARY_SENSOR,
    Platform.SENSOR,
]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up this integration using UI."""
    hass.data.setdefault(DOMAIN, {})
    host = entry.data[CONF_HOST]

    api = Smobot(host)

    device_info = DeviceInfo(
        identifiers={(DOMAIN, DOMAIN)},
        name="SmoBot",
        model="SMOBOT",
        manufacturer=MANUFACTURER,
    )
    hass.data[DOMAIN][entry.entry_id] = coordinator = SmoBotDataUpdateCoordinator(
        hass, device_info, api
    )

    try:
        await coordinator.async_config_entry_first_refresh()
    except ConfigEntryNotReady as ex:
        await api.close()
        raise ex

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


# async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
#     """Handle removal of an entry."""
#     if unloaded := await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
#         coordinator: SmoBotDataUpdateCoordinator = hass.data[DOMAIN].pop(entry.entry_id)
#     return unloaded
