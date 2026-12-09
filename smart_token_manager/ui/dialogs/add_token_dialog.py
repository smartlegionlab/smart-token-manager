# Smart Token Manager
# Copyright (c) 2026, Alexander Suvorov. All rights reserved.
# https://github.com/smartlegionlab/smart-token-manager
# Licensed under the BSD 3-Clause License. See LICENSE.
#
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QApplication,
    QDialog,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
)

from smart_token_manager.core.alphabet import TokenAlphabet
from smart_token_manager.core.keygen import KeyDerivation
from smart_token_manager.models.token_record import TokenRecord
from smart_token_manager.ui.styles.theme_manager import ThemeManager


class AddTokenDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Create Token Record")
        self.setMinimumWidth(580)
        self.max_description_length = TokenRecord.MAX_DESCRIPTION_LENGTH
        self.max_token_length = TokenAlphabet.MAX_TOKEN_LENGTH
        self.min_secret_length = KeyDerivation.MIN_SECRET_LENGTH

        self.setStyleSheet(ThemeManager.get_input_style() + ThemeManager.get_groupbox_style())

        self.layout = QVBoxLayout(self)
        self.layout.setSpacing(10)

        self._build_description_group()
        self._build_token_group()
        self._build_secret_group()
        self._build_buttons()

        self.update_counters()
        self.check_inputs()

    def _build_description_group(self):
        group = QGroupBox("Description")
        group_layout = QVBoxLayout()

        self.description_label = QLabel("Human readable name of the record:")
        group_layout.addWidget(self.description_label)

        self.description_input = QLineEdit(self)
        self.description_input.setPlaceholderText(
            f"Enter description, up to {self.max_description_length} characters"
        )
        self.description_input.textChanged.connect(self.on_description_changed)
        group_layout.addWidget(self.description_input)

        self.description_counter = QLabel("")
        self.description_counter.setAlignment(Qt.AlignmentFlag.AlignRight)
        group_layout.addWidget(self.description_counter)

        self.description_warning = QLabel("")
        self.description_warning.setWordWrap(True)
        self.description_warning.setStyleSheet(ThemeManager.get_label_style("warning"))
        group_layout.addWidget(self.description_warning)

        group.setLayout(group_layout)
        self.layout.addWidget(group)

    def _build_token_group(self):
        group = QGroupBox("Token")
        group_layout = QVBoxLayout()

        self.token_label = QLabel("Token to protect:")
        group_layout.addWidget(self.token_label)

        self.token_input = QPlainTextEdit(self)
        self.token_input.setPlaceholderText("Paste or type the token")
        self.token_input.setMinimumHeight(80)
        self.token_input.setMaximumHeight(110)
        self.token_input.setStyleSheet(ThemeManager.get_mono_style())
        self.token_input.textChanged.connect(self.on_token_changed)
        group_layout.addWidget(self.token_input)

        token_buttons = QHBoxLayout()
        self.paste_button = QPushButton("Paste")
        self.paste_button.setStyleSheet(ThemeManager.get_button_style("secondary"))
        self.paste_button.clicked.connect(self.paste_token)
        token_buttons.addWidget(self.paste_button)

        self.clear_button = QPushButton("Clear")
        self.clear_button.setStyleSheet(ThemeManager.get_button_style("secondary"))
        self.clear_button.clicked.connect(self.clear_token)
        token_buttons.addWidget(self.clear_button)

        token_buttons.addStretch()

        self.token_counter = QLabel("")
        token_buttons.addWidget(self.token_counter)

        group_layout.addLayout(token_buttons)

        self.token_warning = QLabel("")
        self.token_warning.setWordWrap(True)
        self.token_warning.setStyleSheet(ThemeManager.get_label_style("error"))
        group_layout.addWidget(self.token_warning)

        group.setLayout(group_layout)
        self.layout.addWidget(group)

    def _build_secret_group(self):
        group = QGroupBox("Secret Phrase")
        group_layout = QVBoxLayout()

        self.secret_label = QLabel(f"Secret phrase, minimum {self.min_secret_length} characters:")
        group_layout.addWidget(self.secret_label)

        self.secret_input = QLineEdit(self)
        self.secret_input.setPlaceholderText(
            f"Enter your secret phrase, minimum {self.min_secret_length} characters"
        )
        self.secret_input.setEchoMode(QLineEdit.Password)
        self.secret_input.textChanged.connect(self.check_inputs)
        group_layout.addWidget(self.secret_input)

        self.show_secret_button = QPushButton("Show")
        self.show_secret_button.setCheckable(True)
        self.show_secret_button.setMaximumWidth(120)
        self.show_secret_button.setStyleSheet(ThemeManager.get_button_style("secondary"))
        self.show_secret_button.clicked.connect(self.toggle_secret_visibility)
        group_layout.addWidget(self.show_secret_button, alignment=Qt.AlignmentFlag.AlignCenter)

        self.secret_warning = QLabel(f"Secret phrase must be at least {self.min_secret_length} characters")
        self.secret_warning.setStyleSheet(ThemeManager.get_label_style("error"))
        self.secret_warning.setVisible(False)
        group_layout.addWidget(self.secret_warning)

        group.setLayout(group_layout)
        self.layout.addWidget(group)

    def _build_buttons(self):
        button_layout = QHBoxLayout()

        self.cancel_button = QPushButton("Cancel", self)
        self.cancel_button.setStyleSheet(ThemeManager.get_button_style("secondary"))
        self.cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(self.cancel_button)

        self.submit_button = QPushButton("Create Record", self)
        self.submit_button.setDefault(True)
        self.submit_button.setStyleSheet(ThemeManager.get_button_style("primary"))
        self.submit_button.clicked.connect(self.accept)
        button_layout.addWidget(self.submit_button)

        self.layout.addLayout(button_layout)

    def paste_token(self):
        text = QApplication.clipboard().text()
        if not text:
            return
        self.token_input.setPlainText(text)

    def clear_token(self):
        self.token_input.clear()

    def on_description_changed(self):
        text = self.description_input.text()
        if len(text) > self.max_description_length:
            cursor = self.description_input.cursorPosition()
            self.description_input.setText(text[: self.max_description_length])
            self.description_input.setCursorPosition(min(cursor, self.max_description_length))
        self.update_counters()
        self.check_inputs()

    def on_token_changed(self):
        self.update_counters()
        self.check_inputs()

    def update_counters(self):
        description_length = len(self.description_input.text())
        remaining = self.max_description_length - description_length
        if remaining < 0:
            self.description_counter.setText(f"{description_length}/{self.max_description_length} EXCEEDED")
            self.description_counter.setStyleSheet(ThemeManager.get_label_style("error"))
        elif remaining <= 20:
            self.description_counter.setText(
                f"{description_length}/{self.max_description_length}, {remaining} left"
            )
            self.description_counter.setStyleSheet(ThemeManager.get_label_style("warning"))
        else:
            self.description_counter.setText(
                f"{description_length}/{self.max_description_length}"
            )
            self.description_counter.setStyleSheet(ThemeManager.get_label_style("muted"))

        token_length = len(self.token_input.toPlainText())
        self.token_counter.setText(f"{token_length}/{self.max_token_length} characters")
        if token_length > self.max_token_length:
            self.token_counter.setStyleSheet(ThemeManager.get_label_style("error"))
        else:
            self.token_counter.setStyleSheet(ThemeManager.get_label_style("muted"))

    def validate_description(self):
        text = self.description_input.text().strip()
        if not text:
            self.description_warning.setText("Description must not be empty")
            return False
        if len(text) > self.max_description_length:
            self.description_warning.setText(
                f"Description must not exceed {self.max_description_length} characters"
            )
            return False
        if any(ord(char) < 32 or ord(char) == 127 for char in text):
            self.description_warning.setText("Description must not contain control characters")
            return False
        self.description_warning.setText("")
        return True

    def validate_token(self):
        token = self.token_input.toPlainText()
        if not token:
            self.token_warning.setText("Token must not be empty")
            return False
        if len(token) > self.max_token_length:
            self.token_warning.setText(
                f"Token must not exceed {self.max_token_length} characters, got {len(token)}"
            )
            return False
        positions = TokenAlphabet.unsupported_positions(token)
        if positions:
            preview = ", ".join(str(position) for position in positions[:5])
            self.token_warning.setText(
                f"Unsupported characters at positions: {preview}. "
                "Only printable ASCII characters are supported."
            )
            return False
        self.token_warning.setText("")
        return True

    def check_inputs(self):
        description_valid = self.validate_description()
        token_valid = self.validate_token()
        secret = self.secret_input.text()
        secret_valid = len(secret) >= self.min_secret_length
        self.secret_warning.setVisible(bool(secret) and not secret_valid)
        self.submit_button.setEnabled(description_valid and token_valid and secret_valid)

    def toggle_secret_visibility(self):
        if self.show_secret_button.isChecked():
            self.secret_input.setEchoMode(QLineEdit.Normal)
            self.show_secret_button.setText("Hide")
        else:
            self.secret_input.setEchoMode(QLineEdit.Password)
            self.show_secret_button.setText("Show")

    def get_inputs(self):
        description = self.description_input.text().strip()
        token = self.token_input.toPlainText()
        secret = self.secret_input.text()
        if not description or not token or len(secret) < self.min_secret_length:
            return None, None, None
        return description, token, secret

    def accept(self):
        if not self.submit_button.isEnabled():
            QMessageBox.warning(self, "Incomplete Data", "Fill in all fields with valid values.")
            return
        super().accept()

    def showEvent(self, event):
        self.description_input.setFocus()
        super().showEvent(event)
