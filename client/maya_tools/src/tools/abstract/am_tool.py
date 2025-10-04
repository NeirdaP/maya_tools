from typing import Tuple

from maya_tools.src.tools.abstract.tool import Tool
from maya_tools.src.tools.abstract.run_mel_tool import RunMELTool

SPACE = ' ' * 4


def setup():
    import os
    import sys
    from smks_core.src.logging.singletons import LOGGER
    import maya.mel as mel
    from maya_tools.src.lib.mel_tools import am as am_module


    # maya_tools/src/lib/mel_tools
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
    _icon_name = "automonk"

    def color(self):
        return 250, 90, 220

    def run(self):
        import maya.mel as mel

        setup()
        mel.eval("source \"%s\"" % self.get_mel_file())


class AMTool(Tool):
    _icon_name = "automonk"
    def color(self) -> Tuple[int, int, int]:
        return self.ToolColor.VIOLET

    def run(self):
        setup()
