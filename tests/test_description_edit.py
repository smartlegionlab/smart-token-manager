# Smart Token Manager
# Copyright (c) 2026, Alexander Suvorov. All rights reserved.
# https://github.com/smartlegionlab/smart-token-manager
# Licensed under the BSD 3-Clause License. See LICENSE.
#
import pytest

from smart_token_manager.core.errors import RecordError, StorageError
from smart_token_manager.managers.token_manager import TokenManager
from smart_token_manager.master import TokenMaster

SECRET = "RiverStone-Lantern-42"
TOKEN = "ghp_0123456789abcdefghijklmnopqrstuvwxyz"


@pytest.fixture
def manager(tmp_path):
    return TokenManager(tmp_path / "tokens.json")


def make_record(description="GitHub", token=TOKEN, secret=SECRET):
    return TokenMaster.create_record(description, token, secret)


def test_update_description_changes_only_description(manager):
    record = make_record()
    manager.add(record)

    changed = manager.update_description(record.id, "GitHub production")

    assert changed is True
    updated = manager.require(record.id)
    assert updated.description == "GitHub production"
    assert updated.id == record.id
    assert updated.public_key == record.public_key
    assert updated.coordinates == record.coordinates
    assert updated.created_at == record.created_at
    assert updated.algorithm == record.algorithm
    assert TokenMaster.restore_token(updated, SECRET) == TOKEN


def test_update_description_is_persisted(manager, tmp_path):
    record = make_record()
    manager.add(record)
    manager.update_description(record.id, "Renamed")

    reloaded = TokenManager(tmp_path / "tokens.json")
    assert reloaded.require(record.id).description == "Renamed"


def test_update_description_with_same_value_reports_no_change(manager):
    record = make_record()
    manager.add(record)
    assert manager.update_description(record.id, "GitHub") is False


def test_update_description_validates_input(manager):
    record = make_record()
    manager.add(record)
    with pytest.raises(RecordError):
        manager.update_description(record.id, "   ")
    with pytest.raises(RecordError):
        manager.update_description(record.id, "bad\nvalue")
    with pytest.raises(RecordError):
        manager.update_description(record.id, "x" * 256)
    with pytest.raises(RecordError):
        manager.update_description("missing", "Renamed")
    assert manager.require(record.id).description == "GitHub"


def test_update_description_rolls_back_on_storage_error(manager, monkeypatch):
    record = make_record()
    manager.add(record)

    def broken_save():
        raise StorageError("disk is read only")

    monkeypatch.setattr(manager, "_save", broken_save)
    with pytest.raises(StorageError):
        manager.update_description(record.id, "Renamed")
    assert manager.require(record.id).description == "GitHub"


def test_record_with_description_keeps_identity():
    record = make_record()
    copy = record.with_description("Another name")
    assert copy.id == record.id
    assert copy.public_key == record.public_key
    assert copy.coordinates == record.coordinates
    assert copy.created_at == record.created_at
    assert copy.algorithm == record.algorithm
    assert copy.description == "Another name"


def test_duplicate_add_is_rejected(manager):
    first = make_record("GitHub")
    second = make_record("GitHub again")

    manager.add(first)
    with pytest.raises(RecordError) as error:
        manager.add(second)
    assert "identical coordinates" in str(error.value)
    assert manager.count == 1


def test_duplicate_with_different_secret_is_allowed(manager):
    first = make_record("GitHub", TOKEN, SECRET)
    second = make_record("GitHub", TOKEN, SECRET + "x")
    manager.add(first)
    manager.add(second)
    assert manager.count == 2


def test_duplicate_import_is_skipped(manager, tmp_path):
    record = make_record()
    manager.add(record)
    payload = {"records": {"copied-id": record.to_dict()}}

    added, skipped = manager.import_data(payload)

    assert (added, skipped) == (0, 1)


def test_import_after_clear_restores_record_and_allows_description_change(manager, tmp_path):
    record = make_record()
    manager.add(record)
    payload = manager.export_data()
    manager.clear()

    added, skipped = manager.import_data(payload)
    assert (added, skipped) == (1, 0)
    imported = manager.records[0]
    assert manager.update_description(imported.id, "Imported") is True
    assert TokenMaster.restore_token(manager.require(imported.id), SECRET) == TOKEN
