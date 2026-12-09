# Smart Token Manager
# Copyright (c) 2026, Alexander Suvorov. All rights reserved.
# https://github.com/smartlegionlab/smart-token-manager
# Licensed under the BSD 3-Clause License. See LICENSE.
#
import base64
import json
import zlib

from smart_token_manager.core.errors import PayloadError
from smart_token_manager.models.token_record import TokenRecord


class TokenPayload:
    PREFIX = "STM1:"
    COMPRESSION_LEVEL = 9

    @classmethod
    def encode(cls, record):
        if not isinstance(record, TokenRecord):
            raise PayloadError("Payload encoding requires a token record")
        raw = json.dumps(
            record.to_dict(), separators=(",", ":"), sort_keys=True, ensure_ascii=False
        ).encode("utf-8")
        packed = zlib.compress(raw, cls.COMPRESSION_LEVEL)
        encoded = base64.urlsafe_b64encode(packed).decode("ascii").rstrip("=")
        return cls.PREFIX + encoded

    @classmethod
    def decode(cls, text):
        if not isinstance(text, str):
            raise PayloadError("Payload must be a string")
        payload = text.strip()
        if not payload:
            raise PayloadError("Payload must not be empty")
        if payload.startswith("{"):
            return cls._decode_json(payload)
        if not payload.startswith(cls.PREFIX):
            raise PayloadError(f"Payload must start with {cls.PREFIX}")
        encoded = payload[len(cls.PREFIX):]
        if not encoded:
            raise PayloadError("Payload body must not be empty")
        padding = "=" * (-len(encoded) % 4)
        try:
            packed = base64.urlsafe_b64decode(encoded + padding)
        except (ValueError, TypeError):
            raise PayloadError("Payload is not valid base64 data") from None
        try:
            raw = zlib.decompress(packed)
        except zlib.error:
            raise PayloadError("Payload is not valid compressed data") from None
        return cls._decode_json(raw.decode("utf-8"))

    @classmethod
    def _decode_json(cls, raw):
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            raise PayloadError("Payload is not valid JSON data") from None
        if isinstance(data, dict) and "records" in data:
            raise PayloadError("Payload must contain a single token record")
        try:
            return TokenRecord.from_dict(data)
        except Exception as error:
            raise PayloadError(f"Payload does not contain a valid token record: {error}") from None
