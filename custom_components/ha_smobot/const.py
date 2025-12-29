"""Constants for smobot."""

from datetime import timedelta
from logging import Logger, getLogger

LOGGER: Logger = getLogger(__package__)

NAME = "SMOBOT"
DOMAIN = "smobot"
MANUFACTURER = NAME
PING_INTERVAL = timedelta(seconds=10)
DEFAULT_MIN_TEMP = 180
DEFAULT_MAX_TEMP = 600
DEFAULT_PROBE_MIN_TEMP = 50
DEFAULT_PROBE_MAX_TEMP = 800
DEFAULT_PROBE_FAHRENHEIT_STEP = 1
DEFAULT_PROBE_CELSIUS_STEP = 1
