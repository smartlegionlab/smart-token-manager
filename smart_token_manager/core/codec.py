# Smart Token Manager
# Copyright (c) 2026, Alexander Suvorov. All rights reserved.
# https://github.com/smartlegionlab/smart-token-manager
# Licensed under the BSD 3-Clause License. See LICENSE.
#
from smart_token_manager.core.alphabet import TokenAlphabet
from smart_token_manager.core.coordinates import CoordinateCodec
from smart_token_manager.core.errors import EncodingError, SecretError, VerificationError
from smart_token_manager.core.keygen import KeyDerivation
from smart_token_manager.core.stream import TokenStream


class TokenCodec:
    @classmethod
    def create(cls, token, secret):
        TokenAlphabet.validate(token)
        KeyDerivation.validate_secret(secret)
        try:
            private_key = KeyDerivation.derive_private_key(secret)
            public_key = KeyDerivation.derive_public_key(secret)
            coordinates = cls.encode_coordinates(token, private_key)
            restored = cls.decode_coordinates(coordinates, private_key)
        except (MemoryError, RecursionError) as error:
            raise EncodingError(f"Cannot encode the token: {error}") from None
        if restored != token:
            raise EncodingError("Encoded coordinates do not reproduce the original token")
        return public_key, coordinates

    @classmethod
    def encode(cls, token, secret):
        return cls.create(token, secret)

    @classmethod
    def encode_coordinates(cls, token, private_key):
        TokenAlphabet.validate(token)
        KeyDerivation.validate_private_key(private_key)
        coordinates = []
        for position, char in enumerate(token):
            coordinates.append(TokenStream.rank_of(private_key, position, char))
        return coordinates

    @classmethod
    def decode_coordinates(cls, coordinates, private_key):
        items = CoordinateCodec.validate(coordinates)
        KeyDerivation.validate_private_key(private_key)
        chars = []
        for position, rank in enumerate(items):
            chars.append(TokenStream.char_at_rank(private_key, position, rank))
        return "".join(chars)

    @classmethod
    def decode(cls, secret, public_key, coordinates):
        if not KeyDerivation.verify_public_key(secret, public_key):
            raise VerificationError("Secret phrase does not match the stored public key")
        return cls.decode_coordinates(coordinates, KeyDerivation.derive_private_key(secret))

    @classmethod
    def fingerprint(cls):
        return {
            "alphabet": TokenAlphabet.ALPHABET,
            "mapping": list(TokenStream.MAPPING),
            "private": [KeyDerivation.PRIVATE_MIN_STEPS, KeyDerivation.PRIVATE_MAX_STEPS],
            "public": [KeyDerivation.PUBLIC_MIN_STEPS, KeyDerivation.PUBLIC_MAX_STEPS],
        }
