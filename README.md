# mqtt-telemetry-helpers

Small, dependency-free Python module for the boring but error-prone parts of MQTT telemetry from ESP32 and other devices: a consistent topic scheme, a validated JSON payload, wildcard matching, and an in-memory broker so subscriber logic can be unit tested without a network.

## Topic scheme

`<site>/<device>/<kind>/<metric>` where `kind` is `telemetry`, `status` or `cmd`.

```python
from mqtt_telemetry import build_topic, parse_topic, topic_matches

t = build_topic("farm1", "esp32-01", "telemetry", "temperature")
parse_topic(t)                                   # {'site': 'farm1', 'device': 'esp32-01', ...}
topic_matches("farm1/+/telemetry/#", t)          # True
```

## Payload

```python
from mqtt_telemetry import encode, decode

msg = encode(21.5, ts=1700000000, unit="C")      # b'{"v":1,"ts":1700000000,"value":21.5,"unit":"C"}'
decode(msg)                                      # {'ts': 1700000000, 'value': 21.5, 'unit': 'C'}
```

`decode` raises `PayloadError` for bad JSON, wrong version, missing or non-numeric values (including booleans and NaN), so a bad message cannot silently enter your data.

## Test subscriber logic without a broker

```python
from mqtt_telemetry import MemoryBroker

broker = MemoryBroker()
broker.subscribe("farm1/+/telemetry/#", lambda topic, payload: print(topic))
broker.publish("farm1/esp32-01/telemetry/temperature", msg)
```

## Tests

```bash
pip install pytest
pytest
```

## Limits

- `MemoryBroker` implements wildcards and retained messages only. No QoS, no sessions, no network. It is for tests, not production.
- This is a convention and a validator, not an MQTT client. Pair it with paho-mqtt or the client on your device.
- Not tested against a real broker or on hardware.
