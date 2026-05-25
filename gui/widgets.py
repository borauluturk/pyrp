"""
Custom GUI Widgets - Log viewer, status cards, and other reusable components.
"""

from datetime import datetime

from PyQt6.QtWidgets import (
    QTextEdit, QFrame, QLabel, QVBoxLayout, QHBoxLayout, QWidget,
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QTextCursor, QColor, QFont

from gui.styles import COLORS


class LogViewer(QTextEdit):
    """
    Color-coded log viewer widget.
    Displays log messages with color coding based on level:
    - SUCCESS (green), ERROR (red), WARNING (yellow), INFO (blue), DEBUG (gray)
    """

    # Log level color mapping
    LEVEL_COLORS = {
        "SUCCESS": COLORS["success"],
        "ERROR": COLORS["error"],
        "WARNING": COLORS["warning"],
        "INFO": COLORS["accent_blue"],
        "DEBUG": COLORS["text_secondary"],
    }

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setReadOnly(True)
        self.setFont(QFont("Cascadia Code", 11))
        self.setLineWrapMode(QTextEdit.LineWrapMode.WidgetWidth)
        self._max_lines = 1000

    def append_log(self, message: str, level: str = "INFO"):
        """
        Append a log message with timestamp and color coding.

        Args:
            message: The log message text.
            level: Log level (SUCCESS, ERROR, WARNING, INFO, DEBUG).
        """
        timestamp = datetime.now().strftime("%H:%M:%S")
        color = self.LEVEL_COLORS.get(level.upper(), COLORS["text_primary"])
        level_tag = level.upper()[:3]

        # Build HTML formatted log line
        html = (
            f'<span style="color:{COLORS["text_secondary"]}">[{timestamp}]</span> '
            f'<span style="color:{color};font-weight:bold">[{level_tag}]</span> '
            f'<span style="color:{COLORS["text_primary"]}">{message}</span>'
        )

        self.append(html)

        # Auto-scroll to bottom
        cursor = self.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        self.setTextCursor(cursor)

        # Trim if too many lines
        if self.document().blockCount() > self._max_lines:
            cursor = self.textCursor()
            cursor.movePosition(QTextCursor.MoveOperation.Start)
            cursor.movePosition(
                QTextCursor.MoveOperation.Down,
                QTextCursor.MoveMode.KeepAnchor,
                self.document().blockCount() - self._max_lines
            )
            cursor.removeSelectedText()

    def clear_logs(self):
        """Clear all log messages."""
        self.clear()


class StatusCard(QFrame):
    """
    Statistics display card showing a value and label.
    Used for displaying metrics like Total, Success, Failed counts.
    """

    def __init__(
        self,
        label: str,
        value: str = "0",
        color: str = "",
        parent=None
    ):
        super().__init__(parent)
        self.setProperty("class", "stat-card")
        self.setMinimumHeight(80)
        self.setMinimumWidth(100)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(4)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Value label (big number)
        self.value_label = QLabel(value)
        self.value_label.setProperty("class", "stat-value")
        self.value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        if color:
            self.value_label.setStyleSheet(f"color: {color}; font-size: 26px; font-weight: bold;")
        else:
            self.value_label.setStyleSheet(
                f"color: {COLORS['text_primary']}; font-size: 26px; font-weight: bold;"
            )

        # Label text
        self.label_widget = QLabel(label)
        self.label_widget.setProperty("class", "stat-label")
        self.label_widget.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label_widget.setStyleSheet(
            f"color: {COLORS['text_secondary']}; font-size: 11px; "
            f"font-weight: 500; letter-spacing: 1px;"
        )

        layout.addWidget(self.value_label)
        layout.addWidget(self.label_widget)

    def set_value(self, value):
        """Update the displayed value."""
        self.value_label.setText(str(value))

    def get_value(self) -> str:
        """Get the current displayed value."""
        return self.value_label.text()


class HeaderWidget(QWidget):
    """
    Application header with title and subtitle.
    """

    def __init__(self, title: str, subtitle: str = "", parent=None):
        super().__init__(parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 8)
        layout.setSpacing(2)

        # Title
        title_label = QLabel(title)
        title_label.setStyleSheet(
            f"color: {COLORS['accent_blue']}; "
            f"font-size: 22px; font-weight: bold; "
            f"background: transparent;"
        )
        layout.addWidget(title_label)

        # Subtitle
        if subtitle:
            subtitle_label = QLabel(subtitle)
            subtitle_label.setStyleSheet(
                f"color: {COLORS['text_secondary']}; "
                f"font-size: 13px; background: transparent;"
            )
            layout.addWidget(subtitle_label)

        # Separator line
        separator = QFrame()
        separator.setProperty("class", "separator")
        separator.setFixedHeight(1)
        separator.setStyleSheet(f"background-color: {COLORS['border']};")
        layout.addWidget(separator)


class SectionHeader(QWidget):
    """
    Section header label with optional icon indicator.
    """

    def __init__(self, text: str, icon: str = "", parent=None):
        super().__init__(parent)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 8, 0, 4)
        layout.setSpacing(6)

        if icon:
            icon_label = QLabel(icon)
            icon_label.setStyleSheet(f"font-size: 14px; background: transparent;")
            layout.addWidget(icon_label)

        label = QLabel(text)
        label.setStyleSheet(
            f"color: {COLORS['text_primary']}; "
            f"font-size: 13px; font-weight: 600; background: transparent;"
        )
        layout.addWidget(label)
        layout.addStretch()
