# Smart Token Manager
# Copyright (c) 2026, Alexander Suvorov. All rights reserved.
# https://github.com/smartlegionlab/smart-token-manager
# Licensed under the BSD 3-Clause License. See LICENSE.
#
import json
import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

pytest.importorskip("PyQt5")

from PyQt5.QtWidgets import QApplication, QDialog, QMessageBox

from smart_token_manager.core.payload import TokenPayload
from smart_token_manager.managers.token_manager import TokenManager
from smart_token_manager.master import TokenMaster

SECRET = "RiverStone-Lantern-42"
TOKEN = "ghp_0123456789abcdefghijklmnopqrstuvwxyz"


@pytest.fixture(scope="module")
def qapp():
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    return app


@pytest.fixture
def silent_messages(monkeypatch):
    calls = []
    monkeypatch.setattr(QMessageBox, "information", lambda *args, **kwargs: calls.append(args) or QMessageBox.Ok)
    monkeypatch.setattr(QMessageBox, "warning", lambda *args, **kwargs: calls.append(args) or QMessageBox.Ok)
    monkeypatch.setattr(QMessageBox, "critical", lambda *args, **kwargs: calls.append(args) or QMessageBox.Ok)
    return calls


def test_export_dialog_writes_file(qapp, tmp_path, silent_messages):
    from smart_token_manager.ui.dialogs.export_import_dialog import ExportImportDialog

    manager = TokenManager(tmp_path / "tokens.json")
    manager.add(TokenMaster.create_record("GitHub", TOKEN, SECRET))

    dialog = ExportImportDialog(None, mode="export", manager=manager)
    target = tmp_path / "export.json"
    dialog.selected_file = str(target)
    dialog.export_records()

    data = json.loads(target.read_text(encoding="utf-8"))
    assert data["_metadata"]["count"] == 1
    assert len(data["records"]) == 1

    dialog.format_minified.setChecked(True)
    dialog.include_metadata.setChecked(False)
    dialog.selected_file = str(tmp_path / "minified.json")
    dialog.export_records()
    data = json.loads((tmp_path / "minified.json").read_text(encoding="utf-8"))
    assert "_metadata" not in data


def test_import_dialog_merges_records(qapp, tmp_path, silent_messages):
    from smart_token_manager.ui.dialogs.export_import_dialog import ExportImportDialog

    source = TokenManager(tmp_path / "source.json")
    record = TokenMaster.create_record("GitHub", TOKEN, SECRET)
    source.add(record)
    export_path = tmp_path / "export.json"
    export_path.write_text(json.dumps(source.export_data()), encoding="utf-8")

    target = TokenManager(tmp_path / "target.json")
    dialog = ExportImportDialog(None, mode="import", manager=target)
    dialog.selected_file = str(export_path)
    dialog.import_records()

    assert target.count == 1
    assert target.records[0].description == "GitHub"


def test_import_dialog_rejects_broken_json(qapp, tmp_path, silent_messages):
    from smart_token_manager.ui.dialogs.export_import_dialog import ExportImportDialog

    manager = TokenManager(tmp_path / "tokens.json")
    broken = tmp_path / "broken.json"
    broken.write_text("{not json", encoding="utf-8")

    dialog = ExportImportDialog(None, mode="import", manager=manager)
    dialog.selected_file = str(broken)
    dialog.import_records()

    assert manager.count == 0
    assert silent_messages


def test_import_dialog_reports_missing_file(qapp, tmp_path, silent_messages):
    from smart_token_manager.ui.dialogs.export_import_dialog import ExportImportDialog

    manager = TokenManager(tmp_path / "tokens.json")
    dialog = ExportImportDialog(None, mode="import", manager=manager)
    dialog.selected_file = str(tmp_path / "absent.json")
    dialog.import_records()
    assert silent_messages


def test_get_dialog_validates_secret(qapp):
    from smart_token_manager.ui.dialogs.get_token_dialog import GetTokenDialog

    dialog = GetTokenDialog(None, "GitHub", 40)
    assert dialog.submit_button.isEnabled() is False
    dialog.secret_input.setText(SECRET)
    assert dialog.submit_button.isEnabled() is True
    assert dialog.get_secret() == SECRET
    dialog.show_secret_button.setChecked(True)
    dialog.toggle_secret_visibility()
    assert dialog.show_secret_button.text() == "Hide"
    dialog.show_secret_button.setChecked(False)
    dialog.toggle_secret_visibility()
    assert dialog.show_secret_button.text() == "Show"
    dialog.close()


def test_add_dialog_validates_and_toggles(qapp):
    from smart_token_manager.ui.dialogs.add_token_dialog import AddTokenDialog

    dialog = AddTokenDialog()
    dialog.description_input.setText("x" * 300)
    description = dialog.description_input.text()
    assert len(description) == dialog.max_description_length

    dialog.token_input.setPlainText(TOKEN)
    dialog.secret_input.setText(SECRET)
    assert dialog.submit_button.isEnabled() is True
    assert dialog.get_inputs() == (description, TOKEN, SECRET)

    dialog.token_input.setPlainText("")
    assert dialog.submit_button.isEnabled() is False
    assert dialog.get_inputs() == (None, None, None)

    dialog.show_secret_button.setChecked(True)
    dialog.toggle_secret_visibility()
    assert dialog.show_secret_button.text() == "Hide"

    QApplication.clipboard().setText(TOKEN)
    dialog.paste_token()
    assert dialog.token_input.toPlainText() == TOKEN
    dialog.clear_token()
    assert dialog.token_input.toPlainText() == ""
    dialog.close()


def test_edit_dialog_counters(qapp):
    from smart_token_manager.ui.dialogs.edit_description_dialog import EditDescriptionDialog

    record = TokenMaster.create_record("GitHub", TOKEN, SECRET)
    dialog = EditDescriptionDialog(None, record)
    dialog.description_input.setText("y" * 300)
    assert len(dialog.description_input.text()) == dialog.max_length
    dialog.description_input.setText("   ")
    assert dialog.save_button.isEnabled() is False
    dialog.close()


def test_qr_dialog_copy(qapp):
    from smart_token_manager.ui.dialogs.qr_dialog import QRDialog

    record = TokenMaster.create_record("GitHub", TOKEN, SECRET)
    dialog = QRDialog(None, record)
    assert dialog.payload == TokenPayload.encode(record)
    dialog.copy_payload()
    assert QApplication.clipboard().text() == dialog.payload
    dialog.close()
