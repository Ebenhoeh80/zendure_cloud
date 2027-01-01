"""Read-only Zendure cloud client (no Home Assistant imports in this package)."""

from .api import APP_VERSION, ApiError, AuthError, DeviceRef, Session, ZendureApi
from .crypto import RsaPublicKey, parse_spki_base64
from .mapping import (
    DERIVED,
    HEMS_IGNORED_FIELDS,
    HEMS_MAPPED_FIELDS,
    HYPOTHESIS,
    MAX_PACKS,
    METER_IGNORED_FIELDS,
    METER_MAPPED_FIELDS,
    VERIFIED,
    Measurement,
    map_hems_system,
    map_meter,
    map_solarflow,
)

__all__ = [
    "APP_VERSION",
    "ApiError",
    "AuthError",
    "DeviceRef",
    "Session",
    "ZendureApi",
    "RsaPublicKey",
    "parse_spki_base64",
    "DERIVED",
    "HEMS_IGNORED_FIELDS",
    "HEMS_MAPPED_FIELDS",
    "HYPOTHESIS",
    "MAX_PACKS",
    "METER_IGNORED_FIELDS",
    "METER_MAPPED_FIELDS",
    "VERIFIED",
    "Measurement",
    "map_hems_system",
    "map_meter",
    "map_solarflow",
]
