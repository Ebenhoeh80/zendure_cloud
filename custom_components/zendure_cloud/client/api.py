"""Read-only client for the Zendure cloud API as used by the Zendure app (version 7.2.0).

Only read endpoints are implemented. Every request is signed as the app does.
Credentials and tokens are never logged.
"""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from typing import Any

from .crypto import RsaPublicKey, signature_header

DEFAULT_BASE = "https://app.zendure.tech/v2/"
APP_VERSION = "7.2.0"
TIMEOUT_S = 30

PATH_LOGIN = "auth/app/token"
PATH_DEVICE_LIST = "productModule/device/queryDeviceListByConsumerId"
PATH_SOLARFLOW_DETAIL = "device/solarFlow/detail"
PATH_METER_DETAIL = "device/ct/circuit/detail"


class ApiError(Exception):
    """Non-success response from the cloud (code and message only, no payload)."""

    def __init__(self, code: int | None, message: str) -> None:
        super().__init__(f"Zendure API error {code}: {message}")
        self.code = code
        self.message = message


class AuthError(ApiError):
    """The session token is missing or no longer accepted."""


@dataclass
class Session:
    token: str = field(repr=False)
    base_url: str
    user_id: str
    iot_url: str
    iot_user: str
    iot_password_enc: str = field(repr=False)
    raw_login: dict[str, Any] = field(repr=False, default_factory=dict)


@dataclass(frozen=True)
class DeviceRef:
    """Minimal device identity from the device list. Keys are kept in memory only."""

    device_id: int
    product_type: int
    standard: str
    product_key: str
    device_key: str
    name: str

    @property
    def is_meter(self) -> bool:
        return self.product_type == 25 and self.standard == "D"

    @property
    def is_solarflow(self) -> bool:
        return self.product_type == 22 and self.standard == "O"


def _region_base(login_data: dict[str, Any]) -> str:
    url = str(login_data.get("serverNodeUrl") or DEFAULT_BASE)
    return url if url.endswith("/") else url + "/"


class ZendureApi:
    """Signed, read-only HTTP access to the Zendure cloud."""

    def __init__(self, key: RsaPublicKey, base_url: str = DEFAULT_BASE) -> None:
        self._key = key
        self._base = base_url if base_url.endswith("/") else base_url + "/"
        self._session: Session | None = None

    def _post(self, path: str, body: Any | None, token: str | None, base: str | None = None) -> dict[str, Any]:
        ts = int(time.time())
        headers = {
            "Accept-Language": "de",
            "appVersion": APP_VERSION,
            "timestamps": str(ts),
            "sign": signature_header(self._key, APP_VERSION, path, ts),
            "style": "light",
        }
        data = None
        if body is not None:
            headers["Content-Type"] = "application/json; charset=UTF-8"
            data = json.dumps(body).encode("utf-8")
        if token:
            headers["Blade-Auth"] = f"bearer {token}"
        request = urllib.request.Request((base or self._base) + path, data=data, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(request, timeout=TIMEOUT_S) as response:
                raw = response.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as err:
            raise ApiError(err.code, "HTTP error") from None
        except urllib.error.URLError:
            raise ApiError(None, "network error") from None
        try:
            payload = json.loads(raw)
        except json.JSONDecodeError:
            raise ApiError(None, "response is not JSON") from None
        code = payload.get("code")
        if code == 401:
            raise AuthError(401, "session not accepted")
        if code != 200:
            raise ApiError(code, str(payload.get("msg") or "unknown error"))
        return payload

    def login(self, account: str, password: str) -> Session:
        """Password login. The server returns the region, the session token and the IoT credentials."""
        payload = self._post(PATH_LOGIN, {
            "account": account,
            "appType": "Android",
            "grantType": "password",
            "password": password,
            "tenantId": "",
        }, token=None)
        data = payload.get("data") or {}
        session = Session(
            token=str(data["accessToken"]),
            base_url=_region_base(data),
            user_id=str(data.get("userId") or ""),
            iot_url=str(data.get("iotUrl") or ""),
            iot_user=str(data.get("iotUserName") or ""),
            iot_password_enc=str(data.get("iotPassword") or ""),
            raw_login={k: v for k, v in data.items() if k not in ("accessToken", "iotPassword")},
        )
        self._session = session
        return session

    def _require(self) -> Session:
        if self._session is None:
            raise AuthError(None, "not logged in")
        return self._session

    def list_devices(self) -> list[DeviceRef]:
        session = self._require()
        payload = self._post(PATH_DEVICE_LIST, None, session.token, session.base_url)
        refs: list[DeviceRef] = []
        for item in payload.get("data") or []:
            if not isinstance(item, dict):
                continue
            if item.get("id") is None or item.get("productType") is None:
                continue
            refs.append(DeviceRef(
                device_id=int(item["id"]),
                product_type=int(item["productType"]),
                standard=str(item.get("standard") or ""),
                product_key=str(item.get("productKey") or ""),
                device_key=str(item.get("deviceKey") or ""),
                name=str(item.get("name") or item.get("productName") or ""),
            ))
        return refs

    def solarflow_detail(self, device: DeviceRef) -> dict[str, Any]:
        session = self._require()
        payload = self._post(PATH_SOLARFLOW_DETAIL, {"deviceId": device.device_id}, session.token, session.base_url)
        return payload.get("data") or {}

    def meter_detail(self, device: DeviceRef) -> dict[str, Any]:
        session = self._require()
        payload = self._post(PATH_METER_DETAIL, {"deviceId": device.device_id}, session.token, session.base_url)
        return payload.get("data") or {}
