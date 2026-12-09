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

from smart_token_manager.ui.styles.theme_manager import ThemeManager


class GetTokenDialog(QDialog):
    def __init__(self, parent=None, description="", token_length=0):
        super().__init__(parent)
        self.setWindowTitle("Restore Token")
        self.setMinimumWidth(520)
        self.setMaximumWidth(640)
        self.description = description
        self.token_length = token_length

        self.setStyleSheet(ThemeManager.get_input_style() + ThemeManager.get_groupbox_style())

        self.layout = QVBoxLayout(self)
        self.layout.setSpacing(10)

        header = QLabel(f"<h3>Secret Phrase Required</h3>")
        header.setTextFormat(Qt.TextFormat.RichText)
        header.setWordWrap(True)
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.layout.addWidget(header)

        description_group = QGroupBox("Record")
        description_layout = QVBoxLayout()

        self.description_text = QTextEdit()
        self.description_text.setPlainText(description)
        self.description_text.setReadOnly(True)
        self.description_text.setMinimumHeight(40)
        self.description_text.setMaximumHeight(60)
        self.description_text.setStyleSheet(ThemeManager.get_mono_style())
        description_layout.addWidget(self.description_text)

        length_label = QLabel(f"Token length: {token_length} characters")
        length_label.setStyleSheet(ThemeManager.get_label_style("muted"))
        description_layout.addWidget(length_label)

        description_group.setLayout(description_layout)
        self.layout.addWidget(description_group)

        secret_group = QGroupBox("Secret Phrase")
        secret_layout = QVBoxLayout()

        self.secret_input = QLineEdit(self)
        self.secret_input.setPlaceholderText("Enter your secret phrase")
        self.secret_input.setEchoMode(QLineEdit.Password)
        self.secret_input.textChanged.connect(self.check_inputs)
        secret_layout.addWidget(self.secret_input)

        self.show_secret_button = QPushButton("Show")
        self.show_secret_button.setCheckable(True)
        self.show_secret_button.setMaximumWidth(120)
        self.show_secret_button.setStyleSheet(ThemeManager.get_button_style("secondary"))
        self.show_secret_button.clicked.connect(self.toggle_secret_visibility)
        secret_layout.addWidget(self.show_secret_button, alignment=Qt.AlignmentFlag.AlignCenter)

        secret_group.setLayout(secret_layout)
        self.layout.addWidget(secret_group)

        note = QLabel(
            "The secret phrase is not stored. The public key is derived again "
            "to verify the secret before the token is restored."
        )
        note.setWordWrap(True)
        note.setStyleSheet(ThemeManager.get_label_style("muted"))
        self.layout.addWidget(note)

        button_layout = QHBoxLayout()

        self.cancel_button = QPushButton("Cancel", self)
        self.cancel_button.setStyleSheet(ThemeManager.get_button_style("secondary"))
        self.cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(self.cancel_button)

        self.submit_button = QPushButton("Restore Token", self)
        self.submit_button.setDefault(True)
        self.submit_button.setEnabled(False)
        self.submit_button.setStyleSheet(ThemeManager.get_button_style("primary"))
        self.submit_button.clicked.connect(self.accept)
        button_layout.addWidget(self.submit_button)

        self.layout.addLayout(button_layout)

    def check_inputs(self):
        self.submit_button.setEnabled(bool(self.secret_input.text()))

    def toggle_secret_visibility(self):
        if self.show_secret_button.isChecked():
            self.secret_input.setEchoMode(QLineEdit.Normal)
            self.show_secret_button.setText("Hide")
        else:
            self.secret_input.setEchoMode(QLineEdit.Password)
            self.show_secret_button.setText("Show")

    def get_secret(self):
        return self.secret_input.text()

    def showEvent(self, event):
        self.secret_input.setFocus()
        super().showEvent(event)
