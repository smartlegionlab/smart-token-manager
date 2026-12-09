# Smart Token Manager
# Copyright (c) 2026, Alexander Suvorov. All rights reserved.
# https://github.com/smartlegionlab/smart-token-manager
# Licensed under the BSD 3-Clause License. See LICENSE.
#
import qrcode
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QImage, QPixmap
from PyQt5.QtWidgets import (
    QApplication,
    QDialog,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
)

from smart_token_manager.core.payload import TokenPayload
from smart_token_manager.ui.styles.theme_manager import ThemeManager


class QRDialog(QDialog):
    def __init__(self, parent=None, record=None):
        super().__init__(parent)
        self.setWindowTitle("QR Payload")
        self.setMinimumWidth(560)
        self.setMaximumWidth(640)
        self.setModal(True)

        self.record = record
        self.payload = TokenPayload.encode(record)

        self.setStyleSheet(ThemeManager.get_input_style())

        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        title = QLabel("QR Payload for Token Record")
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet(f"color: {ThemeManager.COLORS['primary']};")
        layout.addWidget(title)

        description_label = QLabel(f"<b>Description:</b> {record.description}")
        description_label.setTextFormat(Qt.TextFormat.RichText)
        description_label.setWordWrap(True)
        layout.addWidget(description_label)

        details_label = QLabel(
            f"<b>Token length:</b> {record.token_length} characters<br>"
            f"<b>Payload size:</b> {len(self.payload)} characters"
        )
        details_label.setTextFormat(Qt.TextFormat.RichText)
        layout.addWidget(details_label)

        self.qr_label = QLabel()
        self.qr_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.qr_label.setStyleSheet("background: white; padding: 15px; border-radius: 8px;")
        self.generate_qr()
        layout.addWidget(self.qr_label)

        payload_label = QLabel("<b>Payload:</b>")
        payload_label.setTextFormat(Qt.TextFormat.RichText)
        layout.addWidget(payload_label)

        self.payload_text = QTextEdit()
        self.payload_text.setPlainText(self.payload)
        self.payload_text.setReadOnly(True)
        self.payload_text.setMinimumHeight(60)
        self.payload_text.setMaximumHeight(90)
        self.payload_text.setStyleSheet(ThemeManager.get_mono_style())
        layout.addWidget(self.payload_text)

        note = QLabel(
            "The payload contains the public key and the coordinates. "
            "No token and no secret phrase are included."
        )
        note.setWordWrap(True)
        note.setStyleSheet(ThemeManager.get_label_style("muted"))
        layout.addWidget(note)

        button_layout = QHBoxLayout()

        self.copy_button = QPushButton("Copy Payload")
        self.copy_button.setStyleSheet(ThemeManager.get_button_style("info"))
        self.copy_button.clicked.connect(self.copy_payload)
        button_layout.addWidget(self.copy_button)

        close_button = QPushButton("Close")
        close_button.setStyleSheet(ThemeManager.get_button_style("primary"))
        close_button.clicked.connect(self.accept)
        button_layout.addWidget(close_button)

        layout.addLayout(button_layout)

    def generate_qr(self):
        try:
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_M,
                box_size=8,
                border=2,
            )
            qr.add_data(self.payload)
            qr.make(fit=True)
            image = qr.make_image(fill_color="black", back_color="white").convert("RGB")
        except Exception as error:
            self.qr_label.setText(f"QR code cannot be generated:\n{error}")
            self.qr_label.setStyleSheet(f"color: {ThemeManager.COLORS['error']};")
            self.qr_label.setWordWrap(True)
            return

        width, height = image.size
        data = image.tobytes()
        qimage = QImage(data, width, height, 3 * width, QImage.Format_RGB888)
        pixmap = QPixmap.fromImage(qimage).scaled(
            260,
            260,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        self.qr_label.setPixmap(pixmap)

    def copy_payload(self):
        QApplication.clipboard().setText(self.payload)
        self.copy_button.setText("Copied")
        parent = self.parent()
        if parent is not None and hasattr(parent, "show_status_message"):
            parent.show_status_message("Payload copied to clipboard", 2000)
