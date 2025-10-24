from smks_core.src.smks_utils.colors import PrefColor


def get_color_from_path(exists, enabled):
    if enabled:
        if exists:
            return PrefColor.GREEN.value
        else:
            return PrefColor.RED.value
    else:
        return PrefColor.MAYA_BUTTON.value
