import os
import re
import json
import yaml
import threading
import platform
import subprocess
from pathlib import Path
from datetime import datetime

from PySide6.QtCore import (
    QThread, Signal, Qt, QStandardPaths, QTimer
)
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QTreeWidget, QTreeWidgetItem, QFileDialog, QMessageBox,
    QProgressBar, QApplication, QLabel, QCheckBox,
    QLineEdit, QGroupBox, QGridLayout, QMenu, QStyle
)
from PySide6.QtGui import QFont, QCursor, QDragEnterEvent, QDropEvent, QAction, QColor

from core.tree_generator import TreeGenerator
from core.settings_manager import SettingsManager
from core.performance_settings import PerformanceSettings
from gui.html_exporter import HTMLExporter
from gui.pdf_exporter import PDFExporter
from utils.translator import translator
from utils.theme_utils import highlight_colors, get_system_theme


class TreeGenWorker(QThread):
    tree_finished = Signal(object)
    node_received = Signal(str, int, bool, str)
    error = Signal(str)
    progress = Signal(int, int, str)
    warning = Signal(str)

    def __init__(self, root, ft, whitelist, skip_bin, use_gi, custom, ps):
        super().__init__()
        self.root = root
        self.ft = ft
        self.whitelist = whitelist
        self.skip_bin = skip_bin
        self.use_gi = use_gi
        self.custom = custom
        self.ps = ps
        self._stop_event = threading.Event()

    def cancel(self):
        self._stop_event.set()

    def run(self):
        try:
            gen = TreeGenerator.generate_stream(
                self.root, self.ft, self.whitelist, self.skip_bin, self.use_gi,
                self.custom,
                progress_callback=lambda p, t, e: self.progress.emit(p, t, e),
                warning_callback=lambda m: self.warning.emit(m),
                cancel_event=self._stop_event,
                performance_settings=self.ps,
                stats_callback=lambda s: self.tree_finished.emit(s),
                line_callback=lambda line, is_dir, depth, full_path: self.node_received.emit(line, depth, is_dir, full_path)
            )
            for _ in gen:
                pass
        except InterruptedError:
            self.error.emit("用户取消了")
        except Exception as e:
            self.error.emit(str(e))


class TreeTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.settings = SettingsManager()
        self.ps = PerformanceSettings()
        self.current_root = ""
        self.current_stats = None
        self.worker = None
        self.raw_lines = []
        self.last_snapshot = {}

        self._tree_node_limit = 5000
        self._tree_node_count = 0

        self.poll_timer = QTimer(self)
        self.poll_timer.timeout.connect(self._check_changes)
        self.poll_timer.start(2000)

        self.setAcceptDrops(True)
        self._update_highlight()
        self._setup_ui()
        self._load_ui()
        self._setup_context_menu()

    def _setup_watcher(self):
        if self.settings.get_auto_refresh():
            if not self.poll_timer.isActive():
                self.poll_timer.start(2000)
        else:
            if self.poll_timer.isActive():
                self.poll_timer.stop()

    def _update_highlight(self):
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
        colors = highlight_colors.get(theme, highlight_colors["light"])
        self.highlight_bg = QColor(colors["highlight"])
        self.highlight_fg = QColor(colors["highlighted_text"])

    def _setup_ui(self):
        self.path_label = QLabel(translator.tr("path_label"))
        self.path_edit = QLineEdit()
        self.path_edit.setPlaceholderText(translator.tr("path_placeholder"))
        self.path_edit.textChanged.connect(self._on_path_changed)
        self.browse_btn = QPushButton(translator.tr("browse"))
        self.browse_btn.clicked.connect(self._browse)

        self.ext_label = QLabel(translator.tr("ext_whitelist"))
        self.ext_edit = QLineEdit()
        self.ext_edit.setPlaceholderText(".py,.txt,.md")
        self.ext_edit.editingFinished.connect(self._on_ext_changed)

        self.skip_bin_cb = QCheckBox(translator.tr("skip_binary"))
        self.skip_bin_cb.stateChanged.connect(self._on_skip_changed)
        self.gitignore_cb = QCheckBox(translator.tr("use_gitignore"))
        self.gitignore_cb.stateChanged.connect(self._on_gitignore_changed)

        self.start_btn = QPushButton(translator.tr("btn_start"))
        self.start_btn.setEnabled(False)
        self.start_btn.clicked.connect(self.generate_tree_async)

        layout = QVBoxLayout(self)
        gb = QGroupBox(translator.tr("filter_group"))
        fl = QGridLayout(gb)

        fl.addWidget(self.path_label, 0, 0)
        fl.addWidget(self.path_edit, 0, 1)
        fl.addWidget(self.browse_btn, 0, 2)

        fl.addWidget(self.ext_label, 1, 0)
        fl.addWidget(self.ext_edit, 1, 1, 1, 2)

        fl.addWidget(self.skip_bin_cb, 2, 0, 1, 2)
        fl.addWidget(self.gitignore_cb, 3, 0, 1, 2)

        sl = QHBoxLayout()
        sl.addStretch()
        sl.addWidget(self.start_btn)
        fl.addLayout(sl, 4, 0, 1, 3)

        layout.addWidget(gb)

        export_layout = QHBoxLayout()
        self.export_md = QPushButton(translator.tr("btn_export_md"))
        self.export_md.clicked.connect(self._export_md)
        self.export_html = QPushButton(translator.tr("btn_export_html"))
        self.export_html.clicked.connect(self._export_html)
        self.export_json = QPushButton(translator.tr("btn_export_json"))
        self.export_json.clicked.connect(self._export_json)
        self.export_yaml = QPushButton(translator.tr("btn_export_yaml"))
        self.export_yaml.clicked.connect(self._export_yaml)
        self.export_pdf = QPushButton(translator.tr("btn_export_pdf"))
        self.export_pdf.clicked.connect(self._export_pdf)
        self.copy_btn = QPushButton(translator.tr("btn_copy_tree"))
        self.copy_btn.clicked.connect(self._copy_tree)

        for b in [self.export_md, self.export_html, self.export_json,
                  self.export_yaml, self.export_pdf, self.copy_btn]:
            b.setEnabled(False)

        export_layout.addWidget(self.export_md)
        export_layout.addWidget(self.export_html)
        export_layout.addWidget(self.export_json)
        export_layout.addWidget(self.export_yaml)
        export_layout.addWidget(self.export_pdf)
        export_layout.addWidget(self.copy_btn)
        export_layout.addStretch()
        layout.addLayout(export_layout)

        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)

        self.tree = QTreeWidget()
        self.tree.setHeaderLabel(translator.tr("directory_tree"))
        self.tree.setFont(QFont("Menlo", 11))
        self.tree.setIndentation(20)
        layout.addWidget(self.tree)

        self.stats_label = QLabel()
        self.stats_label.setWordWrap(True)
        layout.addWidget(self.stats_label)

        cancel_layout = QHBoxLayout()
        cancel_layout.addStretch()
        self.cancel_btn = QPushButton(translator.tr("cancel"))
        self.cancel_btn.setVisible(False)
        self.cancel_btn.clicked.connect(self._cancel)
        cancel_layout.addWidget(self.cancel_btn)
        layout.addLayout(cancel_layout)

        self.retranslate_ui()

    def _setup_context_menu(self):
        self.tree.setContextMenuPolicy(Qt.CustomContextMenu)
        self.tree.customContextMenuRequested.connect(self._show_context_menu)

    def _show_context_menu(self, pos):
        item = self.tree.itemAt(pos)
        if not item:
            return
        menu = QMenu()
        if platform.system() == "Darwin":
            text = "在访达中显示"
        elif platform.system() == "Windows":
            text = "在文件管理器中显示"
        else:
            text = translator.tr("open_in_file_manager")
        act = QAction(text, self)
        act.triggered.connect(lambda: self._reveal(item))
        menu.addAction(act)
        menu.exec(self.tree.viewport().mapToGlobal(pos))

    def _reveal(self, item):
        full_path = item.data(0, Qt.UserRole)
        if full_path and Path(full_path).exists():
            p = Path(full_path)
            try:
                if platform.system() == "Darwin":
                    subprocess.run(["open", "-R", str(p)])
                elif platform.system() == "Windows":
                    subprocess.run(["explorer", "/select,", str(p)])
                else:
                    subprocess.run(["xdg-open", str(p.parent)])
            except Exception:
                pass

    def retranslate_ui(self):
        self.path_label.setText(translator.tr("path_label"))
        self.ext_label.setText(translator.tr("ext_whitelist"))
        self.path_edit.setPlaceholderText(translator.tr("path_placeholder"))
        self.browse_btn.setText(translator.tr("browse"))
        self.skip_bin_cb.setText(translator.tr("skip_binary"))
        self.gitignore_cb.setText(translator.tr("use_gitignore"))
        self.start_btn.setText(translator.tr("btn_start"))
        self.export_md.setText(translator.tr("btn_export_md"))
        self.export_html.setText(translator.tr("btn_export_html"))
        self.export_json.setText(translator.tr("btn_export_json"))
        self.export_yaml.setText(translator.tr("btn_export_yaml"))
        self.export_pdf.setText(translator.tr("btn_export_pdf"))
        self.copy_btn.setText(translator.tr("btn_copy_tree"))
        self.cancel_btn.setText(translator.tr("cancel"))
        self.tree.setHeaderLabel(translator.tr("directory_tree"))
        if self.current_stats:
            self._update_stats()

    def _load_ui(self):
        self.ext_edit.setText(self.settings.get_ext_whitelist())
        self.skip_bin_cb.setChecked(self.settings.get_skip_binary())
        self.gitignore_cb.setChecked(self.settings.get_use_gitignore())

    def reload_ui_settings(self):
        self.ext_edit.setText(self.settings.get_ext_whitelist())
        self.skip_bin_cb.setChecked(self.settings.get_skip_binary())
        self.gitignore_cb.setChecked(self.settings.get_use_gitignore())

    def _on_ext_changed(self):
        self.settings.set_ext_whitelist(self.ext_edit.text())

    def _on_skip_changed(self):
        self.settings.set_skip_binary(self.skip_bin_cb.isChecked())

    def _on_gitignore_changed(self):
        self.settings.set_use_gitignore(self.gitignore_cb.isChecked())

    def _on_path_changed(self, text):
        if text.strip():
            try:
                p = Path(text.strip()).resolve()
                if p.exists() and p.is_dir():
                    self.current_root = str(p)
                    self.start_btn.setEnabled(True)
                    self._refresh_snapshot()
                    return
            except Exception:
                pass
        self.start_btn.setEnabled(False)

    def _browse(self):
        folder = QFileDialog.getExistingDirectory(
            self,
            translator.tr("browse"),
            str(Path.home())
        )
        if folder:
            self.current_root = folder
            self.path_edit.setText(folder)
            self.start_btn.setEnabled(True)
            self._refresh_snapshot()
            self._enable_exports(False)

    def _refresh_snapshot(self):
        if not self.current_root or not Path(self.current_root).exists():
            self.last_snapshot = {}
            return
        self.last_snapshot = self._get_snapshot()

    def _get_snapshot(self):
        snap = {}
        try:
            for root, dirs, files in os.walk(self.current_root):
                d = Path(root)
                try:
                    snap[str(d)] = d.stat().st_mtime
                except Exception:
                    snap[str(d)] = 0
                for f in files:
                    p = d / f
                    try:
                        snap[str(p)] = p.stat().st_mtime
                    except Exception:
                        snap[str(p)] = 0
        except Exception:
            pass
        return snap

    def _check_changes(self):
        if not self.current_root or not self.settings.get_auto_refresh():
            return
        if self.worker and self.worker.isRunning():
            return
        new = self._get_snapshot()
        if new != self.last_snapshot:
            self.last_snapshot = new
            self.generate_tree_async()

    def _enable_exports(self, enabled):
        for b in [self.export_md, self.export_html, self.export_json,
                  self.export_yaml, self.export_pdf, self.copy_btn]:
            b.setEnabled(enabled)

    def generate_tree_async(self):
        self._parent_stack = {}
        self._tree_node_count = 0

        if self.worker and self.worker.isRunning():
            self.window().show_status("已有任务在运行", 2000)
            return

        ft = self.settings.get_default_filter_type()
        ext_text = self.ext_edit.text()
        ext_list = [e.strip().lower() for e in ext_text.split(",") if e.strip()]
        skip_bin = self.skip_bin_cb.isChecked()
        use_gi = self.gitignore_cb.isChecked()
        custom = self.settings.get_custom_ignore_patterns()

        self.settings.set_ext_whitelist(ext_text)
        self.settings.set_skip_binary(skip_bin)
        self.settings.set_use_gitignore(use_gi)

        self.start_btn.setEnabled(False)
        self._enable_exports(False)
        self.cancel_btn.setVisible(True)
        self.cancel_btn.setEnabled(True)

        if self.ps.get_enable_prescan():
            self.progress_bar.setVisible(True)
            self.progress_bar.setValue(0)
            self.progress_bar.setFormat("预扫描...")
        else:
            self.progress_bar.setVisible(False)

        self.tree.clear()
        self.stats_label.clear()
        self.raw_lines = []
        QApplication.setOverrideCursor(QCursor(Qt.WaitCursor))

        self.worker = TreeGenWorker(
            self.current_root, ft, ext_list, skip_bin, use_gi, custom, self.ps
        )
        self.worker.node_received.connect(self._add_node)
        self.worker.tree_finished.connect(self._on_finished)
        self.worker.error.connect(self._on_error)
        self.worker.progress.connect(self._on_progress)
        self.worker.warning.connect(self._on_warning)
        self.worker.start()

    def _add_node(self, line, depth, is_dir, full_path):
        self.raw_lines.append(line)

        if self._tree_node_count >= self._tree_node_limit:
            return

        if not hasattr(self, '_parent_stack'):
            self._parent_stack = {}
        if depth == 0:
            parent = self.tree.invisibleRootItem()
        else:
            parent = self._parent_stack.get(depth - 1)
            if parent is None:
                parent = self.tree.invisibleRootItem()

        name = re.sub(r'^[├└─│ ]+', '', line).rstrip('/')
        item = QTreeWidgetItem(parent)
        item.setText(0, name)
        item.setIcon(0, self.style().standardIcon(QStyle.SP_DirIcon if is_dir else QStyle.SP_FileIcon))
        if full_path:
            item.setData(0, Qt.UserRole, full_path)
        self._parent_stack[depth] = item
        self._tree_node_count += 1

    def _cancel(self):
        if self.worker:
            self.worker.cancel()
            self.cancel_btn.setEnabled(False)
            self.cancel_btn.setText(translator.tr("cancelling"))

    def _on_progress(self, current, total, eta):
        if total > 0:
            percent = int(current / total * 100)
            self.progress_bar.setValue(percent)
            if eta and eta != "0秒":
                self.progress_bar.setFormat(f"{current}/{total} ({percent}%) 剩余 {eta}")
            else:
                self.progress_bar.setFormat(f"{current}/{total} ({percent}%)")

    def _on_warning(self, msg):
        self.window().show_status(msg, 3000)

    def _on_finished(self, stats):
        self.current_stats = stats
        self._update_stats()
        self.progress_bar.setVisible(False)
        self.cancel_btn.setVisible(False)
        self.start_btn.setEnabled(True)
        self._enable_exports(True)
        QApplication.restoreOverrideCursor()
        if self.worker:
            self.worker.deleteLater()
            self.worker = None
        if hasattr(self, '_parent_stack'):
            delattr(self, '_parent_stack')

        if self._tree_node_count >= self._tree_node_limit:
            self.window().show_status(
                f"界面仅显示前 {self._tree_node_limit} 个节点，完整数据可正常导出",
                5000
            )

    def _update_stats(self):
        s = self.current_stats
        if not s:
            return
        total_mb = s.total_size / (1024 * 1024)
        avg_kb = (s.total_size / s.total_files) / 1024 if s.total_files > 0 else 0
        max_mb = s.max_file_size / (1024 * 1024)
        self.stats_label.setText(f"""
        {translator.tr('stat_total_size').format(total_mb)}<br>
        {translator.tr('stat_avg_file_size').format(avg_kb)}<br>
        {translator.tr('stat_max_file').format(s.max_file_path, max_mb)}<br>
        {translator.tr('stat_max_depth').format(s.max_depth)}<br>
        """)

    def _on_error(self, msg):
        QMessageBox.critical(self, translator.tr("error_title"), msg)
        self.progress_bar.setVisible(False)
        self.cancel_btn.setVisible(False)
        self.start_btn.setEnabled(True)
        self._enable_exports(False)
        QApplication.restoreOverrideCursor()
        if self.worker:
            self.worker.deleteLater()
            self.worker = None

    def _get_tree_text(self):
        return "\n".join(self.raw_lines)

    def _get_save_path(self, ext, file_filter):
        name = Path(self.current_root).name if self.current_root else "directory"
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        try:
            base_dir = Path(self.settings.get_default_export_dir())
            if not base_dir.exists() or not base_dir.is_dir():
                base_dir = Path.home() / "Downloads"
        except Exception:
            base_dir = Path.home() / "Downloads"
        default = str(base_dir / f"{name}_{ts}.{ext}")
        key_map = {
            "md": "btn_export_md",
            "html": "btn_export_html",
            "json": "btn_export_json",
            "yaml": "btn_export_yaml",
            "pdf": "btn_export_pdf",
        }
        title = translator.tr(key_map.get(ext, "btn_export_md"))
        return QFileDialog.getSaveFileName(self, title, default, file_filter)

    def _export_md(self):
        if not self.current_stats:
            QMessageBox.warning(self, translator.tr("warning_title"), translator.tr("no_stats"))
            return
        path, _ = self._get_save_path("md", "Markdown (*.md)")
        if not path:
            return
        try:
            tree = self._get_tree_text()
            with open(path, 'w', encoding='utf-8') as f:
                f.write(f"# {translator.tr('app_title')}: {Path(self.current_root).name}\n\n")
                f.write("## Statistics\n\n")
                f.write(f"- Total directories: {self.current_stats.total_dirs}\n")
                f.write(f"- Total files: {self.current_stats.total_files}\n")
                f.write(f"- Total code lines: {self.current_stats.total_code_lines}\n")
                f.write(f"- Total size: {self.current_stats.total_size / (1024*1024):.2f} MB\n")
                f.write("- Language composition:\n")
                for ext, cnt in sorted(self.current_stats.language_counts.items()):
                    lines = self.current_stats.language_lines.get(ext, 0)
                    f.write(f"  - `{ext}`: {cnt} files, {lines} lines\n")
                f.write("\n## Directory Tree\n\n<pre>\n")
                f.write(tree)
                f.write("\n</pre>\n")
            QMessageBox.information(self, translator.tr("success_title"),
                                    translator.tr("export_success").format(path))
        except Exception as e:
            QMessageBox.critical(self, translator.tr("error_title"),
                                 translator.tr("export_fail").format(str(e)))

    def _export_html(self):
        if not self.current_stats:
            QMessageBox.warning(self, translator.tr("warning_title"), translator.tr("no_stats"))
            return
        path, _ = self._get_save_path("html", "HTML (*.html)")
        if not path:
            return
        try:
            HTMLExporter.export(self._get_tree_text(), self.current_stats, path, self.current_root)
            QMessageBox.information(self, translator.tr("success_title"),
                                    translator.tr("export_success").format(path))
        except Exception as e:
            QMessageBox.critical(self, translator.tr("error_title"),
                                 translator.tr("export_fail").format(str(e)))

    def _export_json(self):
        if not self.current_stats:
            QMessageBox.warning(self, translator.tr("warning_title"), translator.tr("no_stats"))
            return
        path, _ = self._get_save_path("json", "JSON (*.json)")
        if not path:
            return
        try:
            data = {
                "root": self.current_root,
                "tree": self._get_tree_text(),
                "statistics": self.current_stats.to_dict()
            }
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            QMessageBox.information(self, translator.tr("success_title"),
                                    translator.tr("export_success").format(path))
        except Exception as e:
            QMessageBox.critical(self, translator.tr("error_title"),
                                 translator.tr("export_fail").format(str(e)))

    def _export_yaml(self):
        if not self.current_stats:
            QMessageBox.warning(self, translator.tr("warning_title"), translator.tr("no_stats"))
            return
        path, _ = self._get_save_path("yaml", "YAML (*.yaml *.yml)")
        if not path:
            return
        try:
            data = {
                "root": self.current_root,
                "tree": self._get_tree_text(),
                "statistics": self.current_stats.to_dict()
            }
            import yaml
            def str_presenter(dumper, data):
                if '\n' in data:
                    return dumper.represent_scalar('tag:yaml.org,2002:str', data, style='|')
                return dumper.represent_scalar('tag:yaml.org,2002:str', data)
            yaml.add_representer(str, str_presenter)
            with open(path, 'w', encoding='utf-8') as f:
                yaml.dump(data, f, allow_unicode=True, sort_keys=False, default_flow_style=False)
            QMessageBox.information(self, translator.tr("success_title"),
                                    translator.tr("export_success").format(path))
        except Exception as e:
            QMessageBox.critical(self, translator.tr("error_title"),
                                 translator.tr("export_fail").format(str(e)))

    def _export_pdf(self):
        if not self.current_stats:
            QMessageBox.warning(self, translator.tr("warning_title"), translator.tr("no_stats"))
            return
        path, _ = self._get_save_path("pdf", "PDF (*.pdf)")
        if not path:
            return
        try:
            PDFExporter.export(self._get_tree_text(), self.current_stats, path, self.current_root)
            QMessageBox.information(self, translator.tr("success_title"),
                                    translator.tr("export_success").format(path))
        except Exception as e:
            QMessageBox.critical(self, translator.tr("error_title"),
                                 translator.tr("export_fail").format(str(e)))

    def _copy_tree(self):
        tree = self._get_tree_text()
        if not tree:
            QMessageBox.warning(self, translator.tr("warning_title"), translator.tr("no_content"))
            return
        QApplication.clipboard().setText(tree)
        QMessageBox.information(self, translator.tr("success_title"),
                                translator.tr("copied_to_clipboard"))

    def dragEnterEvent(self, e):
        if e.mimeData().hasUrls():
            e.acceptProposedAction()

    def dropEvent(self, e):
        urls = e.mimeData().urls()
        if urls:
            path = urls[0].toLocalFile()
            if path and Path(path).is_dir():
                self.current_root = path
                self.path_edit.setText(path)
                self.start_btn.setEnabled(True)
                self._refresh_snapshot()