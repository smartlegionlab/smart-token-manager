# Smart Token Manager
# Copyright (c) 2026, Alexander Suvorov. All rights reserved.
# https://github.com/smartlegionlab/smart-token-manager
# Licensed under the BSD 3-Clause License. See LICENSE.
#
"""Smart Token Manager: deterministic token storage without token storage."""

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

__version__ = "1.0.0"
__author__ = "Alexander Suvorov"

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
    "__author__",
    "__version__",
]
