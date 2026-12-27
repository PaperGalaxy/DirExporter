import json
import sys
from pathlib import Path


def _get_data_dir():
    if getattr(sys, 'frozen', False):
        base = Path(sys._MEIPASS)
    else:
        base = Path(__file__).parent.parent
    return base / "data"


class Translator:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._cache = {}
            cls._instance._lang = "zh_CN"
        return cls._instance

    def _load_lang(self, lang):
        if lang in self._cache:
            return self._cache[lang]
        path = _get_data_dir() / f"{lang}.json"
        data = {}
        try:
            if path.exists():
                with open(path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
        except Exception:
            data = {}
        self._cache[lang] = data
        return data

    def tr(self, key):
        data = self._load_lang(self._lang)
        return data.get(key, key)

    def set_language(self, lang):
        data = self._load_lang(lang)
        if data:
            self._lang = lang

    def current_language(self):
        return self._lang


translator = Translator()

ALL_LANGUAGES = {
    "zh_CN": "简体中文",
    "zh_TW": "繁體中文",
    "en_US": "English",
    "ja": "日本語",
    "ru": "Русский",
    "de": "Deutsch",
    "fr": "Français",
    "es": "Español"
}