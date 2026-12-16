"""Validation and bounded, process-local abuse controls for marketing forms."""

import hashlib
import hmac
import re
import secrets
from threading import Lock
from time import monotonic

from flask import request

EMAIL = re.compile(
    r"[a-z0-9_+%'-]+(?:\.[a-z0-9_+%'-]+)*@"
    r"(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?",
    re.ASCII,
)


def form_fields():
    data = request.get_json(silent=True) if request.is_json else request.form
    if request.is_json and not isinstance(data, dict):
        raise ValueError("expected a JSON object")
    if any(not isinstance(value, str) for value in data.values()):
        raise ValueError("expected text fields")
    return data


def form_email(raw):
    email = raw.strip().lower()
    if not raw.isascii() or len(email) > 254 or not EMAIL.fullmatch(email):
        raise ValueError("invalid email")
    if len(email.split("@", 1)[0]) > 64:
        raise ValueError("invalid email")
    return email


class FormThrottle:
    """Fixed windows; no raw addresses, persistence, or trust in forwarding headers."""

    window = 60
    capacity = 4096

    def __init__(self):
        self._key = secrets.token_bytes(32)
        self._buckets = {}
        self._lock = Lock()

    def allow(self, form, kind, value, limit):
        digest = hmac.digest(self._key, value.encode(), hashlib.sha256)
        key = (form, kind, digest)
        with self._lock:
            window = int(monotonic()) // self.window
            if len(self._buckets) >= self.capacity and key not in self._buckets:
                self._buckets = {
                    k: v for k, v in self._buckets.items() if v[0] == window
                }
                if len(self._buckets) >= self.capacity:
                    return False
            previous, used = self._buckets.get(key, (window, 0))
            used = used if previous == window else 0
            if used >= limit:
                return False
            self._buckets[key] = (window, used + 1)
            return True
