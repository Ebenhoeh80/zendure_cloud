import asyncio
from contextlib import contextmanager
from types import SimpleNamespace
from unittest.mock import patch

import aiohttp
import pytest
import pytest_socket
from aiohttp import web
from aiohttp.test_utils import TestServer
from tests import _client  # noqa: F401  (loads the library)
from zendure_client.api import (
    DEFAULT_BASE,
    SHARED_CACHE_MAX_S,
    SHARED_RETRY_S,
    ApiError,
    AuthError,
    DeviceRef,
    ZendureApi,
)
from zendure_client.crypto import parse_spki_base64

from tests.test_crypto import PUB, build_spki_base64


@pytest.fixture(autouse=True)
def _loopback_sockets():
    """The client tests talk to a local aiohttp server. Re-enable sockets for this module only."""
    pytest_socket.enable_socket()
    yield
    pytest_socket.disable_socket(allow_unix_socket=True)


def _app(routes: dict[str, object]) -> web.Application:
    app = web.Application()
    for path, handler in routes.items():
        app.router.add_post("/v2/" + path, handler)
    return app


def _json(payload, status: int = 200):
    async def handler(request: web.Request) -> web.Response:
        return web.json_response(payload, status=status)

    return handler


async def test_login_keeps_region_and_hides_token_from_repr():
    payload = {
        "code": 200,
        "data": {
            "accessToken": "t0k3n",
            "userId": "u1",
            "serverNodeUrl": "https://region.invalid/v2",
            "iotUrl": "mq.invalid",
            "iotUserName": "user",
            "iotPassword": "enc",
            "country": "DE",
        },
    }
    async with (
        aiohttp.ClientSession() as http,
        TestServer(_app({"auth/app/token": _json(payload)})) as server,
    ):
        api = ZendureApi(http, PUB, base_url=str(server.make_url("/v2/")))
        session = await api.login("a@example.invalid", "pw")
    assert session.base_url == "https://region.invalid/v2/"
    assert session.user_id == "u1"
    assert "t0k3n" not in repr(session)
    assert not hasattr(session, "iot_password_enc")


async def test_401_in_body_raises_auth_error():
    async with (
        aiohttp.ClientSession() as http,
        TestServer(_app({"auth/app/token": _json({"code": 401, "msg": "x"})})) as server,
    ):
        api = ZendureApi(http, PUB, base_url=str(server.make_url("/v2/")))
        with pytest.raises(AuthError):
            await api.login("a", "b")


async def test_other_error_code_raises_api_error():
    async with (
        aiohttp.ClientSession() as http,
        TestServer(_app({"auth/app/token": _json({"code": 500, "msg": "server"})})) as server,
    ):
        api = ZendureApi(http, PUB, base_url=str(server.make_url("/v2/")))
        with pytest.raises(ApiError) as ctx:
            await api.login("a", "b")
    assert ctx.value.code == 500


async def test_http_error_does_not_leak_body():
    async def forbidden(request: web.Request) -> web.Response:
        return web.Response(status=403, text="secret body")

    async with (
        aiohttp.ClientSession() as http,
        TestServer(_app({"auth/app/token": forbidden})) as server,
    ):
        api = ZendureApi(http, PUB, base_url=str(server.make_url("/v2/")))
        with pytest.raises(ApiError) as ctx:
            await api.login("a", "b")
    assert ctx.value.code == 403
    assert "secret" not in str(ctx.value)


async def test_slow_server_hits_request_timeout():
    async def slow(request: web.Request) -> web.Response:
        await asyncio.sleep(1)
        return web.json_response({"code": 200, "data": {}})

    async with (
        aiohttp.ClientSession() as http,
        TestServer(_app({"auth/app/token": slow})) as server,
    ):
        api = ZendureApi(http, PUB, base_url=str(server.make_url("/v2/")), timeout_s=0.1)
        with pytest.raises(ApiError) as ctx:
            await api.login("a", "b")
    assert ctx.value.code is None
    assert ctx.value.message == "timeout"


async def test_unreachable_host_raises_network_error():
    async with aiohttp.ClientSession() as http:
        api = ZendureApi(http, PUB, base_url="http://127.0.0.1:9/v2/", timeout_s=2)
        with pytest.raises(ApiError) as ctx:
            await api.login("a", "b")
    assert ctx.value.code is None


async def test_device_list_keeps_only_complete_entries():
    payload = {
        "code": 200,
        "data": [
            {
                "id": 7,
                "productType": 25,
                "standard": "D",
                "productKey": "p",
                "deviceKey": "d",
                "name": "Zähler",
            },
            {"productType": 22},
            "not-a-dict",
        ],
    }
    routes = {
        "productModule/device/queryDeviceListByConsumerId": _json(payload),
        "hems/system/list": _json({"code": 200, "data": []}),
    }
    async with aiohttp.ClientSession() as http, TestServer(_app(routes)) as server:
        api = ZendureApi(http, PUB, base_url=str(server.make_url("/v2/")))
        api._session = type("S", (), {"token": "t", "base_url": str(server.make_url("/v2/"))})()
        devices = await api.list_devices()
    assert len(devices) == 1
    assert devices[0].is_meter
    assert not devices[0].is_solarflow


async def test_guest_sees_devices_of_shared_home_and_duplicates_are_merged():
    own = {"code": 200, "data": [{"id": 7, "productType": 25, "standard": "D", "name": "Zähler"}]}
    systems = {"code": 200, "data": [{"id": "home-1"}]}
    detail = {
        "code": 200,
        "data": {
            "deviceList": [
                {"deviceId": 7, "productType": 25, "deviceName": "Zähler"},
                {"deviceId": 9, "productType": 22, "standard": "", "deviceName": "SolarFlow"},
            ]
        },
    }
    routes = {
        "productModule/device/queryDeviceListByConsumerId": _json(own),
        "hems/system/list": _json(systems),
        "hems/system/detail": _json(detail),
    }
    async with aiohttp.ClientSession() as http, TestServer(_app(routes)) as server:
        api = ZendureApi(http, PUB, base_url=str(server.make_url("/v2/")))
        api._session = type("S", (), {"token": "t", "base_url": str(server.make_url("/v2/"))})()
        devices = await api.list_devices()
    assert sorted(d.device_id for d in devices) == [7, 9]
    assert {d.device_id: d.is_meter or d.is_solarflow for d in devices} == {7: True, 9: True}


async def test_hems_system_details_reads_detail_for_each_system():
    systems = {"code": 200, "data": [{"id": 101}, {"id": "home-2"}]}

    async def detail(request: web.Request) -> web.Response:
        body = await request.json()
        return web.json_response(
            {
                "code": 200,
                "data": {
                    "id": body["id"],
                    "chargeLimit": 1200,
                    "dischargeLimit": 800,
                    "currentLimit": 63,
                },
            }
        )

    routes = {"hems/system/list": _json(systems), "hems/system/detail": detail}
    async with aiohttp.ClientSession() as http, TestServer(_app(routes)) as server:
        api = ZendureApi(http, PUB, base_url=str(server.make_url("/v2/")))
        api._session = type("S", (), {"token": "t", "base_url": str(server.make_url("/v2/"))})()
        details = await api.hems_system_details()
    assert [d["id"] for d in details] == [101, "home-2"]
    assert details[0]["chargeLimit"] == 1200


async def test_hems_system_details_paginates_home_systems():
    async def systems(request: web.Request) -> web.Response:
        body = await request.json()
        page = body["pageNum"]
        records = [{"id": 100 + n} for n in range(50)] if page == 1 else [{"id": 151}]
        return web.json_response({"code": 200, "data": {"records": records}})

    async def detail(request: web.Request) -> web.Response:
        body = await request.json()
        return web.json_response(
            {
                "code": 200,
                "data": {
                    "id": body["id"],
                    "chargeLimit": 1200,
                    "dischargeLimit": 800,
                    "currentLimit": 63,
                },
            }
        )

    routes = {"hems/system/list": systems, "hems/system/detail": detail}
    async with aiohttp.ClientSession() as http, TestServer(_app(routes)) as server:
        api = ZendureApi(http, PUB, base_url=str(server.make_url("/v2/")))
        api._session = type("S", (), {"token": "t", "base_url": str(server.make_url("/v2/"))})()
        details = await api.hems_system_details()
    assert len(details) == 51
    assert details[-1]["id"] == 151


async def test_hems_detail_failure_does_not_drop_other_system_details():
    systems = {"code": 200, "data": [{"id": 101}, {"id": 102}]}

    async def detail(request: web.Request) -> web.Response:
        body = await request.json()
        if body["id"] == 101:
            return web.json_response({"code": 500, "msg": "one system failed"})
        return web.json_response(
            {
                "code": 200,
                "data": {
                    "id": 102,
                    "chargeLimit": 1200,
                    "dischargeLimit": 800,
                    "currentLimit": 63,
                },
            }
        )

    routes = {"hems/system/list": _json(systems), "hems/system/detail": detail}
    async with aiohttp.ClientSession() as http, TestServer(_app(routes)) as server:
        api = ZendureApi(http, PUB, base_url=str(server.make_url("/v2/")))
        api._session = type("S", (), {"token": "t", "base_url": str(server.make_url("/v2/"))})()
        details = await api.hems_system_details()
    assert [detail["id"] for detail in details] == [102]


async def test_shared_system_401_triggers_auth_error_instead_of_optional_fallback():
    own = {"code": 200, "data": [{"id": 7, "productType": 25, "standard": "D", "name": "Zähler"}]}
    systems = {"code": 200, "data": [{"id": "home-1"}]}
    routes = {
        "productModule/device/queryDeviceListByConsumerId": _json(own),
        "hems/system/list": _json(systems),
        "hems/system/detail": _json({"code": 401, "msg": "session"}),
    }
    async with aiohttp.ClientSession() as http, TestServer(_app(routes)) as server:
        api = ZendureApi(http, PUB, base_url=str(server.make_url("/v2/")))
        api._session = type("S", (), {"token": "t", "base_url": str(server.make_url("/v2/"))})()
        with pytest.raises(AuthError):
            await api.list_devices()


async def test_hems_system_details_isolates_malformed_detail():
    routes = {
        "hems/system/list": _json({"code": 200, "data": [{"id": "home-1"}]}),
        "hems/system/detail": _json({"code": 200, "data": [1]}),
    }
    async with aiohttp.ClientSession() as http, TestServer(_app(routes)) as server:
        api = ZendureApi(http, PUB, base_url=str(server.make_url("/v2/")))
        api._session = type("S", (), {"token": "t", "base_url": str(server.make_url("/v2/"))})()
        details = await api.hems_system_details()
    assert details == []


def test_device_ref_classification():
    meter = DeviceRef(1, 25, "D", "p", "d", "")
    sf = DeviceRef(2, 22, "O", "p", "d", "")
    assert meter.is_meter and not sf.is_meter
    assert sf.is_solarflow and not meter.is_solarflow


async def test_region_without_https_falls_back_to_default():
    payload = {
        "code": 200,
        "data": {"accessToken": "t", "serverNodeUrl": "http://insecure.invalid/v2"},
    }
    async with (
        aiohttp.ClientSession() as http,
        TestServer(_app({"auth/app/token": _json(payload)})) as server,
    ):
        api = ZendureApi(http, PUB, base_url=str(server.make_url("/v2/")))
        session = await api.login("a", "b")
    assert session.base_url == DEFAULT_BASE


async def test_login_without_token_is_unexpected_response():
    async with (
        aiohttp.ClientSession() as http,
        TestServer(_app({"auth/app/token": _json({"code": 200, "data": {}})})) as server,
    ):
        api = ZendureApi(http, PUB, base_url=str(server.make_url("/v2/")))
        with pytest.raises(ApiError) as ctx:
            await api.login("a", "b")
    assert ctx.value.message == "unexpected login response"


def test_key_with_short_modulus_is_rejected():
    with pytest.raises(ValueError):
        parse_spki_base64(build_spki_base64(2**100 + 1, 65537))


@pytest.mark.parametrize("body", ["[1, 2]", "5", "null", '"text"'])
async def test_non_object_response_is_api_error(body):
    async def handler(request: web.Request) -> web.Response:
        return web.Response(text=body, content_type="application/json")

    async with (
        aiohttp.ClientSession() as http,
        TestServer(_app({"auth/app/token": handler})) as server,
    ):
        api = ZendureApi(http, PUB, base_url=str(server.make_url("/v2/")))
        with pytest.raises(ApiError) as ctx:
            await api.login("a", "b")
    assert ctx.value.code is None


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("solarflow_detail", "device/solarFlow/detail"),
        ("meter_detail", "device/ct/circuit/detail"),
    ],
)
async def test_detail_with_list_data_is_api_error(method, path):
    routes = {path: _json({"code": 200, "data": [1, 2]})}
    async with aiohttp.ClientSession() as http, TestServer(_app(routes)) as server:
        api = ZendureApi(http, PUB, base_url=str(server.make_url("/v2/")))
        api._session = type("S", (), {"token": "t", "base_url": str(server.make_url("/v2/"))})()
        device = DeviceRef(9, 22, "O", "p", "d", "")
        with pytest.raises(ApiError) as ctx:
            await getattr(api, method)(device)
    assert ctx.value.code is None


SHARED_FAILURES = {
    "server_error": {"hems/system/list": _json({"code": 500, "msg": "x"})},
    "records_not_a_list": {"hems/system/list": _json({"code": 200, "data": {"records": 5}})},
    "detail_not_an_object": {
        "hems/system/list": _json({"code": 200, "data": [{"id": "home-1"}]}),
        "hems/system/detail": _json({"code": 200, "data": [1]}),
    },
    "detail_error": {
        "hems/system/list": _json({"code": 200, "data": [{"id": "home-1"}]}),
        "hems/system/detail": _json({"code": 500, "msg": "x"}),
    },
}


@pytest.mark.parametrize("failure", list(SHARED_FAILURES))
async def test_failing_shared_path_keeps_own_devices(failure, caplog):
    own = {"code": 200, "data": [{"id": 7, "productType": 25, "standard": "D", "name": "Zähler"}]}
    routes = {
        "productModule/device/queryDeviceListByConsumerId": _json(own),
        **SHARED_FAILURES[failure],
    }
    async with aiohttp.ClientSession() as http, TestServer(_app(routes)) as server:
        api = ZendureApi(http, PUB, base_url=str(server.make_url("/v2/")))
        api._session = type("S", (), {"token": "t", "base_url": str(server.make_url("/v2/"))})()
        with caplog.at_level("INFO"):
            devices = await api.list_devices()
    assert [d.device_id for d in devices] == [7]
    assert "own devices only" in caplog.text


async def test_shared_failure_is_logged_once_and_not_asked_again_during_backoff(caplog):
    own = {"code": 200, "data": [{"id": 7, "productType": 25, "standard": "D", "name": "Zähler"}]}
    asked = []

    async def shared_list(request: web.Request) -> web.Response:
        asked.append(1)
        return web.json_response({"code": 500, "msg": "x"})

    routes = {
        "productModule/device/queryDeviceListByConsumerId": _json(own),
        "hems/system/list": shared_list,
    }
    async with aiohttp.ClientSession() as http, TestServer(_app(routes)) as server:
        api = ZendureApi(http, PUB, base_url=str(server.make_url("/v2/")))
        api._session = type("S", (), {"token": "t", "base_url": str(server.make_url("/v2/"))})()
        with caplog.at_level("INFO"):
            for _ in range(3):
                devices = await api.list_devices()
                assert [d.device_id for d in devices] == [7]
    assert len(asked) == 1
    assert caplog.text.count("Shared devices unavailable") == 1


async def test_shared_devices_are_asked_again_after_backoff_and_recovery_is_logged(caplog):
    own = {"code": 200, "data": [{"id": 7, "productType": 25, "standard": "D", "name": "Zähler"}]}
    state = {"fail": True}
    asked = []

    async def shared_list(request: web.Request) -> web.Response:
        asked.append(1)
        if state["fail"]:
            return web.json_response({"code": 500, "msg": "x"})
        return web.json_response({"code": 200, "data": [{"id": "home-1"}]})

    detail = {
        "code": 200,
        "data": {
            "deviceList": [
                {
                    "deviceId": 9,
                    "productType": 22,
                    "standard": "O",
                    "productKey": "p",
                    "deviceKey": "d",
                    "name": "SolarFlow",
                }
            ]
        },
    }
    routes = {
        "productModule/device/queryDeviceListByConsumerId": _json(own),
        "hems/system/list": shared_list,
        "hems/system/detail": _json(detail),
    }
    async with aiohttp.ClientSession() as http, TestServer(_app(routes)) as server:
        api = ZendureApi(http, PUB, base_url=str(server.make_url("/v2/")))
        api._session = type("S", (), {"token": "t", "base_url": str(server.make_url("/v2/"))})()
        with caplog.at_level("INFO"):
            first = await api.list_devices()
            state["fail"] = False
            api._shared_retry_at = 0.0
            second = await api.list_devices()
    assert [d.device_id for d in first] == [7]
    assert sorted(d.device_id for d in second) == [7, 9]
    assert len(asked) == 2
    assert "available again" in caplog.text


@contextmanager
def _clock(start: float):
    """Controls the clock of the client only; the event loop keeps the real monotonic clock."""
    now = [start]
    fake = SimpleNamespace(monotonic=lambda: now[0], time=lambda: now[0])
    with patch("zendure_client.api.time", fake):
        yield now


def _guest_list(device_ids):
    return {
        "code": 200,
        "data": {
            "deviceList": [
                {
                    "deviceId": device_id,
                    "productType": 22,
                    "standard": "O",
                    "productKey": "p",
                    "deviceKey": "d",
                    "name": "SolarFlow",
                }
                for device_id in device_ids
            ]
        },
    }


def _guest_routes(state: dict, asked: list) -> dict:
    own = {"code": 200, "data": [{"id": 7, "productType": 25, "standard": "D", "name": "Zähler"}]}

    async def shared_list(request: web.Request) -> web.Response:
        asked.append(1)
        if state["fail"]:
            return web.json_response({"code": 500, "msg": "x"})
        return web.json_response({"code": 200, "data": [{"id": "home-1"}]})

    async def shared_detail(request: web.Request) -> web.Response:
        return web.json_response(state["detail"])

    return {
        "productModule/device/queryDeviceListByConsumerId": _json(own),
        "hems/system/list": shared_list,
        "hems/system/detail": shared_detail,
        "device/solarFlow/detail": _json({"code": 200, "data": {"packDataList": []}}),
    }


async def test_guest_devices_stay_listed_during_a_failure_and_keep_their_detail(caplog):
    state = {"fail": False, "detail": _guest_list([9])}
    asked = []
    async with (
        aiohttp.ClientSession() as http,
        TestServer(_app(_guest_routes(state, asked))) as server,
    ):
        api = ZendureApi(http, PUB, base_url=str(server.make_url("/v2/")))
        api._session = type("S", (), {"token": "t", "base_url": str(server.make_url("/v2/"))})()
        with _clock(1000.0), caplog.at_level("INFO"):
            first = await api.list_devices()
            state["fail"] = True
            second = await api.list_devices()
            third = await api.list_devices()
        guest = next(d for d in second if d.device_id == 9)
        detail = await api.solarflow_detail(guest)
    assert sorted(d.device_id for d in first) == [7, 9]
    assert sorted(d.device_id for d in second) == [7, 9]
    assert sorted(d.device_id for d in third) == [7, 9]
    assert len(asked) == 2
    assert caplog.text.count("Shared devices unavailable") == 1
    assert detail == {"packDataList": []}


async def test_guest_devices_are_dropped_after_the_cache_limit():
    state = {"fail": False, "detail": _guest_list([9])}
    asked = []
    async with (
        aiohttp.ClientSession() as http,
        TestServer(_app(_guest_routes(state, asked))) as server,
    ):
        api = ZendureApi(http, PUB, base_url=str(server.make_url("/v2/")))
        api._session = type("S", (), {"token": "t", "base_url": str(server.make_url("/v2/"))})()
        with _clock(1000.0) as now:
            assert sorted(d.device_id for d in await api.list_devices()) == [7, 9]
            state["fail"] = True
            now[0] = 1000.0 + SHARED_CACHE_MAX_S + 1
            expired = await api.list_devices()
    assert [d.device_id for d in expired] == [7]
    assert len(asked) == 2


async def test_recovered_guest_list_replaces_the_cache():
    state = {"fail": False, "detail": _guest_list([9])}
    asked = []
    async with (
        aiohttp.ClientSession() as http,
        TestServer(_app(_guest_routes(state, asked))) as server,
    ):
        api = ZendureApi(http, PUB, base_url=str(server.make_url("/v2/")))
        api._session = type("S", (), {"token": "t", "base_url": str(server.make_url("/v2/"))})()
        with _clock(1000.0) as now:
            await api.list_devices()
            state["fail"] = True
            await api.list_devices()
            now[0] = 1000.0 + SHARED_RETRY_S
            state["fail"] = False
            state["detail"] = _guest_list([11])
            recovered = await api.list_devices()
            now[0] = 1000.0 + SHARED_RETRY_S + 1
            state["fail"] = True
            after = await api.list_devices()
    assert sorted(d.device_id for d in recovered) == [7, 11]
    assert sorted(d.device_id for d in after) == [7, 11]
    assert len(asked) == 4
