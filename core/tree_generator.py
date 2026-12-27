import fnmatch
import threading
import time
import logging
from pathlib import Path
from typing import List, Optional, Callable

try:
    import pathspec
    HAS_PATHSPEC = True
except ImportError:
    HAS_PATHSPEC = False

from core.statistics import TreeStatistics, count_nonempty_lines
from core.system_monitor import SystemMonitor
from core.performance_settings import PerformanceSettings

logger = logging.getLogger(__name__)


class TreeGenerator:
    IGNORE = {
        '.git', '__pycache__', 'node_modules', '.DS_Store', '.idea',
        '*.pyc', '*.pyo', '*.so', '*.dll', '*.dylib', '*.exe',
        '*.app', '*.dmg', '*.iso', '*.bin', '*.dat', '*.db',
    }

    TEXT_EXTS = {
        '.py', '.txt', '.md', '.yml', '.yaml', '.json', '.xml', '.svg',
        '.css', '.js', '.html', '.htm', '.c', '.cpp', '.h', '.hpp',
        '.java', '.go', '.rs', '.sh', '.bat', '.ps1', '.ini', '.cfg',
        '.conf', '.toml', '.rst', '.tex', '.bib', '.log', '.rtf', '.csv',
        '.ts', '.tsx', '.jsx', '.vue', '.svelte'
    }

    class AdaptiveState:
        def __init__(self, ps):
            self.ps = ps
            self._enabled = ps.get_count_lines_enabled()
            self._adaptive_on = ps.get_adaptive_mode()
            self._disabled = False
            self._last_check = 0
            self._interval = 100
            self._warn_thresh = ps.get_warning_memory_threshold()
            # 恢复阈值 = 告警阈值 - 5，形成缓冲区间，避免频繁抖动
            self._recover_thresh = max(0.0, self._warn_thresh - 5.0)

        def should(self):
            """当前是否应该执行行数统计"""
            return self._enabled and not self._disabled

        def update(self, cnt):
            """每处理 _interval 个文件检查一次内存，返回是否发生了状态切换"""
            # 自适应模式关闭时，不做任何降级，行统计始终按开关状态执行
            if not self._adaptive_on:
                if self._disabled:
                    self._disabled = False
                return False

            if cnt - self._last_check < self._interval:
                return False
            self._last_check = cnt

            mem = SystemMonitor.mem()

            if mem > self._warn_thresh and not self._disabled:
                self._disabled = True
                return True

            if mem <= self._recover_thresh and self._disabled:
                self._disabled = False
                return True

            return False

    @classmethod
    def generate_stream(
        cls,
        startpath: str,
        filter_type: int = 0,
        ext_whitelist: List[str] = None,
        skip_binary: bool = True,
        use_gitignore: bool = True,
        extra_ignore_patterns: List[str] = None,
        progress_callback: Optional[Callable] = None,
        warning_callback: Optional[Callable] = None,
        cancel_event: Optional[threading.Event] = None,
        performance_settings: Optional[PerformanceSettings] = None,
        stats_callback: Optional[Callable] = None,
        line_callback: Optional[Callable] = None,
    ):
        ps = performance_settings or PerformanceSettings()
        root = Path(startpath).resolve(strict=True)
        if not root.exists():
            raise FileNotFoundError(f"路径不存在: {startpath}")

        enable_prescan = ps.get_enable_prescan()
        total_files = 0
        if enable_prescan:
            if warning_callback:
                warning_callback("预扫描中...")
            total_files = cls._count_total_files(
                root, filter_type, ext_whitelist or [],
                skip_binary, use_gitignore, extra_ignore_patterns or [],
                ps, cancel_event
            )
            if warning_callback:
                warning_callback(f"预扫描完成: {total_files}")

        stats = TreeStatistics()
        stats.add_dir()

        ignore_patterns = set(cls.IGNORE)
        if extra_ignore_patterns:
            ignore_patterns.update(extra_ignore_patterns)

        gitignore_spec = None
        if use_gitignore and HAS_PATHSPEC:
            gf = root / '.gitignore'
            if gf.exists():
                try:
                    with open(gf, 'r', encoding='utf-8') as f:
                        gitignore_spec = pathspec.PathSpec.from_lines('gitwildmatch', f)
                except Exception as e:
                    logger.warning(f"读取 .gitignore 失败: {e}")

        max_depth = ps.get_max_depth()
        max_warn = ps.get_max_file_count()
        skip_large = ps.get_skip_large_files()
        large_thresh_mb = ps.get_large_file_threshold_mb()

        adaptive = cls.AdaptiveState(ps)
        processed = 0
        start = time.time()
        warned = False

        root_line = str(root) + "/"
        if line_callback:
            line_callback(root_line, True, 0, str(root))
        yield root_line

        def _filter_entries(path):
            """返回 (过滤后的列表, 错误信息)。列表元素 (entry, is_dir)。"""
            try:
                entries = sorted(path.iterdir(), key=lambda x: x.name.lower())
            except PermissionError as e:
                logger.warning(f"权限不足，跳过目录: {path} - {e}")
                return None, "权限不足"
            except (TimeoutError, OSError) as e:
                logger.warning(f"访问目录失败: {path} - {e}")
                return None, "访问失败"

            result = []
            for entry in entries:
                if cancel_event and cancel_event.is_set():
                    raise InterruptedError("用户取消")
                name = entry.name
                if name.startswith('.') or entry.is_symlink():
                    continue
                if any(fnmatch.fnmatch(name, p) for p in ignore_patterns):
                    continue
                if gitignore_spec:
                    try:
                        if gitignore_spec.match_file(str(entry.relative_to(root))):
                            continue
                    except ValueError:
                        continue
                try:
                    is_dir = entry.is_dir()
                except (PermissionError, OSError, TimeoutError) as e:
                    logger.warning(f"无法判断 {entry} 类型: {e}")
                    continue
                if filter_type == 1 and not is_dir:
                    continue
                if filter_type == 2 and is_dir:
                    continue
                if ext_whitelist and not is_dir:
                    if entry.suffix.lower() not in ext_whitelist:
                        continue
                if skip_binary and not is_dir and cls._is_binary(str(entry)):
                    continue
                result.append((entry, is_dir))
            return result, None

        def _process_node(entry, depth, is_dir):
            nonlocal processed, warned
            if is_dir:
                stats.add_dir(depth)
            else:
                lines = 0
                if adaptive.should():
                    try:
                        size_mb = entry.stat().st_size / (1024 * 1024)
                    except (TimeoutError, OSError) as e:
                        logger.warning(f"获取文件大小失败: {entry} - {e}")
                        size_mb = 0
                    if skip_large and size_mb > large_thresh_mb:
                        lines = 0
                    else:
                        lines = count_nonempty_lines(entry)
                stats.add_file(entry, depth, lines)

            processed += 1

            if progress_callback and (processed % 50 == 0 or processed == total_files):
                if enable_prescan and total_files > 0:
                    elapsed = time.time() - start
                    speed = processed / elapsed if elapsed > 0 else 0
                    remaining = max(0, total_files - processed)
                    eta = remaining / speed if speed > 0 else 0
                    progress_callback(processed, total_files, cls._fmt_time(eta))
                else:
                    progress_callback(processed, 0, "")

            if not warned and max_warn > 0 and processed > max_warn:
                if warning_callback:
                    warning_callback(f"已处理 {processed} 个文件，超过阈值 {max_warn}")
                warned = True

            if adaptive.update(processed) and warning_callback:
                warning_callback("内存恢复，重新启用行统计" if adaptive.should() else "内存过高，禁用行统计")

        stack = []

        entries, err = _filter_entries(root)
        if err:
            err_line = "└── [" + err + "]"
            if line_callback:
                line_callback(err_line, False, 1, "")
            yield err_line
        elif entries:
            for idx, (entry, is_dir) in enumerate(entries):
                is_last = (idx == len(entries) - 1)
                stack.append((entry, "", 1, is_last, is_dir))

        while stack:
            if cancel_event and cancel_event.is_set():
                raise InterruptedError("用户取消")

            entry, prefix, depth, is_last, is_dir = stack.pop()

            _process_node(entry, depth, is_dir)

            connector = "└── " if is_last else "├── "
            line = prefix + connector + entry.name
            try:
                full_path = str(entry.resolve())
            except (OSError, RuntimeError):
                full_path = str(entry)
            if line_callback:
                line_callback(line, is_dir, depth, full_path)
            yield line

            if is_dir and (max_depth == 0 or depth < max_depth):
                sub_entries, sub_err = _filter_entries(entry)
                if sub_err:
                    sub_prefix = prefix + ("    " if is_last else "│   ")
                    err_line = sub_prefix + "└── [" + sub_err + "]"
                    if line_callback:
                        line_callback(err_line, False, depth + 1, "")
                    yield err_line
                elif sub_entries:
                    sub_prefix = prefix + ("    " if is_last else "│   ")
                    # 反向压栈，保证弹出顺序与原始递归顺序一致
                    for sub_idx in range(len(sub_entries) - 1, -1, -1):
                        sub_entry, sub_is_dir = sub_entries[sub_idx]
                        sub_is_last = (sub_idx == len(sub_entries) - 1)
                        stack.append((sub_entry, sub_prefix, depth + 1, sub_is_last, sub_is_dir))

        if stats_callback:
            stats_callback(stats)

    @classmethod
    def generate(
        cls,
        startpath: str,
        filter_type: int = 0,
        ext_whitelist: List[str] = None,
        skip_binary: bool = True,
        use_gitignore: bool = True,
        extra_ignore_patterns: List[str] = None,
        progress_callback: Optional[Callable] = None,
        cancel_event: Optional[threading.Event] = None,
        performance_settings: Optional[PerformanceSettings] = None,
    ):
        lines = []
        stats_holder = []

        def line_collector(line, is_dir, depth, full_path):
            lines.append(line)

        gen = cls.generate_stream(
            startpath, filter_type, ext_whitelist, skip_binary, use_gitignore,
            extra_ignore_patterns, progress_callback, None, cancel_event,
            performance_settings,
            stats_callback=lambda s: stats_holder.append(s),
            line_callback=line_collector
        )
        for _ in gen:
            pass

        if not stats_holder:
            raise RuntimeError("统计信息获取失败")
        return "\n".join(lines), stats_holder[0]

    @classmethod
    def _count_total_files(
        cls, root, filter_type, ext_whitelist, skip_binary,
        use_gitignore, extra_ignore_patterns, ps, cancel_event
    ):
        cnt = 0
        ignore = set(cls.IGNORE)
        if extra_ignore_patterns:
            ignore.update(extra_ignore_patterns)

        gitignore_spec = None
        if use_gitignore and HAS_PATHSPEC:
            gf = root / '.gitignore'
            if gf.exists():
                try:
                    with open(gf, 'r', encoding='utf-8') as f:
                        gitignore_spec = pathspec.PathSpec.from_lines('gitwildmatch', f)
                except Exception:
                    pass

        stack = [(root, 0)]
        while stack:
            if cancel_event and cancel_event.is_set():
                raise InterruptedError("用户取消预扫描")
            path, depth = stack.pop()
            try:
                for entry in path.iterdir():
                    name = entry.name
                    if name.startswith('.') or entry.is_symlink():
                        continue
                    if any(fnmatch.fnmatch(name, p) for p in ignore):
                        continue
                    if gitignore_spec:
                        try:
                            if gitignore_spec.match_file(str(entry.relative_to(root))):
                                continue
                        except ValueError:
                            continue
                    try:
                        is_dir = entry.is_dir()
                    except Exception:
                        continue
                    if filter_type == 1 and not is_dir:
                        continue
                    if filter_type == 2 and is_dir:
                        continue
                    if ext_whitelist and not is_dir and entry.suffix.lower() not in ext_whitelist:
                        continue
                    if skip_binary and not is_dir and cls._is_binary(str(entry)):
                        continue
                    if is_dir:
                        stack.append((entry, depth + 1))
                    else:
                        cnt += 1
            except (PermissionError, TimeoutError, OSError):
                continue
        return cnt

    @staticmethod
    def _is_binary(path):
        p = Path(path)
        if p.suffix.lower() in TreeGenerator.TEXT_EXTS:
            return False
        try:
            with open(p, 'rb') as f:
                return b'\0' in f.read(8192)
        except (TimeoutError, OSError):
            return True

    @staticmethod
    def _fmt_time(sec):
        if sec < 60:
            return f"{sec:.0f}秒"
        elif sec < 3600:
            return f"{int(sec//60)}分{int(sec%60)}秒"
        else:
            return f"{int(sec//3600)}小时{int((sec%3600)//60)}分"