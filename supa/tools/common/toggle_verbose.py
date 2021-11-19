from smks_core.utils.python import logging_tools

from supa.tools import Tool, get_toolbox_for


class ToggleVerbose(Tool):

    def title(self):
        return "Verbose"

    def color(self):
        return 50, 255, 58

    def icon(self):
        return "verbose"

    def run(self, session, environment, context_oid):
        logger = LOGGER.getLogger('maya_tools')
        if logger.level == LOGGER.DEBUG:
            logger.setLevel(LOGGER.INFO)
            logger.info("Verbose deactivated")
        else:
            logger.setLevel(LOGGER.DEBUG)
            logger.debug("Verbose activated")


ToggleVerbose(get_toolbox_for(__file__))
