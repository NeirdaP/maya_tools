import logging
import maya.utils

myLogger = logging.getLogger("MyLogger")
myLogger.propagate = False
handler = maya.utils.MayaGuiLogHandler()
handler.setLevel(logging.INFO)
formatter = logging.Formatter("%(asctime)s %(message)s")
handler.setFormatter(formatter)
myLogger.addHandler(handler)

myLogger.warning('is when this event was logged.')