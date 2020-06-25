import logging

from supa.tools import Tool, get_toolbox_for


class ToggleVerbose(Tool):

    def title(self):
        return "Verbose"

    def color(self):
        return 50, 255, 58

    def icon(self):
        return "verbose"

    def run(self, session, environment, context_oid):
        logger = logging.getLogger('maya_tools')
        if logger.level == logging.DEBUG:
            logger.setLevel(logging.INFO)
            logger.info("Verbose deactivated")
        else:
            logger.setLevel(logging.DEBUG)
            logger.debug("Verbose activated")


ToggleVerbose(get_toolbox_for(__file__))
