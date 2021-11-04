import logging
from supa.tools import RunMELTool, Tool

SPACE = ' ' * 4


class PrintHandler(logging.StreamHandler):

    def emit(self, record):
        print self.format(record)
        self.flush()


def setup():
    import os
    import sys
    from smks_core.utils.python import logging_tools
    import maya.mel as mel
    from supa.lib.mel_tools import am as am_module

    LOGGER = logging_tools.get_smks_core_logger()

    # maya_tools/supa/lib/mel_tools
    # am_root = os.path.join(os.path.dirname(os.path.dirname(__file__)))
    am_root = os.path.dirname(os.path.dirname(am_module.__file__))

    MAYA_SCRIPT_PATH = os.environ.get("MAYA_SCRIPT_PATH", "")
    MAYA_SCRIPT_PATH = MAYA_SCRIPT_PATH.split(';')

    if am_root not in MAYA_SCRIPT_PATH:
        LOGGER.debug(
            'Adding am_root {} to MAYA_SCRIPT_PATH...'.format(am_root))
        MAYA_SCRIPT_PATH.append(am_root)
        os.environ["MAYA_SCRIPT_PATH"] = ';'.join(MAYA_SCRIPT_PATH)
    LOGGER.debug("SETUP AM:")
    for path in MAYA_SCRIPT_PATH:
        LOGGER.debug('{}- {}'.format(SPACE, path))
    mel.eval("rehash; source \"am/amSrc.mel\";")

    sys.path.append(am_root)
    sys.path.append(os.path.join(am_root, "am", "python"))


class AMMELTool(RunMELTool):

    def __init__(self, toolbox):
        super(AMMELTool, self).__init__(toolbox)

    def color(self):
        return 250, 90, 220

    def icon(self):
        return "automonk"

    def run(self, session, environment, context_oid):
        import maya.mel as mel

        setup()
        mel.eval("source \"%s\"" % self.get_mel_file())


class AMTool(Tool):

    def __init__(self, toolbox):
        super(AMTool, self).__init__(toolbox)

    def color(self):
        return 250, 90, 220

    def icon(self):
        return "automonk"

    def run(self, session, environment, context_oid):
        setup()
