import io
import json
import random
from tests import _client  # noqa: F401  (loads the library)
import unittest
import urllib.error
from unittest import mock

from tests.test_crypto import PUB
from zendure_client.api import ApiError, AuthError, DeviceRef, ZendureApi
from zendure_client.mqtt_feed import is_report_topic, parse_report


class _Response(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def _fake_urlopen(payload):
    def opener(request, timeout=None):
        return _Response(json.dumps(payload).encode("utf-8"))
    return opener


class ApiTest(unittest.TestCase):
    def setUp(self):
        self.api = ZendureApi(PUB, base_url="https://example.invalid/v2")

    def test_login_keeps_region_and_hides_password_fields_from_repr(self):
        payload = {"code": 200, "data": {
            "accessToken": "t0k3n", "userId": "u1", "serverNodeUrl": "https://region.invalid/v2",
            "iotUrl": "mq.invalid", "iotUserName": "user", "iotPassword": "enc", "country": "DE"}}
        with mock.patch("urllib.request.urlopen", _fake_urlopen(payload)):
            session = self.api.login("a@example.invalid", "pw")
        self.assertEqual(session.base_url, "https://region.invalid/v2/")
        self.assertNotIn("t0k3n", repr(session))
        self.assertNotIn("pw", session.raw_login.values())

    def test_401_raises_auth_error(self):
        with mock.patch("urllib.request.urlopen", _fake_urlopen({"code": 401, "msg": "x"})):
            with self.assertRaises(AuthError):
                self.api.login("a", "b")

    def test_other_error_code_raises_api_error(self):
        with mock.patch("urllib.request.urlopen", _fake_urlopen({"code": 500, "msg": "server"})):
            with self.assertRaises(ApiError) as ctx:
                self.api.login("a", "b")
        self.assertEqual(ctx.exception.code, 500)

    def test_http_error_does_not_leak_body(self):
        def boom(request, timeout=None):
            raise urllib.error.HTTPError(request.full_url, 403, "forbidden", {}, io.BytesIO(b"secret body"))
        with mock.patch("urllib.request.urlopen", boom):
            with self.assertRaises(ApiError) as ctx:
                self.api.login("a", "b")
        self.assertNotIn("secret", str(ctx.exception))

    def test_device_list_keeps_only_complete_entries(self):
        self.api._session = mock.Mock(token="t", base_url="https://example.invalid/v2/")
        payload = {"code": 200, "data": [
            {"id": 7, "productType": 25, "standard": "D", "productKey": "p", "deviceKey": "d", "name": "Zähler"},
            {"productType": 22},
            "not-a-dict",
        ]}
        with mock.patch("urllib.request.urlopen", _fake_urlopen(payload)):
            devices = self.api.list_devices()
        self.assertEqual(len(devices), 1)
        self.assertTrue(devices[0].is_meter)
        self.assertFalse(devices[0].is_solarflow)

    def test_device_ref_classification(self):
        meter = DeviceRef(1, 25, "D", "p", "d", "")
        sf = DeviceRef(2, 22, "O", "p", "d", "")
        self.assertTrue(meter.is_meter and not sf.is_meter)
        self.assertTrue(sf.is_solarflow and not meter.is_solarflow)


class MqttParserTest(unittest.TestCase):
    def test_report_topics(self):
        self.assertTrue(is_report_topic("/pk/dk/report"))
        self.assertTrue(is_report_topic("/pk/dk/read/reply"))
        self.assertFalse(is_report_topic("/pk/dk/energy"))

    def test_parse_report_extracts_properties_and_circuits(self):
        raw = json.dumps({"properties": {"totalPower": 228}, "circuits": [{"phase": 1, "p": 45}]})
        props, circuits = parse_report(raw)
        self.assertEqual(props["totalPower"], 228)
        self.assertEqual(circuits, [{"phase": 1, "p": 45}])

    def test_parse_report_rejects_non_json(self):
        with self.assertRaises(ValueError):
            parse_report(b"not json")


if __name__ == "__main__":
    unittest.main()

