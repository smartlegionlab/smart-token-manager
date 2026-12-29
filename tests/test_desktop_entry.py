# Smart Token Manager
# Copyright (c) 2026, Alexander Suvorov. All rights reserved.
# https://github.com/smartlegionlab/smart-token-manager
# Licensed under the BSD 3-Clause License. See LICENSE.
#
import sys
from pathlib import Path

from smart_token_manager.core.configs.desktop_entry_config import DesktopEntryDialogConfig
from smart_token_manager.managers.desktop_entry import DesktopEntryService


def make_service(tmp_path, monkeypatch):
    config = DesktopEntryDialogConfig()
    menu = tmp_path / "applications" / config.desktop_file_name
    desktop = tmp_path / "Desktop" / config.desktop_file_name
    monkeypatch.setattr(DesktopEntryDialogConfig, "menu_entry_path", property(lambda self: str(menu)))
    monkeypatch.setattr(DesktopEntryDialogConfig, "desktop_entry_path", property(lambda self: str(desktop)))
    service = DesktopEntryService(config)
    monkeypatch.setattr(DesktopEntryService, "refresh_menu_database", staticmethod(lambda: False))
    monkeypatch.setattr(DesktopEntryService, "is_supported", staticmethod(lambda: True))
    return service, menu, desktop


def test_entry_content(tmp_path, monkeypatch):
    service, menu, desktop = make_service(tmp_path, monkeypatch)
    written = service.write_entry([str(menu)])

    assert written == [str(menu)]
    text = menu.read_text(encoding="utf-8")
    assert text.startswith("[Desktop Entry]\n")
    assert "Type=Application" in text
    assert "Name=Smart Token Manager" in text
    assert "Terminal=false" in text
    assert "Categories=Utility;Security;" in text
    assert "X-Smart-Token-Manager-Generated=true" in text
    assert "Exec=" in text
    assert "Icon=" in text
    assert oct(menu.stat().st_mode)[-3:] == "755"


def test_writes_both_targets(tmp_path, monkeypatch):
    service, menu, desktop = make_service(tmp_path, monkeypatch)
    service.write_entry([str(menu), str(desktop)])
    assert menu.exists()
    assert desktop.exists()


def test_remove_only_generated_entries(tmp_path, monkeypatch):
    service, menu, desktop = make_service(tmp_path, monkeypatch)
    service.write_entry([str(menu), str(desktop)])

    assert service.remove_entry(str(menu)) is True
    assert not menu.exists()
    assert service.remove_entry(str(menu)) is False

    desktop.write_text("[Desktop Entry]\nName=Foreign\n", encoding="utf-8")
    assert service.remove_entry(str(desktop)) is False
    assert desktop.exists()


def test_existing_entries(tmp_path, monkeypatch):
    service, menu, desktop = make_service(tmp_path, monkeypatch)
    assert service.existing_entries() == []
    service.write_entry([str(menu), str(desktop)])
    assert sorted(service.existing_entries()) == sorted([str(menu), str(desktop)])


def test_launcher_path_quotes(tmp_path, monkeypatch):
    service, menu, desktop = make_service(tmp_path, monkeypatch)
    launcher = service.launcher_path()
    assert launcher.startswith('"')
    assert launcher.endswith('"')


def prepare_script(tmp_path, monkeypatch):
    script = tmp_path / "app.py"
    script.write_text("", encoding="utf-8")
    monkeypatch.setattr(sys, "argv", [str(script)])
    return script


def test_interpreter_prefers_active_virtualenv(tmp_path, monkeypatch):
    service, menu, desktop = make_service(tmp_path, monkeypatch)
    venv = tmp_path / ".venv"
    venv_python = venv / "bin" / "python"
    venv_python.parent.mkdir(parents=True)
    venv_python.write_text("", encoding="utf-8")

    monkeypatch.setattr(sys, "prefix", str(venv))
    monkeypatch.setattr(sys, "base_prefix", "/usr")
    monkeypatch.setattr(sys, "executable", "/usr/bin/python3.12")

    assert service.interpreter_path() == str(venv_python)


def test_interpreter_keeps_symlinked_executable(tmp_path, monkeypatch):
    service, menu, desktop = make_service(tmp_path, monkeypatch)
    target = tmp_path / "system-python"
    target.write_text("", encoding="utf-8")
    link = tmp_path / "python-venv" / "bin" / "python"
    link.parent.mkdir(parents=True)
    link.symlink_to(target)

    monkeypatch.setattr(sys, "prefix", "/usr")
    monkeypatch.setattr(sys, "base_prefix", "/usr")
    monkeypatch.setattr(sys, "executable", str(link))

    interpreter = service.interpreter_path()
    assert interpreter == str(link)
    assert str(target) not in interpreter


def test_launcher_path_keeps_virtualenv_interpreter(tmp_path, monkeypatch):
    service, menu, desktop = make_service(tmp_path, monkeypatch)
    script = prepare_script(tmp_path, monkeypatch)
    venv = tmp_path / ".venv"
    venv_python = venv / "bin" / "python"
    venv_python.parent.mkdir(parents=True)
    venv_python.write_text("", encoding="utf-8")

    monkeypatch.setattr(sys, "prefix", str(venv))
    monkeypatch.setattr(sys, "base_prefix", "/usr")
    monkeypatch.setattr(sys, "executable", "/usr/bin/python3.12")

    assert service.launcher_path() == f'"{venv_python}" "{script.resolve()}"'


def test_entry_exec_line_uses_virtualenv_interpreter(tmp_path, monkeypatch):
    service, menu, desktop = make_service(tmp_path, monkeypatch)
    prepare_script(tmp_path, monkeypatch)
    venv = tmp_path / ".venv"
    venv_python = venv / "bin" / "python"
    venv_python.parent.mkdir(parents=True)
    venv_python.write_text("", encoding="utf-8")

    monkeypatch.setattr(sys, "prefix", str(venv))
    monkeypatch.setattr(sys, "base_prefix", "/usr")
    monkeypatch.setattr(sys, "executable", "/usr/bin/python3.12")

    service.write_entry([str(menu)])
    text = menu.read_text(encoding="utf-8")
    assert f"Exec={service.launcher_path()}" in text


def test_interpreter_falls_back_without_executable(tmp_path, monkeypatch):
    service, menu, desktop = make_service(tmp_path, monkeypatch)
    monkeypatch.setattr(sys, "prefix", "/usr")
    monkeypatch.setattr(sys, "base_prefix", "/usr")
    monkeypatch.setattr(sys, "executable", "")

    assert service.interpreter_path() == "python3"


def test_icon_prefers_project_icon(tmp_path, monkeypatch):
    service, menu, desktop = make_service(tmp_path, monkeypatch)
    project_icon = Path(service.work_directory()) / "data" / "icons" / "icon.png"
    if project_icon.exists():
        assert service._icon_from_project() == str(project_icon.resolve())
    else:
        assert service._icon_from_project() is None
