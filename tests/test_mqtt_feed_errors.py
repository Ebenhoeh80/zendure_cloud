import json

import pytest
from tests import _client  # noqa: F401  (loads the library)
from zendure_client.mqtt_feed import parse_report


@pytest.mark.parametrize(
    "payload",
    [None, 5, b"", b"[1", "{", "not json"],
    ids=["none", "number", "empty-bytes", "truncated-bytes", "truncated-text", "plain-text"],
)
def test_payload_that_is_not_json_raises_value_error(payload):
    with pytest.raises(ValueError, match="payload is not JSON"):
        parse_report(payload)


@pytest.mark.parametrize(
    "body",
    ["null", "true", "5", '"text"', "[]", "[1, 2]"],
    ids=["null", "true", "number", "string", "empty-list", "list"],
)
def test_json_that_is_not_an_object_raises_value_error(body):
    with pytest.raises(ValueError, match="payload is not an object"):
        parse_report(body)


@pytest.mark.parametrize(
    "value",
    [[1], "x", 5, True],
    ids=["list", "string", "number", "bool"],
)
def test_properties_that_are_not_an_object_raise_value_error(value):
    with pytest.raises(ValueError, match="properties is not an object"):
        parse_report(json.dumps({"properties": value}))


@pytest.mark.parametrize(
    "value", [None, 0, "", [], False], ids=["null", "zero", "empty", "list", "false"]
)
def test_falsy_properties_become_an_empty_dict(value):
    assert parse_report(json.dumps({"properties": value, "circuits": []})) == ({}, [])


def test_missing_sections_become_empty_values():
    assert parse_report("{}") == ({}, [])


def test_circuits_keep_only_object_entries():
    raw = json.dumps({"properties": {"totalPower": 1}, "circuits": [1, "x", None, {"phase": 2}]})
    assert parse_report(raw) == ({"totalPower": 1}, [{"phase": 2}])


@pytest.mark.parametrize("value", [None, [], "text"], ids=["null", "empty-list", "string"])
def test_unusable_circuits_become_an_empty_list(value):
    assert parse_report(json.dumps({"properties": {}, "circuits": value})) == ({}, [])


@pytest.mark.xfail(
    strict=True,
    raises=TypeError,
    reason="Known gap: a non-iterable circuits value raises TypeError, not ValueError. "
    "mqtt_live._on_message catches only ValueError.",
)
def test_non_iterable_circuits_raise_value_error():
    with pytest.raises(ValueError):
        parse_report(json.dumps({"properties": {}, "circuits": 5}))


def test_bytes_payload_is_decoded_as_json():
    raw = json.dumps({"properties": {"x": 1}}).encode("utf-8")
    assert parse_report(raw) == ({"x": 1}, [])
