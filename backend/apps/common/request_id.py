"""Request IDs: ULIDs generated per request unless Caddy already supplied one."""

import os
import re
import time

_CROCKFORD = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"
_SAFE_ID = re.compile(r"^[A-Za-z0-9._:-]{1,128}$")


def new_ulid() -> str:
    """A 26-char ULID: 48-bit millisecond timestamp + 80 random bits, Crockford base32."""
    value = (int(time.time() * 1000) << 80) | int.from_bytes(os.urandom(10), "big")
    chars = []
    for _ in range(26):
        chars.append(_CROCKFORD[value & 0x1F])
        value >>= 5
    return "".join(reversed(chars))


def clean_incoming(value: str | None) -> str | None:
    """Accept an upstream X-Request-ID only if it is short and header-safe."""
    if value and _SAFE_ID.match(value):
        return value
    return None
