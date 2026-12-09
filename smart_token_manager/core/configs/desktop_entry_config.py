# Smart Token Manager
# Copyright (c) 2026, Alexander Suvorov. All rights reserved.
# https://github.com/smartlegionlab/smart-token-manager
# Licensed under the BSD 3-Clause License. See LICENSE.
#
from smart_token_manager.core.configs.base_config import BaseConfig


class DesktopEntryDialogConfig(BaseConfig):
    def __init__(self):
        super().__init__()
        self.app_id = "smart-token-manager"
        self.desktop_file_name = f"{self.app_id}.desktop"
        self.skip_icon_check = False

    @property
    def menu_directory(self):
        return "~/.local/share/applications"

    @property
    def desktop_directory(self):
        return "~/Desktop"

    @property
    def menu_entry_path(self):
        return f"{self.menu_directory}/{self.desktop_file_name}"

    @property
    def desktop_entry_path(self):
        return f"{self.desktop_directory}/{self.desktop_file_name}"

    @property
    def entry_text(self):
        return (
            "[Desktop Entry]\n"
            "Type=Application\n"
            f"Name={self.app_name}\n"
            f"Comment={self.description}\n"
            "Exec={exec_path}\n"
            "Path={work_directory}\n"
            "Icon={icon_path}\n"
            "Terminal=false\n"
            "Categories=Utility;Security;\n"
        )

    def render(self, exec_path, work_directory, icon_path):
        return self.entry_text.format(
            exec_path=exec_path,
            work_directory=work_directory,
            icon_path=icon_path,
        )
