# Smart Token Manager
# Copyright (c) 2026, Alexander Suvorov. All rights reserved.
# https://github.com/smartlegionlab/smart-token-manager
# Licensed under the BSD 3-Clause License. See LICENSE.
#
import hashlib

from smart_token_manager.core.alphabet import TokenAlphabet
from smart_token_manager.core.codec import TokenCodec
from smart_token_manager.core.errors import RecordError
from smart_token_manager.core.keygen import KeyDerivation
from smart_token_manager.models.token_record import TokenRecord


class TokenMaster:
    MIN_SECRET_LENGTH = KeyDerivation.MIN_SECRET_LENGTH
    MAX_TOKEN_LENGTH = None
    FINGERPRINT_ALGORITHM = "sha256"
    FINGERPRINT_LENGTH = 16

    @classmethod
    def fingerprint(cls):
        canonical = TokenCodec.fingerprint()
        parts = [
            cls.FINGERPRINT_ALGORITHM,
            canonical["alphabet"],
            ",".join(str(value) for value in canonical["mapping"]),
            f"p{canonical['private'][0]}-{canonical['private'][1]}",
            f"u{canonical['public'][0]}-{canonical['public'][1]}",
        ]
        return hashlib.sha256("|".join(parts).encode("utf-8")).hexdigest()[: cls.FINGERPRINT_LENGTH]

    @classmethod
    def create_record(cls, description, token, secret):
        public_key, coordinates = TokenCodec.create(token, secret)
        return TokenRecord(
            public_key=public_key,
            description=description,
            coordinates=coordinates,
            algorithm=cls.fingerprint(),
        )

    @classmethod
    def restore_token(cls, record, secret):
        if not isinstance(record, TokenRecord):
            raise TypeError("Token record is required")
        if record.algorithm != cls.fingerprint():
            raise RecordError(
                "The record was created with a different encoding algorithm and cannot be restored by this version"
            )
        return TokenCodec.decode(secret, record.public_key, record.coordinates)

    @classmethod
    def verify_secret(cls, record, secret):
        if not isinstance(record, TokenRecord):
            raise TypeError("Token record is required")
        return KeyDerivation.verify_public_key(secret, record.public_key)

    @classmethod
    def max_token_length(cls):
        return TokenAlphabet.MAX_TOKEN_LENGTH

    @classmethod
    def min_secret_length(cls):
        return KeyDerivation.MIN_SECRET_LENGTH

    @classmethod
    def alphabet_size(cls):
        return TokenAlphabet.size()
