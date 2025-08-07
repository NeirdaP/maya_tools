from smks_core.src.colors.enums import PrefColor
from smks_core.src.python.file_paths.checks import check_file_exists


def get_color_from_path(exists, enabled):
    if enabled:
        if exists:
            return PrefColor.GREEN.value
        else:
            return PrefColor.RED.value
    else:
        return PrefColor.MAYA_BUTTON.value
