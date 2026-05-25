"""
SafeReport — Google Safe Browsing Phishing Reporter Bot
Entry point for the application.
"""

import sys
import os

from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QFont
from PyQt6.QtCore import Qt

from gui.main_window import MainWindow
from gui.styles import get_stylesheet


def main():
    """Initialize and run the application."""
    # High DPI support
    os.environ["QT_ENABLE_HIGHDPI_SCALING"] = "1"

    app = QApplication(sys.argv)

    # Set application metadata
    app.setApplicationName("SafeReport")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("SafeReport")

    # Apply dark theme stylesheet
    app.setStyleSheet(get_stylesheet())

    # Set default font
    font = QFont("Segoe UI", 10)
    app.setFont(font)

    # Create and show main window
    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
