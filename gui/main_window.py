import sys
import os
import platform
import time
from pathlib import Path
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QTabWidget,
    QStyle, QApplication, QPushButton, QStatusBar,
    QLabel, QProgressBar, QMessageBox
)
from PySide6.QtGui import QIcon, QPixmap, QPainter, QFont, QColor, QShortcut, QKeySequence
from PySide6.QtCore import Qt, QSize, QTimer, QPropertyAnimation, QEasingCurve, QEvent
import psutil
from gui.tree_tab import TreeTab
from gui.navigator_tab import NavigatorTab
from gui.settings_dialog import SettingsDialog
from core.settings_manager import SettingsManager
from utils.theme_utils import set_theme, get_system_theme
from utils.translator import translator
from utils.resource_utils import get_icon_path

_all_windows = []
_resource_timer = None
_resource_timer_paused = False


def _update_resources():
    try:
        cpu = psutil.cpu_percent(interval=0.5)
        mem = psutil.virtual_memory().percent
        disk = psutil.disk_usage("/" if sys.platform != "win32" else os.path.splitdrive(sys.executable)[0] + "\\").percent

        for win in _all_windows:
            if win.isVisible():
                win.cpu_bar.setValue(int(cpu))
                win.mem_bar.setValue(int(mem))
                win.disk_bar.setValue(int(disk))

                for bar, val in [(win.cpu_bar, cpu), (win.mem_bar, mem), (win.disk_bar, disk)]:
                    color = "#e53935" if val > 85 else "#fdd835" if val > 60 else "#4caf50"
                    bar.setStyleSheet(f"""
                        QProgressBar{{border:1px solid palette(mid);border-radius:4px;text-align:center;background:transparent;}}
                        QProgressBar::chunk{{border-radius:4px;background-color:{color};}}
                    """)
    except:
        pass


def _start_timer():
    global _resource_timer
    if _resource_timer is None:
        _resource_timer = QTimer()
        _resource_timer.timeout.connect(_update_resources)
        _resource_timer.start(2000)


def _stop_timer():
    global _resource_timer
    if _resource_timer is not None:
        _resource_timer.stop()
        _resource_timer = None


def _pause_timer():
    global _resource_timer_paused
    if _resource_timer is not None and not _resource_timer_paused:
        _resource_timer.stop()
        _resource_timer_paused = True


def _resume_timer():
    global _resource_timer_paused
    if _resource_timer is not None and _resource_timer_paused:
        _resource_timer.start(2000)
        _resource_timer_paused = False


def _check_timer():
    any_visible = any(w.isVisible() for w in _all_windows)
    if any_visible:
        if _resource_timer_paused:
            _resume_timer()
    else:
        if _resource_timer is not None and not _resource_timer_paused:
            _pause_timer()


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.settings = SettingsManager()
        self._is_quitting = False
        self.last_activate_timestamp = 0

        self._apply_language()
        self.setWindowTitle(translator.tr("app_title"))
        self.setMinimumSize(800, 600)
        self.setWindowIcon(self._get_icon())
        self.setAcceptDrops(True)
        self.setWindowOpacity(0.0)

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)

        self.tabs = QTabWidget()
        self.tree_tab = TreeTab(self)
        self.nav_tab = NavigatorTab(self)
        self.tabs.addTab(self.tree_tab, translator.tr("tab_tree"))
        self.tabs.addTab(self.nav_tab, translator.tr("tab_navigator"))
        layout.addWidget(self.tabs)

        status = self.statusBar()
        status.setStyleSheet("QStatusBar::item { border: none; }")
        status.addWidget(QLabel())
        status.addWidget(QLabel())

        self.cpu_bar = QProgressBar()
        self.cpu_bar.setFixedWidth(80)
        self.cpu_bar.setTextVisible(True)
        self.cpu_bar.setFormat("CPU %p%")

        self.mem_bar = QProgressBar()
        self.mem_bar.setFixedWidth(80)
        self.mem_bar.setTextVisible(True)
        self.mem_bar.setFormat("MEM %p%")

        self.disk_bar = QProgressBar()
        self.disk_bar.setFixedWidth(80)
        self.disk_bar.setTextVisible(True)
        self.disk_bar.setFormat("DISK %p%")

        for b in [self.cpu_bar, self.mem_bar, self.disk_bar]:
            b.setStyleSheet("QProgressBar{border:1px solid palette(mid);border-radius:4px;text-align:center;background:transparent;}QProgressBar::chunk{border-radius:4px;background-color:#4caf50;}")

        status.addWidget(self.cpu_bar)
        status.addWidget(self.mem_bar)
        status.addWidget(self.disk_bar)

        self.gear = QPushButton()
        self.gear.setIcon(self._gear_icon())
        self.gear.setIconSize(QSize(20, 20))
        self.gear.setFixedSize(28, 28)
        self.gear.setToolTip(translator.tr("settings"))
        self.gear.setFlat(True)
        self.gear.clicked.connect(self.open_settings)
        status.addPermanentWidget(self.gear)

        self._register_shortcuts()

        _start_timer()
        _all_windows.append(self)
        self.destroyed.connect(self._remove)

    def _remove(self):
        if self in _all_windows:
            _all_windows.remove(self)
        if not _all_windows:
            _stop_timer()

    def hideEvent(self, e):
        super().hideEvent(e)
        _check_timer()

    def showEvent(self, e):
        if hasattr(self, 'anim'):
            self.anim.stop()
            self.anim.deleteLater()
        super().showEvent(e)
        self.apply_theme_and_font()
        self.style().polish(self)
        self.anim = QPropertyAnimation(self, b"windowOpacity")
        self.anim.setDuration(300)
        self.anim.setStartValue(0.0)
        self.anim.setEndValue(1.0)
        self.anim.setEasingCurve(QEasingCurve.OutCubic)
        self.anim.start()
        _check_timer()

    def event(self, e):
        if e.type() == QEvent.WindowActivate:
            self.last_activate_timestamp = time.time()
        return super().event(e)

    def _get_icon(self):
        p = get_icon_path()
        if Path(p).exists():
            return QIcon(p)
        return self.style().standardIcon(QStyle.SP_ComputerIcon)

    def _gear_icon(self):
        app = QApplication.instance()
        if app:
            ic = app.style().standardIcon(QStyle.SP_FileDialogContentsView)
            if not ic.isNull():
                return ic
        pix = QPixmap(QSize(16, 16))
        pix.fill(Qt.transparent)
        p = QPainter(pix)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(QColor(100, 100, 100))
        f = QFont("Segoe UI Emoji", 12, QFont.Bold)
        p.setFont(f)
        p.drawText(pix.rect(), Qt.AlignCenter, "⚙")
        p.end()
        return QIcon(pix)

    def show_status(self, msg, timeout=3000):
        self.statusBar().showMessage(msg, timeout)

    @staticmethod
    def quit_global():
        _stop_timer()
        app = QApplication.instance()
        if hasattr(app, '_tray'):
            app._tray.hide()
        QApplication.quit()

    def quit(self):
        if self._is_quitting:
            return
        self._is_quitting = True
        MainWindow.quit_global()

    def closeEvent(self, e):
        try:
            action = self.settings.get_close_action()
            if action == 0:
                e.ignore()
                self.hide()
                app = QApplication.instance()
                if hasattr(app, '_tray'):
                    app._tray.show_message("DirExporter", translator.tr("minimized_to_tray"))
            else:
                if len(_all_windows) <= 1:
                    e.accept()
                    self.quit()
                else:
                    e.accept()
        except:
            e.accept()

    def _register_shortcuts(self):
        if hasattr(self, '_scs'):
            for sc in self._scs:
                sc.deleteLater()
        self._scs = []

        handlers = {
            "boss_key": self._toggle_boss,
            "open_settings": self.open_settings,
            "generate_tree": self._gen_tree,
        }

        for aid, handler in handlers.items():
            seq = self.settings.get_shortcut(aid)
            if seq:
                try:
                    ks = QKeySequence(seq)
                    if not ks.isEmpty():
                        sc = QShortcut(ks, self)
                        sc.activated.connect(handler)
                        self._scs.append(sc)
                except:
                    pass

        if platform.system() == "Darwin":
            for ks, handler in [
                ("Ctrl+H", self.hide),
                ("Ctrl+M", self.showMinimized),
                ("Ctrl+W", self.close),
                ("Ctrl+,", self.open_settings),
                ("Ctrl+Q", MainWindow.quit_global),
            ]:
                sc = QShortcut(QKeySequence(ks), self)
                sc.activated.connect(handler)
                self._scs.append(sc)

    def _gen_tree(self):
        if hasattr(self.tree_tab, 'generate_tree_async'):
            self.tree_tab.generate_tree_async()
        else:
            self.show_status("目录树生成不可用", 2000)

    def _toggle_boss(self):
        self.hide() if self.isVisible() else self.show_normal()

    def show_normal(self):
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def _apply_language(self):
        translator.set_language(self.settings.get_language())

    def _on_language_changed(self):
        self.setWindowTitle(translator.tr("app_title"))
        self.tabs.setTabText(0, translator.tr("tab_tree"))
        self.tabs.setTabText(1, translator.tr("tab_navigator"))
        self.gear.setToolTip(translator.tr("settings"))
        self.tree_tab.retranslate_ui()
        self.nav_tab.retranslate_ui()
        self._refresh_tab_settings()
        for w in _all_windows:
            if w != self:
                w._on_language_changed()

    def open_settings(self):
        dlg = SettingsDialog(self)
        if dlg.exec():
            self._on_language_changed()
            self.apply_theme()
            self.apply_font()
            self.update_shortcuts()
            self._update_auto_refresh()
            self._refresh_tab_settings()

    def _apply_settings_immediate(self):
        self._on_language_changed()
        self.apply_theme()
        self.apply_font()
        self.update_shortcuts()
        self._update_auto_refresh()
        self._refresh_tab_settings()

    def apply_theme(self):
        self.apply_theme_and_font()

    def apply_font(self):
        self.apply_theme_and_font()

    def apply_theme_and_font(self):
        mode = self.settings.get_theme_mode()
        if mode == 0:
            theme = get_system_theme()
        elif mode == 1:
            theme = "light"
        elif mode == 2:
            theme = "dark"
        elif mode == 3:
            theme = "green"
        elif mode == 4:
            theme = "yellow"
        elif mode == 5:
            theme = "blue"
        elif mode == 6:
            theme = "purple"
        else:
            theme = "light"

        family = self.settings.get_font_family()
        size = self.settings.get_font_size()
        set_theme(self, theme, family, size)
        self.style().unpolish(self)
        self.style().polish(self)
        for w in QApplication.topLevelWidgets():
            if isinstance(w, SettingsDialog):
                w.apply_theme_from_name(theme)
        self.update()
        self.repaint()

    def update_shortcuts(self):
        self._register_shortcuts()

    def _refresh_tab_settings(self):
        if hasattr(self.tree_tab, 'reload_ui_settings'):
            self.tree_tab.reload_ui_settings()

    def _update_auto_refresh(self):
        if hasattr(self.tree_tab, '_setup_watcher'):
            self.tree_tab._setup_watcher()

    def dragEnterEvent(self, e):
        if e.mimeData().hasUrls():
            e.acceptProposedAction()

    def dropEvent(self, e):
        urls = e.mimeData().urls()
        if urls:
            path = urls[0].toLocalFile()
            if path and Path(path).is_dir():
                self.tabs.setCurrentIndex(0)
                self.tree_tab.current_root = path
                self.tree_tab.path_edit.setText(path)
                self.tree_tab._setup_watcher()
                self.tree_tab.start_btn.setEnabled(True)

    @staticmethod
    def create_new_window():
        w = MainWindow()
        w.show()
        return w

    @staticmethod
    def open_settings_if_exists():
        for w in _all_windows:
            if w.isVisible():
                w.open_settings()
                return
        MainWindow.create_new_window().open_settings()

    @staticmethod
    def show_about():
        parent = None
        for w in _all_windows:
            if w.isVisible() and w.isActiveWindow():
                parent = w
                break
        if parent is None:
            for w in _all_windows:
                if w.isVisible():
                    parent = w
                    break
        QMessageBox.about(parent, "关于 DirExporter", "DirExporter 跨平台目录结构导出器\n\n作者: GalaxyRay")