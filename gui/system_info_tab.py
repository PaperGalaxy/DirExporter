from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QGridLayout, QGroupBox
from PySide6.QtCore import QTimer
import platform
import psutil
import subprocess


class SystemInfoTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._update_resources)
        self.timer.start(2000)
        self._update_hardware()
        self._update_resources()

    def setup_ui(self):
        layout = QVBoxLayout(self)

        hw = QGroupBox("硬件配置")
        hl = QGridLayout(hw)
        self.cpu_label = QLabel()
        self.mem_label = QLabel()
        self.gpu_label = QLabel()
        self.os_label = QLabel()
        hl.addWidget(QLabel("CPU:"), 0, 0)
        hl.addWidget(self.cpu_label, 0, 1)
        hl.addWidget(QLabel("内存:"), 1, 0)
        hl.addWidget(self.mem_label, 1, 1)
        hl.addWidget(QLabel("GPU:"), 2, 0)
        hl.addWidget(self.gpu_label, 2, 1)
        hl.addWidget(QLabel("操作系统:"), 3, 0)
        hl.addWidget(self.os_label, 3, 1)
        layout.addWidget(hw)

        res = QGroupBox("实时资源使用")
        rl = QGridLayout(res)
        self.cpu_usage = QLabel()
        self.mem_usage = QLabel()
        self.disk_usage = QLabel()
        rl.addWidget(QLabel("CPU 使用率:"), 0, 0)
        rl.addWidget(self.cpu_usage, 0, 1)
        rl.addWidget(QLabel("内存 使用率:"), 1, 0)
        rl.addWidget(self.mem_usage, 1, 1)
        rl.addWidget(QLabel("磁盘 (根分区) 使用率:"), 2, 0)
        rl.addWidget(self.disk_usage, 2, 1)
        layout.addWidget(res)
        layout.addStretch()

    def _update_hardware(self):
        self.cpu_label.setText(platform.processor() or platform.machine())
        self.mem_label.setText(f"{psutil.virtual_memory().total / (1024**3):.1f} GB")
        self.gpu_label.setText(self._get_gpu() or "未检测到")
        self.os_label.setText(f"{platform.system()} {platform.release()}")

    def _get_gpu(self):
        system = platform.system()
        if system == "Darwin":
            try:
                r = subprocess.run(["system_profiler", "SPDisplaysDataType"], capture_output=True, text=True)
                for line in r.stdout.splitlines():
                    if "Chipset Model" in line:
                        return line.split(":")[1].strip()
                return "Apple (Metal)"
            except Exception:
                return "未知"
        elif system == "Windows":
            # 使用更可靠的 pywin32 或直接读取注册表
            try:
                # 尝试从注册表读取
                import winreg
                key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                    r"SYSTEM\CurrentControlSet\Control\Class\{4d36e968-e325-11ce-bfc1-08002be10318}\0000")
                name, _ = winreg.QueryValueEx(key, "DriverDesc")
                winreg.CloseKey(key)
                return name
            except Exception:
                # 回退到 wmic
                try:
                    r = subprocess.run(["wmic", "path", "win32_videocontroller", "get", "name"],
                                       capture_output=True, text=True, shell=False)
                    for line in r.stdout.splitlines()[1:]:
                        if line.strip():
                            return line.strip()
                except Exception:
                    pass
                return "未知"
        elif system == "Linux":
            try:
                # 使用更安全的子进程调用
                r = subprocess.run(["lspci", "-v"], capture_output=True, text=True)
                for line in r.stdout.splitlines():
                    if "VGA" in line or "3D" in line:
                        return line.split(":")[-1].strip()
                return "未知"
            except Exception:
                return "未知"
        return "未知"

    def _update_resources(self):
        cpu = psutil.cpu_percent(interval=0.5)
        self.cpu_usage.setText(f"{cpu:.1f}%")
        mem = psutil.virtual_memory()
        self.mem_usage.setText(f"{mem.percent:.1f}% ({mem.used / (1024**3):.1f} GB / {mem.total / (1024**3):.1f} GB)")
        disk = psutil.disk_usage("/")
        self.disk_usage.setText(f"{disk.percent:.1f}% (可用 {disk.free / (1024**3):.1f} GB)")