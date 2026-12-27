from pathlib import Path
from typing import List, Tuple, Optional


class FileNavigatorLogic:
    @staticmethod
    def get_siblings(path: str, max_size_mb: int = 0):
        target = Path(path).resolve()
        if not target.exists():
            return [], -1
        parent = target.parent if target.is_file() else target
        try:
            all_entries = sorted(parent.iterdir(), key=lambda x: x.name.lower())
        except:
            return [], -1
        filtered = []
        for p in all_entries:
            if p.is_file() and max_size_mb > 0:
                if p.stat().st_size / (1024 * 1024) > max_size_mb:
                    continue
            filtered.append(p)
        try:
            idx = [i for i, p in enumerate(filtered) if p.resolve() == target][0]
        except IndexError:
            idx = -1
        return filtered, idx

    @staticmethod
    def move_idx(entries: List[Path], idx: int, delta: int):
        new_idx = idx + delta
        if 0 <= new_idx < len(entries):
            return entries[new_idx]
        return None

    @staticmethod
    def tree_with_depth(path: str, max_depth: int = 1, max_size_mb: int = 0):
        target = Path(path).resolve()
        if not target.exists():
            return []
        root = target if target.is_dir() else target.parent
        result = []

        stack = [(root, 0)]
        while stack:
            p, depth = stack.pop()
            if depth > max_depth:
                continue
            result.append((p, depth, p.is_dir()))
            if depth == max_depth or not p.is_dir():
                continue
            try:
                entries = sorted(p.iterdir(), key=lambda x: x.name.lower())
            except OSError:
                continue
            for e in reversed(entries):
                if e.is_file() and max_size_mb > 0:
                    try:
                        if e.stat().st_size / (1024 * 1024) > max_size_mb:
                            continue
                    except OSError:
                        continue
                stack.append((e, depth + 1))
        return result