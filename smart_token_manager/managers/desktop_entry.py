# Smart Token Manager
# Copyright (c) 2026, Alexander Suvorov. All rights reserved.
# https://github.com/smartlegionlab/smart-token-manager
# Licensed under the BSD 3-Clause License. See LICENSE.
#
import os
import shutil
import subprocess
import sys
from pathlib import Path

from smart_token_manager.core.configs.desktop_entry_config import DesktopEntryDialogConfig


class DesktopEntryService:
    GENERATED_FIELD = "X-Smart-Token-Manager-Generated"

    def __init__(self, config=None):
        self.config = config or DesktopEntryDialogConfig()

    def interpreter_path(self):
        if getattr(sys, "frozen", False) and sys.executable:
            return os.path.abspath(sys.executable)
        if sys.prefix != sys.base_prefix:
            venv_python = Path(sys.prefix) / "bin" / "python"
            if venv_python.exists():
                return str(venv_python)
        if sys.executable:
            return os.path.abspath(sys.executable)
        return "python3"

    def launcher_path(self):
        entry_script = Path(sys.argv[0]).expanduser()
        python = self.interpreter_path()
        if entry_script.name.endswith(".py") and entry_script.exists():
            return f'"{python}" "{entry_script.resolve()}"'
        if entry_script.exists():
            return f'"{Path(entry_script).resolve()}"'
        return f'"{python}"'

    def work_directory(self):
        return str(Path(sys.argv[0]).expanduser().resolve().parent)

    @staticmethod
    def icon_source():
        from PyQt5.QtGui import QIcon

        return QIcon(str(Path(__file__).resolve().parents[1] / "assets" / "icon.png"))

    def default_icon_path(self):
        existing = self.icon_source()
        theme_icon = existing.themeName() if not existing.isNull() else ""
        if theme_icon and self.config.skip_icon_check:
            return theme_icon
        if theme_icon and self._icon_lookup_works(theme_icon):
            return theme_icon
        return "applications-utilities"

    def _icon_lookup_works(self, name):
        if not shutil.which("gtk-update-icon-cache"):
            return True
        return bool(name)

    def _icon_from_project(self):
        project_icon = Path(self.work_directory()) / "data" / "icons" / "icon.png"
        if project_icon.exists():
            return str(project_icon.resolve())
        return None

    def write_entry(self, targets):
        icon_path = self._icon_from_project() or self.default_icon_path()
        content = self.config.render(
            exec_path=self.launcher_path(),
            work_directory=self.work_directory(),
            icon_path=icon_path,
        )
        content = content.replace("[Desktop Entry]\n", f"[Desktop Entry]\n{self.GENERATED_FIELD}=true\n", 1)
        written = []
        for target in targets:
            path = Path(target).expanduser()
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
            path.chmod(0o755)
            written.append(str(path))
        self.refresh_menu_database()
        return written

    def remove_entry(self, target):
        path = Path(target).expanduser()
        if not path.exists():
            return False
        if self.GENERATED_FIELD not in path.read_text(encoding="utf-8", errors="ignore"):
            return False
        path.unlink()
        self.refresh_menu_database()
        return True

    def existing_entries(self):
        found = []
        for target in (self.config.menu_entry_path, self.config.desktop_entry_path):
            path = Path(target).expanduser()
            if path.exists():
                found.append(str(path))
        return found

    @staticmethod
    def refresh_menu_database():
        tool = shutil.which("update-desktop-database")
        if not tool:
            return False
        directory = Path("~/.local/share/applications").expanduser()
        if not directory.exists():
            return False
        try:
            subprocess.run([tool, str(directory)], check=False, timeout=10,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except (OSError, subprocess.SubprocessError):
            return False
        return True

    @staticmethod
    def is_supported():
        return sys.platform.startswith("linux") and os.environ.get("XDG_CURRENT_DESKTOP") is not None
