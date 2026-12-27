from pathlib import Path
from typing import Dict, Optional


def count_nonempty_lines(p: Path) -> int:
    try:
        size = p.stat().st_size
        if size > 10 * 1024 * 1024:
            with open(p, 'rb') as f:
                sample = f.read(1024 * 1024).decode('utf-8', errors='ignore')
                cnt = sum(1 for line in sample.splitlines() if line.strip())
            return int(cnt * (size / (1024 * 1024)))
        else:
            with open(p, 'r', encoding='utf-8', errors='ignore') as f:
                return sum(1 for line in f.readlines() if line.strip())
    except (TimeoutError, OSError, UnicodeDecodeError):
        return 0


class TreeStatistics:
    def __init__(self):
        self.total_files = 0
        self.total_dirs = 0
        self.language_counts: Dict[str, int] = {}
        self.total_code_lines = 0
        self.language_lines: Dict[str, int] = {}
        self.max_file_size = 0
        self.max_file_path = ""
        self.total_size = 0
        self.max_depth = 0

    def add_file(self, p: Path, depth: int = 0, lines: Optional[int] = None):
        self.total_files += 1
        ext = p.suffix.lower()
        if ext:
            self.language_counts[ext] = self.language_counts.get(ext, 0) + 1

        if lines is None:
            lines = count_nonempty_lines(p)
        self.total_code_lines += lines
        if ext:
            self.language_lines[ext] = self.language_lines.get(ext, 0) + lines

        try:
            size = p.stat().st_size
        except OSError:
            size = 0
        self.total_size += size
        if size > self.max_file_size:
            self.max_file_size = size
            self.max_file_path = str(p)

        if depth > self.max_depth:
            self.max_depth = depth

    def add_dir(self, depth: int = 0):
        self.total_dirs += 1
        if depth > self.max_depth:
            self.max_depth = depth

    def to_dict(self):
        return {
            "total_files": self.total_files,
            "total_dirs": self.total_dirs,
            "total_code_lines": self.total_code_lines,
            "language_counts": self.language_counts,
            "language_lines": self.language_lines,
            "max_file_size": self.max_file_size,
            "max_file_path": self.max_file_path,
            "total_size": self.total_size,
            "max_depth": self.max_depth,
        }