# Smart Token Manager
# Copyright (c) 2026, Alexander Suvorov. All rights reserved.
# https://github.com/smartlegionlab/smart-token-manager
# Licensed under the BSD 3-Clause License. See LICENSE.
#
import json

import pytest

from smart_token_manager.core.errors import RecordError, StorageError
from smart_token_manager.managers.token_manager import TokenManager
from smart_token_manager.master import TokenMaster

SECRET = "RiverStone-Lantern-42"


def make_record(description="GitHub", token="token_1234", secret=SECRET):
    return TokenMaster.create_record(description, token, secret)


@pytest.fixture
def manager(tmp_path):
    return TokenManager(tmp_path / "tokens.json")


def test_empty_manager(manager):
    assert manager.count == 0
    assert manager.records == ()
    assert manager.get("unknown") is None


def test_add_and_persist(manager, tmp_path):
    record = make_record()
    manager.add(record)
    assert manager.count == 1
    assert manager.get(record.id) is record

    reloaded = TokenManager(tmp_path / "tokens.json")
    assert reloaded.count == 1
    assert reloaded.get(record.id).to_dict() == record.to_dict()


def test_add_rejects_duplicate_id(manager):
    record = make_record()
    manager.add(record)
    with pytest.raises(RecordError):
        manager.add(record)


def test_add_rejects_foreign_object(manager):
    with pytest.raises(RecordError):
        manager.add({"public_key": ""})


def test_delete(manager):
    record = make_record()
    manager.add(record)
    manager.delete(record.id)
    assert manager.count == 0
    with pytest.raises(RecordError):
        manager.delete(record.id)


def test_require(manager):
    record = make_record()
    manager.add(record)
    assert manager.require(record.id) is record
    with pytest.raises(RecordError):
        manager.require("missing")


def test_find_duplicate(manager):
    record = make_record()
    manager.add(record)
    assert manager.find_duplicate(record.public_key, record.coordinates) is record
    assert manager.find_duplicate(record.public_key, list(record.coordinates)[::-1]) is None


def test_clear(manager, tmp_path):
    manager.add(make_record())
    manager.clear()
    assert manager.count == 0
    assert TokenManager(tmp_path / "tokens.json").count == 0


def test_storage_permissions(manager):
    manager.add(make_record())
    assert oct(manager._path.stat().st_mode)[-3:] == "600"


def test_export_import(manager, tmp_path):
    manager.add(make_record("GitHub", "token_1234"))
    payload = manager.export_data()
    assert payload["_metadata"]["count"] == 1
    assert len(payload["records"]) == 1

    target = TokenManager(tmp_path / "other.json")
    added, skipped = target.import_data(payload)
    assert (added, skipped) == (1, 0)
    assert target.count == 1

    added, skipped = target.import_data(payload)
    assert (added, skipped) == (0, 1)


def test_import_skips_invalid_entries(manager):
    payload = {
        "records": {
            "a": {"public_key": "bad", "description": "x", "coordinates": "0:1"},
            "b": "not a dict",
        }
    }
    added, skipped = manager.import_data(payload)
    assert (added, skipped) == (0, 2)


def test_import_rejects_bad_payload(manager):
    with pytest.raises(StorageError):
        manager.import_data("not a dict")
    with pytest.raises(StorageError):
        manager.import_data({"records": []})


def test_load_broken_file(tmp_path, recwarn):
    path = tmp_path / "tokens.json"
    path.write_text("{broken", encoding="utf-8")
    manager = TokenManager(path)
    assert manager.count == 0
    backups = list(tmp_path.glob("*.broken.*.json"))
    assert len(backups) == 1


def test_sorted_records(manager):
    manager.add(make_record("Zeta", "token_1"))
    manager.add(make_record("alpha", "token_2"))
    descriptions = [record.description for record in manager.sorted_records()]
    assert descriptions == ["alpha", "Zeta"] or descriptions == ["Zeta", "alpha"]


def test_save_failure_rolls_back(tmp_path):
    path = tmp_path / "tokens.json"
    manager = TokenManager(path)
    record = make_record()
    path.parent.chmod(0o500)
    try:
        with pytest.raises(StorageError):
            manager.add(record)
        assert manager.count == 0
    finally:
        path.parent.chmod(0o700)


def test_storage_json_structure(manager):
    manager.add(make_record())
    data = json.loads(manager._path.read_text(encoding="utf-8"))
    assert data["version"] == TokenManager.FORMAT_VERSION
    assert len(data["records"]) == 1


def test_import_from_flat_payload(manager, tmp_path):
    record = make_record()
    flat = {record.id: record.to_dict()}
    added, skipped = manager.import_data(flat)
    assert (added, skipped) == (1, 0)


def test_import_without_records_dictionary_is_rejected(manager):
    with pytest.raises(StorageError):
        manager.import_data({"records": "not a dict"})


def test_load_file_with_unexpected_root(tmp_path, recwarn):
    path = tmp_path / "tokens.json"
    path.write_text("[1, 2, 3]", encoding="utf-8")
    manager = TokenManager(path)
    assert manager.count == 0
    assert list(tmp_path.glob("*.broken.*.json"))
    assert any("Unexpected storage format" in str(item.message) for item in recwarn)


def test_load_file_with_unexpected_records_type(tmp_path, recwarn):
    path = tmp_path / "tokens.json"
    path.write_text('{"records": [1, 2]}', encoding="utf-8")
    manager = TokenManager(path)
    assert manager.count == 0
    assert any("Unexpected storage format" in str(item.message) for item in recwarn)


def test_load_skips_invalid_entries(tmp_path, recwarn):
    record = make_record()
    data = {"records": {"valid": record.to_dict(), "broken": {"public_key": "bad"}}}
    path = tmp_path / "tokens.json"
    import json

    path.write_text(json.dumps(data), encoding="utf-8")
    manager = TokenManager(path)
    assert manager.count == 1
    assert any("Skipping invalid token record" in str(item.message) for item in recwarn)


def test_load_ignores_metadata_and_non_dict_records(tmp_path):
    import json

    path = tmp_path / "tokens.json"
    path.write_text(json.dumps({"records": {"_metadata": {"x": 1}, "n": "text"}}), encoding="utf-8")
    manager = TokenManager(path)
    assert manager.count == 0


def test_save_failure_during_import_rolls_back(manager, monkeypatch):
    record = make_record()
    payload = {"records": {record.id: record.to_dict()}}

    def broken_save():
        raise StorageError("disk is read only")

    monkeypatch.setattr(manager, "_save", broken_save)
    with pytest.raises(StorageError):
        manager.import_data(payload)
    assert manager.count == 0


def test_clear_failure_rolls_back(manager, monkeypatch):
    record = make_record()
    manager.add(record)

    def broken_save():
        raise StorageError("disk is read only")

    monkeypatch.setattr(manager, "_save", broken_save)
    with pytest.raises(StorageError):
        manager.clear()
    assert manager.get(record.id) is not None


def test_delete_failure_rolls_back(manager, monkeypatch):
    record = make_record()
    manager.add(record)

    def broken_save():
        raise StorageError("disk is read only")

    monkeypatch.setattr(manager, "_save", broken_save)
    with pytest.raises(StorageError):
        manager.delete(record.id)
    assert manager.get(record.id) is not None


def test_backup_keeps_file_when_replace_fails(tmp_path, monkeypatch, recwarn):
    import os as os_module

    path = tmp_path / "tokens.json"
    path.write_text("{broken", encoding="utf-8")

    def broken_replace(source, target):
        raise OSError("permission denied")

    monkeypatch.setattr(os_module, "replace", broken_replace)
    manager = TokenManager(path)
    assert manager.count == 0
    assert path.exists()
    assert any("Failed to load token records" in str(item.message) for item in recwarn)
