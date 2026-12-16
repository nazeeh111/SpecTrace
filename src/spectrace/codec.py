"""Strict, reproducible input and output. No floats, silent key overwrites or eval."""

from __future__ import annotations

import json
import os
import tempfile
from hashlib import sha256
from pathlib import Path


class Invalid(ValueError):
    """Input cannot be interpreted safely."""


def require(ok, reason):
    if not ok:
        raise Invalid(reason)


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def _unique(items):
    obj = {}
    for key, val in items:
        require(key not in obj, f"Duplicate key {key!r}")
        obj[key] = val
    return obj


def _number(token):
    raise Invalid(f"Quote decimal quantities with units ({token!r})")


def loads(data):
    return json.loads(data, object_pairs_hook=_unique, parse_float=_number, parse_constant=_number)


def read(path):
    return loads(Path(path).read_bytes())


def canonical(data):
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(data):
    return sha256(canonical(data).encode()).hexdigest()


def save(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as stream:
        try:
            json.dump(data, stream, sort_keys=True, ensure_ascii=False, indent=2, allow_nan=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        except BaseException:
            Path(stream.name).unlink(missing_ok=True)
            raise
    os.replace(stream.name, path)
