# Smart Token Manager
# Copyright (c) 2026, Alexander Suvorov. All rights reserved.
# https://github.com/smartlegionlab/smart-token-manager
# Licensed under the BSD 3-Clause License. See LICENSE.
#
import hashlib

from smart_token_manager.core.alphabet import TokenAlphabet
from smart_token_manager.core.errors import EncodingError


def uniform_mapping():
    size = TokenAlphabet.size()
    limit = (256 // size) * size
    order = sorted(range(limit), key=lambda byte: hashlib.sha256(bytes([byte])).digest())
    mapping = [byte % size for byte in order]
    return tuple(mapping)


class TokenStream:
    BLOCK_SIZE = 32
    MAX_STREAM_LENGTH = 1000000
    LIMIT = (256 // TokenAlphabet.size()) * TokenAlphabet.size()
    MAPPING = uniform_mapping()

    @classmethod
    def seed(cls, private_key, position):
        if isinstance(position, bool) or not isinstance(position, int) or position < 0:
            raise EncodingError(f"Position must be a non negative integer, got {position!r}")
        return hashlib.sha256(f"{private_key}:{position}".encode("utf-8")).hexdigest()

    @classmethod
    def characters(cls, private_key, position):
        limit = cls.LIMIT
        mapping = cls.MAPPING
        seed = cls.seed(private_key, position)
        counter = 0
        while True:
            block = hashlib.sha256(f"{seed}:{counter}".encode("utf-8")).digest()
            for byte in block:
                if byte < limit:
                    yield TokenAlphabet.char_at(mapping[byte])
            counter += 1

    @classmethod
    def rank_of(cls, private_key, position, char):
        if not TokenAlphabet.supports(char):
            raise EncodingError(f"Character is not supported: {char!r}")
        seen = set()
        for consumed, candidate in enumerate(cls.characters(private_key, position), start=1):
            if consumed > cls.MAX_STREAM_LENGTH:
                raise EncodingError("Character stream length limit exceeded")
            if candidate in seen:
                continue
            if candidate == char:
                return len(seen)
            seen.add(candidate)
            if len(seen) >= TokenAlphabet.size():
                raise EncodingError("Character not found in the derived permutation")

    @classmethod
    def char_at_rank(cls, private_key, position, rank):
        size = TokenAlphabet.size()
        if isinstance(rank, bool) or not isinstance(rank, int) or rank < 0 or rank >= size:
            raise EncodingError(f"Rank out of range: {rank}")
        seen = set()
        for consumed, candidate in enumerate(cls.characters(private_key, position), start=1):
            if consumed > cls.MAX_STREAM_LENGTH:
                raise EncodingError("Character stream length limit exceeded")
            if candidate in seen:
                continue
            if len(seen) == rank:
                return candidate
            seen.add(candidate)
