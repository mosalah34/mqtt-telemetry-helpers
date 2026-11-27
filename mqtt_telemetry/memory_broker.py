"""Tiny in-process pub/sub using MQTT wildcard rules. For tests, not a real broker."""
from __future__ import annotations

from .topics import topic_matches


class MemoryBroker:
    def __init__(self):
        self._subs = []
        self.retained = {}

    def subscribe(self, pattern, callback):
        self._subs.append((pattern, callback))
        for topic, payload in self.retained.items():
            if topic_matches(pattern, topic):
                callback(topic, payload)

    def publish(self, topic, payload, retain=False):
        if retain:
            self.retained[topic] = payload
        for pattern, cb in list(self._subs):
            if topic_matches(pattern, topic):
                cb(topic, payload)
