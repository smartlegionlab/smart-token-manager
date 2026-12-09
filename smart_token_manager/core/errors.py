# Smart Token Manager
# Copyright (c) 2026, Alexander Suvorov. All rights reserved.
# https://github.com/smartlegionlab/smart-token-manager
# Licensed under the BSD 3-Clause License. See LICENSE.
#
class SmartTokenError(Exception):
    pass


class SecretError(SmartTokenError, ValueError):
    pass


class TokenError(SmartTokenError, ValueError):
    pass


class RecordError(SmartTokenError, ValueError):
    pass


class EncodingError(SmartTokenError, RuntimeError):
    pass


class VerificationError(SmartTokenError, ValueError):
    pass


class PayloadError(SmartTokenError, ValueError):
    pass


class StorageError(SmartTokenError, RuntimeError):
    pass
