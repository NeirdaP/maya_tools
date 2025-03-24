from smks_core.src.colors.enums import PrefColor
from smks_core.src.python.file_paths import check_file_exists


class PaletteController:

    @staticmethod
    def get_color_from_path(path, enabled) -> tuple:
        if enabled:
            exists = check_file_exists(path)
            if exists:
                return PrefColor.GREEN.value
            else:
                return PrefColor.RED.value
        else:
            return PrefColor.GRAY.value
