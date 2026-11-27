import pytest
from mqtt_telemetry import *


def test_build_and_parse_roundtrip():
    t = build_topic("farm1", "esp32-01", "telemetry", "temperature")
    assert t == "farm1/esp32-01/telemetry/temperature"
    assert parse_topic(t)["device"] == "esp32-01"


@pytest.mark.parametrize("bad", [("a b", "d", "telemetry", "m"), ("s", "d", "oops", "m"), ("s", "d/x", "status", "m")])
def test_build_rejects_bad(bad):
    with pytest.raises(ValueError):
        build_topic(*bad)


def test_parse_rejects_bad():
    with pytest.raises(ValueError):
        parse_topic("only/three/parts")


@pytest.mark.parametrize("pat,topic,ok", [
    ("a/+/c", "a/b/c", True), ("a/+/c", "a/b/d", False), ("a/#", "a/b/c", True),
    ("a/#", "a", True), ("#", "x/y", True), ("a/b", "a/b/c", False),
    ("a/b/c", "a/b", False), ("a/#/c", "a/b/c", False),
])
def test_matching(pat, topic, ok):
    assert topic_matches(pat, topic) is ok


def test_payload_roundtrip():
    d = decode(encode(21.5, 1700000000, "C"))
    assert d == {"ts": 1700000000, "value": 21.5, "unit": "C"}


@pytest.mark.parametrize("data", [b"nope", b"[]", b'{"v":2,"ts":1,"value":1}', b'{"v":1,"ts":1}',
                                  b'{"v":1,"ts":1,"value":"x"}', b'{"v":1,"ts":1,"value":true}', b'{"v":1,"value":1}'])
def test_decode_rejects(data):
    with pytest.raises(PayloadError):
        decode(data)


def test_encode_rejects_nan():
    with pytest.raises(PayloadError):
        encode(float("nan"), 1)


def test_broker_wildcards_and_retain():
    b = MemoryBroker()
    got = []
    b.subscribe("farm1/+/telemetry/#", lambda t, p: got.append(t))
    b.publish("farm1/d1/telemetry/temperature", b"x")
    b.publish("farm1/d1/status/online", b"x")
    assert got == ["farm1/d1/telemetry/temperature"]
    b.publish("farm1/d2/status/online", b"1", retain=True)
    late = []
    b.subscribe("farm1/+/status/online", lambda t, p: late.append(p))
    assert late == [b"1"]
