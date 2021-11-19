import traceback
from smks_core.utils.python import logging_tools


try:
    from supa.lib.py_tools.features.mixamo_tools import mixamo_tools_dialog

    force_init_model = False
    if force_init_model or 'MODEL' not in locals():
        MODEL = mixamo_tools_dialog.MixamoToolsDialogModel()
    LOGGER.debug('MODEL.connect_mode: {}'.format(MODEL.connect_mode))
    LOGGER.debug('MODEL: {}'.format(MODEL))
    new_ui = mixamo_tools_dialog.MixamoToolsDialog(MODEL)
    new_ui.show()

except Exception:
    traceback.print_exc()
