import traceback
from maya import cmds

try:
    from ayon_maya.api import lib
    from maya_tools.src.tools import install

    def install_maya_tools():
        install(None, None, None)

    if not lib.IS_HEADLESS:
        cmds.evalDeferred(install_maya_tools, lowestPriority=True)

except Exception as e:
    traceback.print_exc()
    print(f'Failed to install maya_tools: {e}')
