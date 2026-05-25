"""
GUI Styles - Professional dark theme QSS stylesheet for the application.
Color palette inspired by modern dark UI design with blue accent colors.
"""

# Color Palette Constants
COLORS = {
    "bg_primary": "#0d1117",       # Main background (deep dark)
    "bg_secondary": "#161b22",     # Secondary background (panels)
    "bg_card": "#21262d",          # Card/container background
    "bg_input": "#0d1117",         # Input field background
    "bg_hover": "#30363d",         # Hover state background
    "bg_selected": "#1f6feb33",    # Selected item background (semi-transparent blue)

    "border": "#30363d",           # Default border
    "border_focus": "#58a6ff",     # Focus border (accent blue)
    "border_light": "#484f58",     # Lighter border

    "text_primary": "#e6edf3",     # Primary text
    "text_secondary": "#8b949e",   # Secondary/muted text
    "text_placeholder": "#6e7681", # Placeholder text

    "accent_blue": "#58a6ff",      # Primary accent
    "accent_blue_hover": "#79c0ff",# Accent hover
    "accent_blue_dark": "#1f6feb", # Darker accent for backgrounds

    "success": "#3fb950",          # Success green
    "success_dark": "#238636",     # Success dark
    "error": "#f85149",            # Error red
    "error_dark": "#da3633",       # Error dark
    "warning": "#d29922",          # Warning yellow
    "info": "#58a6ff",             # Info blue

    "scrollbar_bg": "#161b22",     # Scrollbar track
    "scrollbar_handle": "#30363d", # Scrollbar handle
    "scrollbar_hover": "#484f58",  # Scrollbar hover

    "progress_bg": "#21262d",      # Progress bar background
    "progress_chunk": "#58a6ff",   # Progress bar fill
}


def get_stylesheet() -> str:
    """Return the complete QSS stylesheet for the application."""
    c = COLORS
    return f"""
    /* ===== GLOBAL ===== */
    QMainWindow {{
        background-color: {c['bg_primary']};
        color: {c['text_primary']};
    }}

    QWidget {{
        background-color: transparent;
        color: {c['text_primary']};
        font-family: 'Segoe UI', 'Roboto', sans-serif;
        font-size: 13px;
    }}

    QWidget#centralWidget {{
        background-color: {c['bg_primary']};
    }}

    /* ===== LABELS ===== */
    QLabel {{
        color: {c['text_primary']};
        background: transparent;
        padding: 0px;
        border: none;
    }}

    QLabel[class="title"] {{
        font-size: 20px;
        font-weight: bold;
        color: {c['accent_blue']};
    }}

    QLabel[class="subtitle"] {{
        font-size: 14px;
        color: {c['text_secondary']};
    }}

    QLabel[class="section-header"] {{
        font-size: 14px;
        font-weight: 600;
        color: {c['text_primary']};
        padding: 4px 0px;
    }}

    QLabel[class="stat-value"] {{
        font-size: 24px;
        font-weight: bold;
    }}

    QLabel[class="stat-label"] {{
        font-size: 11px;
        color: {c['text_secondary']};
        text-transform: uppercase;
    }}

    /* ===== GROUP BOX ===== */
    QGroupBox {{
        background-color: {c['bg_secondary']};
        border: 1px solid {c['border']};
        border-radius: 8px;
        margin-top: 12px;
        padding: 16px 12px 12px 12px;
        font-size: 13px;
        font-weight: 600;
        color: {c['text_primary']};
    }}

    QGroupBox::title {{
        subcontrol-origin: margin;
        subcontrol-position: top left;
        left: 14px;
        top: 2px;
        padding: 0 6px;
        color: {c['accent_blue']};
        background-color: {c['bg_secondary']};
    }}

    /* ===== LINE EDIT ===== */
    QLineEdit {{
        background-color: {c['bg_input']};
        color: {c['text_primary']};
        border: 1px solid {c['border']};
        border-radius: 6px;
        padding: 8px 12px;
        font-size: 13px;
        selection-background-color: {c['accent_blue_dark']};
    }}

    QLineEdit:focus {{
        border: 1px solid {c['border_focus']};
    }}

    QLineEdit:hover {{
        border: 1px solid {c['border_light']};
    }}

    QLineEdit:disabled {{
        background-color: {c['bg_card']};
        color: {c['text_placeholder']};
    }}

    QLineEdit[echoMode="2"] {{
        lineedit-password-character: 9679;
    }}

    /* ===== TEXT EDIT (Log Viewer) ===== */
    QTextEdit {{
        background-color: {c['bg_input']};
        color: {c['text_primary']};
        border: 1px solid {c['border']};
        border-radius: 6px;
        padding: 8px;
        font-family: 'Cascadia Code', 'Consolas', 'Courier New', monospace;
        font-size: 12px;
        selection-background-color: {c['accent_blue_dark']};
    }}

    QTextEdit:focus {{
        border: 1px solid {c['border_focus']};
    }}

    /* ===== PUSH BUTTON ===== */
    QPushButton {{
        background-color: {c['bg_card']};
        color: {c['text_primary']};
        border: 1px solid {c['border']};
        border-radius: 6px;
        padding: 8px 16px;
        font-size: 13px;
        font-weight: 500;
        min-height: 16px;
    }}

    QPushButton:hover {{
        background-color: {c['bg_hover']};
        border-color: {c['border_light']};
    }}

    QPushButton:pressed {{
        background-color: {c['border']};
    }}

    QPushButton:disabled {{
        background-color: {c['bg_card']};
        color: {c['text_placeholder']};
        border-color: {c['border']};
    }}

    /* Primary Button */
    QPushButton[class="primary"] {{
        background-color: {c['accent_blue_dark']};
        color: #ffffff;
        border: 1px solid {c['accent_blue_dark']};
    }}

    QPushButton[class="primary"]:hover {{
        background-color: {c['accent_blue']};
        border-color: {c['accent_blue']};
    }}

    QPushButton[class="primary"]:pressed {{
        background-color: #1158d6;
    }}

    QPushButton[class="primary"]:disabled {{
        background-color: #1f6feb55;
        color: #ffffff88;
        border-color: transparent;
    }}

    /* Success Button */
    QPushButton[class="success"] {{
        background-color: {c['success_dark']};
        color: #ffffff;
        border: 1px solid {c['success_dark']};
        font-size: 14px;
        font-weight: bold;
        padding: 10px 24px;
    }}

    QPushButton[class="success"]:hover {{
        background-color: {c['success']};
        border-color: {c['success']};
    }}

    QPushButton[class="success"]:pressed {{
        background-color: #196c2e;
    }}

    QPushButton[class="success"]:disabled {{
        background-color: #23863655;
        color: #ffffff88;
        border-color: transparent;
    }}

    /* Danger Button */
    QPushButton[class="danger"] {{
        background-color: {c['error_dark']};
        color: #ffffff;
        border: 1px solid {c['error_dark']};
        font-size: 14px;
        font-weight: bold;
        padding: 10px 24px;
    }}

    QPushButton[class="danger"]:hover {{
        background-color: {c['error']};
        border-color: {c['error']};
    }}

    QPushButton[class="danger"]:pressed {{
        background-color: #b62324;
    }}

    QPushButton[class="danger"]:disabled {{
        background-color: #da363355;
        color: #ffffff88;
        border-color: transparent;
    }}

    /* ===== SPIN BOX ===== */
    QSpinBox {{
        background-color: {c['bg_input']};
        color: {c['text_primary']};
        border: 1px solid {c['border']};
        border-radius: 6px;
        padding: 6px 10px;
        font-size: 13px;
        min-height: 18px;
    }}

    QSpinBox:focus {{
        border: 1px solid {c['border_focus']};
    }}

    QSpinBox:hover {{
        border: 1px solid {c['border_light']};
    }}

    QSpinBox::up-button, QSpinBox::down-button {{
        background-color: {c['bg_card']};
        border: none;
        border-left: 1px solid {c['border']};
        width: 20px;
    }}

    QSpinBox::up-button:hover, QSpinBox::down-button:hover {{
        background-color: {c['bg_hover']};
    }}

    QSpinBox::up-arrow {{
        image: none;
        border-left: 4px solid transparent;
        border-right: 4px solid transparent;
        border-bottom: 5px solid {c['text_secondary']};
        width: 0px;
        height: 0px;
    }}

    QSpinBox::down-arrow {{
        image: none;
        border-left: 4px solid transparent;
        border-right: 4px solid transparent;
        border-top: 5px solid {c['text_secondary']};
        width: 0px;
        height: 0px;
    }}

    /* ===== CHECK BOX ===== */
    QCheckBox {{
        color: {c['text_primary']};
        spacing: 8px;
        font-size: 13px;
    }}

    QCheckBox::indicator {{
        width: 18px;
        height: 18px;
        border: 2px solid {c['border_light']};
        border-radius: 4px;
        background-color: {c['bg_input']};
    }}

    QCheckBox::indicator:checked {{
        background-color: {c['accent_blue_dark']};
        border-color: {c['accent_blue_dark']};
    }}

    QCheckBox::indicator:hover {{
        border-color: {c['accent_blue']};
    }}

    /* ===== LIST WIDGET ===== */
    QListWidget {{
        background-color: {c['bg_input']};
        color: {c['text_primary']};
        border: 1px solid {c['border']};
        border-radius: 6px;
        padding: 4px;
        outline: none;
        font-size: 12px;
    }}

    QListWidget::item {{
        padding: 6px 8px;
        border-radius: 4px;
        border: none;
    }}

    QListWidget::item:selected {{
        background-color: {c['bg_selected']};
        color: {c['accent_blue']};
    }}

    QListWidget::item:hover {{
        background-color: {c['bg_hover']};
    }}

    /* ===== PROGRESS BAR ===== */
    QProgressBar {{
        background-color: {c['progress_bg']};
        border: 1px solid {c['border']};
        border-radius: 6px;
        text-align: center;
        color: {c['text_primary']};
        font-size: 12px;
        font-weight: 600;
        min-height: 22px;
    }}

    QProgressBar::chunk {{
        background-color: {c['progress_chunk']};
        border-radius: 5px;
    }}

    /* ===== SCROLL BAR ===== */
    QScrollBar:vertical {{
        background-color: {c['scrollbar_bg']};
        width: 10px;
        margin: 0px;
        border-radius: 5px;
    }}

    QScrollBar::handle:vertical {{
        background-color: {c['scrollbar_handle']};
        min-height: 30px;
        border-radius: 5px;
    }}

    QScrollBar::handle:vertical:hover {{
        background-color: {c['scrollbar_hover']};
    }}

    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0px;
    }}

    QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
        background: none;
    }}

    QScrollBar:horizontal {{
        background-color: {c['scrollbar_bg']};
        height: 10px;
        margin: 0px;
        border-radius: 5px;
    }}

    QScrollBar::handle:horizontal {{
        background-color: {c['scrollbar_handle']};
        min-width: 30px;
        border-radius: 5px;
    }}

    QScrollBar::handle:horizontal:hover {{
        background-color: {c['scrollbar_hover']};
    }}

    QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
        width: 0px;
    }}

    QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {{
        background: none;
    }}

    /* ===== FRAMES ===== */
    QFrame[class="card"] {{
        background-color: {c['bg_secondary']};
        border: 1px solid {c['border']};
        border-radius: 8px;
    }}

    QFrame[class="stat-card"] {{
        background-color: {c['bg_card']};
        border: 1px solid {c['border']};
        border-radius: 8px;
        padding: 8px;
    }}

    QFrame[class="separator"] {{
        background-color: {c['border']};
        max-height: 1px;
        min-height: 1px;
    }}

    /* ===== TOOLTIPS ===== */
    QToolTip {{
        background-color: {c['bg_card']};
        color: {c['text_primary']};
        border: 1px solid {c['border']};
        border-radius: 4px;
        padding: 6px 10px;
        font-size: 12px;
    }}

    /* ===== COMBO BOX ===== */
    QComboBox {{
        background-color: {c['bg_input']};
        color: {c['text_primary']};
        border: 1px solid {c['border']};
        border-radius: 6px;
        padding: 6px 12px;
        font-size: 13px;
        min-height: 18px;
    }}

    QComboBox:hover {{
        border: 1px solid {c['border_light']};
    }}

    QComboBox:focus {{
        border: 1px solid {c['border_focus']};
    }}

    QComboBox:disabled {{
        background-color: {c['bg_card']};
        color: {c['text_placeholder']};
    }}

    QComboBox::drop-down {{
        subcontrol-origin: padding;
        subcontrol-position: top right;
        width: 28px;
        border-left: 1px solid {c['border']};
        border-top-right-radius: 6px;
        border-bottom-right-radius: 6px;
        background-color: {c['bg_card']};
    }}

    QComboBox::drop-down:hover {{
        background-color: {c['bg_hover']};
    }}

    QComboBox::down-arrow {{
        image: none;
        border-left: 5px solid transparent;
        border-right: 5px solid transparent;
        border-top: 6px solid {c['text_secondary']};
        width: 0px;
        height: 0px;
    }}

    QComboBox QAbstractItemView {{
        background-color: {c['bg_card']};
        color: {c['text_primary']};
        border: 1px solid {c['border_light']};
        border-radius: 6px;
        padding: 4px;
        selection-background-color: {c['accent_blue_dark']};
        selection-color: #ffffff;
        outline: none;
    }}

    QComboBox QAbstractItemView::item {{
        padding: 8px 12px;
        min-height: 24px;
        border-radius: 4px;
    }}

    QComboBox QAbstractItemView::item:hover {{
        background-color: {c['bg_hover']};
    }}

    QComboBox QAbstractItemView::item:selected {{
        background-color: {c['accent_blue_dark']};
        color: #ffffff;
    }}

    /* ===== FILE DIALOG ===== */
    QFileDialog {{
        background-color: {c['bg_primary']};
    }}

    /* ===== STATUS BAR ===== */
    QStatusBar {{
        background-color: {c['bg_secondary']};
        color: {c['text_secondary']};
        border-top: 1px solid {c['border']};
        font-size: 12px;
    }}

    /* ===== MENU BAR ===== */
    QMenuBar {{
        background-color: {c['bg_secondary']};
        color: {c['text_primary']};
        border-bottom: 1px solid {c['border']};
    }}

    QMenuBar::item:selected {{
        background-color: {c['bg_hover']};
    }}

    QMenu {{
        background-color: {c['bg_card']};
        color: {c['text_primary']};
        border: 1px solid {c['border']};
        border-radius: 6px;
        padding: 4px;
    }}

    QMenu::item {{
        padding: 6px 24px;
        border-radius: 4px;
    }}

    QMenu::item:selected {{
        background-color: {c['bg_hover']};
    }}
    """
