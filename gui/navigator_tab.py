from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QLineEdit, QFileDialog, QMessageBox, QGroupBox,
    QLabel, QSpinBox, QListWidget, QListWidgetItem,
    QToolButton, QStyle
)
from PySide6.QtCore import Qt, QStandardPaths, QSize
from pathlib import Path

from core.file_navigator import FileNavigatorLogic
from utils.translator import translator


class NavigatorTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_root = None
        self.current_tree_entries = []
        self.navigator = FileNavigatorLogic()
        layout = QVBoxLayout(self)

        path_layout = QHBoxLayout()
        self.path_edit = QLineEdit()
        self.path_edit.setPlaceholderText(translator.tr("navigator_path_placeholder"))
        self.browse_btn = QPushButton(translator.tr("navigator_browse"))
        self.browse_btn.clicked.connect(self.browse_path)
        path_layout.addWidget(self.path_edit)
        path_layout.addWidget(self.browse_btn)
        layout.addLayout(path_layout)

        filter_group = QGroupBox()
        filter_layout = QHBoxLayout(filter_group)

        self.depth_label = QLabel(translator.tr("navigator_depth"))
        filter_layout.addWidget(self.depth_label)
        self.depth_spin = QSpinBox()
        self.depth_spin.setRange(1, 5)
        self.depth_spin.setValue(1)
        self.depth_spin.setFixedWidth(150)
        filter_layout.addWidget(self.depth_spin)

        depth_help_btn = QToolButton()
        depth_help_btn.setIcon(self.style().standardIcon(QStyle.SP_MessageBoxInformation))
        depth_help_btn.setFixedSize(16, 16)
        depth_help_btn.setStyleSheet("border: none; background: transparent;")
        depth_help_btn.clicked.connect(
            lambda: QMessageBox.information(
                self, translator.tr("help_title"), translator.tr("help_navigator_depth"), QMessageBox.Ok
            )
        )
        filter_layout.addWidget(depth_help_btn)
        filter_layout.addSpacing(30)

        self.max_size_label = QLabel(translator.tr("navigator_max_size"))
        filter_layout.addWidget(self.max_size_label)
        self.size_spin = QSpinBox()
        self.size_spin.setRange(0, 9999)
        self.size_spin.setSuffix(" MB")
        self.size_spin.setFixedWidth(150)
        filter_layout.addWidget(self.size_spin)

        size_help_btn = QToolButton()
        size_help_btn.setIcon(self.style().standardIcon(QStyle.SP_MessageBoxInformation))
        size_help_btn.setFixedSize(16, 16)
        size_help_btn.setStyleSheet("border: none; background: transparent;")
        size_help_btn.clicked.connect(
            lambda: QMessageBox.information(
                self, translator.tr("help_title"), translator.tr("help_navigator_max_size"), QMessageBox.Ok
            )
        )
        filter_layout.addWidget(size_help_btn)
        filter_layout.addStretch(1)
        layout.addWidget(filter_group)

        nav_layout = QHBoxLayout()
        nav_layout.addStretch()

        self.prev_btn = QPushButton(translator.tr("navigator_prev"))
        self.prev_btn.setMinimumWidth(80)
        self.next_btn = QPushButton(translator.tr("navigator_next"))
        self.next_btn.setMinimumWidth(80)
        self.refresh_btn = QPushButton(translator.tr("navigator_refresh"))
        self.refresh_btn.setMinimumWidth(80)

        nav_layout.addWidget(self.prev_btn)
        nav_layout.addSpacing(10)
        nav_layout.addWidget(self.next_btn)
        nav_layout.addSpacing(10)
        nav_layout.addWidget(self.refresh_btn)

        layout.addLayout(nav_layout)

        self.result_list = QListWidget()
        self.result_list.setUniformItemSizes(True)
        self.result_list.setIconSize(QSize(24, 24))
        layout.addWidget(self.result_list)

        self.prev_btn.clicked.connect(lambda: self._navigate(-1))
        self.next_btn.clicked.connect(lambda: self._navigate(1))
        self.refresh_btn.clicked.connect(self.load_current_path)
        self.path_edit.returnPressed.connect(self.load_current_path)
        self.depth_spin.valueChanged.connect(self.load_current_path)
        self.size_spin.valueChanged.connect(self.load_current_path)

        self.current_siblings = []
        self.current_sibling_index = -1

        def on_size_changed(value):
            self.size_spin.setSuffix(" (" + translator.tr("unlimited") + ")" if value == 0 else " MB")
            self.size_spin.setFixedWidth(150)
        self.size_spin.valueChanged.connect(on_size_changed)
        on_size_changed(self.size_spin.value())

    def retranslate_ui(self):
        self.path_edit.setPlaceholderText(translator.tr("navigator_path_placeholder"))
        self.browse_btn.setText(translator.tr("navigator_browse"))
        self.prev_btn.setText(translator.tr("navigator_prev"))
        self.next_btn.setText(translator.tr("navigator_next"))
        self.refresh_btn.setText(translator.tr("navigator_refresh"))
        self.depth_label.setText(translator.tr("navigator_depth"))
        self.max_size_label.setText(translator.tr("navigator_max_size"))

    def browse_path(self):
        path = QFileDialog.getExistingDirectory(
            self, translator.tr("navigator_browse"),
            QStandardPaths.writableLocation(QStandardPaths.HomeLocation),
            QFileDialog.ShowDirsOnly
        )
        if path:
            self.path_edit.setText(path)
            self.load_current_path()

    def load_current_path(self):
        raw = self.path_edit.text().strip()
        if not raw:
            return
        target = Path(raw).resolve()
        if not target.exists():
            QMessageBox.warning(self, translator.tr("error_title"), "路径不存在")
            return
        max_size = self.size_spin.value()
        depth = self.depth_spin.value()
        self.current_tree_entries = self.navigator.tree_with_depth(str(target), depth, max_size)

        parent = target.parent if target.is_file() else target
        try:
            siblings = sorted(parent.iterdir(), key=lambda x: x.name.lower())
        except Exception:
            siblings = []
        self.current_siblings = siblings

        idx = -1
        try:
            idx = [i for i, p in enumerate(siblings) if p.resolve() == target][0]
        except IndexError:
            target_str = str(target.resolve()).lower()
            for i, p in enumerate(siblings):
                if str(p.resolve()).lower() == target_str:
                    idx = i
                    break
        self.current_sibling_index = idx

        self.display_tree()

    def display_tree(self):
        self.result_list.clear()
        for path, depth, is_dir in self.current_tree_entries:
            indent = "    " * depth
            icon = "📁" if is_dir else "📄"
            name = path.name + ("/" if is_dir else "")
            size = ""
            if path.is_file():
                kb = path.stat().st_size / 1024
                size = f" ({kb:.1f} KB)"
            text = f"{indent}{icon} {name}{size}"
            item = QListWidgetItem(text)
            item.setToolTip(str(path))
            if path.resolve() == Path(self.path_edit.text().strip()).resolve():
                font = item.font()
                font.setBold(True)
                item.setFont(font)
            self.result_list.addItem(item)

    def _navigate(self, delta):
        if not self.current_siblings or self.current_sibling_index == -1:
            self.load_current_path()
            if not self.current_siblings or self.current_sibling_index == -1:
                return
        new_idx = self.current_sibling_index + delta
        if 0 <= new_idx < len(self.current_siblings):
            self.current_sibling_index = new_idx
            new_path = self.current_siblings[self.current_sibling_index]
            self.path_edit.setText(str(new_path))
            self.load_current_path()