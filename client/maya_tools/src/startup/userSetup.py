import traceback
from maya import cmds

try:
    from maya_tools.src.services.maya_tools_install import install
    from ayon_maya.api import lib

    def install_maya_tools():
        install(None, None, None)

    if not lib.IS_HEADLESS:
        cmds.evalDeferred(
                install_maya_tools,
                lowestPriority=True
            )

except Exception as e:
    traceback.print_exc()