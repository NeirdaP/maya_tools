try:
    import logging
    from smks_core.utils.maya import maya_logging

    def reset():
        logging.getLogger('').handlers = []
        logging.getLogger(maya_logging.NAME).handlers = []
    reset()

    logger = maya_logging.set(logging.DEBUG)

except Exception:
    import traceback
    traceback.print_exc()
