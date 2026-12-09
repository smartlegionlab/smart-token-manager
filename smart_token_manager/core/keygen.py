# Smart Token Manager
# Copyright (c) 2026, Alexander Suvorov. All rights reserved.
# https://github.com/smartlegionlab/smart-token-manager
# Licensed under the BSD 3-Clause License. See LICENSE.
#
import hashlib
import hmac

from smart_token_manager.core.errors import SecretError


class KeyDerivation:
    MIN_SECRET_LENGTH = 12
    PRIVATE_MIN_STEPS = 15
    PRIVATE_MAX_STEPS = 30
    PUBLIC_MIN_STEPS = 45
    PUBLIC_MAX_STEPS = 60
    PRIVATE_SALT = "private"
    PUBLIC_SALT = "public"

    @classmethod
    def validate_secret(cls, secret):
        if not isinstance(secret, str):
            raise SecretError("Secret phrase must be a string")
        if len(secret) < cls.MIN_SECRET_LENGTH:
            raise SecretError(
                f"Secret phrase must be at least {cls.MIN_SECRET_LENGTH} characters"
            )

    @staticmethod
    def hash(text):
        return hashlib.sha256(str(text).encode("utf-8")).hexdigest()

    @classmethod
    def steps_from_secret(cls, secret, minimum, maximum, salt):
        value = int(cls.hash(f"{secret}:{salt}")[:8], 16)
        return minimum + value % (maximum - minimum + 1)

    @classmethod
    def create_key(cls, secret, steps, salt):
        digest = cls.hash(f"{secret}:{salt}")
        for iteration in range(steps):
            digest = cls.hash(f"{digest}:{iteration}")
        return digest

    @classmethod
    def derive_private_key(cls, secret):
        cls.validate_secret(secret)
        steps = cls.steps_from_secret(
            secret, cls.PRIVATE_MIN_STEPS, cls.PRIVATE_MAX_STEPS, cls.PRIVATE_SALT
        )
        return cls.create_key(secret, steps, cls.PRIVATE_SALT)

    @classmethod
    def derive_public_key(cls, secret):
        cls.validate_secret(secret)
        steps = cls.steps_from_secret(
            secret, cls.PUBLIC_MIN_STEPS, cls.PUBLIC_MAX_STEPS, cls.PUBLIC_SALT
        )
        return cls.create_key(secret, steps, cls.PUBLIC_SALT)

    @classmethod
    def verify_public_key(cls, secret, public_key):
        if not isinstance(public_key, str):
            return False
        return hmac.compare_digest(cls.derive_public_key(secret), public_key)

    @classmethod
    def validate_public_key(cls, public_key):
        if not isinstance(public_key, str):
            raise SecretError("Public key must be a string")
        if len(public_key) != 64:
            raise SecretError("Public key must be 64 hexadecimal characters")
        try:
            int(public_key, 16)
        except ValueError:
            raise SecretError("Public key must be 64 hexadecimal characters") from None

    @classmethod
    def validate_private_key(cls, private_key):
        if not isinstance(private_key, str):
            raise SecretError("Private key must be a string")
        if len(private_key) != 64:
            raise SecretError("Private key must be 64 hexadecimal characters")
        if private_key.lower() != private_key:
            raise SecretError("Private key must be lower case hexadecimal")
        try:
            int(private_key, 16)
        except ValueError:
            raise SecretError("Private key must be 64 hexadecimal characters") from None
