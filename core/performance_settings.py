from PySide6.QtCore import QSettings


class PerformanceSettings:
    def __init__(self):
        self.s = QSettings("徐嘉宏", "DirExporter")
        # 默认值字典
        self._defaults = {
            "perf_max_file_count": 0,
            "perf_max_depth": 0,
            "perf_count_lines": True,
            "perf_skip_large_files": True,
            "perf_large_file_threshold": 10,
            "perf_warning_memory": 90.0,
            "perf_warning_cpu": 90.0,
            "perf_adaptive_mode": True,
            "perf_enable_prescan": False,
        }

    def get(self, key):
        return self.s.value(key, self._defaults.get(key))

    def set(self, key, val):
        self.s.setValue(key, val)

    # 保留方法名方便调用
    def get_max_file_count(self):
        return self.s.value("perf_max_file_count", 0, int)

    def set_max_file_count(self, v):
        self.s.setValue("perf_max_file_count", v)

    def get_max_depth(self):
        return self.s.value("perf_max_depth", 0, int)

    def set_max_depth(self, v):
        self.s.setValue("perf_max_depth", v)

    def get_count_lines_enabled(self):
        return self.s.value("perf_count_lines", True, bool)

    def set_count_lines_enabled(self, v):
        self.s.setValue("perf_count_lines", v)

    def get_skip_large_files(self):
        return self.s.value("perf_skip_large_files", True, bool)

    def set_skip_large_files(self, v):
        self.s.setValue("perf_skip_large_files", v)

    def get_large_file_threshold_mb(self):
        return self.s.value("perf_large_file_threshold", 10, int)

    def set_large_file_threshold_mb(self, v):
        self.s.setValue("perf_large_file_threshold", v)

    def get_warning_memory_threshold(self):
        return self.s.value("perf_warning_memory", 90.0, float)

    def set_warning_memory_threshold(self, v):
        self.s.setValue("perf_warning_memory", v)

    def get_warning_cpu_threshold(self):
        return self.s.value("perf_warning_cpu", 90.0, float)

    def set_warning_cpu_threshold(self, v):
        self.s.setValue("perf_warning_cpu", v)

    def get_adaptive_mode(self):
        return self.s.value("perf_adaptive_mode", True, bool)

    def set_adaptive_mode(self, v):
        self.s.setValue("perf_adaptive_mode", v)

    def get_enable_prescan(self):
        return self.s.value("perf_enable_prescan", False, bool)

    def set_enable_prescan(self, v):
        self.s.setValue("perf_enable_prescan", v)