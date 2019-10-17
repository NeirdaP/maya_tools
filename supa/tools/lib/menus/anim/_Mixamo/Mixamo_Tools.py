import traceback
import logging


try:
    from supa.tools.lib.mixamo_tools import mixamo_tools_ui
    # reload(mixamo_tools_ui)
    logger = logging.getLogger(':')
    logger.setLevel(logging.INFO)

    force_init_model = False
    if force_init_model or 'MODEL' not in locals():
        MODEL = mixamo_tools_ui.MixamoToolsUiModel()
    logger.debug('MODEL.connect_mode: {}'.format(MODEL.connect_mode))
    logger.debug('MODEL: {}'.format(MODEL))
    new_ui = mixamo_tools_ui.MixamoToolsUi(MODEL)
    new_ui.show()

except Exception:
    traceback.print_exc()
