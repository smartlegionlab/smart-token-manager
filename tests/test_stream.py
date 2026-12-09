# Smart Token Manager
# Copyright (c) 2026, Alexander Suvorov. All rights reserved.
# https://github.com/smartlegionlab/smart-token-manager
# Licensed under the BSD 3-Clause License. See LICENSE.
#
import pytest

from smart_token_manager.core.alphabet import TokenAlphabet
from smart_token_manager.core.errors import EncodingError
from smart_token_manager.core.keygen import KeyDerivation
from smart_token_manager.core.stream import TokenStream

SECRET = "RiverStone-Lantern-42"
PRIVATE_KEY = KeyDerivation.derive_private_key(SECRET)


def test_stream_is_deterministic():
    first = [TokenStream.char_at_rank(PRIVATE_KEY, 3, rank) for rank in range(20)]
    second = [TokenStream.char_at_rank(PRIVATE_KEY, 3, rank) for rank in range(20)]
    assert first == second
    assert len(set(first)) == 20


def test_stream_depends_on_position():
    first = [TokenStream.char_at_rank(PRIVATE_KEY, 0, rank) for rank in range(10)]
    second = [TokenStream.char_at_rank(PRIVATE_KEY, 1, rank) for rank in range(10)]
    assert first != second


def test_stream_depends_on_key():
    other_key = KeyDerivation.derive_private_key(SECRET + "x")
    first = [TokenStream.char_at_rank(PRIVATE_KEY, 0, rank) for rank in range(10)]
    second = [TokenStream.char_at_rank(other_key, 0, rank) for rank in range(10)]
    assert first != second


def test_rank_and_char_are_inverse():
    for position in range(5):
        for rank in range(TokenAlphabet.size()):
            char = TokenStream.char_at_rank(PRIVATE_KEY, position, rank)
            assert TokenStream.rank_of(PRIVATE_KEY, position, char) == rank


def test_rank_is_unique_per_position():
    ranks = {}
    for rank in range(TokenAlphabet.size()):
        char = TokenStream.char_at_rank(PRIVATE_KEY, 7, rank)
        ranks[char] = rank
    assert len(ranks) == TokenAlphabet.size()


def test_invalid_rank():
    with pytest.raises(EncodingError):
        TokenStream.char_at_rank(PRIVATE_KEY, 0, -1)
    with pytest.raises(EncodingError):
        TokenStream.char_at_rank(PRIVATE_KEY, 0, TokenAlphabet.size())
    with pytest.raises(EncodingError):
        TokenStream.char_at_rank(PRIVATE_KEY, 0, "1")


def test_invalid_position():
    with pytest.raises(EncodingError):
        TokenStream.char_at_rank(PRIVATE_KEY, -1, 0)
    with pytest.raises(EncodingError):
        TokenStream.rank_of(PRIVATE_KEY, 1.5, "a")


def test_invalid_char():
    with pytest.raises(EncodingError):
        TokenStream.rank_of(PRIVATE_KEY, 0, "\n")
