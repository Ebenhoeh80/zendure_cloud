"""Constants for the Zendure integration."""

from typing import Final

DOMAIN: Final = "zendure_cloud"

# Public Zendure Android app RSA key used for the app protocol (app version 7.2.0).
# The public key is intentionally bundled for setup UX; it is not an account credential.
APP_PUBLIC_KEY_B64: Final = (
    "MIGfMA0GCSqGSIb3DQEBAQUAA4GNADCBiQKBgQCwoqArnVK5cuSHL3t9uf3d1CGlmcaFE/NT"
    "+t84RuMfLZzfuZbmElP3XmyywvTkNUlBdr6Za2tjVKQqKo5AVV1cxVpa+GLrLpSuH4U/zeLz"
    "eKLpNy9k+B9FoLXBDT4LaJoIcj9VLhlZWMTLxVwXU5NhI/lxWj7cK337dux7NbKltwIDAQAB"
)

CONF_ACCOUNT: Final = "account"
CONF_PASSWORD: Final = "password"
CONF_APP_KEY: Final = "app_public_key"  # Legacy config-entry field; removed during v1 migration.
CONF_POLL_INTERVAL_S: Final = "poll_interval_s"
CONF_MQTT_TLS: Final = "mqtt_tls"

DEFAULT_POLL_INTERVAL_S: Final = 60
MIN_POLL_INTERVAL_S: Final = 10
MAX_POLL_INTERVAL_S: Final = 300
MQTT_PLAIN_PORT: Final = 1883
MQTT_TLS_PORT: Final = 8883
VALIDATE_TIMEOUT_S: Final = 65

MANUFACTURER: Final = "Zendure"
MODEL_METER: Final = "Smart Meter D0"
MODEL_SOLARFLOW: Final = "SolarFlow 800 Pro2"
