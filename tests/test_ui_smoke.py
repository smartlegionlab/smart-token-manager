# Smart Token Manager
# Copyright (c) 2026, Alexander Suvorov. All rights reserved.
# https://github.com/smartlegionlab/smart-token-manager
# Licensed under the BSD 3-Clause License. See LICENSE.
#
import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

pytest.importorskip("PyQt5")

from PyQt5.QtWidgets import QApplication

from smart_token_manager.core.payload import TokenPayload
from smart_token_manager.managers.token_manager import TokenManager
from smart_token_manager.master import TokenMaster


@pytest.fixture(scope="session")
def qapp():
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    return app


@pytest.fixture
def window(qapp, tmp_path, monkeypatch):
    monkeypatch.setattr(TokenManager, "DEFAULT_DIRECTORY", tmp_path)
    from smart_token_manager.ui.main_window import MainWindow

    main_window = MainWindow()
    yield main_window
    main_window.hide()
    main_window.deleteLater()


def test_window_starts_empty(window):
    assert window.manager.count == 0
    assert window.table_widget.rowCount() == 0


def test_window_shows_stored_records(window):
    record = TokenMaster.create_record("GitHub", "ghp_0123456789abcdefghijklmnopqrstuvwxyz", "RiverStone-Lantern-42")
    window.manager.add(record)
    window.reload_records()
    assert window.table_widget.rowCount() == 1
    assert window.table_widget.item(0, 0).text() == "GitHub"
    assert window.table_widget.item(0, 1).text() == "40"


def test_window_filter(window):
    first = TokenMaster.create_record("GitHub", "ghp_0123456789abcdefghijklmnopqrstuvwxyz", "RiverStone-Lantern-42")
    second = TokenMaster.create_record("Stripe", "sk_live_0123456789", "RiverStone-Lantern-42")
    window.manager.add(first)
    window.manager.add(second)
    window.reload_records()
    window.search_input.setText("stripe")
    assert window.table_widget.rowCount() == 1
    assert window.table_widget.item(0, 0).text() == "Stripe"
    window.clear_search()
    assert window.table_widget.rowCount() == 2


def test_window_selected_record(window):
    record = TokenMaster.create_record("GitHub", "token_1234", "RiverStone-Lantern-42")
    window.manager.add(record)
    window.reload_records()
    window.table_widget.selectRow(0)
    assert window.selected_record().id == record.id


def test_qr_dialog_builds(window):
    from smart_token_manager.ui.dialogs.qr_dialog import QRDialog

    record = TokenMaster.create_record("GitHub", "ghp_0123456789abcdefghijklmnopqrstuvwxyz", "RiverStone-Lantern-42")
    window.manager.add(record)
    dialog = QRDialog(window, record)
    assert dialog.payload.startswith(TokenPayload.PREFIX)
    assert dialog.payload_text.toPlainText() == dialog.payload


def test_add_dialog_validation(qapp):
    from smart_token_manager.ui.dialogs.add_token_dialog import AddTokenDialog

    dialog = AddTokenDialog()
    assert not dialog.submit_button.isEnabled()

    dialog.description_input.setText("GitHub")
    dialog.token_input.setPlainText("token_1234")
    dialog.secret_input.setText("short")
    assert not dialog.submit_button.isEnabled()

    dialog.secret_input.setText("RiverStone-Lantern-42")
    assert dialog.submit_button.isEnabled()
    assert dialog.get_inputs() == ("GitHub", "token_1234", "RiverStone-Lantern-42")

    dialog.token_input.setPlainText("token\n1234")
    assert not dialog.submit_button.isEnabled()
    assert "positions" in dialog.token_warning.text().lower() or dialog.token_warning.text()
    dialog.close()


def test_display_dialog_copy(qapp):
    from smart_token_manager.ui.dialogs.display_token_dialog import TokenDisplayDialog

    dialog = TokenDisplayDialog(None, "GitHub", "token_1234")
    dialog.copy_token()
    assert QApplication.clipboard().text() == "token_1234"
    dialog.close()


def test_edit_description_dialog_state(qapp):
    from smart_token_manager.ui.dialogs.edit_description_dialog import EditDescriptionDialog

    record = TokenMaster.create_record("GitHub", "token_1234", "RiverStone-Lantern-42")
    dialog = EditDescriptionDialog(None, record)
    assert dialog.save_button.isEnabled() is False

    dialog.description_input.setText("")
    assert dialog.save_button.isEnabled() is False

    dialog.description_input.setText("GitHub work")
    assert dialog.save_button.isEnabled() is True
    assert dialog.get_description() == "GitHub work"

    dialog.description_input.setText("GitHub")
    assert dialog.save_button.isEnabled() is False
    dialog.close()


def test_window_edit_description_keeps_coordinates(window):
    from smart_token_manager.managers.token_manager import TokenManager

    record = TokenMaster.create_record("GitHub", "token_1234", "RiverStone-Lantern-42")
    window.manager.add(record)
    window.reload_records()

    window.manager.update_description(record.id, "GitHub work")
    window.reload_records()

    assert window.table_widget.rowCount() == 1
    assert window.table_widget.item(0, 0).text() == "GitHub work"
    updated = window.manager.require(record.id)
    assert updated.coordinates == record.coordinates
    assert TokenMaster.restore_token(updated, "RiverStone-Lantern-42") == "token_1234"


def test_window_duplicate_add_is_blocked(window):
    from smart_token_manager.core.errors import RecordError

    record = TokenMaster.create_record("GitHub", "token_1234", "RiverStone-Lantern-42")
    duplicate = TokenMaster.create_record("GitHub copy", "token_1234", "RiverStone-Lantern-42")
    window.manager.add(record)
    with pytest.raises(RecordError):
        window.manager.add(duplicate)
    window.reload_records()
    assert window.table_widget.rowCount() == 1
