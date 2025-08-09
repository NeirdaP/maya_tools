import traceback
from smks_core.src.logging.singletons import LOGGER

try:
    from maya_tools.supa.lib.py_tools.features.mixamo_tools import mixamo_tools_dialog

    force_init_model = False
    if force_init_model or 'MODEL' not in locals():
        MODEL = mixamo_tools_dialog.MixamoToolsDialogModel()
    LOGGER.debug('MODEL.connect_mode: {}'.format(MODEL.connect_mode))
    LOGGER.debug('MODEL: {}'.format(MODEL))
    new_ui = mixamo_tools_dialog.MixamoToolsWidget(MODEL)
    new_ui.show()

except Exception:
    traceback.print_exc()
