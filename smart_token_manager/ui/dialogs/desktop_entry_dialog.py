# Smart Token Manager
# Copyright (c) 2026, Alexander Suvorov. All rights reserved.
# https://github.com/smartlegionlab/smart-token-manager
# Licensed under the BSD 3-Clause License. See LICENSE.
#
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QCheckBox,
    QDialog,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
)

from smart_token_manager.core.configs.desktop_entry_config import DesktopEntryDialogConfig
from smart_token_manager.managers.desktop_entry import DesktopEntryService
from smart_token_manager.ui.styles.theme_manager import ThemeManager


class DesktopEntryDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.config = DesktopEntryDialogConfig()
        self.service = DesktopEntryService(self.config)

        self.setWindowTitle("Desktop Shortcut")
        self.setMinimumWidth(560)
        self.setModal(True)
        self.setStyleSheet(ThemeManager.get_input_style() + ThemeManager.get_groupbox_style())

        self.layout = QVBoxLayout(self)
        self.layout.setSpacing(12)

        header = QLabel("<h3>Create Launcher</h3>")
        header.setTextFormat(Qt.TextFormat.RichText)
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.layout.addWidget(header)

        info = QLabel(
            "Creates a .desktop launcher for Smart Token Manager. "
            "Token records are not copied or modified."
        )
        info.setWordWrap(True)
        info.setStyleSheet(ThemeManager.get_label_style("muted"))
        self.layout.addWidget(info)

        targets_group = QGroupBox("Targets")
        targets_layout = QVBoxLayout()

        self.menu_checkbox = QCheckBox(f"Application menu: {self.config.menu_entry_path}")
        self.menu_checkbox.setChecked(True)
        targets_layout.addWidget(self.menu_checkbox)

        self.desktop_checkbox = QCheckBox(f"Desktop: {self.config.desktop_entry_path}")
        self.desktop_checkbox.setChecked(False)
        targets_layout.addWidget(self.desktop_checkbox)

        targets_group.setLayout(targets_layout)
        self.layout.addWidget(targets_group)

        command_group = QGroupBox("Launcher command")
        command_layout = QVBoxLayout()
        command_label = QLabel(self.service.launcher_path())
        command_label.setWordWrap(True)
        command_label.setStyleSheet(ThemeManager.get_mono_style())
        command_layout.addWidget(command_label)
        command_group.setLayout(command_layout)
        self.layout.addWidget(command_group)

        self.remove_checkbox = QCheckBox("Remove an existing launcher instead")
        self.remove_checkbox.toggled.connect(self._on_remove_toggled)
        self.layout.addWidget(self.remove_checkbox)

        button_layout = QHBoxLayout()

        cancel_button = QPushButton("Cancel")
        cancel_button.setStyleSheet(ThemeManager.get_button_style("secondary"))
        cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(cancel_button)

        self.action_button = QPushButton("Create")
        self.action_button.setDefault(True)
        self.action_button.setStyleSheet(ThemeManager.get_button_style("primary"))
        self.action_button.clicked.connect(self.execute)
        button_layout.addWidget(self.action_button)

        self.layout.addLayout(button_layout)

    def _on_remove_toggled(self, checked):
        self.action_button.setText("Remove" if checked else "Create")
        self.action_button.setStyleSheet(
            ThemeManager.get_button_style("danger" if checked else "primary")
        )

    def selected_targets(self):
        targets = []
        if self.menu_checkbox.isChecked():
            targets.append(self.config.menu_entry_path)
        if self.desktop_checkbox.isChecked():
            targets.append(self.config.desktop_entry_path)
        return targets

    def execute(self):
        targets = self.selected_targets()
        if not targets:
            QMessageBox.warning(self, "No Target", "Select at least one target.")
            return

        if self.remove_checkbox.isChecked():
            removed = [target for target in targets if self.service.remove_entry(target)]
            if removed:
                QMessageBox.information(self, "Removed", "Removed:\n" + "\n".join(removed))
                self.accept()
            else:
                QMessageBox.information(self, "Not Found", "No launcher created by this application was found.")
            return

        if not self.service.is_supported():
            QMessageBox.warning(
                self,
                "Unsupported Session",
                "Desktop launchers are supported on Linux desktops only.",
            )
            return

        try:
            written = self.service.write_entry(targets)
        except OSError as error:
            QMessageBox.critical(self, "Failed", f"Cannot write the launcher:\n{error}")
            return

        message = "Created:\n" + "\n".join(written)
        if self.desktop_checkbox.isChecked():
            message += (
                "\n\nIf the desktop shows the file as untrusted, open its context menu "
                "and choose Allow Launching once."
            )
        QMessageBox.information(self, "Launcher Created", message)
        self.accept()
