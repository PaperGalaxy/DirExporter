import psutil
from typing import Tuple


class SystemMonitor:
    @staticmethod
    def mem():
        return psutil.virtual_memory().percent

    @staticmethod
    def cpu(interval: float = 0.5):
        return psutil.cpu_percent(interval=interval)

    @staticmethod
    def disk(path: str = "/"):
        usage = psutil.disk_usage(path)
        return usage.percent, usage.free / (1024 ** 3)