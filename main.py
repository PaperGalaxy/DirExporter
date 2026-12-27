import sys
import os
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt
from gui.main_window import MainWindow
from gui.tray_icon import TrayIcon

if getattr(sys, 'frozen', False):
    os.chdir(os.path.dirname(sys.executable))

os.environ['QT_LOGGING_RULES'] = '*.debug=false;*.warning=false'
if sys.platform == "darwin":
    os.environ['QT_MAC_WANTS_LAYER'] = '1'


def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)

    tray = TrayIcon()
    tray.show()
    app._tray = tray

    MainWindow.create_new_window()

    def on_state_changed(state):
        if state == Qt.ApplicationActive:
            from gui.main_window import _all_windows
            hidden = [w for w in _all_windows if not w.isVisible()]
            if hidden:
                hidden.sort(key=lambda w: w.last_activate_timestamp, reverse=True)
                w = hidden[0]
                w.showNormal()
                w.raise_()
                w.activateWindow()
                return
            visible = [w for w in _all_windows if w.isVisible()]
            if visible:
                visible.sort(key=lambda w: w.last_activate_timestamp, reverse=True)
                w = visible[0]
                w.raise_()
                w.activateWindow()
                return
            MainWindow.create_new_window()

    app.applicationStateChanged.connect(on_state_changed)
    sys.exit(app.exec())


if __name__ == "__main__":
    main()