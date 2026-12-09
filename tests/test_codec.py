# Smart Token Manager
# Copyright (c) 2026, Alexander Suvorov. All rights reserved.
# https://github.com/smartlegionlab/smart-token-manager
# Licensed under the BSD 3-Clause License. See LICENSE.
#
import secrets

import pytest

from smart_token_manager.core.alphabet import TokenAlphabet
from smart_token_manager.core.codec import TokenCodec
from smart_token_manager.core.errors import (
    EncodingError,
    SecretError,
    TokenError,
    VerificationError,
)
from smart_token_manager.master import TokenMaster

SECRET = "RiverStone-Lantern-42"
TOKENS = [
    "token_1234",
    "ghp_0123456789abcdefghijklmnopqrstuvwxyz",
    "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.signature",
    "with space inside",
    TokenAlphabet.ALPHABET,
]


def test_encode_returns_key_and_coordinates():
    public_key, coordinates = TokenCodec.encode("token_1234", SECRET)
    assert len(public_key) == 64
    assert len(coordinates) == len("token_1234")
    assert all(0 <= item < TokenAlphabet.size() for item in coordinates)


def test_encode_is_deterministic():
    first = TokenCodec.encode("token_1234", SECRET)
    second = TokenCodec.encode("token_1234", SECRET)
    assert first == second


def test_roundtrip_for_all_tokens():
    for token in TOKENS:
        public_key, coordinates = TokenCodec.encode(token, SECRET)
        assert TokenCodec.decode(SECRET, public_key, coordinates) == token


def test_roundtrip_for_random_tokens():
    for length in (1, 2, 7, 40, 100):
        token = "".join(
            secrets.choice(TokenAlphabet.ALPHABET) for _ in range(length)
        )
        public_key, coordinates = TokenCodec.encode(token, SECRET)
        assert TokenCodec.decode(SECRET, public_key, coordinates) == token


def test_wrong_secret_is_rejected():
    public_key, coordinates = TokenCodec.encode("token_1234", SECRET)
    with pytest.raises(VerificationError):
        TokenCodec.decode(SECRET + "x", public_key, coordinates)


def test_different_secret_produces_different_coordinates():
    first_key, first = TokenCodec.encode("token_1234", SECRET)
    second_key, second = TokenCodec.encode("token_1234", SECRET + "x")
    assert first_key != second_key
    assert first != second


def test_different_tokens_produce_different_coordinates():
    _, first = TokenCodec.encode("token_1234", SECRET)
    _, second = TokenCodec.encode("token_1235", SECRET)
    assert first != second


def test_unsupported_token_is_rejected():
    with pytest.raises(TokenError):
        TokenCodec.encode("token\n1234", SECRET)
    with pytest.raises(TokenError):
        TokenCodec.encode("", SECRET)


def test_short_secret_is_rejected():
    with pytest.raises(SecretError):
        TokenCodec.encode("token_1234", "short")


def test_corrupted_coordinates_raise():
    public_key, coordinates = TokenCodec.encode("token_1234", SECRET)
    broken = list(coordinates)
    broken[0] = TokenAlphabet.size()
    with pytest.raises(EncodingError):
        TokenCodec.decode(SECRET, public_key, broken)


def test_create_checks_restoration(monkeypatch):
    token = "token_1234"
    public_key, coordinates = TokenCodec.create(token, SECRET)
    assert TokenCodec.decode(SECRET, public_key, coordinates) == token


def test_create_fails_when_restoration_differs(monkeypatch):
    from smart_token_manager.core.codec import TokenCodec as codec
    from smart_token_manager.core.errors import EncodingError as Error

    monkeypatch.setattr(
        codec, "decode_coordinates", classmethod(lambda cls, coordinates, private_key: "corrupted")
    )
    with pytest.raises(Error):
        codec.create("token_1234", SECRET)


def test_encode_is_alias_of_create():
    assert TokenCodec.encode("token_1234", SECRET) == TokenCodec.create("token_1234", SECRET)
