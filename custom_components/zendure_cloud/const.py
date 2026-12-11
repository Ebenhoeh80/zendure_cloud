"""Constants for the Zendure integration."""

from typing import Final

DOMAIN: Final = "zendure_cloud"

CONF_ACCOUNT: Final = "account"
CONF_PASSWORD: Final = "password"
CONF_APP_KEY: Final = "app_public_key"
CONF_POLL_INTERVAL_S: Final = "poll_interval_s"

DEFAULT_POLL_INTERVAL_S: Final = 60
MIN_POLL_INTERVAL_S: Final = 10
MAX_POLL_INTERVAL_S: Final = 300
VALIDATE_TIMEOUT_S: Final = 65

MANUFACTURER: Final = "Zendure"
MODEL_METER: Final = "Smart Meter D0"
MODEL_SOLARFLOW: Final = "SolarFlow 800 Pro2"
