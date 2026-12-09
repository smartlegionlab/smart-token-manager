# Smart Token Manager
# Copyright (c) 2026, Alexander Suvorov. All rights reserved.
# https://github.com/smartlegionlab/smart-token-manager
# Licensed under the BSD 3-Clause License. See LICENSE.
#
import pytest

from smart_token_manager.core.alphabet import TokenAlphabet
from smart_token_manager.core.errors import TokenError


def test_alphabet_covers_printable_ascii():
    assert len(TokenAlphabet.ALPHABET) == 95
    assert TokenAlphabet.ALPHABET[0] == " "
    assert TokenAlphabet.ALPHABET[-1] == "~"
    assert TokenAlphabet.size() == 95


def test_alphabet_char_and_index_roundtrip():
    for index in range(TokenAlphabet.size()):
        char = TokenAlphabet.char_at(index)
        assert TokenAlphabet.index_of(char) == index


def test_alphabet_rejects_invalid_index():
    with pytest.raises(TokenError):
        TokenAlphabet.char_at(-1)
    with pytest.raises(TokenError):
        TokenAlphabet.char_at(TokenAlphabet.size())
    with pytest.raises(TokenError):
        TokenAlphabet.char_at("1")


def test_alphabet_rejects_unsupported_characters():
    for char in ["", "ab", "ё", "é", "\n", "\t", "\x00"]:
        assert not TokenAlphabet.supports(char)


def test_validate_token_accepts_full_alphabet():
    TokenAlphabet.validate(TokenAlphabet.ALPHABET)


def test_validate_token_rejects_empty():
    with pytest.raises(TokenError):
        TokenAlphabet.validate("")


def test_validate_token_rejects_long_token():
    with pytest.raises(TokenError):
        TokenAlphabet.validate("a" * (TokenAlphabet.MAX_TOKEN_LENGTH + 1))


def test_validate_token_reports_unsupported_position():
    with pytest.raises(TokenError) as error:
        TokenAlphabet.validate("abcё")
    assert "4" in str(error.value) or "3" in str(error.value)


def test_unsupported_positions():
    assert TokenAlphabet.unsupported_positions("ab\ncd") == [2]
