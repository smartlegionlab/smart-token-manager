# Smart Token Manager
# Copyright (c) 2026, Alexander Suvorov. All rights reserved.
# https://github.com/smartlegionlab/smart-token-manager
# Licensed under the BSD 3-Clause License. See LICENSE.
#
import pytest

from smart_token_manager.core.codec import TokenCodec
from smart_token_manager.core.errors import EncodingError, PayloadError, RecordError
from smart_token_manager.core.keygen import KeyDerivation
from smart_token_manager.core.payload import TokenPayload
from smart_token_manager.master import TokenMaster

SECRET = "RiverStone-Lantern-42"


@pytest.fixture
def record():
    return TokenMaster.create_record("GitHub", "ghp_0123456789abcdefghijklmnopqrstuvwxyz", SECRET)


def test_record_properties(record):
    assert record.description == "GitHub"
    assert record.token_length == 40
    assert len(record.public_key) == 64
    assert list(record.coordinates) == TokenCodec.encode_coordinates(
        "ghp_0123456789abcdefghijklmnopqrstuvwxyz",
        KeyDerivation.derive_private_key(SECRET),
    )


def test_to_dict_and_back(record):
    restored = type(record).from_dict(record.to_dict())
    assert restored.id == record.id
    assert restored.public_key == record.public_key
    assert restored.coordinates == record.coordinates
    assert restored.description == record.description
    assert restored.created_at == record.created_at


def test_from_dict_requires_fields(record):
    data = record.to_dict()
    del data["public_key"]
    with pytest.raises(RecordError):
        type(record).from_dict(data)


def test_token_length_is_not_stored(record):
    data = record.to_dict()
    assert "token_length" not in data
    assert record.token_length == len(record.coordinates)


def test_from_dict_accepts_legacy_length_field(record):
    data = record.to_dict()
    data["token_length"] = record.token_length
    assert type(record).from_dict(data).token_length == record.token_length


def test_from_dict_rejects_length_mismatch(record):
    data = record.to_dict()
    data["token_length"] = 5
    with pytest.raises(RecordError):
        type(record).from_dict(data)


def test_description_validation(record):
    with pytest.raises(RecordError):
        type(record)(record.public_key, "   ", record.coordinates)
    with pytest.raises(RecordError):
        type(record)(record.public_key, "a\nb", record.coordinates)
    with pytest.raises(RecordError):
        type(record)(record.public_key, "a" * 256, record.coordinates)


def test_public_key_validation(record):
    with pytest.raises(RecordError):
        type(record)("bad", "GitHub", record.coordinates)


def test_coordinates_validation(record):
    with pytest.raises(EncodingError):
        type(record)(record.public_key, "GitHub", [])
    with pytest.raises(EncodingError):
        type(record)(record.public_key, "GitHub", [200])


def test_matches(record):
    assert record.matches(record.public_key, record.coordinates)
    assert not record.matches(record.public_key, list(record.coordinates)[::-1])
    assert not record.matches("0" * 64, record.coordinates)


def test_payload_roundtrip(record):
    payload = TokenPayload.encode(record)
    assert payload.startswith(TokenPayload.PREFIX)
    restored = TokenPayload.decode(payload)
    assert restored.to_dict() == record.to_dict()


def test_payload_is_compact(record):
    payload = TokenPayload.encode(record)
    assert len(payload) < 400


def test_payload_decode_accepts_plain_json(record):
    import json

    restored = TokenPayload.decode(json.dumps(record.to_dict()))
    assert restored.id == record.id


def test_payload_rejects_bad_input():
    for value in ["", "  ", "STM1:", "STM1:!!!!", "unknown", None, 5]:
        with pytest.raises(PayloadError):
            TokenPayload.decode(value)


def test_payload_rejects_collection(record):
    import json

    with pytest.raises(PayloadError):
        TokenPayload.decode(json.dumps({"records": {record.id: record.to_dict()}}))
