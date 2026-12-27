import platform
import subprocess
import logging
from PySide6.QtWidgets import QWidget
from PySide6.QtGui import QPalette, QColor

THEME_COLORS = {
    "light": {
        "bg": "#f5f7fa",
        "fg": "#2c3e50",
        "btn": "#e2e8f0",
        "btn_hover": "#cbd5e1",
        "btn_pressed": "#94a3b8",
        "input_bg": "#ffffff",
        "input_border": "#cbd5e1",
        "tab_bg": "#e2e8f0",
        "tab_sel": "#3b82f6",
        "tab_sel_fg": "#ffffff",
        "highlight": "#3b82f6",
        "highlighted_text": "#ffffff",
        "prog": "#3b82f6",
        "hover": "#e2e8f0",
        "scroll_handle": "#cbd5e1",
        "border": "#cbd5e1"
    },
    "dark": {
        "border": "#313244",
        "bg": "#1e1e2e",
        "fg": "#cdd6f4",
        "btn": "#313244",
        "btn_hover": "#45475a",
        "btn_pressed": "#11111b",
        "input_bg": "#181825",
        "input_border": "#313244",
        "tab_bg": "#313244",
        "tab_sel": "#89b4fa",
        "tab_sel_fg": "#1e1e2e",
        "highlight": "#89b4fa",
        "highlighted_text": "#1e1e2e",
        "prog": "#89b4fa",
        "hover": "#313244",
        "scroll_handle": "#45475a"
    },
    "green": {
        "bg": "#e8f5e9",
        "fg": "#1b5e20",
        "btn": "#c8e6c9",
        "btn_hover": "#a5d6a7",
        "btn_pressed": "#81c784",
        "input_bg": "#ffffff",
        "input_border": "#a5d6a7",
        "tab_bg": "#c8e6c9",
        "tab_sel": "#4caf50",
        "tab_sel_fg": "#ffffff",
        "highlight": "#4caf50",
        "highlighted_text": "#ffffff",
        "prog": "#4caf50",
        "hover": "#c8e6c9",
        "scroll_handle": "#a5d6a7",
        "border": "#a5d6a7"
    },
    "yellow": {
        "fg": "#5d4037",
        "bg": "#fef9e6",
        "btn": "#f5e6c8",
        "btn_hover": "#eed9b2",
        "btn_pressed": "#e0cda0",
        "input_bg": "#fffdf7",
        "input_border": "#e0cda0",
        "tab_bg": "#f5e6c8",
        "tab_sel": "#ffb74d",
        "tab_sel_fg": "#ffffff",
        "highlight": "#ffb74d",
        "highlighted_text": "#ffffff",
        "prog": "#ffb74d",
        "hover": "#f5e6c8",
        "scroll_handle": "#e0cda0",
        "border": "#e0cda0"
    },
    "blue": {
        "bg": "#3d4c75",
        "fg": "#e8f0ff",
        "btn": "#4d5c8f",
        "btn_hover": "#5d6ca5",
        "btn_pressed": "#2d3c5f",
        "input_bg": "#2a3555",
        "input_border": "#6a7bb5",
        "tab_bg": "#4d5c8f",
        "tab_sel": "#7a9eff",
        "tab_sel_fg": "#1e2a4a",
        "highlight": "#7a9eff",
        "highlighted_text": "#1e2a4a",
        "prog": "#7a9eff",
        "hover": "#4d5c8f",
        "scroll_handle": "#6a7bb5",
        "border": "#6a7bb5"
    },
    "purple": {
        "bg": "#f3f0ff",
        "fg": "#4a3a6e",
        "btn": "#e4d5ff",
        "btn_hover": "#d4c0ff",
        "btn_pressed": "#b89eff",
        "input_bg": "#ffffff",
        "input_border": "#d4c0ff",
        "tab_bg": "#e4d5ff",
        "tab_sel": "#a88bea",
        "tab_sel_fg": "#ffffff",
        "highlight": "#a88bea",
        "highlighted_text": "#ffffff",
        "prog": "#a88bea",
        "hover": "#e4d5ff",
        "scroll_handle": "#d4c0ff",
        "border": "#d4c0ff"
    }
}

highlight_colors = {k: {"highlight": v["highlight"], "highlighted_text": v["highlighted_text"]} for k, v in THEME_COLORS.items()}


def get_system_theme():
    try:
        if platform.system() == "Darwin":
            res = subprocess.run(["defaults", "read", "-g", "AppleInterfaceStyle"], capture_output=True, text=True)
            return "dark" if "Dark" in res.stdout else "light"
        elif platform.system() == "Windows":
            import winreg
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize")
            value, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
            winreg.CloseKey(key)
            return "dark" if value == 0 else "light"
        else:
            return "light"
    except Exception:
        return "light"


def set_theme(widget, theme_name, font_family=None, font_size=None):
    try:
        font_qss = ""
        if font_family and font_size:
            font_qss = f"""
                QMainWindow, QWidget {{
                    font-family: "{font_family}" !important;
                    font-size: {font_size}pt !important;
                }}
            """
        elif font_family:
            font_qss = f"""
                QMainWindow, QWidget {{
                    font-family: "{font_family}" !important;
                }}
            """
        elif font_size:
            font_qss = f"""
                QMainWindow, QWidget {{
                    font-size: {font_size}pt !important;
                }}
            """

        if theme_name not in THEME_COLORS:
            theme_name = "light"

        c = THEME_COLORS[theme_name]

        style = f"""{font_qss}
            QMainWindow, QWidget {{ background-color: {c["bg"]}; color: {c["fg"]}; }}
            QPushButton {{ background-color: {c["btn"]}; border: none; border-radius: 8px; padding: 8px 16px; font-weight: 500; }}
            QPushButton:hover {{ background-color: {c["btn_hover"]}; }}
            QPushButton:pressed {{ background-color: {c["btn_pressed"]}; }}
            QTextEdit, QLineEdit, QSpinBox, QComboBox, QListWidget {{ 
                background-color: {c["input_bg"]}; color: {c["fg"]}; 
                border: 1px solid {c["input_border"]}; border-radius: 6px; padding: 6px; 
            }}
            QGroupBox {{ border: 1px solid {c["border"]}; border-radius: 10px; margin-top: 14px; font-weight: bold; }}
            QGroupBox::title {{ subcontrol-origin: margin; left: 12px; padding: 0 6px; }}
            QTabWidget::pane {{ border: 1px solid {c["border"]}; border-radius: 8px; background-color: {c["bg"]}; }}
            QTabBar::tab {{ background-color: {c["tab_bg"]}; padding: 8px 16px; margin-right: 3px; border-top-left-radius: 6px; border-top-right-radius: 6px; }}
            QTabBar::tab:hover {{ background-color: {c["btn_hover"]}; }}
            QTabBar::tab:selected {{ background-color: {c["tab_sel"]}; color: {c["tab_sel_fg"]}; }}
            QMenuBar {{ background-color: {c["bg"]}; color: {c["fg"]}; }}
            QMenu {{ background-color: {c["input_bg"]}; color: {c["fg"]}; border: 1px solid {c["border"]}; border-radius: 8px; }}
            QMenu::item:selected {{ background-color: {c["hover"]}; border-radius: 4px; }}
            QProgressBar {{ border: none; border-radius: 6px; background-color: {c["btn"]}; text-align: center; }}
            QProgressBar::chunk {{ background-color: {c["prog"]}; border-radius: 6px; }}
            QStatusBar {{ background-color: {c["bg"]}; color: {c["fg"]}; }}
            QToolTip {{ background-color: {c["input_bg"]}; color: {c["fg"]}; border: 1px solid {c["border"]}; border-radius: 4px; }}
            QTreeWidget {{ background-color: {c["input_bg"]}; alternate-background-color: {c["bg"]}; border: 1px solid {c["border"]}; border-radius: 8px; }}
            QTreeWidget::item {{ padding: 4px; }}
            QTreeWidget::item:hover {{ background-color: {c["hover"]}; }}
            QScrollBar:vertical {{ background: {c["bg"]}; width: 10px; border-radius: 5px; }}
            QScrollBar::handle:vertical {{ background: {c["scroll_handle"]}; border-radius: 5px; }}
            QScrollBar::handle:vertical:hover {{ background: {c["prog"]}; }}
        """

        palette = widget.palette()
        highlight = QColor(c["highlight"])
        highlighted_text = QColor(c["highlighted_text"])
        palette.setColor(QPalette.Highlight, highlight)
        palette.setColor(QPalette.HighlightedText, highlighted_text)
        widget.setPalette(palette)

        widget.setStyleSheet(style)
        widget.style().polish(widget)
    except Exception as e:
        logging.error(f"应用主题失败: {e}")