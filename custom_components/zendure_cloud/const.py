"""Constants for the Zendure integration."""

from datetime import timedelta
from typing import Final

DOMAIN: Final = "zendure_cloud"

CONF_ACCOUNT: Final = "account"
CONF_PASSWORD: Final = "password"
CONF_APP_KEY: Final = "app_public_key"

UPDATE_INTERVAL: Final = timedelta(seconds=60)
VALIDATE_TIMEOUT_S: Final = 90
FETCH_TIMEOUT_S: Final = 120

MANUFACTURER: Final = "Zendure"
MODEL_METER: Final = "Smart Meter D0"
MODEL_SOLARFLOW: Final = "SolarFlow 800 Pro"

