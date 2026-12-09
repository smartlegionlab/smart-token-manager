# Smart Token Manager
# Copyright (c) 2026, Alexander Suvorov. All rights reserved.
# https://github.com/smartlegionlab/smart-token-manager
# Licensed under the BSD 3-Clause License. See LICENSE.
#
from smart_token_manager.core.alphabet import TokenAlphabet
from smart_token_manager.core.errors import EncodingError


class CoordinateCodec:
    BASE = 36
    DIGITS = "0123456789abcdefghijklmnopqrstuvwxyz"
    SEPARATOR = ":"
    DIGIT_VALUES = {char: index for index, char in enumerate(DIGITS)}

    @classmethod
    def encode_value(cls, value):
        if isinstance(value, bool) or not isinstance(value, int):
            raise EncodingError(f"Coordinate must be an integer, got {value!r}")
        if value < 0 or value >= TokenAlphabet.size():
            raise EncodingError(f"Coordinate out of range: {value}")
        if value == 0:
            return cls.DIGITS[0]
        digits = []
        current = value
        while current > 0:
            current, remainder = divmod(current, cls.BASE)
            digits.append(cls.DIGITS[remainder])
        return "".join(reversed(digits))

    @classmethod
    def decode_value(cls, text):
        if not isinstance(text, str) or not text:
            raise EncodingError("Coordinate text must not be empty")
        value = 0
        for char in text:
            digit = cls.DIGIT_VALUES.get(char.lower())
            if digit is None:
                raise EncodingError(f"Invalid coordinate digit: {char!r}")
            value = value * cls.BASE + digit
            if value >= TokenAlphabet.size():
                raise EncodingError(f"Coordinate out of range: {value}")
        return value

    @classmethod
    def validate(cls, coordinates):
        if isinstance(coordinates, (str, bytes)):
            raise EncodingError("Coordinates must be a sequence of integers")
        try:
            items = list(coordinates)
        except TypeError:
            raise EncodingError("Coordinates must be a sequence of integers") from None
        if not items:
            raise EncodingError("Coordinates must not be empty")
        if len(items) > TokenAlphabet.MAX_TOKEN_LENGTH:
            raise EncodingError(
                f"Coordinates must not exceed {TokenAlphabet.MAX_TOKEN_LENGTH} entries, got {len(items)}"
            )
        for item in items:
            cls.encode_value(item)
        return items

    @classmethod
    def to_text(cls, coordinates):
        items = cls.validate(coordinates)
        return cls.SEPARATOR.join(cls.encode_value(item) for item in items)

    @classmethod
    def from_text(cls, text):
        if not isinstance(text, str):
            raise EncodingError("Coordinate text must be a string")
        stripped = text.strip()
        if not stripped:
            raise EncodingError("Coordinate text must not be empty")
        parts = stripped.split(cls.SEPARATOR)
        if len(parts) > TokenAlphabet.MAX_TOKEN_LENGTH:
            raise EncodingError(
                f"Coordinate text must not exceed {TokenAlphabet.MAX_TOKEN_LENGTH} entries, got {len(parts)}"
            )
        coordinates = []
        for part in parts:
            if not part:
                raise EncodingError("Coordinate text contains an empty entry")
            coordinates.append(cls.decode_value(part))
        return coordinates
