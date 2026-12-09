# Smart Token Manager
# Copyright (c) 2026, Alexander Suvorov. All rights reserved.
# https://github.com/smartlegionlab/smart-token-manager
# Licensed under the BSD 3-Clause License. See LICENSE.
#
import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from smart_token_manager.managers.token_manager import TokenManager


@pytest.fixture(autouse=True)
def isolated_storage(tmp_path, monkeypatch):
    monkeypatch.setattr(TokenManager, "DEFAULT_DIRECTORY", tmp_path / "user-config")
    return tmp_path / "user-config"
