# Smart Token Manager
# Copyright (c) 2026, Alexander Suvorov. All rights reserved.
# https://github.com/smartlegionlab/smart-token-manager
# Licensed under the BSD 3-Clause License. See LICENSE.
#
from datetime import datetime
from pathlib import Path

from PyQt5.QtCore import Qt, QUrl
from PyQt5.QtGui import QDesktopServices, QFont, QIcon, QKeySequence
from PyQt5.QtWidgets import (
    QAction,
    QApplication,
    QDialog,
    QDesktopWidget,
    QFrame,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QInputDialog,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMenu,
    QMenuBar,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QShortcut,
    QStatusBar,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from smart_token_manager.core.configs.main_window_config import MainWindowConfig
from smart_token_manager.core.errors import SmartTokenError
from smart_token_manager.core.payload import TokenPayload
from smart_token_manager.managers.token_manager import TokenManager
from smart_token_manager.master import TokenMaster
from smart_token_manager.models.token_record import TokenRecord
from smart_token_manager.ui.dialogs.add_token_dialog import AddTokenDialog
from smart_token_manager.ui.dialogs.desktop_entry_dialog import DesktopEntryDialog
from smart_token_manager.ui.dialogs.display_token_dialog import TokenDisplayDialog
from smart_token_manager.ui.dialogs.edit_description_dialog import EditDescriptionDialog
from smart_token_manager.ui.dialogs.export_import_dialog import ExportImportDialog
from smart_token_manager.ui.dialogs.get_token_dialog import GetTokenDialog
from smart_token_manager.ui.dialogs.qr_dialog import QRDialog
from smart_token_manager.ui.styles.theme_manager import ThemeManager


class MainWindow(QMainWindow):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.config = MainWindowConfig()
        self.manager = TokenManager()
        self.records = []
        self.visible_records = []

        self.setWindowTitle(self.config.app_name)
        self.resize(900, 620)

        self.setup_application_icon()

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        self.main_layout = QVBoxLayout(central_widget)
        self.main_layout.setSpacing(8)
        self.main_layout.setContentsMargins(0, 0, 0, 0)

        self.menu_bar = QMenuBar()
        self.main_layout.setMenuBar(self.menu_bar)
        self.setup_menu_bar()

        self.setup_header()
        self.setup_toolbar()
        self.setup_search_panel()
        self.setup_table()
        self.setup_actions_panel()
        self.setup_info_panel()
        self.setup_status_bar()
        self.setup_table_context_menu()

        self.reload_records()
        self.center_window()

    def setup_application_icon(self):
        icon_path = Path(__file__).resolve().parent / "assets" / "icon.png"
        if icon_path.exists():
            self.setWindowIcon(QIcon(str(icon_path)))

    def setup_menu_bar(self):
        file_menu = self.menu_bar.addMenu("File")

        export_action = QAction("Export records...", self)
        export_action.setShortcut("Ctrl+E")
        export_action.triggered.connect(self.export_records)
        file_menu.addAction(export_action)

        import_action = QAction("Import records...", self)
        import_action.setShortcut("Ctrl+I")
        import_action.triggered.connect(self.import_records)
        file_menu.addAction(import_action)

        payload_action = QAction("Import payload...", self)
        payload_action.setShortcut("Ctrl+Shift+I")
        payload_action.triggered.connect(self.import_payload)
        file_menu.addAction(payload_action)

        file_menu.addSeparator()

        exit_action = QAction("Exit", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        records_menu = self.menu_bar.addMenu("Records")

        create_action = QAction("Create record", self)
        create_action.setShortcut("Ctrl+N")
        create_action.triggered.connect(self.add_record)
        records_menu.addAction(create_action)

        records_menu.addSeparator()

        get_action = QAction("Restore token", self)
        get_action.setShortcut("Ctrl+G")
        get_action.triggered.connect(self.restore_token_for_selected_row)
        records_menu.addAction(get_action)

        edit_action = QAction("Edit description", self)
        edit_action.setShortcut("Ctrl+Shift+E")
        edit_action.triggered.connect(self.edit_description_for_selected_row)
        records_menu.addAction(edit_action)

        qr_action = QAction("Show QR payload", self)
        qr_action.setShortcut("Ctrl+R")
        qr_action.triggered.connect(self.show_qr_for_selected_row)
        records_menu.addAction(qr_action)

        records_menu.addSeparator()

        delete_action = QAction("Delete record", self)
        delete_action.setShortcut("Del")
        delete_action.triggered.connect(self.delete_selected_row)
        records_menu.addAction(delete_action)

        refresh_action = QAction("Refresh", self)
        refresh_action.setShortcut("F5")
        refresh_action.triggered.connect(self.reload_records)
        records_menu.addAction(refresh_action)

        tools_menu = self.menu_bar.addMenu("Tools")

        desktop_entry_action = QAction("Create desktop shortcut...", self)
        desktop_entry_action.setShortcut("Ctrl+Alt+S")
        desktop_entry_action.triggered.connect(self.create_desktop_entry)
        tools_menu.addAction(desktop_entry_action)

        help_menu = self.menu_bar.addMenu("Help")

        help_action = QAction("Help", self)
        help_action.setShortcut("F1")
        help_action.triggered.connect(self.show_help)
        help_menu.addAction(help_action)

        shortcuts_action = QAction("Keyboard shortcuts", self)
        shortcuts_action.setShortcut("Ctrl+/")
        shortcuts_action.triggered.connect(self.show_keyboard_shortcuts)
        help_menu.addAction(shortcuts_action)

        help_menu.addSeparator()

        disclaimer_action = QAction("Disclaimer", self)
        disclaimer_action.setShortcut("Ctrl+D")
        disclaimer_action.triggered.connect(self.show_disclaimer)
        help_menu.addAction(disclaimer_action)

        license_action = QAction("License", self)
        license_action.setShortcut("Ctrl+L")
        license_action.triggered.connect(self.show_license)
        help_menu.addAction(license_action)

        help_menu.addSeparator()

        about_action = QAction("About", self)
        about_action.setShortcut("Ctrl+A")
        about_action.triggered.connect(self.show_about)
        help_menu.addAction(about_action)

    def create_desktop_entry(self):
        DesktopEntryDialog(self).exec_()

    def setup_header(self):
        header_panel = QWidget()
        header_panel.setStyleSheet(f"background-color: {ThemeManager.COLORS['bg_header']};")
        header_layout = QVBoxLayout(header_panel)
        header_layout.setContentsMargins(20, 15, 20, 15)

        title_label = QLabel(self.config.app_name)
        title_font = QFont()
        title_font.setPointSize(18)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setStyleSheet(f"color: {ThemeManager.COLORS['primary']};")
        header_layout.addWidget(title_label)

        subtitle_label = QLabel(
            "Tokens are not stored. Only the public key and the coordinates are kept."
        )
        subtitle_label.setWordWrap(True)
        subtitle_label.setStyleSheet(ThemeManager.get_label_style("muted"))
        header_layout.addWidget(subtitle_label)

        self.main_layout.addWidget(header_panel)

    def setup_toolbar(self):
        panel = QWidget()
        panel.setStyleSheet(f"background-color: {ThemeManager.COLORS['bg_panel']};")
        layout = QHBoxLayout(panel)
        layout.setContentsMargins(20, 10, 20, 10)

        self.btn_add = QPushButton("+ Add")
        self.btn_add.setMinimumHeight(38)
        self.btn_add.setMinimumWidth(100)
        self.btn_add.setStyleSheet(ThemeManager.get_button_style("primary"))
        self.btn_add.clicked.connect(self.add_record)
        layout.addWidget(self.btn_add)

        self.btn_import = QPushButton("Import")
        self.btn_import.setMinimumHeight(38)
        self.btn_import.setMinimumWidth(100)
        self.btn_import.setStyleSheet(ThemeManager.get_button_style("secondary"))
        self.btn_import.clicked.connect(self.import_records)
        layout.addWidget(self.btn_import)

        self.btn_payload = QPushButton("Import Payload")
        self.btn_payload.setMinimumHeight(38)
        self.btn_payload.setMinimumWidth(130)
        self.btn_payload.setStyleSheet(ThemeManager.get_button_style("secondary"))
        self.btn_payload.clicked.connect(self.import_payload)
        layout.addWidget(self.btn_payload)

        layout.addStretch()

        self.main_layout.addWidget(panel)

    def setup_search_panel(self):
        panel = QWidget()
        panel.setStyleSheet(f"background-color: {ThemeManager.COLORS['bg_panel']};")
        layout = QHBoxLayout(panel)
        layout.setContentsMargins(20, 0, 20, 10)

        search_label = QLabel("Search")
        search_label.setStyleSheet(ThemeManager.get_label_style("muted"))
        layout.addWidget(search_label)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Filter by description or public key")
        self.search_input.setMinimumHeight(30)
        self.search_input.setStyleSheet(ThemeManager.get_input_style())
        self.search_input.textChanged.connect(self.apply_filter)
        layout.addWidget(self.search_input, 1)

        QShortcut(QKeySequence("Ctrl+F"), self, activated=self.focus_search)

        self.btn_clear_search = QPushButton("Clear")
        self.btn_clear_search.setMinimumWidth(80)
        self.btn_clear_search.setMinimumHeight(30)
        self.btn_clear_search.setStyleSheet(ThemeManager.get_button_style("secondary"))
        self.btn_clear_search.clicked.connect(self.clear_search)
        layout.addWidget(self.btn_clear_search)

        self.main_layout.addWidget(panel)

    def setup_table(self):
        self.table_widget = QTableWidget()
        self.table_widget.setColumnCount(4)
        self.table_widget.setHorizontalHeaderLabels(
            ["Description", "Token length", "Public key", "Created"]
        )
        self.table_widget.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table_widget.setSelectionBehavior(QTableWidget.SelectRows)
        self.table_widget.setSelectionMode(QTableWidget.SingleSelection)
        self.table_widget.setAlternatingRowColors(False)
        self.table_widget.verticalHeader().setVisible(False)
        self.table_widget.setStyleSheet(ThemeManager.get_table_style())

        header = self.table_widget.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.Stretch)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)

        self.table_widget.doubleClicked.connect(self.restore_token_for_selected_row)

        self.main_layout.addWidget(self.table_widget, 1)

    def setup_actions_panel(self):
        panel = QWidget()
        panel.setStyleSheet(f"background-color: {ThemeManager.COLORS['bg_panel']};")
        layout = QHBoxLayout(panel)
        layout.setContentsMargins(20, 10, 20, 10)

        self.btn_get = QPushButton("Get")
        self.btn_get.setMinimumHeight(38)
        self.btn_get.setMinimumWidth(100)
        self.btn_get.setStyleSheet(ThemeManager.get_button_style("success"))
        self.btn_get.clicked.connect(self.restore_token_for_selected_row)
        layout.addWidget(self.btn_get)

        self.btn_edit = QPushButton("Edit")
        self.btn_edit.setMinimumHeight(38)
        self.btn_edit.setMinimumWidth(100)
        self.btn_edit.setStyleSheet(ThemeManager.get_button_style("warning"))
        self.btn_edit.clicked.connect(self.edit_description_for_selected_row)
        layout.addWidget(self.btn_edit)

        self.btn_delete = QPushButton("Delete")
        self.btn_delete.setMinimumHeight(38)
        self.btn_delete.setMinimumWidth(100)
        self.btn_delete.setStyleSheet(ThemeManager.get_button_style("danger"))
        self.btn_delete.clicked.connect(self.delete_selected_row)
        layout.addWidget(self.btn_delete)

        self.btn_qr = QPushButton("QR")
        self.btn_qr.setMinimumHeight(38)
        self.btn_qr.setMinimumWidth(100)
        self.btn_qr.setStyleSheet(ThemeManager.get_button_style("info"))
        self.btn_qr.clicked.connect(self.show_qr_for_selected_row)
        layout.addWidget(self.btn_qr)

        self.btn_export = QPushButton("Export")
        self.btn_export.setMinimumHeight(38)
        self.btn_export.setMinimumWidth(100)
        self.btn_export.setStyleSheet(ThemeManager.get_button_style("secondary"))
        self.btn_export.clicked.connect(self.export_records)
        layout.addWidget(self.btn_export)

        layout.addStretch()

        self.btn_exit = QPushButton("Exit")
        self.btn_exit.setMinimumHeight(38)
        self.btn_exit.setMinimumWidth(100)
        self.btn_exit.setStyleSheet(ThemeManager.get_button_style("secondary"))
        self.btn_exit.clicked.connect(self.close)
        layout.addWidget(self.btn_exit)

        self.main_layout.addWidget(panel)

    def setup_info_panel(self):
        panel = QWidget()
        panel.setStyleSheet(f"background-color: {ThemeManager.COLORS['bg_panel']};")
        layout = QHBoxLayout(panel)
        layout.setContentsMargins(20, 6, 20, 6)

        self.storage_label = QLabel("")
        self.storage_label.setWordWrap(True)
        self.storage_label.setStyleSheet(ThemeManager.get_label_style("muted"))
        layout.addWidget(self.storage_label, 1)

        self.count_label = QLabel("0 records")
        self.count_label.setStyleSheet(
            f"color: {ThemeManager.COLORS['primary']}; font-size: 12px; font-weight: bold;"
        )
        layout.addWidget(self.count_label)

        self.main_layout.addWidget(panel)

    def setup_status_bar(self):
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready")

    def setup_table_context_menu(self):
        self.table_widget.setContextMenuPolicy(Qt.CustomContextMenu)
        self.table_widget.customContextMenuRequested.connect(self.show_table_context_menu)

    def show_table_context_menu(self, position):
        item = self.table_widget.itemAt(position)
        if not item:
            return
        record = self.record_for_row(item.row())
        if record is None:
            return

        context_menu = QMenu(self)

        get_action = context_menu.addAction("Restore token")
        get_action.triggered.connect(lambda: self.restore_token(record.id))

        edit_action = context_menu.addAction("Edit description")
        edit_action.triggered.connect(lambda: self.edit_description(record.id))

        qr_action = context_menu.addAction("Show QR payload")
        qr_action.triggered.connect(lambda: self.show_qr(record.id))

        copy_action = context_menu.addAction("Copy public key")
        copy_action.triggered.connect(lambda: self.copy_public_key(record))

        context_menu.addSeparator()

        delete_action = context_menu.addAction("Delete record")
        delete_action.triggered.connect(lambda: self.delete_record(record.id))

        context_menu.exec_(self.table_widget.viewport().mapToGlobal(position))

    def center_window(self):
        frame = self.frameGeometry()
        center_point = QDesktopWidget().availableGeometry().center()
        frame.moveCenter(center_point)
        self.move(frame.topLeft())

    def record_for_row(self, row):
        if row < 0 or row >= len(self.visible_records):
            return None
        return self.visible_records[row]

    def selected_record(self):
        return self.record_for_row(self.table_widget.currentRow())

    def reload_records(self):
        self.records = self.manager.sorted_records()
        self.apply_filter()

    def apply_filter(self):
        search_text = self.search_input.text().strip().lower()
        filtered = self.records
        if search_text:
            filtered = [
                record
                for record in self.records
                if search_text in record.description.lower()
                or search_text in record.public_key.lower()
            ]

        self.table_widget.setRowCount(0)
        self.table_widget.setRowCount(len(filtered))

        for row, record in enumerate(filtered):
            description_item = QTableWidgetItem(record.description)
            self.table_widget.setItem(row, 0, description_item)

            length_item = QTableWidgetItem(str(record.token_length))
            length_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table_widget.setItem(row, 1, length_item)

            key_item = QTableWidgetItem(record.public_key_short)
            key_item.setToolTip(record.public_key)
            self.table_widget.setItem(row, 2, key_item)

            created_item = QTableWidgetItem(self.format_timestamp(record.created_at))
            self.table_widget.setItem(row, 3, created_item)

        self.visible_records = filtered
        total = self.manager.count
        if search_text:
            self.count_label.setText(f"{len(filtered)} of {total} records")
        else:
            self.count_label.setText(f"{total} records")
        self.storage_label.setText(f"Storage: {self.manager.file_path}")

    @staticmethod
    def format_timestamp(value):
        try:
            moment = datetime.fromisoformat(value)
        except ValueError:
            return value
        return moment.strftime("%Y-%m-%d %H:%M")

    def clear_search(self):
        self.search_input.clear()
        self.search_input.setFocus()

    def focus_search(self):
        self.search_input.setFocus()
        self.search_input.selectAll()

    def add_record(self):
        dialog = AddTokenDialog(self)
        if dialog.exec_() != QDialog.Accepted:
            return
        description, token, secret = dialog.get_inputs()
        if not description or not token or not secret:
            QMessageBox.warning(
                self, "Missing Information", "Description, token and secret phrase are required."
            )
            return

        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            record = TokenMaster.create_record(description, token, secret)
        except SmartTokenError as error:
            QApplication.restoreOverrideCursor()
            QMessageBox.critical(self, "Error", f"Cannot create the record:\n{error}")
            return
        finally:
            QApplication.restoreOverrideCursor()

        duplicate = self.manager.find_duplicate(record.public_key, record.coordinates)
        if duplicate is not None:
            QMessageBox.warning(
                self,
                "Duplicate Record",
                f"A record with identical coordinates already exists:\n\n"
                f'"{duplicate.description}"\n\n'
                "The same secret phrase and the same token produce the same record.",
            )
            return

        try:
            self.manager.add(record)
        except SmartTokenError as error:
            QMessageBox.critical(self, "Error", f"Cannot store the record:\n{error}")
            return

        self.reload_records()
        self.show_status_message(f'Record "{record.description}" created', 3000)
        QMessageBox.information(
            self,
            "Record Created",
            f'Record "{record.description}" created.\n\n'
            f"Token length: {record.token_length} characters\n"
            f"Coordinates: {record.token_length} values\n"
            f"Public key: {record.public_key_short}\n\n"
            "The token itself was not stored.",
        )

    def restore_token_for_selected_row(self):
        record = self.selected_record()
        if record is None:
            self.show_status_message("No record selected", 2000)
            return
        self.restore_token(record.id)

    def restore_token(self, record_id):
        record = self.manager.get(record_id)
        if record is None:
            QMessageBox.warning(self, "Not Found", "The record no longer exists.")
            self.reload_records()
            return

        dialog = GetTokenDialog(self, record.description, record.token_length)
        if dialog.exec_() != QDialog.Accepted:
            return
        secret = dialog.get_secret()
        if not secret:
            return

        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            token = TokenMaster.restore_token(record, secret)
        except SmartTokenError as error:
            QApplication.restoreOverrideCursor()
            self.show_status_message("Token cannot be restored", 3000)
            QMessageBox.warning(self, "Restore Failed", str(error))
            return
        finally:
            QApplication.restoreOverrideCursor()

        self.show_status_message(f'Token restored for "{record.description}"', 3000)
        TokenDisplayDialog(self, record.description, token).exec_()

    def edit_description_for_selected_row(self):
        record = self.selected_record()
        if record is None:
            self.show_status_message("No record selected", 2000)
            return
        self.edit_description(record.id)

    def edit_description(self, record_id):
        record = self.manager.get(record_id)
        if record is None:
            QMessageBox.warning(self, "Not Found", "The record no longer exists.")
            self.reload_records()
            return

        dialog = EditDescriptionDialog(self, record)
        if dialog.exec_() != QDialog.Accepted:
            return

        try:
            changed = self.manager.update_description(record_id, dialog.get_description())
        except SmartTokenError as error:
            QMessageBox.critical(self, "Error", f"Cannot update the description:\n{error}")
            return

        if not changed:
            self.show_status_message("Description is unchanged", 2000)
            return

        self.reload_records()
        self.show_status_message("Description updated", 3000)

    def delete_selected_row(self):
        record = self.selected_record()
        if record is None:
            self.show_status_message("No record selected", 2000)
            return
        self.delete_record(record.id)

    def delete_record(self, record_id):
        record = self.manager.get(record_id)
        if record is None:
            QMessageBox.warning(self, "Not Found", "The record no longer exists.")
            self.reload_records()
            return

        dialog = QDialog(self)
        dialog.setWindowTitle("Confirm Deletion")
        dialog.setMinimumWidth(480)
        dialog.setModal(True)
        dialog.setStyleSheet(f"QDialog {{ background-color: {ThemeManager.COLORS['bg_dark']}; }}")

        layout = QVBoxLayout(dialog)
        layout.setSpacing(12)

        title = QLabel("Delete Token Record")
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet(f"color: {ThemeManager.COLORS['danger']};")
        layout.addWidget(title)

        info = QLabel(
            "Only the metadata is deleted. The token stays restorable as long as "
            "you remember the secret phrase and keep the record data."
        )
        info.setWordWrap(True)
        info.setStyleSheet(ThemeManager.get_label_style("muted"))
        layout.addWidget(info)

        description_group = QGroupBox("Record")
        description_layout = QVBoxLayout()

        description_text = QTextEdit()
        description_text.setPlainText(record.description)
        description_text.setReadOnly(True)
        description_text.setFixedHeight(40)
        description_text.setStyleSheet(ThemeManager.get_mono_style())
        description_layout.addWidget(description_text)

        details = QLabel(
            f"Token length: {record.token_length} characters<br>"
            f"Public key: {record.public_key_short}"
        )
        details.setTextFormat(Qt.TextFormat.RichText)
        details.setStyleSheet(ThemeManager.get_label_style("muted"))
        description_layout.addWidget(details)

        description_group.setLayout(description_layout)
        layout.addWidget(description_group)

        question = QLabel("<b>Delete this record permanently?</b>")
        question.setWordWrap(True)
        question.setAlignment(Qt.AlignmentFlag.AlignCenter)
        question.setStyleSheet(f"color: {ThemeManager.COLORS['warning']}; padding: 8px;")
        layout.addWidget(question)

        button_layout = QHBoxLayout()
        cancel_button = QPushButton("Cancel")
        cancel_button.setMinimumHeight(34)
        cancel_button.setStyleSheet(ThemeManager.get_button_style("secondary"))
        cancel_button.clicked.connect(dialog.reject)
        button_layout.addWidget(cancel_button)

        delete_button = QPushButton("Delete")
        delete_button.setMinimumHeight(34)
        delete_button.setStyleSheet(ThemeManager.get_button_style("danger"))
        delete_button.clicked.connect(dialog.accept)
        button_layout.addWidget(delete_button)

        layout.addLayout(button_layout)

        self.center_dialog(dialog)
        if dialog.exec_() != QDialog.Accepted:
            return

        try:
            self.manager.delete(record_id)
        except SmartTokenError as error:
            QMessageBox.critical(self, "Error", f"Cannot delete the record:\n{error}")
            return

        self.reload_records()
        self.show_status_message(f'Record "{record.description}" deleted', 3000)

    def show_qr_for_selected_row(self):
        record = self.selected_record()
        if record is None:
            self.show_status_message("No record selected", 2000)
            return
        self.show_qr(record.id)

    def show_qr(self, record_id):
        record = self.manager.get(record_id)
        if record is None:
            QMessageBox.warning(self, "Not Found", "The record no longer exists.")
            return
        QRDialog(self, record).exec_()

    def copy_public_key(self, record):
        QApplication.clipboard().setText(record.public_key)
        self.show_status_message("Public key copied to clipboard", 2000)

    def export_records(self):
        dialog = ExportImportDialog(self, mode="export", manager=self.manager)
        if dialog.exec_() == QDialog.Accepted:
            self.show_status_message("Records exported", 3000)

    def import_records(self):
        dialog = ExportImportDialog(self, mode="import", manager=self.manager)
        if dialog.exec_() == QDialog.Accepted:
            self.reload_records()
            self.show_status_message(f"Records imported, total: {self.manager.count}", 3000)

    def import_payload(self):
        text, accepted = QInputDialog.getMultiLineText(
            self,
            "Import Payload",
            "Paste the payload exported from another device:",
            "",
        )
        if not accepted or not text.strip():
            return
        try:
            record = TokenPayload.decode(text)
        except SmartTokenError as error:
            QMessageBox.critical(self, "Invalid Payload", str(error))
            return

        if self.manager.get(record.id) is not None:
            QMessageBox.information(
                self, "Already Present", "A record with this identifier already exists."
            )
            return

        duplicate = self.manager.find_duplicate(record.public_key, record.coordinates)
        if duplicate is not None:
            QMessageBox.information(
                self,
                "Already Present",
                f'A record with identical coordinates already exists:\n\n"{duplicate.description}"',
            )
            return

        try:
            self.manager.add(record)
        except SmartTokenError as error:
            QMessageBox.critical(self, "Error", f"Cannot store the record:\n{error}")
            return

        self.reload_records()
        self.show_status_message(f'Record "{record.description}" imported', 3000)

    def show_help(self):
        self.show_text_dialog(
            "Help",
            "Smart Token Manager Help",
            self.config.help_text,
            rich_text=True,
            accept_text="Ok",
        )

    def show_disclaimer(self):
        self.show_text_dialog(
            "Disclaimer",
            "LEGAL DISCLAIMER",
            self.config.disclaimer_text,
            rich_text=False,
            accept_text="Agree",
        )

    def show_license(self):
        self.show_text_dialog(
            "License",
            "BSD 3-CLAUSE LICENSE",
            self.config.license_text,
            rich_text=False,
            accept_text="Agree",
        )

    def show_keyboard_shortcuts(self):
        self.show_text_dialog(
            "Keyboard Shortcuts",
            "KEYBOARD SHORTCUTS",
            self.config.short_cuts_text,
            rich_text=False,
            accept_text="Ok",
        )

    def show_text_dialog(self, title, heading, text, rich_text, accept_text):
        dialog = QDialog(self)
        dialog.setWindowTitle(title)
        dialog.setMinimumWidth(680)
        dialog.setMinimumHeight(520)
        dialog.setModal(True)
        dialog.setStyleSheet(f"QDialog {{ background-color: {ThemeManager.COLORS['bg_dark']}; }}")

        layout = QVBoxLayout(dialog)

        title_label = QLabel(f"<h2 style='color: {ThemeManager.COLORS['primary']};'>{heading}</h2>")
        title_label.setTextFormat(Qt.TextFormat.RichText)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.NoFrame)
        scroll_area.setStyleSheet(ThemeManager.get_scroll_area_style())

        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)

        text_label = QLabel(text)
        text_label.setTextFormat(
            Qt.TextFormat.RichText if rich_text else Qt.TextFormat.PlainText
        )
        text_label.setWordWrap(True)
        text_label.setOpenExternalLinks(rich_text)
        text_label.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextBrowserInteraction
            if rich_text
            else Qt.TextInteractionFlag.TextSelectableByMouse
        )
        if rich_text:
            text_label.setStyleSheet(
                f"background-color: {ThemeManager.COLORS['bg_medium']}; padding: 15px; border-radius: 5px;"
            )
        else:
            text_label.setStyleSheet(
                f"background-color: {ThemeManager.COLORS['bg_medium']}; "
                f"color: {ThemeManager.COLORS['text_normal']}; padding: 15px; "
                "font-family: monospace; font-size: 10pt;"
            )
        content_layout.addWidget(text_label)
        scroll_area.setWidget(content_widget)
        layout.addWidget(scroll_area)

        button_layout = QHBoxLayout()
        button_layout.addStretch()
        ok_button = QPushButton(accept_text)
        ok_button.setMinimumWidth(110)
        ok_button.setMinimumHeight(34)
        ok_button.setStyleSheet(ThemeManager.get_button_style("primary"))
        ok_button.clicked.connect(dialog.accept)
        button_layout.addWidget(ok_button)
        button_layout.addStretch()
        layout.addLayout(button_layout)

        self.center_dialog(dialog)
        dialog.exec_()

    def show_about(self):
        dialog = QDialog(self)
        dialog.setWindowTitle(f"About {self.config.app_name}")
        dialog.setMinimumWidth(720)
        dialog.setMinimumHeight(560)
        dialog.setModal(True)
        dialog.setStyleSheet(f"QDialog {{ background-color: {ThemeManager.COLORS['bg_dark']}; }}")

        layout = QVBoxLayout(dialog)
        layout.setSpacing(10)

        title_label = QLabel(
            f"<h1 style='color: {ThemeManager.COLORS['primary']}; margin: 0;'>"
            f"{self.config.app_name}</h1>"
        )
        title_label.setTextFormat(Qt.TextFormat.RichText)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)

        version_label = QLabel(f"<b>Version {self.config.version}</b>")
        version_label.setTextFormat(Qt.TextFormat.RichText)
        version_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(version_label)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.NoFrame)
        scroll_area.setMinimumHeight(320)
        scroll_area.setStyleSheet(ThemeManager.get_scroll_area_style())

        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setSpacing(12)

        description_label = QLabel(self.config.description)
        description_label.setWordWrap(True)
        description_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        description_label.setStyleSheet(ThemeManager.get_label_style("muted"))
        content_layout.addWidget(description_label)

        info_frame = QFrame()
        info_frame.setStyleSheet(
            f"QFrame {{ background-color: {ThemeManager.COLORS['bg_medium']}; border-radius: 8px; padding: 10px; }}"
        )
        info_layout = QVBoxLayout(info_frame)

        summary_label = QLabel(
            "<b>STORAGE MODEL</b><br>"
            "Public key: verification of the secret phrase<br>"
            "Token length: number of coordinates<br>"
            "Coordinates: one rank per token character<br>"
            "Token and secret phrase: never stored"
        )
        summary_label.setWordWrap(True)
        summary_label.setStyleSheet(ThemeManager.get_label_style("muted"))
        info_layout.addWidget(summary_label)

        foundation_label = QLabel(
            "<b>TECHNICAL FOUNDATION</b><br>"
            "SHA-256 chaining for key derivation<br>"
            "Private key: 15 to 30 iterations, dynamic per secret<br>"
            "Public key: 45 to 60 iterations, dynamic per secret<br>"
            "Character set: 95 printable ASCII characters including space"
        )
        foundation_label.setWordWrap(True)
        foundation_label.setStyleSheet(ThemeManager.get_label_style("muted"))
        info_layout.addWidget(foundation_label)

        content_layout.addWidget(info_frame)

        links_frame = QFrame()
        links_frame.setStyleSheet(
            f"QFrame {{ background-color: {ThemeManager.COLORS['bg_panel']}; border-radius: 8px; padding: 10px; }}"
        )
        links_layout = QHBoxLayout(links_frame)

        github_button = QPushButton("GitHub")
        github_button.setStyleSheet(ThemeManager.get_button_style("primary"))
        github_button.clicked.connect(
            lambda: QDesktopServices.openUrl(QUrl(self.config.project_url))
        )
        links_layout.addWidget(github_button)

        issues_button = QPushButton("Report Issue")
        issues_button.setStyleSheet(ThemeManager.get_button_style("secondary"))
        issues_button.clicked.connect(
            lambda: QDesktopServices.openUrl(QUrl(f"{self.config.project_url}/issues"))
        )
        links_layout.addWidget(issues_button)

        license_button = QPushButton("License")
        license_button.setStyleSheet(ThemeManager.get_button_style("success"))
        license_button.clicked.connect(self.show_license)
        links_layout.addWidget(license_button)

        disclaimer_button = QPushButton("Disclaimer")
        disclaimer_button.setStyleSheet(ThemeManager.get_button_style("warning"))
        disclaimer_button.clicked.connect(self.show_disclaimer)
        links_layout.addWidget(disclaimer_button)

        content_layout.addWidget(links_frame)

        copyright_label = QLabel(self.config.copyright)
        copyright_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        copyright_label.setStyleSheet(ThemeManager.get_label_style("muted"))
        content_layout.addWidget(copyright_label)

        scroll_area.setWidget(content_widget)
        layout.addWidget(scroll_area)

        button_layout = QHBoxLayout()
        button_layout.addStretch()
        close_button = QPushButton("Close")
        close_button.setMinimumWidth(110)
        close_button.setMinimumHeight(34)
        close_button.setStyleSheet(ThemeManager.get_button_style("primary"))
        close_button.clicked.connect(dialog.accept)
        button_layout.addWidget(close_button)
        button_layout.addStretch()
        layout.addLayout(button_layout)

        self.center_dialog(dialog)
        dialog.exec_()

    def center_dialog(self, dialog):
        dialog.adjustSize()
        x = self.x() + (self.width() - dialog.width()) // 2
        y = self.y() + (self.height() - dialog.height()) // 2
        dialog.move(max(x, 0), max(y, 0))

    def show_status_message(self, message, duration=3000):
        self.status_bar.showMessage(message, duration)

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key_Return, Qt.Key_Enter) and self.table_widget.hasFocus():
            self.restore_token_for_selected_row()
            event.accept()
            return
        super().keyPressEvent(event)

    def closeEvent(self, event):
        if self.manager.count > 0:
            reply = QMessageBox.question(
                self,
                "Exit",
                "Are you sure you want to exit?",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No,
            )
            if reply != QMessageBox.Yes:
                event.ignore()
                return
        event.accept()
