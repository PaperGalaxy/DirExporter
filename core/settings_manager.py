import sys
import platform
import subprocess
from pathlib import Path
from PySide6.QtCore import QSettings


class SettingsManager:
    def __init__(self):
        self.s = QSettings("徐嘉宏", "DirExporter")
        if not self.s.contains("close_action"):
            self.s.setValue("close_action", 1)

    def get(self, key, default=None):
        return self.s.value(key, default)

    def set(self, key, val):
        self.s.setValue(key, val)

    def get_theme_mode(self):
        return self.s.value("theme", 0, int)

    def set_theme_mode(self, mode):
        self.s.setValue("theme", mode)

    def get_autostart(self):
        return self.s.value("autostart", False, bool)

    def set_autostart(self, enabled):
        self.s.setValue("autostart", enabled)
        self._apply_autostart(enabled)

    def _apply_autostart(self, enabled):
        name = "DirExporter"
        try:
            if platform.system() == "Darwin":
                plist = Path.home() / "Library/LaunchAgents/com.galaxyray.direxporter.plist"
                if enabled:
                    exe = sys.executable
                    args = [] if getattr(sys, 'frozen', False) else [str(Path(__file__).parent.parent / 'main.py')]
                    content = f'''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>Label</key><string>com.galaxyray.direxporter</string>
<key>ProgramArguments</key><array>
    <string>{exe}</string>
    {''.join(f'<string>{a}</string>' for a in args)}
</array>
<key>RunAtLoad</key><true/>
</dict></plist>'''
                    plist.write_text(content, encoding='utf-8')
                    subprocess.run(["launchctl", "load", str(plist)])
                else:
                    if plist.exists():
                        subprocess.run(["launchctl", "unload", str(plist)])
                        plist.unlink()
                return True
            elif platform.system() == "Windows":
                import winreg
                key = winreg.HKEY_CURRENT_USER
                subkey = r"Software\Microsoft\Windows\CurrentVersion\Run"
                with winreg.OpenKey(key, subkey, 0, winreg.KEY_SET_VALUE) as reg:
                    if enabled:
                        exe = f'"{sys.executable}"' if getattr(sys, 'frozen', False) else f'"{sys.executable}" "{Path(__file__).parent.parent / "main.py"}"'
                        winreg.SetValueEx(reg, name, 0, winreg.REG_SZ, exe)
                    else:
                        try:
                            winreg.DeleteValue(reg, name)
                        except:
                            pass
                return True
            else:
                return True
        except Exception:
            return False

    def get_close_action(self):
        return self.s.value("close_action", 1, int)

    def set_close_action(self, action):
        self.s.setValue("close_action", action)

    def get_default_filter_type(self):
        return self.s.value("default_filter_type", 0, int)

    def set_default_filter_type(self, filter_type):
        self.s.setValue("default_filter_type", filter_type)

    def get_ext_whitelist(self):
        return self.s.value("ext_whitelist", "", str)

    def set_ext_whitelist(self, whitelist):
        self.s.setValue("ext_whitelist", whitelist)

    def get_skip_binary(self):
        return self.s.value("skip_binary", True, bool)

    def set_skip_binary(self, enabled):
        self.s.setValue("skip_binary", enabled)

    def get_use_gitignore(self):
        return self.s.value("use_gitignore", True, bool)

    def set_use_gitignore(self, enabled):
        self.s.setValue("use_gitignore", enabled)

    def get_default_export_dir(self):
        val = self.s.value("default_export_dir", "", str)
        if val:
            try:
                p = Path(val)
                if p.exists() and p.is_dir():
                    return str(p)
            except Exception:
                pass
        return str(Path.home() / "Downloads")

    def set_default_export_dir(self, path):
        self.s.setValue("default_export_dir", path)

    def _get_mac_system_language(self):
        try:
            result = subprocess.run(
                ["defaults", "read", "NSGlobalDomain", "AppleLanguages"],
                capture_output=True, text=True
            )
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                for line in lines:
                    if '(' in line and ')' in line:
                        continue
                    lang = line.strip().strip('"').strip(',')
                    if lang.startswith("zh"):
                        if "zh-Hant" in lang or "zh-TW" in lang or "zh-HK" in lang:
                            return "zh_TW"
                        return "zh_CN"
                    if lang.startswith("en"):
                        return "en_US"
                    if lang.startswith("ja"):
                        return "ja"
                    if lang.startswith("ru"):
                        return "ru"
                    if lang.startswith("de"):
                        return "de"
                    if lang.startswith("fr"):
                        return "fr"
                    if lang.startswith("es"):
                        return "es"
        except Exception:
            pass
        return None

    def get_language(self):
        lang = self.s.value("language", "")
        if lang and lang != "system":
            return lang

        if platform.system() == "Darwin":
            mac_lang = self._get_mac_system_language()
            if mac_lang:
                return mac_lang

        try:
            from PySide6.QtCore import QLocale
            code = QLocale.system().name()
            if code.startswith("zh"):
                if any(x in code for x in ["Hant", "TW", "HK", "MO"]):
                    return "zh_TW"
                return "zh_CN"
            if code.startswith("en"):
                return "en_US"
            if code.startswith("ja"):
                return "ja"
            if code.startswith("ru"):
                return "ru"
            if code.startswith("de"):
                return "de"
            if code.startswith("fr"):
                return "fr"
            if code.startswith("es"):
                return "es"
        except:
            pass

        try:
            import locale
            loc = locale.getdefaultlocale()
            if loc and loc[0]:
                lc = loc[0]
                if lc.startswith("zh"):
                    if any(x in lc for x in ["TW", "HK", "MO"]):
                        return "zh_TW"
                    return "zh_CN"
                if lc.startswith("en"):
                    return "en_US"
                if lc.startswith("ja"):
                    return "ja"
                if lc.startswith("ru"):
                    return "ru"
                if lc.startswith("de"):
                    return "de"
                if lc.startswith("fr"):
                    return "fr"
                if lc.startswith("es"):
                    return "es"
        except:
            pass

        return "en_US"

    def set_language(self, lang):
        self.s.setValue("language", lang)

    def get_custom_ignore_patterns(self):
        val = self.s.value("custom_ignore", "")
        return [p.strip() for p in val.split("\n") if p.strip()] if val else []

    def set_custom_ignore_patterns(self, patterns):
        self.s.setValue("custom_ignore", "\n".join(patterns))

    def get_font_family(self):
        return self.s.value("font_family", "", str)

    def set_font_family(self, family):
        self.s.setValue("font_family", family)

    def get_font_size(self):
        return self.s.value("font_size", 9, int)

    def set_font_size(self, size):
        self.s.setValue("font_size", size)

    def get_shortcut(self, action_id):
        return self.s.value(f"shortcut_{action_id}", "", str)

    def set_shortcut(self, action_id, seq):
        self.s.setValue(f"shortcut_{action_id}", seq)

    def get_auto_refresh(self):
        return self.s.value("auto_refresh", False, bool)

    def set_auto_refresh(self, enabled):
        self.s.setValue("auto_refresh", enabled)