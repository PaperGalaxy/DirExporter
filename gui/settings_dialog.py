import sys
import os
from pathlib import Path

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QComboBox, QCheckBox, QLineEdit, QPushButton,
    QTextEdit, QWidget, QSpinBox, QToolButton,
    QStackedWidget, QFontComboBox, QKeySequenceEdit,
    QGroupBox, QFormLayout, QFrame, QMessageBox, QStyle, QApplication,
    QFileDialog
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QKeySequence, QCursor, QShortcut

from core.settings_manager import SettingsManager
from core.performance_settings import PerformanceSettings
from utils.translator import translator
from utils.theme_utils import highlight_colors


class SettingsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.settings = SettingsManager()
        self.ps = PerformanceSettings()

        translator.set_language(self.settings.get_language())

        self.setWindowTitle(translator.tr("settings_title"))
        self.setMinimumWidth(750)
        self.setMinimumHeight(550)

        self.quit_sc = QShortcut(QKeySequence("Ctrl+Q"), self)
        self.quit_sc.setContext(Qt.ApplicationShortcut)
        self.quit_sc.activated.connect(self._force_quit)

        self._setup_ui()
        self._load_settings()
        self._load_shortcuts()
        self.retranslate_ui()

    def _force_quit(self):
        if self.parent() and hasattr(self.parent(), 'quit'):
            self.parent().quit()
        else:
            QApplication.quit()

    def _help_btn(self, key):
        b = QToolButton()
        b.setIcon(self.style().standardIcon(QStyle.SP_MessageBoxInformation))
        b.setCursor(QCursor(Qt.PointingHandCursor))
        b.setFixedSize(16, 16)
        b.setStyleSheet("border:none;background:transparent;")
        b.clicked.connect(lambda: QMessageBox.information(
            self, translator.tr("help_title"), translator.tr(key), QMessageBox.Ok))
        return b

    def _setup_ui(self):
        ml = QVBoxLayout(self)
        cl = QHBoxLayout()

        self.nav_container = QWidget()
        self.nav_container.setFixedWidth(160)
        self.nav_layout = QVBoxLayout(self.nav_container)
        self.nav_layout.setContentsMargins(0, 6, 0, 0)
        self.nav_layout.setSpacing(3)
        self.nav_layout.setAlignment(Qt.AlignTop)

        self.nav_actions = [
            ("general_tab", "⚙️"),
            ("perf_tab", "⚡"),
            ("appearance_tab", "🎨"),
            ("shortcuts_tab", "⌨️")
        ]

        self.nav_btns = []
        for idx, (key, emoji) in enumerate(self.nav_actions):
            b = QPushButton(f"{emoji}  {translator.tr(key)}")
            b.setCheckable(True)
            b.setAutoExclusive(True)
            b.setFlat(True)
            b.setCursor(Qt.PointingHandCursor)
            b.setFixedHeight(36)
            b.setStyleSheet(
                "QPushButton{text-align:left;padding:0px 12px;margin:0px;border:none;"
                "border-radius:6px;font-size:14px;background:transparent;min-height:36px;max-height:36px;}"
                "QPushButton:hover{background:rgba(255,255,255,0.12);}"
            )
            b.clicked.connect(lambda checked, i=idx: self.stacked.setCurrentIndex(i))
            self.nav_layout.addWidget(b)
            self.nav_btns.append(b)

        cl.addWidget(self.nav_container)

        sep = QFrame()
        sep.setFrameShape(QFrame.VLine)
        sep.setFrameShadow(QFrame.Sunken)
        cl.addWidget(sep)
        cl.addSpacing(12)

        self.stacked = QStackedWidget()
        self.general_page = self._create_general()
        self.perf_page = self._create_perf()
        self.appearance_page = self._create_appearance()
        self.shortcuts_page = self._create_shortcuts()
        self.stacked.addWidget(self.general_page)
        self.stacked.addWidget(self.perf_page)
        self.stacked.addWidget(self.appearance_page)
        self.stacked.addWidget(self.shortcuts_page)
        cl.addWidget(self.stacked)

        ml.addLayout(cl)

        bc = QWidget()
        bc.setObjectName("action_bar")
        bcl = QHBoxLayout(bc)
        bcl.setContentsMargins(10, 8, 10, 8)

        self.apply_btn = QPushButton(translator.tr("apply"))
        self.ok_btn = QPushButton(translator.tr("ok"))
        self.cancel_btn = QPushButton(translator.tr("cancel"))

        self.apply_btn.clicked.connect(self._apply)
        self.ok_btn.clicked.connect(self.accept)
        self.cancel_btn.clicked.connect(self.reject)

        bcl.addStretch()
        bcl.addWidget(self.apply_btn)
        bcl.addSpacing(12)
        bcl.addWidget(self.ok_btn)
        bcl.addSpacing(12)
        bcl.addWidget(self.cancel_btn)

        ml.addWidget(bc)

    def apply_theme_from_name(self, name):
        if name not in highlight_colors:
            return
        color = highlight_colors[name]["highlight"]
        for b in self.nav_btns:
            b.setStyleSheet(f"""
                QPushButton{{text-align:left;padding:0px 12px;margin:0px;border:none;
                border-radius:6px;font-size:14px;background:transparent;min-height:36px;max-height:36px;}}
                QPushButton:hover{{background:rgba(255,255,255,0.12);}}
                QPushButton:checked{{background-color:{color}!important;color:palette(highlighted-text);}}
            """)

    def _create_general(self):
        page = QWidget()
        layout = QVBoxLayout(page)

        ll = QHBoxLayout()
        self.lang_label = QLabel(translator.tr("settings_language"))
        ll.addWidget(self.lang_label)
        self.lang_combo = QComboBox()
        self.lang_combo.setMinimumWidth(180)
        ll.addWidget(self.lang_combo)
        ll.addStretch()
        layout.addLayout(ll)

        dl = QHBoxLayout()
        self.export_dir_label = QLabel(translator.tr("settings_default_export_dir"))
        dl.addWidget(self.export_dir_label)
        self.export_dir_edit = QLineEdit()
        self.export_dir_edit.setMinimumWidth(240)
        self.export_dir_edit.setReadOnly(True)
        dl.addWidget(self.export_dir_edit)
        self.export_dir_btn = QPushButton(translator.tr("settings_choose_dir"))
        self.export_dir_btn.setMinimumWidth(90)
        self.export_dir_btn.clicked.connect(self._choose_export_dir)
        dl.addWidget(self.export_dir_btn)
        dl.addWidget(self._help_btn("help_general_default_export_dir"))
        dl.addStretch()
        layout.addLayout(dl)

        self.auto_refresh_cb = QCheckBox(translator.tr("enable_auto_refresh"))
        self.autostart_cb = QCheckBox(translator.tr("settings_autostart"))
        self.close_combo = QComboBox()
        self.close_combo.setMinimumWidth(150)
        self.filter_combo = QComboBox()
        self.filter_combo.setMinimumWidth(150)
        self.ext_edit = QLineEdit()
        self.ext_edit.setPlaceholderText(".py,.txt,.md")
        self.ext_edit.setMinimumWidth(200)
        self.skip_binary_cb = QCheckBox(translator.tr("settings_skip_binary"))
        self.gitignore_cb = QCheckBox(translator.tr("settings_gitignore"))
        self.custom_ignore_edit = QTextEdit()
        self.custom_ignore_edit.setPlaceholderText("*.tmp\nbuild/\ndist/")
        self.custom_ignore_edit.setMaximumHeight(100)

        for label, widget, help_key in [
            (translator.tr("enable_auto_refresh"), self.auto_refresh_cb, "help_general_auto_refresh"),
            (translator.tr("settings_autostart"), self.autostart_cb, "help_general_autostart"),
        ]:
            hl = QHBoxLayout()
            hl.addWidget(widget)
            hl.addWidget(self._help_btn(help_key))
            hl.addStretch()
            layout.addLayout(hl)

        hl = QHBoxLayout()
        hl.addWidget(QLabel(translator.tr("settings_close_action")))
        hl.addWidget(self.close_combo)
        hl.addWidget(self._help_btn("help_general_close_action"))
        hl.addStretch()
        layout.addLayout(hl)

        hl = QHBoxLayout()
        hl.addWidget(QLabel(translator.tr("settings_filter_default")))
        hl.addWidget(self.filter_combo)
        hl.addWidget(self._help_btn("help_general_filter_default"))
        hl.addStretch()
        layout.addLayout(hl)

        hl = QHBoxLayout()
        hl.addWidget(QLabel(translator.tr("settings_ext_whitelist_label")))
        hl.addWidget(self.ext_edit)
        hl.addWidget(self._help_btn("help_general_ext_whitelist"))
        hl.addStretch()
        layout.addLayout(hl)

        hl = QHBoxLayout()
        hl.addWidget(self.skip_binary_cb)
        hl.addWidget(self._help_btn("help_general_skip_binary"))
        hl.addStretch()
        layout.addLayout(hl)

        hl = QHBoxLayout()
        hl.addWidget(self.gitignore_cb)
        hl.addWidget(self._help_btn("help_general_gitignore"))
        hl.addStretch()
        layout.addLayout(hl)

        hl = QHBoxLayout()
        hl.addWidget(QLabel(translator.tr("settings_custom_ignore")))
        hl.addWidget(self._help_btn("help_general_custom_ignore"))
        hl.addStretch()
        layout.addLayout(hl)

        layout.addWidget(self.custom_ignore_edit)
        layout.addStretch()
        return page

    def _choose_export_dir(self):
        current = self.export_dir_edit.text().strip()
        if not current or not Path(current).exists():
            current = str(Path.home() / "Downloads")
        folder = QFileDialog.getExistingDirectory(
            self,
            translator.tr("settings_choose_dir"),
            current
        )
        if folder:
            self.export_dir_edit.setText(folder)

    def _create_perf(self):
        page = QWidget()
        layout = QVBoxLayout(page)

        self.max_file_spin = QSpinBox()
        self.max_file_spin.setRange(0, 1000000)
        self.max_file_spin.setFixedWidth(120)
        self.max_file_spin.setFocusPolicy(Qt.StrongFocus)

        self.max_depth_spin = QSpinBox()
        self.max_depth_spin.setRange(0, 999)
        self.max_depth_spin.setFixedWidth(120)
        self.max_depth_spin.setFocusPolicy(Qt.StrongFocus)

        self.count_lines_cb = QCheckBox(translator.tr("perf_count_lines"))
        self.skip_large_cb = QCheckBox(translator.tr("perf_skip_large"))
        self.adaptive_mode_cb = QCheckBox(translator.tr("perf_adaptive_mode"))
        self.enable_prescan_cb = QCheckBox(translator.tr("enable_prescan"))

        self.mem_thresh_spin = QSpinBox()
        self.mem_thresh_spin.setRange(50, 99)
        self.mem_thresh_spin.setFixedWidth(120)
        self.mem_thresh_spin.setFocusPolicy(Qt.StrongFocus)

        self.cpu_thresh_spin = QSpinBox()
        self.cpu_thresh_spin.setRange(50, 99)
        self.cpu_thresh_spin.setFixedWidth(120)
        self.cpu_thresh_spin.setFocusPolicy(Qt.StrongFocus)

        for label, widget, help_key in [
            (translator.tr("perf_max_file_count"), self.max_file_spin, "help_perf_max_file_count"),
            (translator.tr("perf_max_depth"), self.max_depth_spin, "help_perf_max_depth"),
            (translator.tr("perf_count_lines"), self.count_lines_cb, "help_perf_count_lines"),
            (translator.tr("perf_skip_large"), self.skip_large_cb, "help_perf_skip_large"),
            (translator.tr("perf_adaptive_mode"), self.adaptive_mode_cb, "help_perf_adaptive_mode"),
            (translator.tr("enable_prescan"), self.enable_prescan_cb, "help_perf_enable_prescan"),
            (translator.tr("perf_mem_threshold"), self.mem_thresh_spin, "help_perf_mem_threshold"),
            (translator.tr("perf_cpu_threshold"), self.cpu_thresh_spin, "help_perf_cpu_threshold"),
        ]:
            hl = QHBoxLayout()
            if isinstance(widget, QCheckBox):
                hl.addWidget(widget)
            else:
                hl.addWidget(QLabel(label))
                hl.addWidget(widget)
            hl.addWidget(self._help_btn(help_key))
            hl.addStretch()
            layout.addLayout(hl)

        layout.addStretch()
        return page

    def _create_appearance(self):
        page = QWidget()
        layout = QVBoxLayout(page)

        self.theme_group = QGroupBox(translator.tr("settings_theme"))
        tl = QVBoxLayout(self.theme_group)
        self.theme_combo = QComboBox()
        tl.addWidget(self.theme_combo)
        layout.addWidget(self.theme_group)

        self.font_group = QGroupBox(translator.tr("font_settings"))
        fl = QFormLayout(self.font_group)
        self.font_combo = QFontComboBox()
        self.font_combo.setCurrentFont(QFont("Segoe UI", 9))
        self.font_size_spin = QSpinBox()
        self.font_size_spin.setRange(8, 24)
        self.font_size_spin.setFixedWidth(120)
        self.font_size_spin.setFocusPolicy(Qt.StrongFocus)
        fl.addRow(translator.tr("font_family"), self.font_combo)
        fl.addRow(translator.tr("font_size"), self.font_size_spin)
        layout.addWidget(self.font_group)

        layout.addStretch()
        return page

    def _create_shortcuts(self):
        page = QWidget()
        layout = QVBoxLayout(page)

        self.shortcuts_note = QLabel(translator.tr("shortcuts_note"))
        self.shortcuts_note.setWordWrap(True)
        layout.addWidget(self.shortcuts_note)

        self.shortcut_widgets = []
        container = QWidget()
        cl = QVBoxLayout(container)
        cl.setSpacing(8)

        self.shortcut_actions = {
            "boss_key": translator.tr("action_boss_key"),
            "open_settings": translator.tr("action_open_settings"),
            "generate_tree": translator.tr("action_generate_tree"),
        }

        for aid, name in self.shortcut_actions.items():
            row = QWidget()
            rl = QHBoxLayout(row)
            rl.setContentsMargins(0, 0, 0, 0)

            label = QLabel(name)
            label.setMinimumWidth(120)

            key_edit = QKeySequenceEdit()
            key_edit.setMinimumWidth(150)
            key_edit.setFocusPolicy(Qt.StrongFocus)
            key_edit.setClearButtonEnabled(True)

            clear_btn = QPushButton("✖")
            clear_btn.setFixedSize(28, 28)
            clear_btn.clicked.connect(lambda checked, ke=key_edit: ke.clear())

            rl.addWidget(label)
            rl.addWidget(key_edit)
            rl.addWidget(clear_btn)

            if aid == "boss_key":
                rl.addWidget(self._help_btn("help_shortcut_boss_key"))

            rl.addStretch()
            cl.addWidget(row)
            self.shortcut_widgets.append((aid, key_edit))

        layout.addWidget(container)
        layout.addStretch()
        return page

    def _load_shortcuts(self):
        for aid, key_edit in self.shortcut_widgets:
            seq = self.settings.get_shortcut(aid)
            if seq:
                key_edit.setKeySequence(QKeySequence(seq))
            else:
                key_edit.clear()

    def retranslate_ui(self):
        self.setWindowTitle(translator.tr("settings_title"))

        for idx, (key, emoji) in enumerate(self.nav_actions):
            if idx < len(self.nav_btns):
                self.nav_btns[idx].setText(f"{emoji}  {translator.tr(key)}")

        self.apply_btn.setText(translator.tr("apply"))
        self.ok_btn.setText(translator.tr("ok"))
        self.cancel_btn.setText(translator.tr("cancel"))

        self.lang_label.setText(translator.tr("settings_language"))
        self.export_dir_label.setText(translator.tr("settings_default_export_dir"))
        self.export_dir_btn.setText(translator.tr("settings_choose_dir"))
        self.auto_refresh_cb.setText(translator.tr("enable_auto_refresh"))
        self.autostart_cb.setText(translator.tr("settings_autostart"))
        self.skip_binary_cb.setText(translator.tr("settings_skip_binary"))
        self.gitignore_cb.setText(translator.tr("settings_gitignore"))

        self.lang_combo.clear()
        self.lang_combo.addItem(translator.tr("settings_language_follow_system"), "system")
        for code, name in [
            ("zh_CN", "中文 (简体)"),
            ("zh_TW", "中文 (繁體)"),
            ("en_US", "English"),
            ("ja", "日本語"),
            ("ru", "Русский"),
            ("de", "Deutsch"),
            ("fr", "Français"),
            ("es", "Español")
        ]:
            self.lang_combo.addItem(name, code)

        raw_lang = self.settings.s.value("language", "")
        target = raw_lang if raw_lang else "system"
        idx = self.lang_combo.findData(target)
        if idx != -1:
            self.lang_combo.setCurrentIndex(idx)
        else:
            sys_idx = self.lang_combo.findData("system")
            if sys_idx != -1:
                self.lang_combo.setCurrentIndex(sys_idx)

        cur_close = self.close_combo.currentIndex()
        self.close_combo.clear()
        self.close_combo.addItems([
            translator.tr("settings_close_tray"),
            translator.tr("settings_close_exit")
        ])
        if 0 <= cur_close < self.close_combo.count():
            self.close_combo.setCurrentIndex(cur_close)

        self.filter_combo.clear()
        self.filter_combo.addItems([
            translator.tr("filter_type_all"),
            translator.tr("filter_type_dir"),
            translator.tr("filter_type_file")
        ])
        self.filter_combo.setCurrentIndex(self.settings.get_default_filter_type())

        self.theme_group.setTitle(translator.tr("settings_theme"))
        cur_mode = self.settings.get_theme_mode()
        theme_map = {0: "system", 1: "light", 2: "dark", 3: "green", 4: "yellow", 5: "blue", 6: "purple"}
        data_value = theme_map.get(cur_mode, "system")
        self.theme_combo.clear()
        order = [
            ("system", "settings_theme_system"),
            ("light", "settings_theme_light"),
            ("dark", "settings_theme_dark"),
            ("green", "settings_theme_green"),
            ("yellow", "settings_theme_yellow"),
            ("blue", "settings_theme_blue"),
            ("purple", "settings_theme_purple"),
        ]
        for val, name in order:
            self.theme_combo.addItem(translator.tr(name), val)
        idx = self.theme_combo.findData(data_value)
        if idx != -1:
            self.theme_combo.setCurrentIndex(idx)

        self.font_group.setTitle(translator.tr("font_settings"))
        self.shortcuts_note.setText(translator.tr("shortcuts_note"))

    def _load_settings(self):
        self.auto_refresh_cb.setChecked(self.settings.get_auto_refresh())
        self.autostart_cb.setChecked(self.settings.get_autostart())
        self.close_combo.setCurrentIndex(self.settings.get_close_action())
        self.filter_combo.setCurrentIndex(self.settings.get_default_filter_type())
        self.ext_edit.setText(self.settings.get_ext_whitelist())
        self.skip_binary_cb.setChecked(self.settings.get_skip_binary())
        self.gitignore_cb.setChecked(self.settings.get_use_gitignore())
        custom = self.settings.get_custom_ignore_patterns()
        self.custom_ignore_edit.setPlainText("\n".join(custom))
        self.export_dir_edit.setText(self.settings.get_default_export_dir())

        self.max_file_spin.setValue(self.ps.get_max_file_count())
        self.max_depth_spin.setValue(self.ps.get_max_depth())
        self.count_lines_cb.setChecked(self.ps.get_count_lines_enabled())
        self.skip_large_cb.setChecked(self.ps.get_skip_large_files())
        self.adaptive_mode_cb.setChecked(self.ps.get_adaptive_mode())
        self.enable_prescan_cb.setChecked(self.ps.get_enable_prescan())
        self.mem_thresh_spin.setValue(int(self.ps.get_warning_memory_threshold()))
        self.cpu_thresh_spin.setValue(int(self.ps.get_warning_cpu_threshold()))

        font_family = self.settings.get_font_family()
        if font_family:
            self.font_combo.setCurrentFont(QFont(font_family))
        self.font_size_spin.setValue(self.settings.get_font_size())

        theme = self.settings.get_theme_mode()
        theme_map = {0: "system", 1: "light", 2: "dark", 3: "green", 4: "yellow", 5: "blue", 6: "purple"}
        self.apply_theme_from_name(theme_map.get(theme, "light"))

        for widget in [self.max_file_spin, self.max_depth_spin,
                       self.mem_thresh_spin, self.cpu_thresh_spin,
                       self.font_size_spin]:
            widget.setFocusPolicy(Qt.StrongFocus)

        self.max_file_spin.setFocus()

    def _apply(self):
        self._save()
        self.retranslate_ui()

        theme = self.settings.get_theme_mode()
        theme_map = {0: "system", 1: "light", 2: "dark", 3: "green", 4: "yellow", 5: "blue", 6: "purple"}
        self.apply_theme_from_name(theme_map.get(theme, "light"))

        if self.parent() and hasattr(self.parent(), '_apply_settings_immediate'):
            self.parent()._apply_settings_immediate()

        if self.parent() and hasattr(self.parent(), 'tree_tab'):
            if hasattr(self.parent().tree_tab, 'reload_ui_settings'):
                self.parent().tree_tab.reload_ui_settings()

    def accept(self):
        self._apply()
        super().accept()

    def _save(self):
        data = self.theme_combo.currentData()
        mode_map = {"system": 0, "light": 1, "dark": 2, "green": 3, "yellow": 4, "blue": 5, "purple": 6}
        self.settings.set_theme_mode(mode_map.get(data, 0))

        selected = self.lang_combo.currentData()
        if selected == "system":
            self.settings.set_language("system")
            new_lang = self.settings.get_language()
        else:
            self.settings.set_language(selected)
            new_lang = selected
        translator.set_language(new_lang)

        export_dir = self.export_dir_edit.text().strip()
        if export_dir:
            self.settings.set_default_export_dir(export_dir)

        self.settings.set_auto_refresh(self.auto_refresh_cb.isChecked())
        self.settings.set_autostart(self.autostart_cb.isChecked())
        self.settings.set_close_action(self.close_combo.currentIndex())
        self.settings.set_default_filter_type(self.filter_combo.currentIndex())
        self.settings.set_ext_whitelist(self.ext_edit.text())
        self.settings.set_skip_binary(self.skip_binary_cb.isChecked())
        self.settings.set_use_gitignore(self.gitignore_cb.isChecked())
        custom = [l.strip() for l in self.custom_ignore_edit.toPlainText().splitlines() if l.strip()]
        self.settings.set_custom_ignore_patterns(custom)

        self.ps.set_max_file_count(self.max_file_spin.value())
        self.ps.set_max_depth(self.max_depth_spin.value())
        self.ps.set_count_lines_enabled(self.count_lines_cb.isChecked())
        self.ps.set_skip_large_files(self.skip_large_cb.isChecked())
        self.ps.set_adaptive_mode(self.adaptive_mode_cb.isChecked())
        self.ps.set_enable_prescan(self.enable_prescan_cb.isChecked())
        self.ps.set_warning_memory_threshold(float(self.mem_thresh_spin.value()))
        self.ps.set_warning_cpu_threshold(float(self.cpu_thresh_spin.value()))

        self.settings.set_font_family(self.font_combo.currentFont().family())
        self.settings.set_font_size(self.font_size_spin.value())

        for aid, key_edit in self.shortcut_widgets:
            seq = key_edit.keySequence()
            self.settings.set_shortcut(aid, "" if seq.isEmpty() else seq.toString())