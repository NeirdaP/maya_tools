from smks_core.pipe.path_tools import check_file_exists

from supa.lib.py_tools.qt import lib


class PaletteController(object):
    def __init__(self):
        super().__init__()

    @staticmethod
    def get_color_from_path(path, enabled, indent=0):
        if enabled:
            exists = check_file_exists(path)
            if exists:
                return lib.GREEN
            else:
                return lib.RED
        else:
            return lib.GREY
