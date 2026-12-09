# Smart Token Manager
# Copyright (c) 2026, Alexander Suvorov. All rights reserved.
# https://github.com/smartlegionlab/smart-token-manager
# Licensed under the BSD 3-Clause License. See LICENSE.
#
import pytest

from smart_token_manager import api

SECRET = "RiverStone-Lantern-42"
TOKEN = "ghp_0123456789abcdefghijklmnopqrstuvwxyz"


def test_facade_roundtrip():
    record = api.create_record("GitHub", TOKEN, SECRET)
    assert api.restore_token(record, SECRET) == TOKEN


def test_facade_low_level_layers():
    public_key, coordinates = api.encode_token(TOKEN, SECRET)
    text = api.CoordinateCodec.to_text(coordinates)
    items = api.CoordinateCodec.from_text(text)
    assert api.decode_coordinates(SECRET, public_key, items) == TOKEN
    assert api.KeyDerivation.verify_public_key(SECRET, public_key)


def test_facade_payload():
    record = api.create_record("GitHub", TOKEN, SECRET)
    payload = api.export_payload(record)
    restored = api.import_payload(payload)
    assert restored.id == record.id
    assert restored.algorithm == record.algorithm


def test_facade_limits():
    assert api.TokenMaster.max_token_length() == 1024
    assert api.TokenMaster.min_secret_length() == 12
    assert api.TokenMaster.alphabet_size() == 95


def test_facade_errors_are_exposed():
    with pytest.raises(api.SecretError):
        api.encode_token(TOKEN, "short")
    with pytest.raises(api.TokenError):
        api.encode_token("bad\ntoken", SECRET)
    with pytest.raises(api.PayloadError):
        api.import_payload("garbage")


def test_facade_version_and_exports():
    assert api.__version__ == "1.1.1"
    for name in api.__all__:
        assert hasattr(api, name)


def test_restore_requires_record_type():
    with pytest.raises(TypeError):
        api.restore_token({"public_key": ""}, SECRET)
    with pytest.raises(TypeError):
        api.TokenMaster.verify_secret("not a record", SECRET)
