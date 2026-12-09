# Smart Token Manager
# Copyright (c) 2026, Alexander Suvorov. All rights reserved.
# https://github.com/smartlegionlab/smart-token-manager
# Licensed under the BSD 3-Clause License. See LICENSE.
#
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QDialog,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
)

from smart_token_manager.models.token_record import TokenRecord
from smart_token_manager.ui.styles.theme_manager import ThemeManager


class EditDescriptionDialog(QDialog):
    def __init__(self, parent=None, record=None):
        super().__init__(parent)
        self.setWindowTitle("Edit Description")
        self.setMinimumWidth(520)
        self.record = record
        self.max_length = TokenRecord.MAX_DESCRIPTION_LENGTH
        self.original = record.description

        self.setStyleSheet(ThemeManager.get_input_style() + ThemeManager.get_groupbox_style())

        self.layout = QVBoxLayout(self)
        self.layout.setSpacing(10)

        header = QLabel("<h3>Edit Description</h3>")
        header.setTextFormat(Qt.TextFormat.RichText)
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.layout.addWidget(header)

        info_group = QGroupBox("Record")
        info_layout = QVBoxLayout()

        details = QLabel(
            f"Token length: {record.token_length} characters<br>"
            f"Public key: {record.public_key_short}"
        )
        details.setTextFormat(Qt.TextFormat.RichText)
        details.setStyleSheet(ThemeManager.get_label_style("muted"))
        info_layout.addWidget(details)

        info_group.setLayout(info_layout)
        self.layout.addWidget(info_group)

        description_group = QGroupBox("Description")
        description_layout = QVBoxLayout()

        self.description_input = QLineEdit(self)
        self.description_input.setText(record.description)
        self.description_input.setPlaceholderText(
            f"Enter description, up to {self.max_length} characters"
        )
        self.description_input.textChanged.connect(self.on_description_changed)
        description_layout.addWidget(self.description_input)

        self.counter_label = QLabel("")
        self.counter_label.setAlignment(Qt.AlignmentFlag.AlignRight)
        description_layout.addWidget(self.counter_label)

        self.warning_label = QLabel("")
        self.warning_label.setWordWrap(True)
        self.warning_label.setStyleSheet(ThemeManager.get_label_style("warning"))
        description_layout.addWidget(self.warning_label)

        description_group.setLayout(description_layout)
        self.layout.addWidget(description_group)

        note = QLabel(
            "Only the description changes. The coordinates, the public key and the creation time "
            "stay the same, so the token is still restored the same way."
        )
        note.setWordWrap(True)
        note.setStyleSheet(ThemeManager.get_label_style("muted"))
        self.layout.addWidget(note)

        button_layout = QHBoxLayout()

        self.cancel_button = QPushButton("Cancel", self)
        self.cancel_button.setStyleSheet(ThemeManager.get_button_style("secondary"))
        self.cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(self.cancel_button)

        self.save_button = QPushButton("Save", self)
        self.save_button.setDefault(True)
        self.save_button.setStyleSheet(ThemeManager.get_button_style("primary"))
        self.save_button.clicked.connect(self.accept)
        button_layout.addWidget(self.save_button)

        self.layout.addLayout(button_layout)

        self.update_state()

    def on_description_changed(self):
        text = self.description_input.text()
        if len(text) > self.max_length:
            cursor = self.description_input.cursorPosition()
            self.description_input.setText(text[: self.max_length])
            self.description_input.setCursorPosition(min(cursor, self.max_length))
        self.update_state()

    def validate(self):
        text = self.description_input.text().strip()
        if not text:
            self.warning_label.setText("Description must not be empty")
            return False
        if any(ord(char) < 32 or ord(char) == 127 for char in text):
            self.warning_label.setText("Description must not contain control characters")
            return False
        self.warning_label.setText("")
        return True

    def update_state(self):
        value = len(self.description_input.text())
        remaining = self.max_length - value
        if remaining < 20:
            self.counter_label.setText(f"{value}/{self.max_length}, {remaining} left")
            self.counter_label.setStyleSheet(ThemeManager.get_label_style("warning"))
        else:
            self.counter_label.setText(f"{value}/{self.max_length}")
            self.counter_label.setStyleSheet(ThemeManager.get_label_style("muted"))

        valid = self.validate()
        changed = self.description_input.text().strip() != self.original
        self.save_button.setEnabled(valid and changed)

    def get_description(self):
        return self.description_input.text().strip()

    def showEvent(self, event):
        self.description_input.setFocus()
        self.description_input.selectAll()
        super().showEvent(event)
