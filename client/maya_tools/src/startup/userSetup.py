import traceback
from maya import cmds

try:
    from ayon_maya.api import lib
    from maya_tools.src.tools import first_install

    if not lib.IS_HEADLESS:
        cmds.evalDeferred(first_install, lowestPriority=True)

except Exception as e:
    traceback.print_exc()
    print(f'Failed to install maya_tools: {e}')
