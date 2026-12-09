# Smart Token Manager
# Copyright (c) 2026, Alexander Suvorov. All rights reserved.
# https://github.com/smartlegionlab/smart-token-manager
# Licensed under the BSD 3-Clause License. See LICENSE.
#
import uuid
from datetime import datetime, timezone

from smart_token_manager.core.coordinates import CoordinateCodec
from smart_token_manager.core.errors import RecordError, SecretError
from smart_token_manager.core.keygen import KeyDerivation


class TokenRecord:
    MAX_DESCRIPTION_LENGTH = 255

    def __init__(self, public_key, description, coordinates, record_id=None, created_at=None, algorithm=None):
        self._public_key = self._validate_public_key(public_key)
        self._description = self._validate_description(description)
        self._coordinates = tuple(CoordinateCodec.validate(coordinates))
        self._id = self._validate_id(record_id)
        self._created_at = self._validate_created_at(created_at)
        self._algorithm = self._validate_algorithm(algorithm)

    @classmethod
    def _validate_public_key(cls, public_key):
        try:
            KeyDerivation.validate_public_key(public_key)
        except SecretError as error:
            raise RecordError(str(error)) from None
        return public_key

    @classmethod
    def _validate_description(cls, description):
        if not isinstance(description, str):
            raise RecordError("Description must be a string")
        cleaned = description.strip()
        if not cleaned:
            raise RecordError("Description must not be empty")
        if len(cleaned) > cls.MAX_DESCRIPTION_LENGTH:
            raise RecordError(
                f"Description must not exceed {cls.MAX_DESCRIPTION_LENGTH} characters"
            )
        if any(ord(char) < 32 or ord(char) == 127 for char in cleaned):
            raise RecordError("Description must not contain control characters")
        return cleaned

    @classmethod
    def _validate_id(cls, record_id):
        if record_id is None:
            return str(uuid.uuid4())
        if not isinstance(record_id, str) or not record_id.strip():
            raise RecordError("Record identifier must be a non empty string")
        return record_id.strip()

    @classmethod
    def _validate_created_at(cls, created_at):
        if created_at is None:
            return datetime.now(timezone.utc).replace(microsecond=0).isoformat()
        if not isinstance(created_at, str) or not created_at.strip():
            raise RecordError("Creation timestamp must be a non empty string")
        return created_at.strip()

    @classmethod
    def _validate_algorithm(cls, algorithm):
        if algorithm is None:
            return None
        if not isinstance(algorithm, str) or not algorithm.strip():
            raise RecordError("Algorithm identifier must be a non empty string")
        return algorithm.strip()

    @property
    def id(self):
        return self._id

    @property
    def public_key(self):
        return self._public_key

    @property
    def description(self):
        return self._description

    @property
    def coordinates(self):
        return self._coordinates

    @property
    def coordinates_text(self):
        return CoordinateCodec.to_text(self._coordinates)

    @property
    def token_length(self):
        return len(self._coordinates)

    @property
    def created_at(self):
        return self._created_at

    @property
    def algorithm(self):
        return self._algorithm

    @property
    def public_key_short(self):
        return f"{self._public_key[:24]}..."

    def with_description(self, description):
        return TokenRecord(
            public_key=self._public_key,
            description=description,
            coordinates=self._coordinates,
            record_id=self._id,
            created_at=self._created_at,
            algorithm=self._algorithm,
        )

    def matches(self, public_key, coordinates):
        if public_key != self._public_key:
            return False
        try:
            return tuple(coordinates) == self._coordinates
        except TypeError:
            return False

    def to_dict(self):
        data = {
            "id": self._id,
            "description": self._description,
            "public_key": self._public_key,
            "coordinates": self.coordinates_text,
            "created_at": self._created_at,
        }
        if self._algorithm is not None:
            data["algorithm"] = self._algorithm
        return data

    @classmethod
    def from_dict(cls, data):
        if not isinstance(data, dict):
            raise RecordError("Record data must be a dictionary")
        required = ("public_key", "description", "coordinates")
        for key in required:
            if key not in data:
                raise RecordError(f"Record data is missing field: {key}")
        coordinates = data["coordinates"]
        if isinstance(coordinates, str):
            coordinates = CoordinateCodec.from_text(coordinates)
        record = cls(
            public_key=data["public_key"],
            description=data["description"],
            coordinates=coordinates,
            record_id=data.get("id"),
            created_at=data.get("created_at"),
            algorithm=data.get("algorithm"),
        )
        if "token_length" in data and int(data["token_length"]) != record.token_length:
            raise RecordError("Stored token length does not match the coordinates count")
        return record

    def __eq__(self, other):
        if not isinstance(other, TokenRecord):
            return NotImplemented
        return self._id == other._id

    def __hash__(self):
        return hash(self._id)

    def __repr__(self):
        return f"TokenRecord(id={self._id!r}, description={self._description!r})"
