# Smart Token Manager
# Copyright (c) 2026, Alexander Suvorov. All rights reserved.
# https://github.com/smartlegionlab/smart-token-manager
# Licensed under the BSD 3-Clause License. See LICENSE.
#
import sys
from pathlib import Path

from PyQt5.QtGui import QFont, QIcon
from PyQt5.QtWidgets import QApplication

from smart_token_manager.core.configs.base_config import BaseConfig
from smart_token_manager.ui.main_window import MainWindow
from smart_token_manager.ui.styles.theme_manager import ThemeManager


def main():
    app = QApplication(sys.argv)
    app.setApplicationName(BaseConfig().app_name)
    app.setStyle("Fusion")

    icon_path = Path(__file__).resolve().parent / "smart_token_manager" / "ui" / "assets" / "icon.png"
    if icon_path.exists():
        app.setWindowIcon(QIcon(str(icon_path)))

    ThemeManager.apply_global_palette(app)

    font = QFont("Segoe UI", 9)
    app.setFont(font)

    app.setStyleSheet(f"""
        QDialog {{
            background-color: {ThemeManager.COLORS['bg_dark']};
        }}
        QStatusBar {{
            color: {ThemeManager.COLORS['text_muted']};
        }}
        QMenuBar {{
            background-color: {ThemeManager.COLORS['bg_panel']};
            color: {ThemeManager.COLORS['text_normal']};
        }}
        QMenuBar::item:selected {{
            background-color: {ThemeManager.COLORS['primary']};
        }}
        QMenu {{
            background-color: {ThemeManager.COLORS['bg_light']};
            color: {ThemeManager.COLORS['text_normal']};
        }}
        QMenu::item:selected {{
            background-color: {ThemeManager.COLORS['primary']};
        }}
        QToolTip {{
            background-color: {ThemeManager.COLORS['bg_light']};
            color: {ThemeManager.COLORS['text_normal']};
            border: 1px solid {ThemeManager.COLORS['border']};
        }}
        QWidget:disabled {{
            color: {ThemeManager.COLORS['text_disabled']};
        }}
    """)

    window = MainWindow()
    window.show()
    return app.exec_()


if __name__ == "__main__":
    sys.exit(main())
