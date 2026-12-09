# Smart Token Manager
# Copyright (c) 2026, Alexander Suvorov. All rights reserved.
# https://github.com/smartlegionlab/smart-token-manager
# Licensed under the BSD 3-Clause License. See LICENSE.
#
import pytest

from smart_token_manager.core.keygen import KeyDerivation
from smart_token_manager.core.stream import TokenStream
from smart_token_manager.core.payload import TokenPayload
from smart_token_manager.master import TokenMaster

SECRET = "RiverStone-Lantern-42"
TOKEN = "ghp_0123456789abcdefghijklmnopqrstuvwxyz"


def test_records_carry_algorithm_fingerprint():
    record = TokenMaster.create_record("GitHub", TOKEN, SECRET)
    assert record.algorithm == TokenMaster.fingerprint()
    assert len(record.algorithm) == TokenMaster.FINGERPRINT_LENGTH
    assert record.algorithm == "f225dc706e5160aa"
    assert record.to_dict()["algorithm"] == record.algorithm


def test_fingerprint_roundtrip_through_dict():
    record = TokenMaster.create_record("GitHub", TOKEN, SECRET)
    restored = type(record).from_dict(record.to_dict())
    assert restored.algorithm == record.algorithm
    assert TokenMaster.restore_token(restored, SECRET) == TOKEN


def test_fingerprint_is_part_of_payload():
    record = TokenMaster.create_record("GitHub", TOKEN, SECRET)
    payload_record = TokenPayload.decode(TokenPayload.encode(record))
    assert payload_record.algorithm == record.algorithm


def test_wrong_algorithm_is_rejected():
    record = TokenMaster.create_record("GitHub", TOKEN, SECRET)
    data = record.to_dict()
    data["algorithm"] = "0" * TokenMaster.FINGERPRINT_LENGTH
    broken = type(record).from_dict(data)
    with pytest.raises(Exception) as error:
        TokenMaster.restore_token(broken, SECRET)
    assert "algorithm" in str(error.value)


def test_legacy_record_without_algorithm_is_rejected():
    record = TokenMaster.create_record("GitHub", TOKEN, SECRET)
    data = record.to_dict()
    del data["algorithm"]
    legacy = type(record).from_dict(data)
    assert legacy.algorithm is None
    with pytest.raises(Exception):
        TokenMaster.restore_token(legacy, SECRET)


def test_stored_vectors_are_stable():
    public_key = KeyDerivation.derive_public_key(SECRET)
    private_key = KeyDerivation.derive_private_key(SECRET)
    assert public_key == "76d269af0001ebbaab1d6f95720d7278973cdb52cc054556b31c001b503fd4d6"
    assert len(TokenStream.MAPPING) == 190
    assert len(set(TokenStream.MAPPING)) == 95
    assert TokenStream.rank_of(private_key, 0, TOKEN[0]) == 87
    assert len(TokenStream.MAPPING) == (256 // 95) * 95


def test_coordinate_text_for_known_token():
    record = TokenMaster.create_record("GitHub", TOKEN, SECRET)
    assert record.coordinates_text == (
        "2f:27:18:24:18:o:u:s:0:q:1b:g:1p:25:14:1i:2g:20:2k:0:u:18:1u:20:"
        "w:1u:26:p:1u:27:j:d:14:2g:25:2h:14:1u:2g:1u"
    )
    assert TokenMaster.restore_token(record, SECRET) == TOKEN
