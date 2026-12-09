# Smart Token Manager
# Copyright (c) 2026, Alexander Suvorov. All rights reserved.
# https://github.com/smartlegionlab/smart-token-manager
# Licensed under the BSD 3-Clause License. See LICENSE.
#
from smart_token_manager.core.errors import TokenError


class TokenAlphabet:
    FIRST_CODE = 32
    LAST_CODE = 126
    ALPHABET = "".join(chr(code) for code in range(FIRST_CODE, LAST_CODE + 1))
    SIZE = len(ALPHABET)
    MAX_TOKEN_LENGTH = 1024
    INDEXES = {char: index for index, char in enumerate(ALPHABET)}

    @classmethod
    def size(cls):
        return cls.SIZE

    @classmethod
    def char_at(cls, index):
        if isinstance(index, bool) or not isinstance(index, int):
            raise TokenError(f"Character index must be an integer, got {index!r}")
        if index < 0 or index >= cls.SIZE:
            raise TokenError(f"Character index out of range: {index}")
        return cls.ALPHABET[index]

    @classmethod
    def index_of(cls, char):
        if not cls.supports(char):
            raise TokenError(f"Character is not supported: {char!r}")
        return cls.INDEXES[char]

    @classmethod
    def supports(cls, char):
        return isinstance(char, str) and len(char) == 1 and char in cls.INDEXES

    @classmethod
    def validate(cls, token):
        if not isinstance(token, str):
            raise TokenError("Token must be a string")
        if not token:
            raise TokenError("Token must not be empty")
        if len(token) > cls.MAX_TOKEN_LENGTH:
            raise TokenError(
                f"Token length must not exceed {cls.MAX_TOKEN_LENGTH} characters, got {len(token)}"
            )
        for position, char in enumerate(token):
            if not cls.supports(char):
                raise TokenError(
                    f"Token contains unsupported character {char!r} at position {position}"
                )

    @classmethod
    def unsupported_positions(cls, token):
        if not isinstance(token, str):
            return []
        return [position for position, char in enumerate(token) if not cls.supports(char)]
