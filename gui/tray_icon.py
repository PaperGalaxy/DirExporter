from PySide6.QtWidgets import QSystemTrayIcon, QMenu, QApplication, QStyle
from PySide6.QtGui import QAction, QIcon
from PySide6.QtCore import Qt
from utils.translator import translator
from utils.resource_utils import get_icon_path
from pathlib import Path


class TrayIcon(QSystemTrayIcon):
    def __init__(self, parent=None):
        super().__init__(parent)
        p = get_icon_path()
        if p and Path(p).exists():
            self.setIcon(QIcon(p))
        else:
            self.setIcon(QApplication.instance().style().standardIcon(QStyle.SP_ComputerIcon))

        menu = QMenu()
        show_act = QAction(translator.tr("show_window"), self)
        show_act.triggered.connect(self._show_window)
        menu.addAction(show_act)

        settings_act = QAction(translator.tr("settings"), self)
        settings_act.triggered.connect(self._open_settings)
        menu.addAction(settings_act)

        menu.addSeparator()

        quit_act = QAction(translator.tr("quit"), self)
        quit_act.triggered.connect(self._quit_app)
        menu.addAction(quit_act)

        self.setContextMenu(menu)
        self.activated.connect(self._on_click)

    def _on_click(self, reason):
        if reason == QSystemTrayIcon.Trigger:
            self._show_window()

    def _show_window(self):
        from gui.main_window import _all_windows
        hidden = [w for w in _all_windows if not w.isVisible()]
        if hidden:
            hidden.sort(key=lambda w: w.last_activate_timestamp, reverse=True)
            win = hidden[0]
            win.showNormal()
            win.raise_()
            win.activateWindow()
            return
        visible = [w for w in _all_windows if w.isVisible()]
        if visible:
            visible.sort(key=lambda w: w.last_activate_timestamp, reverse=True)
            win = visible[0]
            win.raise_()
            win.activateWindow()
            return
        from gui.main_window import MainWindow
        MainWindow.create_new_window()

    def _open_settings(self):
        from gui.main_window import _all_windows
        for w in _all_windows:
            if w.isVisible():
                w.open_settings()
                return
        from gui.main_window import MainWindow
        MainWindow.create_new_window().open_settings()

    def _quit_app(self):
        from gui.main_window import MainWindow
        MainWindow.quit_global()

    def show_message(self, title, msg):
        self.showMessage(title, msg, QSystemTrayIcon.Information, 2000)