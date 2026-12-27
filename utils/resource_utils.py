import sys
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def get_resource_path(relative_path: str) -> str:
    try:
        if getattr(sys, 'frozen', False):
            base_path = Path(sys._MEIPASS)
        else:
            base_path = Path(__file__).parent.parent

        target = base_path / relative_path
        if target.exists():
            return str(target)
        else:
            logger.warning(f"资源文件未找到: {target}")
            return ""
    except Exception as e:
        logger.error(f"获取资源路径时发生异常: {e}")
        return ""


def get_icon_path() -> str:
    if sys.platform == "darwin":
        path = get_resource_path("resources/logo.icns")
        if not path:
            path = get_resource_path("resources/logo.png")
        return path
    elif sys.platform == "win32":
        return get_resource_path("resources/logo.ico")
    else:
        return get_resource_path("resources/logo.png")