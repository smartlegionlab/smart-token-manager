# Smart Token Manager
# Copyright (c) 2026, Alexander Suvorov. All rights reserved.
# https://github.com/smartlegionlab/smart-token-manager
# Licensed under the BSD 3-Clause License. See LICENSE.
#
import pytest

from smart_token_manager.core.alphabet import TokenAlphabet
from smart_token_manager.core.coordinates import CoordinateCodec
from smart_token_manager.core.errors import EncodingError


def test_encode_decode_value():
    for value in range(TokenAlphabet.size()):
        text = CoordinateCodec.encode_value(value)
        assert CoordinateCodec.decode_value(text) == value


def test_zero_value():
    assert CoordinateCodec.encode_value(0) == "0"
    assert CoordinateCodec.decode_value("0") == 0


def test_text_roundtrip():
    coordinates = [0, 4, 24, 88, 9]
    text = CoordinateCodec.to_text(coordinates)
    assert text == "0:4:o:2g:9"
    assert CoordinateCodec.from_text(text) == coordinates


def test_validate_rejects_bad_values():
    with pytest.raises(EncodingError):
        CoordinateCodec.validate([])
    with pytest.raises(EncodingError):
        CoordinateCodec.validate([-1])
    with pytest.raises(EncodingError):
        CoordinateCodec.validate([TokenAlphabet.size()])
    with pytest.raises(EncodingError):
        CoordinateCodec.validate("1:2")
    with pytest.raises(EncodingError):
        CoordinateCodec.validate([1.5])


def test_from_text_rejects_bad_input():
    for text in ["", " ", "1::2", "1:2:", ":", "1:zz", "abc", None, 12]:
        with pytest.raises(EncodingError):
            CoordinateCodec.from_text(text)


def test_from_text_accepts_uppercase_digits():
    assert CoordinateCodec.from_text("A:M") == [10, 22]


def test_to_text_max_length():
    with pytest.raises(EncodingError):
        CoordinateCodec.validate([0] * (TokenAlphabet.MAX_TOKEN_LENGTH + 1))
