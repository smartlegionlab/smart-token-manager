# Smart Token Manager
# Copyright (c) 2026, Alexander Suvorov. All rights reserved.
# https://github.com/smartlegionlab/smart-token-manager
# Licensed under the BSD 3-Clause License. See LICENSE.
#
import json
from datetime import datetime
from pathlib import Path

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QButtonGroup,
    QCheckBox,
    QDialog,
    QFileDialog,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QRadioButton,
    QVBoxLayout,
)

from smart_token_manager.core.configs.export_import_dialog_config import ExportImportDialogConfig
from smart_token_manager.core.errors import StorageError
from smart_token_manager.ui.styles.theme_manager import ThemeManager


class ExportImportDialog(QDialog):
    def __init__(self, parent=None, mode="export", manager=None):
        super().__init__(parent)
        self.mode = mode
        self.manager = manager
        self.config = ExportImportDialogConfig()
        self.selected_file = None

        title = "Export Records" if mode == "export" else "Import Records"
        self.setWindowTitle(title)
        self.setMinimumWidth(520)

        self.setStyleSheet(ThemeManager.get_input_style())

        self.layout = QVBoxLayout(self)
        self.layout.setSpacing(12)

        instruction = QLabel(self.config.export_text if mode == "export" else self.config.import_text)
        instruction.setWordWrap(True)
        instruction.setStyleSheet(ThemeManager.get_label_style("muted"))
        self.layout.addWidget(instruction)

        if mode == "export":
            self._setup_export_options()

        file_group = QGroupBox("File")
        file_layout = QVBoxLayout()

        file_select_layout = QHBoxLayout()
        self.file_path_label = QLabel("No file selected")
        self.file_path_label.setWordWrap(True)
        self.file_path_label.setStyleSheet(ThemeManager.get_label_style("muted"))
        file_select_layout.addWidget(self.file_path_label, 1)

        self.browse_button = QPushButton("Browse...")
        self.browse_button.setStyleSheet(ThemeManager.get_button_style("secondary"))
        self.browse_button.clicked.connect(self.browse_file)
        file_select_layout.addWidget(self.browse_button)

        file_layout.addLayout(file_select_layout)
        file_group.setLayout(file_layout)
        self.layout.addWidget(file_group)

        if mode == "import":
            warning = QLabel(
                "Import merges records into the current storage. "
                "Records with an existing identifier or identical coordinates are skipped."
            )
            warning.setWordWrap(True)
            warning.setStyleSheet(
                f"color: {ThemeManager.COLORS['warning']}; "
                f"background-color: {ThemeManager.COLORS['error_bg']}; padding: 8px; border-radius: 4px;"
            )
            self.layout.addWidget(warning)

        button_layout = QHBoxLayout()

        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.setStyleSheet(ThemeManager.get_button_style("secondary"))
        self.cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(self.cancel_button)

        self.action_button = QPushButton("Export" if mode == "export" else "Import")
        self.action_button.setDefault(True)
        self.action_button.setEnabled(False)
        self.action_button.setStyleSheet(
            ThemeManager.get_button_style("primary" if mode == "export" else "warning")
        )
        self.action_button.clicked.connect(self.execute)
        button_layout.addWidget(self.action_button)

        self.layout.addLayout(button_layout)

    def _setup_export_options(self):
        options_group = QGroupBox("Export Options")
        options_layout = QVBoxLayout()

        format_layout = QHBoxLayout()
        format_layout.addWidget(QLabel("Format:"))

        self.format_group = QButtonGroup(self)
        self.format_json = QRadioButton("JSON (readable)")
        self.format_json.setChecked(True)
        self.format_minified = QRadioButton("JSON (minified)")
        self.format_group.addButton(self.format_json)
        self.format_group.addButton(self.format_minified)

        format_layout.addWidget(self.format_json)
        format_layout.addWidget(self.format_minified)
        format_layout.addStretch()
        options_layout.addLayout(format_layout)

        self.include_metadata = QCheckBox("Include export metadata")
        self.include_metadata.setChecked(True)
        options_layout.addWidget(self.include_metadata)

        options_group.setLayout(options_layout)
        self.layout.addWidget(options_group)

    def browse_file(self):
        if self.mode == "export":
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            default_filename = f"tokens_export_{timestamp}.json"
            file_path, _ = QFileDialog.getSaveFileName(
                self,
                "Export Records",
                str(Path.home() / default_filename),
                "JSON Files (*.json);;All Files (*)",
            )
        else:
            file_path, _ = QFileDialog.getOpenFileName(
                self,
                "Import Records",
                str(Path.home()),
                "JSON Files (*.json);;All Files (*)",
            )

        if file_path:
            self.selected_file = file_path
            self.file_path_label.setText(file_path)
            self.file_path_label.setStyleSheet(f"color: {ThemeManager.COLORS['primary']};")
            self.action_button.setEnabled(True)

    def execute(self):
        if not self.selected_file:
            return
        if self.mode == "export":
            self.export_records()
        else:
            self.import_records()

    def export_records(self):
        try:
            metadata = {}
            if self.include_metadata.isChecked():
                metadata = {
                    "exported_at": datetime.now().isoformat(timespec="seconds"),
                    "app_name": self.config.app_long_name,
                    "app_version": self.config.version,
                    "format_version": self.manager.FORMAT_VERSION,
                    "count": self.manager.count,
                }
            payload = self.manager.export_data(metadata)
            indent = 2 if self.format_json.isChecked() else None
            separators = (",", ":") if self.format_minified.isChecked() else None
            with open(self.selected_file, "w", encoding="utf-8") as stream:
                json.dump(payload, stream, indent=indent, separators=separators, ensure_ascii=False)
        except OSError as error:
            QMessageBox.critical(self, "Export Failed", f"Cannot write the file:\n{error}")
            return
        except (TypeError, ValueError) as error:
            QMessageBox.critical(self, "Export Failed", f"Cannot encode the data:\n{error}")
            return

        QMessageBox.information(
            self,
            "Export Successful",
            f"Exported {self.manager.count} records to:\n{self.selected_file}",
        )
        self.accept()

    def import_records(self):
        try:
            with open(self.selected_file, "r", encoding="utf-8") as stream:
                data = json.load(stream)
        except OSError as error:
            QMessageBox.critical(self, "Import Failed", f"Cannot read the file:\n{error}")
            return
        except json.JSONDecodeError:
            QMessageBox.critical(self, "Import Failed", "Invalid JSON file format.")
            return

        try:
            added, skipped = self.manager.import_data(data)
        except StorageError as error:
            QMessageBox.critical(self, "Import Failed", f"Failed to import records:\n{error}")
            return

        message = f"Import completed:\nAdded: {added}\nSkipped: {skipped}"
        if added:
            message += "\n\nThe record list is refreshed automatically."
        QMessageBox.information(self, "Import Successful", message)
        self.accept()
