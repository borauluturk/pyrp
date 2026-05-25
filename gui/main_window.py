"""
Main Window - Professional GUI for the Phishing Report Bot.
Three-panel layout: Settings | URL Management | Control & Monitor
"""

import os
import math

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QPushButton, QLineEdit, QLabel, QSpinBox, QCheckBox,
    QListWidget, QProgressBar, QGroupBox, QFrame, QFileDialog,
    QMessageBox, QSplitter, QSizePolicy, QAbstractItemView,
    QTextEdit, QComboBox,
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QIcon, QFont

from gui.styles import COLORS
from gui.widgets import LogViewer, StatusCard, HeaderWidget, SectionHeader
from core.message_manager import MessageManager
from core.proxy_manager import ProxyManager
from core.worker import ReportWorker


class MainWindow(QMainWindow):
    """Main application window with three-panel layout."""

    APP_TITLE = "SafeReport — Phishing Reporter"
    APP_VERSION = "1.0.0"

    def __init__(self):
        super().__init__()

        self.setWindowTitle(self.APP_TITLE)
        self.setMinimumSize(1100, 700)
        self.resize(1280, 780)

        # State
        self._workers: list[ReportWorker] = []
        self._is_running = False
        self._total_success = 0
        self._total_fail = 0

        # Message manager
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        messages_dir = os.path.join(project_root, "data", "messages")
        self.message_manager = MessageManager(messages_dir)

        # Build UI
        self._build_ui()

    def _build_ui(self):
        """Construct the complete user interface."""
        central_widget = QWidget()
        central_widget.setObjectName("centralWidget")
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(16, 12, 16, 12)
        main_layout.setSpacing(12)

        # Header
        header = HeaderWidget(
            self.APP_TITLE,
            f"v{self.APP_VERSION} — Google Safe Browsing Automated Phishing Reporter"
        )
        main_layout.addWidget(header)

        # Three-panel splitter
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setHandleWidth(1)
        splitter.setStyleSheet(
            f"QSplitter::handle {{ background-color: {COLORS['border']}; }}"
        )

        # Build panels
        left_panel = self._build_settings_panel()
        center_panel = self._build_url_panel()
        right_panel = self._build_control_panel()

        splitter.addWidget(left_panel)
        splitter.addWidget(center_panel)
        splitter.addWidget(right_panel)

        # Set initial sizes (proportional)
        splitter.setSizes([300, 350, 450])

        main_layout.addWidget(splitter, 1)

        # Status bar
        self.statusBar().showMessage("Ready")

    # =========================================================================
    # LEFT PANEL — Settings
    # =========================================================================
    def _build_settings_panel(self) -> QWidget:
        """Build the settings panel (left)."""
        panel = QFrame()
        panel.setProperty("class", "card")
        panel.setStyleSheet(
            f"QFrame[class='card'] {{ "
            f"background-color: {COLORS['bg_secondary']}; "
            f"border: 1px solid {COLORS['border']}; "
            f"border-radius: 8px; }}"
        )

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(10)

        # Section: API Configuration
        layout.addWidget(SectionHeader("🔑  API Configuration"))

        # Anti-Captcha API Key
        api_label = QLabel("Anti-Captcha API Key (optional)")
        api_label.setStyleSheet(
            f"color: {COLORS['text_secondary']}; font-size: 12px; background: transparent;"
        )
        layout.addWidget(api_label)

        self.api_key_input = QLineEdit()
        self.api_key_input.setPlaceholderText("Leave empty to skip CAPTCHA solving...")
        self.api_key_input.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addWidget(self.api_key_input)

        # API key status hint
        self.api_status_label = QLabel("ℹ CAPTCHA solving disabled (no key)")
        self.api_status_label.setStyleSheet(
            f"color: {COLORS['text_secondary']}; font-size: 11px; background: transparent;"
        )
        layout.addWidget(self.api_status_label)
        self.api_key_input.textChanged.connect(self._update_api_status)

        # Toggle API key visibility
        self.show_api_key_btn = QPushButton("👁 Show")
        self.show_api_key_btn.setFixedHeight(28)
        self.show_api_key_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.show_api_key_btn.clicked.connect(self._toggle_api_key_visibility)
        layout.addWidget(self.show_api_key_btn)

        # Separator
        layout.addWidget(self._create_separator())

        # Section: Proxy
        layout.addWidget(SectionHeader("🌐  Proxy Settings"))

        proxy_label = QLabel("Proxy (ip:port:user:pass)")
        proxy_label.setStyleSheet(
            f"color: {COLORS['text_secondary']}; font-size: 12px; background: transparent;"
        )
        layout.addWidget(proxy_label)

        self.proxy_input = QLineEdit()
        self.proxy_input.setPlaceholderText("ip:port:username:password")
        layout.addWidget(self.proxy_input)

        # Proxy validation indicator
        self.proxy_status_label = QLabel("")
        self.proxy_status_label.setStyleSheet(
            f"font-size: 11px; background: transparent;"
        )
        layout.addWidget(self.proxy_status_label)
        self.proxy_input.textChanged.connect(self._validate_proxy_input)

        # Separator
        layout.addWidget(self._create_separator())

        # Section: Thread Configuration
        layout.addWidget(SectionHeader("⚡  Thread Settings"))

        # Thread count
        thread_row = QHBoxLayout()
        thread_label = QLabel("Threads:")
        thread_label.setStyleSheet(
            f"color: {COLORS['text_secondary']}; background: transparent;"
        )
        self.thread_spin = QSpinBox()
        self.thread_spin.setRange(1, 20)
        self.thread_spin.setValue(1)
        self.thread_spin.setFixedWidth(80)
        thread_row.addWidget(thread_label)
        thread_row.addStretch()
        thread_row.addWidget(self.thread_spin)
        layout.addLayout(thread_row)

        # Target count
        target_row = QHBoxLayout()
        target_label = QLabel("Target Reports:")
        target_label.setStyleSheet(
            f"color: {COLORS['text_secondary']}; background: transparent;"
        )
        self.target_spin = QSpinBox()
        self.target_spin.setRange(1, 999999)
        self.target_spin.setValue(10)
        self.target_spin.setFixedWidth(80)
        target_row.addWidget(target_label)
        target_row.addStretch()
        target_row.addWidget(self.target_spin)
        layout.addLayout(target_row)

        # Separator
        layout.addWidget(self._create_separator())

        # Section: Browser
        layout.addWidget(SectionHeader("🖥️  Browser"))

        # Headless toggle
        headless_row = QHBoxLayout()
        headless_label = QLabel("Headless Mode:")
        headless_label.setStyleSheet(
            f"color: {COLORS['text_secondary']}; background: transparent;"
        )
        self.headless_check = QCheckBox()
        self.headless_check.setToolTip(
            "When enabled, the browser runs in the background without a visible window"
        )
        headless_row.addWidget(headless_label)
        headless_row.addStretch()
        headless_row.addWidget(self.headless_check)
        layout.addLayout(headless_row)

        layout.addStretch()

        # Messages info
        msg_count = self.message_manager.get_message_count()
        msg_info = QLabel(f"📝 {msg_count} report messages loaded")
        msg_info.setStyleSheet(
            f"color: {COLORS['text_secondary']}; font-size: 11px; background: transparent;"
        )
        msg_info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(msg_info)

        return panel

    # =========================================================================
    # CENTER PANEL — URL Management
    # =========================================================================
    def _build_url_panel(self) -> QWidget:
        """Build the URL management panel (center)."""
        panel = QFrame()
        panel.setProperty("class", "card")
        panel.setStyleSheet(
            f"QFrame[class='card'] {{ "
            f"background-color: {COLORS['bg_secondary']}; "
            f"border: 1px solid {COLORS['border']}; "
            f"border-radius: 8px; }}"
        )

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(10)

        # Section header
        layout.addWidget(SectionHeader("🔗  URL Management"))

        # =============================================================
        # FORM FIELD SELECTIONS
        # =============================================================
        layout.addWidget(SectionHeader("📋  Form Fields"))

        # Report Type (Rapor Türü)
        rt_row = QHBoxLayout()
        rt_label = QLabel("Report Type:")
        rt_label.setStyleSheet(
            f"color: {COLORS['text_secondary']}; font-size: 12px; background: transparent;"
        )
        rt_label.setFixedWidth(120)
        self.report_type_combo = QComboBox()
        self.report_type_combo.addItems([
            "Bu sayfa güvenli değil",
            "Bu sayfa güvenli",
        ])
        rt_row.addWidget(rt_label)
        rt_row.addWidget(self.report_type_combo, 1)
        layout.addLayout(rt_row)

        # Threat Type (Tehdit Türü)
        tt_row = QHBoxLayout()
        tt_label = QLabel("Threat Type:")
        tt_label.setStyleSheet(
            f"color: {COLORS['text_secondary']}; font-size: 12px; background: transparent;"
        )
        tt_label.setFixedWidth(120)
        self.threat_type_combo = QComboBox()
        self.threat_type_combo.addItems([
            "Sosyal Mühendislik",
            "Kötü Amaçlı Yazılım",
            "İstenmeyen Yazılım",
            "None",
        ])
        tt_row.addWidget(tt_label)
        tt_row.addWidget(self.threat_type_combo, 1)
        layout.addLayout(tt_row)

        # Threat Category (Tehdit Kategorisi)
        tc_row = QHBoxLayout()
        tc_label = QLabel("Threat Category:")
        tc_label.setStyleSheet(
            f"color: {COLORS['text_secondary']}; font-size: 12px; background: transparent;"
        )
        tc_label.setFixedWidth(120)
        self.threat_category_combo = QComboBox()
        self.threat_category_combo.addItems([
            "Banka/Finansal Kimlik Avı",
            "Kripto Para Borsası Kimlik Avı",
            "Sosyal Medya Platformu Kimlik Avı",
            "Perakende Kimlik Avı",
            "E-posta Sağlayıcı Kimlik Avı",
            "Eğlence Kimlik Avı",
            "Devlet Kurumu Kimlik Avı",
            "Diğer Kimlik Avı",
            "Kargo Takibi Dolandırıcılığı",
            "Sahte Destek Dolandırıcılığı",
            "Resmi Para Cezası Dolandırıcılığı",
            "Sahte Ödül/Hediye Dolandırıcılığı",
            "Diğer Dolandırıcılıklar",
            "None",
        ])
        tc_row.addWidget(tc_label)
        tc_row.addWidget(self.threat_category_combo, 1)
        layout.addLayout(tc_row)

        # Separator before URLs
        layout.addWidget(self._create_separator())

        # Single URL input row
        url_input_row = QHBoxLayout()
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("Enter phishing URL...")
        self.url_input.returnPressed.connect(self._add_url)

        self.add_url_btn = QPushButton("+ Add")
        self.add_url_btn.setProperty("class", "primary")
        self.add_url_btn.setFixedWidth(80)
        self.add_url_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.add_url_btn.clicked.connect(self._add_url)

        url_input_row.addWidget(self.url_input)
        url_input_row.addWidget(self.add_url_btn)
        layout.addLayout(url_input_row)

        # URL list
        self.url_list = QListWidget()
        self.url_list.setSelectionMode(
            QAbstractItemView.SelectionMode.ExtendedSelection
        )
        self.url_list.setMinimumHeight(120)
        layout.addWidget(self.url_list, 1)

        # URL count label
        self.url_count_label = QLabel("0 URLs loaded")
        self.url_count_label.setStyleSheet(
            f"color: {COLORS['text_secondary']}; font-size: 12px; background: transparent;"
        )
        self.url_count_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.url_count_label)

        # Action buttons row
        action_row = QHBoxLayout()

        self.load_file_btn = QPushButton("📂 Load from .txt")
        self.load_file_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.load_file_btn.clicked.connect(self._load_urls_from_file)

        self.remove_selected_btn = QPushButton("🗑 Remove Selected")
        self.remove_selected_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.remove_selected_btn.clicked.connect(self._remove_selected_urls)

        self.clear_urls_btn = QPushButton("✕ Clear All")
        self.clear_urls_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.clear_urls_btn.clicked.connect(self._clear_urls)

        action_row.addWidget(self.load_file_btn)
        action_row.addWidget(self.remove_selected_btn)
        action_row.addWidget(self.clear_urls_btn)
        layout.addLayout(action_row)

        # =============================================================
        # REPORT MESSAGE SECTION
        # =============================================================
        layout.addWidget(self._create_separator())
        layout.addWidget(SectionHeader("✉️  Report Message (Additional Details)"))

        # Message mode selector
        mode_row = QHBoxLayout()
        mode_label = QLabel("Mode:")
        mode_label.setStyleSheet(
            f"color: {COLORS['text_secondary']}; font-size: 12px; background: transparent;"
        )
        self.message_mode_combo = QComboBox()
        self.message_mode_combo.addItems([
            "Random from files (data/messages/)",
            "Custom message (below)"
        ])
        self.message_mode_combo.currentIndexChanged.connect(self._on_message_mode_changed)
        mode_row.addWidget(mode_label)
        mode_row.addWidget(self.message_mode_combo, 1)
        layout.addLayout(mode_row)

        # Random mode info
        self.random_msg_info = QLabel(
            f"📝 {self.message_manager.get_message_count()} messages loaded — "
            f"a random message will be selected for each report"
        )
        self.random_msg_info.setStyleSheet(
            f"color: {COLORS['text_secondary']}; font-size: 11px; background: transparent;"
        )
        self.random_msg_info.setWordWrap(True)
        layout.addWidget(self.random_msg_info)

        # Custom message text area
        self.custom_message_edit = QTextEdit()
        self.custom_message_edit.setPlaceholderText(
            "Enter the message that will be sent as 'Additional Details' "
            "in the Google Safe Browsing report form...\n\n"
            "Example: This website is a phishing attempt that mimics a "
            "legitimate service to steal user credentials."
        )
        self.custom_message_edit.setMinimumHeight(80)
        self.custom_message_edit.setMaximumHeight(120)
        self.custom_message_edit.setVisible(False)  # Hidden by default (random mode)
        layout.addWidget(self.custom_message_edit)

        return panel

    # =========================================================================
    # RIGHT PANEL — Control & Monitor
    # =========================================================================
    def _build_control_panel(self) -> QWidget:
        """Build the control and monitoring panel (right)."""
        panel = QFrame()
        panel.setProperty("class", "card")
        panel.setStyleSheet(
            f"QFrame[class='card'] {{ "
            f"background-color: {COLORS['bg_secondary']}; "
            f"border: 1px solid {COLORS['border']}; "
            f"border-radius: 8px; }}"
        )

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(10)

        # Section header
        layout.addWidget(SectionHeader("📊  Control & Monitor"))

        # Start / Stop buttons
        btn_row = QHBoxLayout()

        self.start_btn = QPushButton("▶  START")
        self.start_btn.setProperty("class", "success")
        self.start_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.start_btn.setMinimumHeight(44)
        self.start_btn.clicked.connect(self._start_bot)

        self.stop_btn = QPushButton("■  STOP")
        self.stop_btn.setProperty("class", "danger")
        self.stop_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.stop_btn.setMinimumHeight(44)
        self.stop_btn.setEnabled(False)
        self.stop_btn.clicked.connect(self._stop_bot)

        btn_row.addWidget(self.start_btn)
        btn_row.addWidget(self.stop_btn)
        layout.addLayout(btn_row)

        # Stats cards grid
        stats_grid = QGridLayout()
        stats_grid.setSpacing(8)

        self.stat_total = StatusCard("TARGET", "0", COLORS["accent_blue"])
        self.stat_success = StatusCard("SUCCESS", "0", COLORS["success"])
        self.stat_fail = StatusCard("FAILED", "0", COLORS["error"])
        self.stat_remaining = StatusCard("REMAINING", "0", COLORS["warning"])

        stats_grid.addWidget(self.stat_total, 0, 0)
        stats_grid.addWidget(self.stat_success, 0, 1)
        stats_grid.addWidget(self.stat_fail, 1, 0)
        stats_grid.addWidget(self.stat_remaining, 1, 1)
        layout.addLayout(stats_grid)

        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setMinimum(0)
        self.progress_bar.setMaximum(100)
        self.progress_bar.setValue(0)
        self.progress_bar.setFormat("%v / %m  (%p%)")
        self.progress_bar.setMinimumHeight(24)
        layout.addWidget(self.progress_bar)

        # Log viewer
        log_header_row = QHBoxLayout()
        log_header_row.addWidget(SectionHeader("📋  Live Log"))

        self.clear_log_btn = QPushButton("Clear")
        self.clear_log_btn.setFixedSize(60, 26)
        self.clear_log_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.clear_log_btn.clicked.connect(lambda: self.log_viewer.clear_logs())
        log_header_row.addWidget(self.clear_log_btn)
        layout.addLayout(log_header_row)

        self.log_viewer = LogViewer()
        self.log_viewer.setMinimumHeight(150)
        layout.addWidget(self.log_viewer, 1)

        return panel

    # =========================================================================
    # HELPER METHODS
    # =========================================================================
    def _create_separator(self) -> QFrame:
        """Create a horizontal separator line."""
        sep = QFrame()
        sep.setFixedHeight(1)
        sep.setStyleSheet(f"background-color: {COLORS['border']};")
        return sep

    def _update_api_status(self, text: str):
        """Update the API key status label."""
        if text.strip():
            self.api_status_label.setText("✓ CAPTCHA solving enabled")
            self.api_status_label.setStyleSheet(
                f"color: {COLORS['success']}; font-size: 11px; background: transparent;"
            )
        else:
            self.api_status_label.setText("ℹ CAPTCHA solving disabled (no key)")
            self.api_status_label.setStyleSheet(
                f"color: {COLORS['text_secondary']}; font-size: 11px; background: transparent;"
            )

    def _on_message_mode_changed(self, index: int):
        """Toggle between random and custom message mode."""
        is_custom = (index == 1)
        self.custom_message_edit.setVisible(is_custom)
        self.random_msg_info.setVisible(not is_custom)

    def _toggle_api_key_visibility(self):
        """Toggle API key input between password and normal mode."""
        if self.api_key_input.echoMode() == QLineEdit.EchoMode.Password:
            self.api_key_input.setEchoMode(QLineEdit.EchoMode.Normal)
            self.show_api_key_btn.setText("🔒 Hide")
        else:
            self.api_key_input.setEchoMode(QLineEdit.EchoMode.Password)
            self.show_api_key_btn.setText("👁 Show")

    def _validate_proxy_input(self, text: str):
        """Validate proxy input and update status label."""
        if not text.strip():
            self.proxy_status_label.setText("")
            return

        pm = ProxyManager(text.strip())
        is_valid, msg = pm.validate()

        if is_valid:
            self.proxy_status_label.setText(f"✓ {msg}")
            self.proxy_status_label.setStyleSheet(
                f"color: {COLORS['success']}; font-size: 11px; background: transparent;"
            )
        else:
            self.proxy_status_label.setText(f"✗ {msg}")
            self.proxy_status_label.setStyleSheet(
                f"color: {COLORS['error']}; font-size: 11px; background: transparent;"
            )

    def _update_url_count(self):
        """Update the URL count label."""
        count = self.url_list.count()
        self.url_count_label.setText(f"{count} URL{'s' if count != 1 else ''} loaded")

    # =========================================================================
    # URL MANAGEMENT
    # =========================================================================
    def _add_url(self):
        """Add a single URL from the input field."""
        url = self.url_input.text().strip()
        if not url:
            return

        # Basic URL validation
        if not url.startswith(("http://", "https://")):
            url = "https://" + url

        # Check for duplicates
        existing_urls = [
            self.url_list.item(i).text()
            for i in range(self.url_list.count())
        ]
        if url in existing_urls:
            self.log_viewer.append_log(f"URL already in list: {url}", "WARNING")
            return

        self.url_list.addItem(url)
        self.url_input.clear()
        self._update_url_count()
        self.log_viewer.append_log(f"URL added: {url}", "INFO")

    def _load_urls_from_file(self):
        """Load URLs from a .txt file (one URL per line)."""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select URL List File",
            "",
            "Text Files (*.txt);;All Files (*)"
        )

        if not file_path:
            return

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                lines = f.readlines()

            existing_urls = set(
                self.url_list.item(i).text()
                for i in range(self.url_list.count())
            )

            added = 0
            skipped = 0
            for line in lines:
                url = line.strip()
                if not url or url.startswith("#"):
                    continue

                if not url.startswith(("http://", "https://")):
                    url = "https://" + url

                if url in existing_urls:
                    skipped += 1
                    continue

                self.url_list.addItem(url)
                existing_urls.add(url)
                added += 1

            self._update_url_count()
            self.log_viewer.append_log(
                f"Loaded {added} URLs from file ({skipped} duplicates skipped)",
                "SUCCESS"
            )

        except Exception as e:
            self.log_viewer.append_log(f"Error loading file: {e}", "ERROR")

    def _remove_selected_urls(self):
        """Remove selected URLs from the list."""
        selected = self.url_list.selectedItems()
        if not selected:
            return

        for item in reversed(selected):
            row = self.url_list.row(item)
            self.url_list.takeItem(row)

        self._update_url_count()
        self.log_viewer.append_log(
            f"Removed {len(selected)} URL(s)", "INFO"
        )

    def _clear_urls(self):
        """Clear all URLs from the list."""
        if self.url_list.count() == 0:
            return

        self.url_list.clear()
        self._update_url_count()
        self.log_viewer.append_log("URL list cleared", "INFO")

    # =========================================================================
    # BOT CONTROL
    # =========================================================================
    def _get_url_list(self) -> list[str]:
        """Get all URLs from the list widget."""
        return [
            self.url_list.item(i).text()
            for i in range(self.url_list.count())
        ]

    def _start_bot(self):
        """Validate inputs and start worker threads."""
        # Validate inputs
        api_key = self.api_key_input.text().strip()

        urls = self._get_url_list()
        if not urls:
            QMessageBox.warning(
                self, "No URLs",
                "Please add at least one phishing URL to report."
            )
            return

        proxy_string = self.proxy_input.text().strip()
        if proxy_string:
            pm = ProxyManager(proxy_string)
            is_valid, msg = pm.validate()
            if not is_valid:
                QMessageBox.warning(
                    self, "Invalid Proxy",
                    f"Proxy configuration error: {msg}"
                )
                return

        # Check message configuration
        is_custom_mode = (self.message_mode_combo.currentIndex() == 1)
        custom_message = ""

        if is_custom_mode:
            custom_message = self.custom_message_edit.toPlainText().strip()
            if not custom_message:
                QMessageBox.warning(
                    self, "No Message",
                    "Custom message mode is selected but no message was entered.\n"
                    "Please enter a report message or switch to 'Random from files' mode."
                )
                return
        else:
            if not self.message_manager.has_messages():
                QMessageBox.warning(
                    self, "No Messages",
                    "No report messages found in data/messages/ folder.\n"
                    "Please add at least one .txt file with a report message."
                )
                return

        # Get settings
        thread_count = self.thread_spin.value()
        target_count = self.target_spin.value()
        headless = self.headless_check.isChecked()

        # Get form field selections
        report_type = self.report_type_combo.currentText()
        threat_type = self.threat_type_combo.currentText()
        threat_category = self.threat_category_combo.currentText()

        # Calculate per-worker target
        per_worker_target = math.ceil(target_count / thread_count)

        # Reset counters
        self._total_success = 0
        self._total_fail = 0

        # Update UI
        self.stat_total.set_value(target_count)
        self.stat_success.set_value(0)
        self.stat_fail.set_value(0)
        self.stat_remaining.set_value(target_count)
        self.progress_bar.setMaximum(target_count)
        self.progress_bar.setValue(0)

        # Disable settings, enable stop
        self._set_running_state(True)

        captcha_status = "Enabled" if api_key else "Disabled"
        msg_mode = "Custom" if is_custom_mode else "Random"
        self.log_viewer.append_log(
            f"Starting {thread_count} worker(s) | Target: {target_count} reports | "
            f"Headless: {'Yes' if headless else 'No'} | "
            f"CAPTCHA: {captcha_status} | Message: {msg_mode}",
            "INFO"
        )
        self.log_viewer.append_log(
            f"Form: {report_type} | {threat_type} | {threat_category}",
            "INFO"
        )

        # Create and start workers
        self._workers = []
        for i in range(thread_count):
            worker = ReportWorker(
                worker_id=i + 1,
                urls=urls,
                proxy_string=proxy_string,
                anticaptcha_key=api_key,
                headless=headless,
                message_manager=self.message_manager,
                target_count=per_worker_target,
                custom_message=custom_message if is_custom_mode else "",
                report_type=report_type,
                threat_type=threat_type,
                threat_category=threat_category,
            )

            # Connect signals
            worker.log_message.connect(self._on_worker_log)
            worker.report_success.connect(self._on_report_success)
            worker.report_fail.connect(self._on_report_fail)
            worker.worker_finished.connect(self._on_worker_finished)
            worker.worker_error.connect(self._on_worker_error)

            self._workers.append(worker)
            worker.start()

        self.statusBar().showMessage(
            f"Running — {thread_count} thread(s) active"
        )

    def _stop_bot(self):
        """Stop all running workers."""
        self.log_viewer.append_log("Stopping all workers...", "WARNING")
        self.statusBar().showMessage("Stopping...")

        for worker in self._workers:
            worker.stop()

    def _set_running_state(self, running: bool):
        """Toggle UI elements between running and stopped states."""
        self._is_running = running

        # Disable/enable input controls
        self.start_btn.setEnabled(not running)
        self.stop_btn.setEnabled(running)
        self.api_key_input.setEnabled(not running)
        self.proxy_input.setEnabled(not running)
        self.thread_spin.setEnabled(not running)
        self.target_spin.setEnabled(not running)
        self.headless_check.setEnabled(not running)
        self.add_url_btn.setEnabled(not running)
        self.load_file_btn.setEnabled(not running)
        self.remove_selected_btn.setEnabled(not running)
        self.clear_urls_btn.setEnabled(not running)
        self.url_input.setEnabled(not running)
        self.message_mode_combo.setEnabled(not running)
        self.custom_message_edit.setEnabled(not running)
        self.report_type_combo.setEnabled(not running)
        self.threat_type_combo.setEnabled(not running)
        self.threat_category_combo.setEnabled(not running)

    # =========================================================================
    # SIGNAL HANDLERS
    # =========================================================================
    def _on_worker_log(self, message: str, level: str):
        """Handle log messages from workers."""
        self.log_viewer.append_log(message, level)

    def _on_report_success(self, url: str):
        """Handle successful report submission."""
        self._total_success += 1
        total = self._total_success + self._total_fail
        target = self.target_spin.value()

        self.stat_success.set_value(self._total_success)
        self.stat_remaining.set_value(max(0, target - self._total_success))
        self.progress_bar.setValue(min(self._total_success, target))

        # Check if target reached
        if self._total_success >= target:
            self.log_viewer.append_log(
                f"🎉 Target of {target} reports reached! Stopping...",
                "SUCCESS"
            )
            self._stop_bot()

    def _on_report_fail(self, url: str, error: str):
        """Handle failed report submission."""
        self._total_fail += 1
        self.stat_fail.set_value(self._total_fail)

    def _on_worker_finished(self, worker_id: int):
        """Handle worker thread completion."""
        self.log_viewer.append_log(
            f"Worker T{worker_id} finished", "INFO"
        )

        # Check if all workers are done
        all_finished = all(
            worker.isFinished() for worker in self._workers
        )

        if all_finished:
            self._set_running_state(False)
            self._workers = []
            self.statusBar().showMessage(
                f"Completed — {self._total_success} successful, "
                f"{self._total_fail} failed"
            )
            self.log_viewer.append_log(
                f"All workers finished. "
                f"Total: {self._total_success} success, {self._total_fail} failed",
                "INFO"
            )

    def _on_worker_error(self, worker_id: int, error: str):
        """Handle fatal worker errors."""
        self.log_viewer.append_log(
            f"Worker T{worker_id} fatal error: {error}", "ERROR"
        )

    # =========================================================================
    # WINDOW EVENTS
    # =========================================================================
    def closeEvent(self, event):
        """Handle window close - stop workers gracefully."""
        if self._is_running:
            reply = QMessageBox.question(
                self,
                "Confirm Exit",
                "Bot is still running. Are you sure you want to exit?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )

            if reply == QMessageBox.StandardButton.No:
                event.ignore()
                return

            # Stop all workers
            for worker in self._workers:
                worker.stop()

            # Wait for workers to finish (with timeout)
            for worker in self._workers:
                worker.wait(3000)

        event.accept()
