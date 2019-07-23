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
    import maya.mel as mel
    import logging

    logger = logging.getLogger('setup')
    logger.setLevel(logging.DEBUG)

    am_root = os.path.join(os.path.dirname(os.path.dirname(__file__)))

    MAYA_SCRIPT_PATH = os.environ.get("MAYA_SCRIPT_PATH", "")
    MAYA_SCRIPT_PATH = MAYA_SCRIPT_PATH.split(';')

    if am_root not in MAYA_SCRIPT_PATH:
        logger.debug(
            'Adding am_root {} to MAYA_SCRIPT_PATH...'.format(am_root))
        MAYA_SCRIPT_PATH.append(am_root)
        os.environ["MAYA_SCRIPT_PATH"] = ';'.join(MAYA_SCRIPT_PATH)
    logger.debug("SETUP AM:")
    for path in MAYA_SCRIPT_PATH:
        logger.debug('{}- {}'.format(SPACE, path))
    mel.eval("rehash; source \"am/amSrc.mel\";")

    sys.path.append(am_root)
    sys.path.append(os.path.join(am_root, "am", "python"))

    logger = logging.getLogger('automonk')
    if not logger.handlers:
        logger.addHandler(PrintHandler(sys.stdout))
    logger.setLevel(logging.DEBUG)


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
