# Smart Token Manager
# Copyright (c) 2026, Alexander Suvorov. All rights reserved.
# https://github.com/smartlegionlab/smart-token-manager
# Licensed under the BSD 3-Clause License. See LICENSE.
#
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtWidgets import (
    QApplication,
    QDialog,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
)

from smart_token_manager.ui.styles.theme_manager import ThemeManager


class TokenDisplayDialog(QDialog):
    def __init__(self, parent=None, description="", token=""):
        super().__init__(parent)
        self.setWindowTitle(f'Token for "{description}"')
        self.setMinimumWidth(560)
        self.setMaximumWidth(720)
        self.token = token

        self.setStyleSheet(ThemeManager.get_input_style())

        self.layout = QVBoxLayout(self)
        self.layout.setSpacing(10)

        header = QLabel("<h3>Token Restored</h3>")
        header.setTextFormat(Qt.TextFormat.RichText)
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

        length_label = QLabel(f"Token length: {len(token)} characters")
        length_label.setStyleSheet(ThemeManager.get_label_style("muted"))
        description_layout.addWidget(length_label)

        description_group.setLayout(description_layout)
        self.layout.addWidget(description_group)

        token_group = QGroupBox("Token")
        token_layout = QVBoxLayout()

        self.token_display = QTextEdit()
        self.token_display.setPlainText(token)
        self.token_display.setReadOnly(True)
        self.token_display.setMinimumHeight(90)
        self.token_display.setStyleSheet(ThemeManager.get_mono_style())
        token_layout.addWidget(self.token_display)

        copy_layout = QHBoxLayout()
        copy_layout.addStretch()
        self.copy_button = QPushButton("Copy to Clipboard")
        self.copy_button.setMinimumWidth(180)
        self.copy_button.setStyleSheet(ThemeManager.get_button_style("success"))
        self.copy_button.clicked.connect(self.copy_token)
        copy_layout.addWidget(self.copy_button)
        token_layout.addLayout(copy_layout)

        token_group.setLayout(token_layout)
        self.layout.addWidget(token_group)

        note = QLabel(
            "The token was rebuilt from the secret phrase and the stored coordinates. "
            "It is not stored anywhere."
        )
        note.setWordWrap(True)
        note.setStyleSheet(ThemeManager.get_label_style("muted"))
        self.layout.addWidget(note)

        self.close_button = QPushButton("Close", self)
        self.close_button.setDefault(True)
        self.close_button.setMinimumWidth(100)
        self.close_button.setStyleSheet(ThemeManager.get_button_style("primary"))
        self.close_button.clicked.connect(self.accept)
        self.layout.addWidget(self.close_button, alignment=Qt.AlignmentFlag.AlignCenter)

    def copy_token(self):
        if not self.token:
            return
        QApplication.clipboard().setText(self.token)
        self.copy_button.setText("Copied")
        self.copy_button.setStyleSheet(ThemeManager.get_button_style("secondary"))
        QTimer.singleShot(1500, self.reset_copy_button)
        parent = self.parent()
        if parent is not None and hasattr(parent, "show_status_message"):
            parent.show_status_message("Token copied to clipboard", 2000)

    def reset_copy_button(self):
        self.copy_button.setText("Copy to Clipboard")
        self.copy_button.setStyleSheet(ThemeManager.get_button_style("success"))
