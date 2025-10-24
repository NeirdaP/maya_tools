from smks_core.src.smks_utils.logging import LOGGER
import maya.utils

myLogger = LOGGER.getLogger("MyLogger")
myLogger.propagate = False
handler = maya.utils.MayaGuiLogHandler()
handler.setLevel(LOGGER.INFO)
formatter = LOGGER.Formatter("%(asctime)s %(message)s")
handler.setFormatter(formatter)
myLogger.addHandler(handler)

myLogger.warning('is when this event was logged.')