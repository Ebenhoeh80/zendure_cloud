"""Read-only client for the Zendure cloud API as used by the Zendure app (version 7.2.0).

Only read endpoints are implemented. Every request is signed as the app does.
Credentials and tokens are never logged. The client takes an aiohttp session, so it
works with the session that Home Assistant shares and respects its timeouts.
"""

from __future__ import annotations

import json
import logging
import time
from dataclasses import dataclass, field
from typing import Any

import aiohttp

from .crypto import RsaPublicKey, signature_header

_LOGGER = logging.getLogger(__name__)

DEFAULT_BASE = "https://app.zendure.tech/v2/"
APP_VERSION = "7.2.0"
REQUEST_TIMEOUT_S = 30
SHARED_RETRY_S = 600
SHARED_CACHE_MAX_S = 3600

PATH_LOGIN = "auth/app/token"
PATH_DEVICE_LIST = "productModule/device/queryDeviceListByConsumerId"
PATH_HEMS_SYSTEM_LIST = "hems/system/list"
PATH_HEMS_SYSTEM_DETAIL = "hems/system/detail"
PATH_SOLARFLOW_DETAIL = "device/solarFlow/detail"
PATH_METER_DETAIL = "device/ct/circuit/detail"


class ApiError(Exception):
    """Non-success response or network failure (code and message only, no payload)."""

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


@dataclass(frozen=True)
class DeviceRef:
    """Minimal device identity from the device lists. Keys are kept in memory only."""

    device_id: int
    product_type: int
    standard: str
    product_key: str
    device_key: str
    name: str

    @property
    def is_meter(self) -> bool:
        return self.product_type == 25 and self.standard in ("D", "")

    @property
    def is_solarflow(self) -> bool:
        return self.product_type == 22 and self.standard in ("O", "")


def _region_base(login_data: dict[str, Any]) -> str:
    """Use the region from the login answer, but only over HTTPS. Otherwise keep the default."""
    url = str(login_data.get("serverNodeUrl") or "")
    if not url.startswith("https://"):
        url = DEFAULT_BASE
    return url if url.endswith("/") else url + "/"


def _parse_devices(items: Any, id_key: str) -> list[DeviceRef]:
    refs: list[DeviceRef] = []
    for item in items if isinstance(items, list) else []:
        if not isinstance(item, dict):
            continue
        try:
            device_id = int(item[id_key])
            product_type = int(item["productType"])
        except (KeyError, TypeError, ValueError):
            continue
        refs.append(
            DeviceRef(
                device_id=device_id,
                product_type=product_type,
                standard=str(item.get("standard") or ""),
                product_key=str(item.get("productKey") or ""),
                device_key=str(item.get("deviceKey") or ""),
                name=str(
                    item.get("name") or item.get("deviceName") or item.get("productName") or ""
                ),
            )
        )
    return refs


def _detail_data(payload: dict[str, Any]) -> dict[str, Any]:
    data = payload.get("data") or {}
    if not isinstance(data, dict):
        raise ApiError(None, "unexpected response data")
    return data


class ZendureApi:
    """Signed, read-only HTTP access to the Zendure cloud."""

    def __init__(
        self,
        session: aiohttp.ClientSession,
        key: RsaPublicKey,
        base_url: str = DEFAULT_BASE,
        timeout_s: float = REQUEST_TIMEOUT_S,
    ) -> None:
        self._http = session
        self._key = key
        self._base = base_url if base_url.endswith("/") else base_url + "/"
        self._timeout = aiohttp.ClientTimeout(total=timeout_s)
        self._session: Session | None = None
        self._shared_failed = False
        self._shared_retry_at = 0.0
        self._shared_cache: list[DeviceRef] = []
        self._shared_cached_at: float | None = None

    async def _post(
        self, path: str, body: Any | None, token: str | None, base: str | None = None
    ) -> dict[str, Any]:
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
        url = (base or self._base) + path
        try:
            async with self._http.post(
                url, data=data, headers=headers, timeout=self._timeout
            ) as response:
                status = response.status
                raw = (await response.read()).decode("utf-8", "replace")
        except TimeoutError:
            raise ApiError(None, "timeout") from None
        except aiohttp.ClientError:
            raise ApiError(None, "network error") from None
        if status == 401:
            raise AuthError(401, "session not accepted")
        if status >= 400:
            raise ApiError(status, "HTTP error")
        try:
            payload = json.loads(raw)
        except json.JSONDecodeError:
            raise ApiError(None, "response is not JSON") from None
        if not isinstance(payload, dict):
            raise ApiError(None, "response is not a JSON object")
        code = payload.get("code")
        if code == 401:
            raise AuthError(401, "session not accepted")
        if code != 200:
            raise ApiError(code, str(payload.get("msg") or "unknown error"))
        return payload

    async def login(self, account: str, password: str) -> Session:
        """Password login. The server returns the region, the session token and the user id."""
        payload = await self._post(
            PATH_LOGIN,
            {
                "account": account,
                "appType": "Android",
                "grantType": "password",
                "password": password,
                "tenantId": "",
            },
            token=None,
        )
        data = payload.get("data")
        if not isinstance(data, dict) or not data.get("accessToken"):
            raise ApiError(200, "unexpected login response")
        session = Session(
            token=str(data["accessToken"]),
            base_url=_region_base(data),
            user_id=str(data.get("userId") or ""),
        )
        self._session = session
        return session

    def _require(self) -> Session:
        if self._session is None:
            raise AuthError(None, "not logged in")
        return self._session

    async def list_devices(self) -> list[DeviceRef]:
        """Devices of the account: its own devices and devices shared with it (family or guest access).

        The consumer list shows the own devices. Devices shared with an account appear in the
        device list of the home system. Both sources are merged by device id.
        """
        session = self._require()
        found: dict[int, DeviceRef] = {}
        payload = await self._post(PATH_DEVICE_LIST, None, session.token, session.base_url)
        for ref in _parse_devices(payload.get("data"), id_key="id"):
            found.setdefault(ref.device_id, ref)
        shared = self._cached_shared_devices()
        if time.monotonic() >= self._shared_retry_at:
            try:
                shared = await self._shared_devices(session)
            except AuthError:
                raise
            except ApiError as err:
                # Shared devices are optional: the own devices stay available, and the shared
                # part is not asked again until the retry time has passed. Until the cache
                # expires, the last successful list of shared devices is kept.
                self._shared_retry_at = time.monotonic() + SHARED_RETRY_S
                if not self._shared_failed:
                    _LOGGER.info(
                        "Shared devices unavailable (code %s), own devices only; retry in %d minutes",
                        err.code,
                        SHARED_RETRY_S // 60,
                    )
                self._shared_failed = True
            else:
                if self._shared_failed:
                    _LOGGER.info("Shared devices available again")
                self._shared_failed = False
                self._shared_cache = shared
                self._shared_cached_at = time.monotonic()
        for ref in shared:
            found.setdefault(ref.device_id, ref)
        return list(found.values())

    async def _shared_devices(self, session: Session) -> list[DeviceRef]:
        refs: dict[int, DeviceRef] = {}
        attempted = 0
        successful = 0
        first_error: ApiError | None = None
        for system_id in await self._home_system_ids(session):
            attempted += 1
            try:
                payload = await self._post(
                    PATH_HEMS_SYSTEM_DETAIL, {"id": system_id}, session.token, session.base_url
                )
                detail = _detail_data(payload)
            except AuthError:
                raise
            except ApiError as err:
                first_error = first_error or err
                continue
            successful += 1
            for ref in _parse_devices(detail.get("deviceList"), id_key="deviceId"):
                refs.setdefault(ref.device_id, ref)
        if attempted and not successful and first_error is not None:
            raise first_error
        return list(refs.values())

    def _cached_shared_devices(self) -> list[DeviceRef]:
        if (
            self._shared_cached_at is None
            or time.monotonic() - self._shared_cached_at > SHARED_CACHE_MAX_S
        ):
            return []
        return self._shared_cache

    async def _home_system_ids(self, session: Session) -> list[Any]:
        ids: list[Any] = []
        seen: set[Any] = set()
        page_num = 1
        while True:
            payload = await self._post(
                PATH_HEMS_SYSTEM_LIST,
                {"pageNum": page_num, "pageSize": 50},
                session.token,
                session.base_url,
            )
            data = payload.get("data")
            systems = data.get("records") if isinstance(data, dict) else data
            if systems is None:
                break
            if not isinstance(systems, list):
                raise ApiError(None, "unexpected response data")

            page_ids: list[Any] = []
            for system in systems:
                if not isinstance(system, dict):
                    continue
                system_id = system.get("id")
                if system_id is None:
                    continue
                if system_id in seen:
                    continue
                seen.add(system_id)
                page_ids.append(system_id)
                ids.append(system_id)

            if isinstance(data, dict):
                pages = data.get("pages")
                if isinstance(pages, int) and page_num >= pages:
                    break
                has_next = data.get("hasNext")
                if isinstance(has_next, bool) and not has_next:
                    break

            if len(systems) < 50 or not page_ids:
                break
            page_num += 1
        return ids

    async def hems_system_details(self) -> list[dict[str, Any]]:
        """Read the visible home systems with their details (read-only limits)."""
        session = self._require()
        details: list[dict[str, Any]] = []
        for system_id in await self._home_system_ids(session):
            try:
                payload = await self._post(
                    PATH_HEMS_SYSTEM_DETAIL, {"id": system_id}, session.token, session.base_url
                )
                detail = _detail_data(payload)
            except AuthError:
                raise
            except ApiError:
                continue
            details.append(detail)
        return details

    async def solarflow_detail(self, device: DeviceRef) -> dict[str, Any]:
        session = self._require()
        payload = await self._post(
            PATH_SOLARFLOW_DETAIL, {"deviceId": device.device_id}, session.token, session.base_url
        )
        return _detail_data(payload)

    async def meter_detail(self, device: DeviceRef) -> dict[str, Any]:
        session = self._require()
        payload = await self._post(
            PATH_METER_DETAIL, {"deviceId": device.device_id}, session.token, session.base_url
        )
        return _detail_data(payload)
