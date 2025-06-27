try:
    print('Set Logging')
    from smks_core.src.logging.singletons import LOGGER
    from smks_core.utils.maya import maya_logging
    def reset():
        LOGGER.getLogger('').handlers = []
        LOGGER.getLogger(maya_LOGGER.NAME).handlers = []
        # reload(maya_logging)
    reset()

    logger = maya_LOGGER.set()

except Exception:
    import traceback
    traceback.print_exc()
