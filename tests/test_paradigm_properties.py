# Smart Token Manager
# Copyright (c) 2026, Alexander Suvorov. All rights reserved.
# https://github.com/smartlegionlab/smart-token-manager
# Licensed under the BSD 3-Clause License. See LICENSE.
#
import collections
import hashlib
import lzma
import math
import zlib

import pytest

from smart_token_manager.core.alphabet import TokenAlphabet
from smart_token_manager.core.codec import TokenCodec
from smart_token_manager.core.coordinates import CoordinateCodec
from smart_token_manager.core.keygen import KeyDerivation
from smart_token_manager.core.stream import TokenStream
from smart_token_manager.master import TokenMaster


def entropy(symbols):
    counts = collections.Counter(symbols)
    total = len(symbols)
    return -sum((count / total) * math.log2(count / total) for count in counts.values())


def compression_ratio(data):
    raw = data.encode()
    return len(zlib.compress(raw, 9)) / len(raw)


def derived_sequence(length, seed=b"paradigm"):
    raw = hashlib.shake_256(seed).digest(length)
    return "".join(TokenAlphabet.char_at(byte % TokenAlphabet.size()) for byte in raw)


def test_roundtrip_for_structured_and_random_tokens():
    secret = "RiverStone-Lantern-42"
    tokens = [
        "ghp_0123456789abcdefghijklmnopqrstuvwxyz",
        "with spaces and 1234",
        TokenAlphabet.ALPHABET,
        derived_sequence(1024),
    ]
    for token in tokens:
        record = TokenMaster.create_record("paradigm", token, secret)
        assert TokenMaster.restore_token(record, secret) == token


def test_stream_permutation_cost_is_stable():
    private_key = KeyDerivation.derive_private_key("RiverStone-Lantern-42")
    seen = set()
    consumed = 0
    for char in TokenStream.characters(private_key, 0):
        consumed += 1
        if char in seen:
            continue
        seen.add(char)
        if len(seen) == TokenAlphabet.size():
            break
    assert len(seen) == TokenAlphabet.size()
    assert 3.0 < consumed / TokenAlphabet.size() < 6.0


def test_position_mapping_is_independent():
    private_key = KeyDerivation.derive_private_key("RiverStone-Lantern-42")
    first = [TokenStream.char_at_rank(private_key, 0, rank) for rank in range(20)]
    second = [TokenStream.char_at_rank(private_key, 1, rank) for rank in range(20)]
    assert first != second
    assert len(set(first)) == 20
    assert len(set(second)) == 20


def test_out_of_range_coordinate_is_rejected():
    secret = "RiverStone-Lantern-42"
    public_key, coordinates = TokenCodec.encode("token_1234", secret)
    broken = list(coordinates)
    broken[2] = TokenAlphabet.size()
    with pytest.raises(Exception):
        TokenCodec.decode(secret, public_key, broken)


def test_error_probability_of_a_wrong_coordinate():
    secret = "RiverStone-Lantern-42"
    token = "token_1234"
    public_key, coordinates = TokenCodec.encode(token, secret)
    restored = TokenCodec.decode(secret, public_key, coordinates)
    assert restored == token

    wrong = list(coordinates)
    wrong[0] = (wrong[0] + 1) % TokenAlphabet.size()
    candidate = TokenCodec.decode(secret, public_key, wrong)
    assert candidate != token
    assert len(candidate) == len(token)


def test_coordinates_are_not_compressible_by_structure_of_the_token():
    secret = "RiverStone-Lantern-42"
    token = derived_sequence(1024)
    public_key, coordinates = TokenCodec.encode(token, secret)
    text = CoordinateCodec.to_text(coordinates)

    token_ratio = compression_ratio(token)
    coordinates_ratio = compression_ratio(text)
    assert 2.4 < len(text) / len(token) < 2.9
    assert coordinates_ratio < token_ratio


def test_entropy_of_generated_symbols_is_near_uniform():
    sequence = derived_sequence(20000)
    measured = entropy(sequence)
    assert measured > 6.5
    assert measured <= math.log2(TokenAlphabet.size())
