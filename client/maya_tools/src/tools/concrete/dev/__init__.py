from maya_tools.src.tools.concrete.dev.attribute_tests import AddAttributeTest
from maya_tools.src.tools.concrete.dev.cmt_unit_test_runner import (
    CMTUnitTestRunnerTool)
from maya_tools.src.tools.concrete.dev.dev_dialog import DevDialog
from maya_tools.src.tools.concrete.dev.eye_dev_dialog_tool import (
    EyeDevToolDialog)
from maya_tools.src.tools.concrete.dev.kabaret_tools_tests import (
    KabaretToolsTest)


DEV_TOOLS = [DevDialog,
             CMTUnitTestRunnerTool,
             KabaretToolsTest,
             AddAttributeTest,
             EyeDevToolDialog,
             ]

__all__ = ['DEV_TOOLS', ]
