"""Passwords and login tokens, with the standard library only."""

import base64
import hashlib
import hmac
import secrets
import time

COST = {"n": 2**14, "r": 8, "p": 1}


def hash_password(password):
    salt = secrets.token_bytes(16)
    key = hashlib.scrypt(password.encode(), salt=salt, **COST)
    return f"{base64.b64encode(salt).decode()}${base64.b64encode(key).decode()}"


def check_password(password, stored):
    salt, key = (base64.b64decode(part) for part in stored.split("$"))
    return hmac.compare_digest(hashlib.scrypt(password.encode(), salt=salt, **COST), key)


# Checked when an email is unknown, so that the answer takes the same time as for a wrong password.
UNKNOWN_USER = hash_password(secrets.token_hex(16))


def new_token():
    """Returns the token for the browser and the hash for the database."""
    token = secrets.token_urlsafe(32)
    return token, hash_token(token)


def hash_token(token):
    return hashlib.sha256(token.encode()).hexdigest()


class Throttle:
    """Stops password guessing: after `limit` wrong tries for one email, wait `seconds`."""

    def __init__(self, limit=5, seconds=300):
        self.limit, self.seconds, self.failures = limit, seconds, {}

    def blocked(self, key):
        recent = [moment for moment in self.failures.get(key, []) if moment > time.monotonic() - self.seconds]
        if recent:
            self.failures[key] = recent
        else:
            self.failures.pop(key, None)
        return len(recent) >= self.limit

    def fail(self, key):
        self.failures.setdefault(key, []).append(time.monotonic())

    def clear(self, key):
        self.failures.pop(key, None)
