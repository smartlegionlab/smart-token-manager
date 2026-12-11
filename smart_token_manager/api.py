# Smart Token Manager
# Copyright (c) 2026, Alexander Suvorov. All rights reserved.
# https://github.com/smartlegionlab/smart-token-manager
# Licensed under the BSD 3-Clause License. See LICENSE.
#
from smart_token_manager.core.alphabet import TokenAlphabet
from smart_token_manager.core.codec import TokenCodec
from smart_token_manager.core.coordinates import CoordinateCodec
from smart_token_manager.core.errors import (
    EncodingError,
    PayloadError,
    RecordError,
    SecretError,
    SmartTokenError,
    StorageError,
    TokenError,
    VerificationError,
)
from smart_token_manager.core.keygen import KeyDerivation
from smart_token_manager.core.payload import TokenPayload
from smart_token_manager.managers.token_manager import TokenManager
from smart_token_manager.master import TokenMaster
from smart_token_manager.models.token_record import TokenRecord


def create_record(description, token, secret):
    return TokenMaster.create_record(description, token, secret)


def restore_token(record, secret):
    return TokenMaster.restore_token(record, secret)


def encode_token(token, secret):
    return TokenCodec.encode(token, secret)


def decode_coordinates(secret, public_key, coordinates):
    return TokenCodec.decode(secret, public_key, coordinates)


def export_payload(record):
    return TokenPayload.encode(record)


def import_payload(text):
    return TokenPayload.decode(text)


__all__ = [
    "CoordinateCodec",
    "EncodingError",
    "KeyDerivation",
    "PayloadError",
    "RecordError",
    "SecretError",
    "SmartTokenError",
    "StorageError",
    "TokenAlphabet",
    "TokenCodec",
    "TokenError",
    "TokenManager",
    "TokenMaster",
    "TokenPayload",
    "TokenRecord",
    "VerificationError",
    "create_record",
    "decode_coordinates",
    "encode_token",
    "export_payload",
    "import_payload",
    "restore_token",
]

__version__ = "1.1.2"
__author__ = "Alexander Suvorov"
