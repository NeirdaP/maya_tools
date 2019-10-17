try:
    print 'Set Logging'
    import logging
    from supa.tools.lib.py_tools.maya import maya_logging
    def reset():
        logging.getLogger('').handlers = []
        logging.getLogger(maya_logging.NAME).handlers = []
        # reload(maya_logging)
    reset()

    logger = maya_logging.set(logging.DEBUG)

except Exception:
    import traceback
    traceback.print_exc()
