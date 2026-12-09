# Smart Token Manager
# Copyright (c) 2026, Alexander Suvorov. All rights reserved.
# https://github.com/smartlegionlab/smart-token-manager
# Licensed under the BSD 3-Clause License. See LICENSE.
#
from datetime import date

from smart_token_manager import __version__ as lib_version


class BaseConfig:
    def __init__(self):
        self.year = str(date.today().year)
        self.app_name = "Smart Token Manager"
        self.app_long_name = "Smart Token Manager Desktop (Python)"
        self.author = "Alexander Suvorov"
        self.version = "1.0.0"
        self.description = (
            "Desktop manager for deterministic token storage. "
            "The token is never stored: only the public key and the coordinates "
            "are kept. The token is restored on demand from the secret phrase."
        )
        self.app_type = "Linux/Desktop"
        self.lib_name = "smart-token-manager"
        self.lib_version = lib_version
        self.lib_lang = "python"
        self.github_url = "https://github.com/smartlegionlab"
        self.project_url = "https://github.com/smartlegionlab/smart-token-manager"

    @property
    def copyright(self):
        return f"Copyright (c) {self.year}, {self.author}. All rights reserved."

    @property
    def copyright_text(self):
        return (
            f'Copyright (c) {self.year}, '
            f'<a href="{self.github_url}" style="color: #2a82da; text-decoration: none;">'
            f"{self.author}</a>. All rights reserved."
        )
