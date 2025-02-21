from smks_core.src.python.file_paths import check_file_exists

from supa.lib.py_tools.qt.config import Color


class PaletteController(object):
    def __init__(self):
        super().__init__()

    @staticmethod
    def get_color_from_path(path, enabled) -> tuple:
        if enabled:
            exists = check_file_exists(path)
            if exists:
                return Color.GREEN
            else:
                return Color.RED
        else:
            return Color.GREY
