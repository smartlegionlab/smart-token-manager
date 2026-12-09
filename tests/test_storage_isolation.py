# Smart Token Manager
# Copyright (c) 2026, Alexander Suvorov. All rights reserved.
# https://github.com/smartlegionlab/smart-token-manager
# Licensed under the BSD 3-Clause License. See LICENSE.
#
import os
from pathlib import Path

from smart_token_manager.managers.token_manager import TokenManager


def test_default_manager_uses_the_isolated_directory(isolated_storage):
    manager = TokenManager()
    assert Path(manager.file_path).parent == isolated_storage
    assert Path(manager.file_path) != Path.home() / ".config" / "smart_token_manager" / "tokens.json"


def test_home_directory_storage_is_never_opened(isolated_storage, monkeypatch):
    real_home_storage = Path.home() / ".config" / "smart_token_manager" / "tokens.json"
    stamp_before = os.stat(real_home_storage).st_mtime if real_home_storage.exists() else None

    manager = TokenManager()
    manager.clear()

    stamp_after = os.stat(real_home_storage).st_mtime if real_home_storage.exists() else None
    assert stamp_before == stamp_after
    assert not Path(manager.file_path).exists() or Path(manager.file_path).parent == isolated_storage
