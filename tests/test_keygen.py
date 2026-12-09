# Smart Token Manager
# Copyright (c) 2026, Alexander Suvorov. All rights reserved.
# https://github.com/smartlegionlab/smart-token-manager
# Licensed under the BSD 3-Clause License. See LICENSE.
#
import pytest

from smart_token_manager.core.errors import SecretError
from smart_token_manager.core.keygen import KeyDerivation

SECRET = "RiverStone-Lantern-42"


def test_secret_validation():
    with pytest.raises(SecretError):
        KeyDerivation.derive_private_key("short")
    with pytest.raises(SecretError):
        KeyDerivation.derive_public_key("short")
    with pytest.raises(SecretError):
        KeyDerivation.derive_public_key(None)


def test_private_key_is_deterministic():
    first = KeyDerivation.derive_private_key(SECRET)
    second = KeyDerivation.derive_private_key(SECRET)
    assert first == second
    assert len(first) == 64


def test_public_key_is_deterministic():
    first = KeyDerivation.derive_public_key(SECRET)
    second = KeyDerivation.derive_public_key(SECRET)
    assert first == second
    assert len(first) == 64


def test_keys_differ_from_each_other():
    assert KeyDerivation.derive_private_key(SECRET) != KeyDerivation.derive_public_key(SECRET)


def test_different_secrets_produce_different_keys():
    keys = {
        KeyDerivation.derive_public_key(f"{SECRET}{index}")
        for index in range(20)
    }
    assert len(keys) == 20


def test_steps_are_within_bounds():
    private_steps = KeyDerivation.steps_from_secret(
        SECRET,
        KeyDerivation.PRIVATE_MIN_STEPS,
        KeyDerivation.PRIVATE_MAX_STEPS,
        KeyDerivation.PRIVATE_SALT,
    )
    public_steps = KeyDerivation.steps_from_secret(
        SECRET,
        KeyDerivation.PUBLIC_MIN_STEPS,
        KeyDerivation.PUBLIC_MAX_STEPS,
        KeyDerivation.PUBLIC_SALT,
    )
    assert KeyDerivation.PRIVATE_MIN_STEPS <= private_steps <= KeyDerivation.PRIVATE_MAX_STEPS
    assert KeyDerivation.PUBLIC_MIN_STEPS <= public_steps <= KeyDerivation.PUBLIC_MAX_STEPS


def test_verify_public_key():
    public_key = KeyDerivation.derive_public_key(SECRET)
    assert KeyDerivation.verify_public_key(SECRET, public_key)
    assert not KeyDerivation.verify_public_key(SECRET + "x", public_key)
    assert not KeyDerivation.verify_public_key(SECRET, public_key[:-1])
    assert not KeyDerivation.verify_public_key(SECRET, None)


def test_validate_public_key():
    KeyDerivation.validate_public_key(KeyDerivation.derive_public_key(SECRET))
    with pytest.raises(SecretError):
        KeyDerivation.validate_public_key("not-a-key")
    with pytest.raises(SecretError):
        KeyDerivation.validate_public_key("z" * 64)
