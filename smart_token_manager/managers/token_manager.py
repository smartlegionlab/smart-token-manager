# Smart Token Manager
# Copyright (c) 2026, Alexander Suvorov. All rights reserved.
# https://github.com/smartlegionlab/smart-token-manager
# Licensed under the BSD 3-Clause License. See LICENSE.
#
import json
import os
import tempfile
import warnings
from pathlib import Path

from smart_token_manager.core.errors import RecordError, StorageError
from smart_token_manager.models.token_record import TokenRecord


class TokenManager:
    DEFAULT_DIRECTORY = Path.home() / ".config" / "smart_token_manager"
    FILE_NAME = "tokens.json"
    FORMAT_VERSION = "1.1"

    def __init__(self, filename=None):
        if filename is None:
            directory = self.DEFAULT_DIRECTORY
            self._path = directory / self.FILE_NAME
        else:
            self._path = Path(filename).expanduser()
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._records = self._load()

    @property
    def file_path(self):
        return str(self._path)

    @property
    def records(self):
        return tuple(self._records.values())

    @property
    def count(self):
        return len(self._records)

    def sorted_records(self):
        return sorted(
            self._records.values(),
            key=lambda record: (record.created_at, record.description.lower()),
            reverse=True,
        )

    def add(self, record):
        if not isinstance(record, TokenRecord):
            raise RecordError("Only token records can be added")
        if record.id in self._records:
            raise RecordError(f"Record with identifier {record.id} already exists")
        duplicate = self.find_duplicate(record.public_key, record.coordinates)
        if duplicate is not None:
            raise RecordError(
                f'A record with identical coordinates already exists: "{duplicate.description}"'
            )
        self._records[record.id] = record
        try:
            self._save()
        except StorageError:
            del self._records[record.id]
            raise

    def get(self, record_id):
        if not isinstance(record_id, str):
            return None
        return self._records.get(record_id)

    def require(self, record_id):
        record = self.get(record_id)
        if record is None:
            raise RecordError(f"Record not found: {record_id}")
        return record

    def update_description(self, record_id, description):
        record = self.require(record_id)
        updated = record.with_description(description)
        if updated.description == record.description:
            return False
        self._records[record_id] = updated
        try:
            self._save()
        except StorageError:
            self._records[record_id] = record
            raise
        return True

    def delete(self, record_id):
        record = self.require(record_id)
        del self._records[record_id]
        try:
            self._save()
        except StorageError:
            self._records[record_id] = record
            raise
        return record

    def find_duplicate(self, public_key, coordinates):
        for record in self._records.values():
            if record.matches(public_key, coordinates):
                return record
        return None

    def clear(self):
        previous = self._records
        self._records = {}
        try:
            self._save()
        except StorageError:
            self._records = previous
            raise

    def export_data(self, metadata=None):
        payload = {"records": {record.id: record.to_dict() for record in self._records.values()}}
        if metadata is None:
            metadata = self.default_metadata()
        if metadata:
            payload = {"_metadata": metadata, **payload}
        return payload

    def default_metadata(self):
        from datetime import datetime, timezone

        return {
            "exported_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
            "format": "smart-token-manager",
            "format_version": self.FORMAT_VERSION,
            "count": self.count,
        }

    def import_data(self, payload):
        if not isinstance(payload, dict):
            raise StorageError("Import payload must be a dictionary")
        raw_records = payload.get("records")
        if raw_records is None:
            raw_records = {key: value for key, value in payload.items() if key != "_metadata"}
        if not isinstance(raw_records, dict):
            raise StorageError("Import payload must contain a records dictionary")

        added_ids = []
        skipped = 0
        for record_id, data in raw_records.items():
            if not isinstance(data, dict):
                skipped += 1
                continue
            try:
                record = TokenRecord.from_dict({**data, "id": data.get("id") or record_id})
            except RecordError:
                skipped += 1
                continue
            if record.id in self._records:
                skipped += 1
                continue
            if self.find_duplicate(record.public_key, record.coordinates) is not None:
                skipped += 1
                continue
            self._records[record.id] = record
            added_ids.append(record.id)

        if added_ids:
            try:
                self._save()
            except StorageError:
                for record_id in added_ids:
                    self._records.pop(record_id, None)
                raise
        return len(added_ids), skipped

    def _load(self):
        if not self._path.exists():
            return {}
        try:
            with open(self._path, "r", encoding="utf-8") as stream:
                data = json.load(stream)
        except (OSError, json.JSONDecodeError) as error:
            self._backup_broken_file()
            warnings.warn(f"Failed to load token records from {self._path}: {error}")
            return {}
        if not isinstance(data, dict):
            self._backup_broken_file()
            warnings.warn(f"Unexpected storage format in {self._path}")
            return {}
        raw_records = data.get("records", data)
        if not isinstance(raw_records, dict):
            self._backup_broken_file()
            warnings.warn(f"Unexpected storage format in {self._path}")
            return {}
        records = {}
        for record_id, item in raw_records.items():
            if record_id == "_metadata" or not isinstance(item, dict):
                continue
            try:
                record = TokenRecord.from_dict({**item, "id": item.get("id") or record_id})
            except RecordError as error:
                warnings.warn(f"Skipping invalid token record: {error}")
                continue
            records[record.id] = record
        return records

    def _backup_broken_file(self):
        if not self._path.exists():
            return
        backup = self._path.with_suffix(f".broken.{int(os.stat(self._path).st_mtime)}.json")
        try:
            os.replace(self._path, backup)
        except OSError:
            return
        warnings.warn(f"Broken storage file moved to {backup}")

    def _save(self):
        data = {
            "version": self.FORMAT_VERSION,
            "records": {record.id: record.to_dict() for record in self._records.values()},
        }
        directory = self._path.parent
        try:
            directory.mkdir(parents=True, exist_ok=True)
            handle, temp_path = tempfile.mkstemp(
                prefix=".tokens-", suffix=".tmp", dir=str(directory)
            )
        except OSError as error:
            raise StorageError(f"Failed to create storage file: {error}") from None
        try:
            with os.fdopen(handle, "w", encoding="utf-8") as stream:
                json.dump(data, stream, indent=2, ensure_ascii=False)
                stream.flush()
                os.fsync(stream.fileno())
            os.chmod(temp_path, 0o600)
            os.replace(temp_path, self._path)
        except OSError as error:
            try:
                os.unlink(temp_path)
            except OSError:
                pass
            raise StorageError(f"Failed to write storage file: {error}") from None
